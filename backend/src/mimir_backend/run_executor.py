"""Execute one durable, trusted owner-scoped run independently of HTTP or SSE."""

import asyncio
from collections.abc import AsyncGenerator
from contextlib import aclosing
from dataclasses import dataclass
from typing import Literal, Protocol
from uuid import UUID

from mimir_backend.canonical_text import CanonicalTextTooLarge, InvalidCanonicalText
from mimir_backend.inference import (
    CancellationToken,
    Cancelled,
    Failed,
    FailureCode,
    InferenceFailure,
    InferenceRequest,
    InferenceService,
    Interrupted,
    InvalidInferenceRequest,
    ModelRegistry,
    Terminal,
    TextDelta,
    UnknownModel,
    UnsupportedCapability,
    Usage,
)
from mimir_backend.working_context import (
    ContextDiagnostics,
    ContextInput,
    HistoryTurn,
    WorkingContextAssembler,
)

type TerminalState = Literal["completed", "failed", "cancelled", "interrupted"]
type RunState = Literal["pending", "running"] | TerminalState


class RunUnavailable(Exception):
    """The run is absent, foreign or concealed by an established fence."""


class RunLeaseLost(Exception):
    """The executor no longer has authority to change durable state."""


class RunStorageError(Exception):
    """Redacted runtime storage error. The database remains authoritative."""


class RunSettled(Exception):
    """A competing terminal transaction already resolved this generation."""

    def __init__(self, state: TerminalState) -> None:
        super().__init__(state)
        self.state = state


@dataclass(frozen=True, slots=True)
class RunTarget:
    """An internal dispatch target, with the owner established by trusted code."""

    owner_id: UUID
    run_id: UUID
    job_id: UUID | None = None
    correlation_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class RunLease:
    target: RunTarget
    token: UUID
    generation: int
    model_config_id: str


@dataclass(frozen=True, slots=True)
class RunContext:
    inputs: ContextInput
    history: AsyncGenerator[HistoryTurn]
    standalone: bool = False


class RunStore(Protocol):
    """Each call ends its own transaction before returning to the executor."""

    async def claim(self, target: RunTarget) -> RunLease | RunState: ...
    async def load_context(self, lease: RunLease) -> RunContext: ...
    async def begin_attempt(
        self, lease: RunLease, provider_config_id: str, diagnostics: ContextDiagnostics
    ) -> bool: ...
    async def renew(self, lease: RunLease) -> bool: ...
    async def checkpoint(self, lease: RunLease, sequence: int, delta: str) -> None: ...
    async def finish(
        self, lease: RunLease, terminal: Terminal, usage: Usage | None = None
    ) -> TerminalState: ...


class RunExecutor:
    """Run the same inference path for either kind of durably submitted work.

    The worker dispatches a trusted target. Reprocessing that target can claim
    pending work or interrupt expired execution, but cannot regenerate it.
    """

    def __init__(
        self,
        store: RunStore,
        models: ModelRegistry,
        inference: InferenceService,
        assembler: WorkingContextAssembler,
        *,
        heartbeat_seconds: float = 30,
    ) -> None:
        if not 0 < heartbeat_seconds < float("inf"):
            raise ValueError("Run heartbeat must be finite and positive")
        self._store = store
        self._models = models
        self._inference = inference
        self._assembler = assembler
        self._heartbeat_seconds = heartbeat_seconds

    async def execute(self, target: RunTarget) -> RunState:
        claim = await self._store.claim(target)
        if not isinstance(claim, RunLease):
            return claim

        cancellation = CancellationToken()
        generation = asyncio.create_task(self._generate(claim, cancellation))
        heartbeat = asyncio.create_task(self._maintain_lease(claim, cancellation))
        try:
            await asyncio.wait(
                {generation, heartbeat}, return_when=asyncio.FIRST_COMPLETED
            )
            if generation.done():
                return generation.result()
            return heartbeat.result()
        except RunSettled as outcome:
            return outcome.state
        finally:
            cancellation.cancel()
            for task in (generation, heartbeat):
                if not task.done():
                    task.cancel()
            # Await cleanup and retrieve exceptions from both tasks. The selected
            # task's outcome or failure already determines the caller's result.
            await asyncio.gather(generation, heartbeat, return_exceptions=True)

    async def _maintain_lease(
        self, lease: RunLease, cancellation: CancellationToken
    ) -> TerminalState:
        while True:
            await asyncio.sleep(self._heartbeat_seconds)
            if await self._store.renew(lease):
                cancellation.cancel()
                return await self._store.finish(lease, Cancelled())

    async def _generate(
        self, lease: RunLease, cancellation: CancellationToken
    ) -> TerminalState:
        try:
            model = self._models.model(lease.model_config_id)
            context_input = await self._store.load_context(lease)
            async with aclosing(context_input.history) as history:
                if context_input.standalone:
                    context = self._assembler.assemble(
                        context_input.inputs,
                        model,
                        reserved_output_tokens=model.max_output_tokens,
                    )
                else:
                    context = await self._assembler.assemble_run_history(
                        context_input.inputs,
                        model,
                        history,
                        reserved_output_tokens=model.max_output_tokens,
                    )
        except UnknownModel:
            return await self._store.finish(
                lease, Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE)
            )
        except InvalidInferenceRequest, InvalidCanonicalText:
            return await self._store.finish(
                lease, Failed(error_code=FailureCode.INVALID_REQUEST)
            )
        except CanonicalTextTooLarge:
            return await self._store.finish(
                lease, Failed(error_code=FailureCode.PAYLOAD_TOO_LARGE)
            )
        except InferenceFailure as error:
            return await self._store.finish(lease, Failed(error_code=error.code))

        if await self._store.begin_attempt(
            lease, model.provider_config_id, context.diagnostics
        ):
            return await self._store.finish(lease, Cancelled())

        request = InferenceRequest(
            run_id=lease.target.run_id,
            model_config_id=model.model_config_id,
            prompt=context.prompt,
            max_output_tokens=model.max_output_tokens,
        )
        sequence = 0
        usage: Usage | None = None
        terminal: Terminal
        try:
            async with aclosing(
                self._inference.stream(request, cancellation)
            ) as events:
                async for event in events:
                    payload = event.payload
                    if isinstance(payload, TextDelta):
                        await self._store.checkpoint(lease, sequence, payload.text)
                        sequence += 1
                    elif isinstance(payload, Usage):
                        if max(payload.input_tokens, payload.output_tokens) >= 2**63:
                            terminal = Failed(
                                error_code=FailureCode.DEPENDENCY_UNAVAILABLE
                            )
                            break
                        usage = payload
                    elif payload.kind != "started":
                        terminal = payload
                        break
                else:
                    # The T13 service normally emits a terminal event even for
                    # an exhausted or interrupted adapter stream.
                    terminal = Interrupted()
        except UnknownModel, UnsupportedCapability, InvalidCanonicalText:
            terminal = Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE)
        except InvalidInferenceRequest:
            terminal = Failed(error_code=FailureCode.INVALID_REQUEST)
        except CanonicalTextTooLarge:
            terminal = Failed(error_code=FailureCode.PAYLOAD_TOO_LARGE)
        return await self._store.finish(lease, terminal, usage)
