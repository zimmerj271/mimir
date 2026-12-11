"""Scripted deterministic provider for offline inference contract tests."""

import asyncio
from collections.abc import AsyncGenerator
from dataclasses import dataclass

from mimir_backend.inference import (
    CancellationToken,
    Cancelled,
    Completed,
    Failed,
    Interrupted,
    ProviderEvent,
    ProviderRequest,
    TextDelta,
    Usage,
)


@dataclass(frozen=True)
class FakeStep:
    payload: ProviderEvent
    # An explicit test-controlled gate; no wall-clock timing or network I/O.
    gate: asyncio.Event | None = None


class FakeInferenceProvider:
    """Replay immutable steps with request-local cursors and cancellation."""

    def __init__(self, steps: tuple[FakeStep, ...]) -> None:
        terminal_types = (Completed, Failed, Cancelled, Interrupted)
        if not steps or not isinstance(steps[-1].payload, terminal_types):
            raise ValueError("A fake script must end in exactly one terminal outcome")
        usage_seen = False
        for step in steps[:-1]:
            if isinstance(step.payload, terminal_types):
                raise ValueError(
                    "A fake script must end in exactly one terminal outcome"
                )
            if isinstance(step.payload, Usage):
                if usage_seen:
                    raise ValueError("A fake script may contain usage only once")
                usage_seen = True
            elif isinstance(step.payload, TextDelta) and usage_seen:
                raise ValueError("Fake text must precede usage")
        self._steps = steps

    async def stream(
        self, request: ProviderRequest, cancellation: CancellationToken
    ) -> AsyncGenerator[ProviderEvent]:
        for step in self._steps:
            if step.gate is not None:
                await self._wait(step.gate, cancellation)
            if cancellation.requested:
                yield Cancelled()
                return
            yield step.payload

    async def _wait(self, gate: asyncio.Event, cancellation: CancellationToken) -> None:
        opened = asyncio.create_task(gate.wait())
        cancelled = asyncio.create_task(cancellation.wait())
        try:
            await asyncio.wait((opened, cancelled), return_when=asyncio.FIRST_COMPLETED)
        finally:
            opened.cancel()
            cancelled.cancel()
            await asyncio.gather(opened, cancelled, return_exceptions=True)
