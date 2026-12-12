"""Deterministic application tests for the shared durable executor."""

from dataclasses import dataclass, field
from uuid import UUID

import pytest

from mimir_backend.inference import (
    Capability,
    Completed,
    Failed,
    FailureCode,
    InferenceService,
    Interrupted,
    ModelConfiguration,
    ModelRegistry,
    ProviderConfiguration,
    TextDelta,
    Usage,
)
from mimir_backend.inference_fake import FakeInferenceProvider, FakeStep
from mimir_backend.run_executor import (
    RunContext,
    RunExecutor,
    RunLease,
    RunSettled,
    RunTarget,
)
from mimir_backend.working_context import (
    ContextInput,
    ContextPolicy,
    CountMode,
    CurrentPrompt,
    HistoryTurn,
    MemoryContext,
    MemoryStatus,
    TokenCount,
    WorkingContextAssembler,
)

TARGET = RunTarget(UUID(int=1), UUID(int=2))
LEASE = RunLease(TARGET, UUID(int=3), 1, "synthetic")


@dataclass
class RecordingStore:
    claim_result: object = LEASE
    current: str = "synthetic user input"
    cancelled_before_attempt: bool = False
    winner: str | None = None
    turns: tuple[HistoryTurn, ...] = ()
    calls: list[tuple] = field(default_factory=list)

    async def claim(self, target):
        self.calls.append(("claim", target))
        return self.claim_result

    async def load_context(self, lease):
        assert lease == LEASE
        self.calls.append(("load_context",))
        return RunContext(
            ContextInput(
                CurrentPrompt(self.current), MemoryContext(MemoryStatus.BYPASSED)
            ),
            self.history(),
        )

    async def history(self):
        for turn in self.turns:
            yield turn

    async def begin_attempt(self, lease, provider_config_id, diagnostics):
        assert lease == LEASE
        assert diagnostics.policy_version == "mimir-context-v1"
        self.calls.append(("attempt", provider_config_id))
        return self.cancelled_before_attempt

    async def renew(self, lease):
        pytest.fail("Unexpected heartbeat in deterministic synchronous flow")

    async def checkpoint(self, lease, sequence, delta):
        assert lease == LEASE
        self.calls.append(("checkpoint", sequence, delta))
        if self.winner is not None:
            raise RunSettled(self.winner)

    async def finish(self, lease, terminal, usage=None):
        assert lease == LEASE
        self.calls.append(("finish", terminal, usage))
        return terminal.kind


class CountCharacters:
    def count(self, tokenizer_id, value):
        assert tokenizer_id == "synthetic-tokenizer"
        return TokenCount(len(value), CountMode.EXACT)


class RecordingProvider(FakeInferenceProvider):
    def __init__(self, *events, store):
        super().__init__(tuple(FakeStep(event) for event in events))
        self.store = store

    def stream(self, request, cancellation):
        assert request.request.run_id == TARGET.run_id
        assert self.store.calls[-1] == ("attempt", "synthetic-provider")
        self.store.calls.append(("provider",))
        return super().stream(request, cancellation)


def executor(store, *events, context_tokens=512):
    registry = ModelRegistry(
        (
            ProviderConfiguration(
                provider_config_id="synthetic-provider", endpoint="synthetic"
            ),
        ),
        (
            ModelConfiguration(
                model_config_id="synthetic",
                provider_config_id="synthetic-provider",
                model_id="synthetic-model",
                tokenizer_id="synthetic-tokenizer",
                context_tokens=context_tokens,
                max_output_tokens=2,
                capabilities=frozenset({Capability.STREAMING, Capability.USAGE}),
            ),
        ),
        "synthetic",
    )
    provider = RecordingProvider(*(events or (Completed(),)), store=store)
    inference = InferenceService(registry, {"synthetic-provider": provider})
    assembler = WorkingContextAssembler(
        "Synthetic policy", ContextPolicy(0, 0, 0, 0, 0), CountCharacters()
    )
    return RunExecutor(store, registry, inference, assembler)


@pytest.mark.asyncio
async def test_run_executor_checkpoints_ordered_lossless_text_before_finalizing():
    store = RecordingStore()
    usage = Usage(input_tokens=10, output_tokens=2)
    runner = executor(
        store, TextDelta(text="é e\u0301 "), TextDelta(text=" 🌿\t"), usage, Completed()
    )
    assert await runner.execute(TARGET) == "completed"
    assert store.calls == [
        ("claim", TARGET),
        ("load_context",),
        ("attempt", "synthetic-provider"),
        ("provider",),
        ("checkpoint", 0, "é e\u0301 "),
        ("checkpoint", 1, " 🌿\t"),
        ("finish", Completed(), usage),
    ]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status", ("pending", "running", "completed", "failed", "cancelled", "interrupted")
)
async def test_run_executor_without_a_claim_never_calls_provider(status):
    store = RecordingStore(claim_result=status)
    assert await executor(store).execute(TARGET) == status
    assert store.calls == [("claim", TARGET)]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "event,code",
    (
        (TextDelta(text="bad\x00"), FailureCode.DEPENDENCY_UNAVAILABLE),
        (
            Usage(input_tokens=2**63, output_tokens=0),
            FailureCode.DEPENDENCY_UNAVAILABLE,
        ),
        (TextDelta(text="é" * 524288), FailureCode.PAYLOAD_TOO_LARGE),
    ),
)
async def test_run_executor_invalid_provider_event_preserves_prior_checkpoint(
    event, code
):
    store = RecordingStore()
    run = executor(store, TextDelta(text="prefix"), event, Completed())
    assert await run.execute(TARGET) == "failed"
    assert store.calls[-2:] == [
        ("checkpoint", 0, "prefix"),
        ("finish", Failed(error_code=code), None),
    ]


@pytest.mark.asyncio
async def test_run_executor_records_interruption_without_restarting():
    store = RecordingStore()
    assert (
        await executor(store, TextDelta(text="partial"), Interrupted()).execute(TARGET)
        == "interrupted"
    )
    assert store.calls.count(("provider",)) == 1
    assert store.calls[-2:] == [
        ("checkpoint", 0, "partial"),
        ("finish", Interrupted(), None),
    ]


@pytest.mark.asyncio
async def test_run_executor_no_provider_if_context_over_budget_or_already_cancelled():
    budget = RecordingStore()
    assert await executor(budget, context_tokens=8).execute(TARGET) == "failed"
    assert budget.calls[2:] == [
        ("finish", Failed(error_code=FailureCode.CONTEXT_BUDGET_EXCEEDED), None)
    ]

    cancelled = RecordingStore(cancelled_before_attempt=True)
    assert await executor(cancelled).execute(TARGET) == "cancelled"
    assert cancelled.calls[-1][1].kind == "cancelled"
    assert ("provider",) not in cancelled.calls


@pytest.mark.asyncio
async def test_run_executor_reports_authoritative_terminal_when_its_checkpoint_loses():
    store = RecordingStore(winner="interrupted")
    assert (
        await executor(store, TextDelta(text="late"), Completed()).execute(TARGET)
        == "interrupted"
    )
    assert store.calls[-1] == ("checkpoint", 0, "late")
