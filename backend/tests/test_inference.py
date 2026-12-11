"""T13: INFER-01 port/fake and INF-01/INF-02 stream-only acceptance."""

import asyncio
from collections.abc import AsyncGenerator
from uuid import UUID

import pytest
from pydantic import ValidationError

from mimir_backend.canonical_text import MAX_TEXT_BYTES
from mimir_backend.inference import (
    CancellationToken,
    Cancelled,
    Capability,
    Completed,
    Failed,
    FailureCode,
    InferenceFailure,
    InferenceRequest,
    InferenceService,
    Interrupted,
    InvalidInferenceRequest,
    ModelConfiguration,
    ModelRegistry,
    ProviderConfiguration,
    ProviderEvent,
    ProviderRequest,
    Started,
    TextDelta,
    UnknownModel,
    UnsupportedCapability,
    Usage,
)
from mimir_backend.inference_fake import FakeInferenceProvider, FakeStep

RUN = UUID("00000000-0000-7000-8000-000000000001")
OTHER_RUN = UUID("00000000-0000-7000-8000-000000000002")


def model(**overrides):
    return ModelConfiguration(
        **{
            "model_config_id": "default",
            "provider_config_id": "local",
            "model_id": "fake-model",
            "context_tokens": 4096,
            "max_output_tokens": 1024,
            "tokenizer_id": "fake-tokenizer",
            "capabilities": frozenset(Capability),
            **overrides,
        }
    )


def registry(*models):
    return ModelRegistry(
        (ProviderConfiguration(provider_config_id="local", endpoint="test://offline"),),
        models or (model(),),
        "default",
    )


def request(**overrides):
    return InferenceRequest(
        **{
            "run_id": RUN,
            "prompt": "Synthetic private prompt",
            "max_output_tokens": 32,
            **overrides,
        }
    )


def fake(*payloads):
    return FakeInferenceProvider(tuple(FakeStep(payload) for payload in payloads))


async def collect(service, command=None, cancellation=None):
    return [
        event
        async for event in service.stream(
            command or request(), cancellation or CancellationToken()
        )
    ]


def assert_stream(events, expected, run=RUN):
    assert [event.payload.kind for event in events] == expected
    assert [event.run_id for event in events] == [run] * len(events)
    assert [event.sequence for event in events] == list(range(1, len(events) + 1))
    assert (
        sum(
            isinstance(event.payload, (Completed, Failed, Cancelled, Interrupted))
            for event in events
        )
        == 1
    )


@pytest.mark.asyncio
async def test_ordered_lossless_stream_and_optional_usage():
    text = "  e\u0301 🌿\r\n"
    provider = fake(TextDelta(text=text[:3]), TextDelta(text=text[3:]), Completed())
    service = InferenceService(registry(), {"local": provider})
    first = await collect(service)
    assert first == await collect(service)
    assert_stream(first, ["started", "text_delta", "text_delta", "completed"])
    assert (
        "".join(e.payload.text for e in first if isinstance(e.payload, TextDelta))
        == text
    )
    measured = InferenceService(
        registry(),
        {
            "local": fake(
                TextDelta(text="yes"),
                Usage(input_tokens=4, output_tokens=1),
                Completed(),
            )
        },
    )
    assert_stream(
        await collect(measured), ["started", "text_delta", "usage", "completed"]
    )


@pytest.mark.parametrize(
    "terminal",
    [
        Completed(),
        Failed(error_code=FailureCode.BACKEND_TIMEOUT),
        Cancelled(),
        Interrupted(),
    ],
)
@pytest.mark.asyncio
async def test_all_terminal_outcomes_are_emitted_once(terminal):
    service = InferenceService(
        registry(), {"local": fake(TextDelta(text="partial"), terminal)}
    )
    assert_stream(await collect(service), ["started", "text_delta", terminal.kind])


class ProbeProvider:
    """An adversarial port implementation, independent from the scripted fake."""

    def __init__(self, events=(), failure=None, close_failure=False):
        self.events = events
        self.failure = failure
        self.close_failure = close_failure
        self.calls = 0
        self.closed = 0
        self.received = None

    async def stream(self, command, cancellation):
        self.calls += 1
        self.received = command
        try:
            for event in self.events:
                yield event
            if self.failure is not None:
                raise self.failure
        finally:
            self.closed += 1
            if self.close_failure:
                raise self.close_failure


@pytest.mark.parametrize(
    "events,expected",
    [
        ((), ["started", "interrupted"]),
        ((TextDelta(text="partial"),), ["started", "text_delta", "interrupted"]),
        (
            (
                Completed(),
                TextDelta(text="late"),
                Failed(error_code=FailureCode.INVALID_REQUEST),
            ),
            ["started", "completed"],
        ),
        (
            (Usage(input_tokens=0, output_tokens=0), TextDelta(text="late")),
            ["started", "usage", "failed"],
        ),
        (
            (
                Usage(input_tokens=0, output_tokens=0),
                Usage(input_tokens=1, output_tokens=1),
            ),
            ["started", "usage", "failed"],
        ),
        ((object(),), ["started", "failed"]),
    ],
)
@pytest.mark.asyncio
async def test_untrusted_provider_order_end_and_duplicate_terminal(events, expected):
    provider = ProbeProvider(events)
    result = await collect(InferenceService(registry(), {"local": provider}))
    assert_stream(result, expected)
    assert provider.calls == provider.closed == 1


@pytest.mark.parametrize(
    "failure,code",
    [
        (InferenceFailure(FailureCode.INVALID_REQUEST), FailureCode.INVALID_REQUEST),
        (
            InferenceFailure(FailureCode.CONTEXT_BUDGET_EXCEEDED),
            FailureCode.CONTEXT_BUDGET_EXCEEDED,
        ),
        (
            TimeoutError("synthetic private provider detail"),
            FailureCode.BACKEND_TIMEOUT,
        ),
        (
            RuntimeError("synthetic private provider detail"),
            FailureCode.DEPENDENCY_UNAVAILABLE,
        ),
    ],
)
@pytest.mark.parametrize("visible", [False, True])
@pytest.mark.asyncio
async def test_typed_redacted_errors_never_retry(failure, code, visible):
    provider = ProbeProvider((TextDelta(text="partial"),) if visible else (), failure)
    events = await collect(InferenceService(registry(), {"local": provider}))
    assert events[-1].payload == Failed(error_code=code)
    assert_stream(events, ["started", *(["text_delta"] if visible else []), "failed"])
    assert provider.calls == provider.closed == 1
    assert "private" not in repr(events)


@pytest.mark.asyncio
async def test_synchronous_adapter_creation_and_cleanup_errors_are_normalized():
    class BrokenProvider:
        def stream(self, command, cancellation):
            raise RuntimeError("private creation diagnostic")

    for provider in (
        BrokenProvider(),
        ProbeProvider(
            (Completed(),), close_failure=RuntimeError("private cleanup diagnostic")
        ),
    ):
        events = await collect(InferenceService(registry(), {"local": provider}))
        assert_stream(events, ["started", "failed"])
        assert events[-1].payload.error_code == FailureCode.DEPENDENCY_UNAVAILABLE


@pytest.mark.asyncio
async def test_pre_cancel_does_not_invoke_provider_and_is_idempotent():
    token = CancellationToken()
    token.cancel()
    token.cancel()
    provider = ProbeProvider((Completed(),))
    events = await collect(
        InferenceService(registry(), {"local": provider}), cancellation=token
    )
    assert_stream(events, ["started", "cancelled"])
    assert provider.calls == 0


@pytest.mark.asyncio
async def test_cancel_during_generation_and_completion_race():
    gate = asyncio.Event()
    provider = FakeInferenceProvider(
        (FakeStep(TextDelta(text="first")), FakeStep(Completed(), gate))
    )
    service = InferenceService(registry(), {"local": provider})
    token = CancellationToken()
    stream = service.stream(request(), token)
    events = [await anext(stream), await anext(stream)]
    waiting = asyncio.create_task(anext(stream))
    await asyncio.sleep(0)  # Let the consumer reach the explicit provider gate.
    token.cancel()
    gate.set()
    events.append(await asyncio.wait_for(waiting, 1))
    assert_stream(events, ["started", "text_delta", "cancelled"])
    with pytest.raises(StopAsyncIteration):
        await anext(stream)
    completed_token = CancellationToken()
    completed = await collect(service, cancellation=completed_token)
    assert_stream(completed, ["started", "text_delta", "completed"])
    # A late request cannot replace a terminal already returned by this stream.
    completed_token.cancel()
    assert completed[-1].payload == Completed()


@pytest.mark.asyncio
async def test_cancelled_producer_is_interrupted_without_cancelling_consumer():
    for provider in (
        ProbeProvider((TextDelta(text="partial"),), asyncio.CancelledError()),
        ProbeProvider(
            (TextDelta(text="partial"), Completed()),
            close_failure=asyncio.CancelledError(),
        ),
    ):
        events = await collect(InferenceService(registry(), {"local": provider}))
        assert_stream(events, ["started", "text_delta", "interrupted"])
        assert provider.calls == provider.closed == 1


@pytest.mark.asyncio
async def test_concurrent_runs_have_isolated_cursor_identity_and_cancellation():
    provider = fake(TextDelta(text="one"), TextDelta(text="two"), Completed())
    service = InferenceService(registry(), {"local": provider})
    cancelled = CancellationToken()
    cancelled.cancel()
    first, second = await asyncio.gather(
        collect(service, cancellation=cancelled),
        collect(service, request(run_id=OTHER_RUN)),
    )
    assert_stream(first, ["started", "cancelled"])
    assert_stream(
        second, ["started", "text_delta", "text_delta", "completed"], OTHER_RUN
    )


@pytest.mark.asyncio
async def test_consumer_closure_and_task_cancellation_release_resources():
    provider = ProbeProvider(
        (TextDelta(text="one"), TextDelta(text="two"), Completed())
    )
    stream = InferenceService(registry(), {"local": provider}).stream(
        request(), CancellationToken()
    )
    await anext(stream)
    await anext(stream)
    await stream.aclose()
    assert provider.closed == 1
    gate = asyncio.Event()
    gated = FakeInferenceProvider((FakeStep(Completed(), gate),))
    stream = InferenceService(registry(), {"local": gated}).stream(
        request(), CancellationToken()
    )
    await anext(stream)
    task = asyncio.create_task(anext(stream))
    await asyncio.sleep(0)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    await stream.aclose()


@pytest.mark.parametrize("text", ["\x00", "\ud800", "\udfff"])
@pytest.mark.asyncio
async def test_invalid_output_is_rejected_before_visibility(text):
    class RawTextProvider:
        async def stream(self, command, cancellation):
            # Model validation itself may reject malformed Unicode. It must
            # happen inside the adapter boundary, before any invalid visibility.
            yield TextDelta(text=text)
            yield Completed()

    events = await collect(InferenceService(registry(), {"local": RawTextProvider()}))
    assert_stream(events, ["started", "failed"])
    assert events[-1].payload.error_code == FailureCode.DEPENDENCY_UNAVAILABLE


@pytest.mark.parametrize("character", ["x", "🌿"])
@pytest.mark.asyncio
async def test_total_utf8_output_boundary_without_truncation(character):
    text = character * (MAX_TEXT_BYTES // len(character.encode()))
    service = InferenceService(
        registry(), {"local": fake(TextDelta(text=text), Completed())}
    )
    assert_stream(await collect(service), ["started", "text_delta", "completed"])
    service = InferenceService(
        registry(),
        {"local": fake(TextDelta(text=text), TextDelta(text="x"), Completed())},
    )
    events = await collect(service)
    assert_stream(events, ["started", "text_delta", "failed"])
    assert events[-1].payload.error_code == FailureCode.PAYLOAD_TOO_LARGE
    assert events[1].payload.text == text


@pytest.mark.parametrize(
    "required", [Capability.STREAMING, Capability.CANCELLATION, Capability.USAGE]
)
@pytest.mark.asyncio
async def test_unsupported_capability_is_rejected_before_adapter(required):
    capabilities = frozenset(Capability) - {required}
    provider = ProbeProvider((Completed(),))
    service = InferenceService(
        registry(model(capabilities=capabilities)), {"local": provider}
    )
    with pytest.raises(UnsupportedCapability):
        await collect(service, request(required_capabilities=frozenset({required})))
    assert provider.calls == 0


@pytest.mark.asyncio
async def test_unadvertised_usage_is_a_provider_failure():
    capabilities = frozenset({Capability.STREAMING})
    service = InferenceService(
        registry(model(capabilities=capabilities)),
        {"local": fake(Usage(input_tokens=0, output_tokens=0), Completed())},
    )
    assert_stream(await collect(service), ["started", "failed"])


@pytest.mark.asyncio
async def test_unknown_disabled_and_output_capacity_rejected_before_adapter():
    provider = ProbeProvider((Completed(),))
    service = InferenceService(
        registry(model(), model(model_config_id="disabled", enabled=False)),
        {"local": provider},
    )
    for identity in ("missing", "disabled"):
        with pytest.raises(UnknownModel):
            await collect(service, request(model_config_id=identity))
    with pytest.raises(InvalidInferenceRequest):
        await collect(service, request(max_output_tokens=1025))
    assert provider.calls == 0
    await collect(service, request(max_output_tokens=1024))
    assert provider.received.model.model_config_id == "default"
    assert provider.received.model.model_id == "fake-model"
    assert provider.received.provider.endpoint == "test://offline"
    assert provider.received.request.prompt == request().prompt


def test_registry_configuration_and_runtime_binding_fail_closed():
    original = registry(model(), model(model_config_id="disabled", enabled=False))
    assert [item.model_config_id for item in original.enabled()] == ["default"]
    provider = ProviderConfiguration(
        provider_config_id="local", endpoint="test://offline"
    )
    for providers, models, default in (
        ((provider, provider), (model(),), "default"),
        ((provider,), (model(), model()), "default"),
        ((provider,), (model(provider_config_id="missing"),), "default"),
        ((provider,), (model(max_output_tokens=4097),), "default"),
        ((provider,), (model(enabled=False),), "default"),
        ((provider,), (model(),), "missing"),
    ):
        with pytest.raises(ValueError):
            ModelRegistry(providers, models, default)
    with pytest.raises(ValueError):
        InferenceService(original, {})
    with pytest.raises(ValidationError):
        original.model().enabled = False


@pytest.mark.parametrize(
    "field,value",
    [
        ("max_output_tokens", 0),
        ("max_output_tokens", True),
        ("context_tokens", -1),
        ("model_config_id", ""),
        ("tokenizer_id", ""),
    ],
)
def test_invalid_configuration_fields(field, value):
    with pytest.raises(ValidationError):
        model(**{field: value})


@pytest.mark.parametrize("identity", ["a\x00b", "\ud800", "x" * (MAX_TEXT_BYTES + 1)])
def test_model_identity_uses_existing_deployment_scalar_byte_policy(identity):
    from mimir_backend.canonical_text import CanonicalTextTooLarge, InvalidCanonicalText

    with pytest.raises((ValidationError, CanonicalTextTooLarge, InvalidCanonicalText)):
        model(model_config_id=identity)


@pytest.mark.asyncio
async def test_fake_port_itself_honors_request_local_cooperative_cancellation():
    gate = asyncio.Event()
    provider = FakeInferenceProvider(
        (FakeStep(TextDelta(text="one")), FakeStep(Completed(), gate))
    )
    token = CancellationToken()
    command = ProviderRequest(
        request=request(), model=model(), provider=registry().provider("local")
    )
    stream = provider.stream(command, token)
    assert await anext(stream) == TextDelta(text="one")
    task = asyncio.create_task(anext(stream))
    token.cancel()
    assert await asyncio.wait_for(task, 1) == Cancelled()
    with pytest.raises(StopAsyncIteration):
        await anext(stream)


def test_sensitive_values_have_redacted_representations():
    assert "Synthetic private prompt" not in repr(request())
    assert "private text" not in repr(TextDelta(text="private text"))
    assert "private endpoint" not in repr(
        ProviderConfiguration(provider_config_id="local", endpoint="private endpoint")
    )
    assert "Synthetic private prompt" not in repr(
        ProviderRequest(
            request=request(), model=model(), provider=registry().provider("local")
        )
    )


@pytest.mark.parametrize(
    "steps",
    [
        (),
        (FakeStep(TextDelta(text="x")),),
        (FakeStep(Completed()), FakeStep(Completed())),
        (
            FakeStep(Usage(input_tokens=0, output_tokens=0)),
            FakeStep(TextDelta(text="late")),
            FakeStep(Completed()),
        ),
        (
            FakeStep(Usage(input_tokens=0, output_tokens=0)),
            FakeStep(Usage(input_tokens=0, output_tokens=0)),
            FakeStep(Completed()),
        ),
    ],
)
def test_fake_script_rejects_ambiguous_or_unordered_outcomes(steps):
    with pytest.raises(ValueError):
        FakeInferenceProvider(steps)


def test_protocol_is_implemented_structurally_without_provider_inheritance():
    # Static checking covers production; this test also exercises the typed seam
    # with an independent adapter implementation rather than a shared superclass.
    class IndependentProvider:
        async def stream(
            self, command: ProviderRequest, cancellation: CancellationToken
        ) -> AsyncGenerator[ProviderEvent]:
            yield Completed()

    InferenceService(registry(), {"local": IndependentProvider()})
    assert Started().kind == "started"
