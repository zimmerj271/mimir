import asyncio
import json
import os
from collections.abc import AsyncIterator
from contextlib import aclosing
from uuid import uuid4

import httpx
import pytest

from mimir_backend.canonical_text import MAX_TEXT_BYTES
from mimir_backend.inference import (
    CancellationToken,
    Cancelled,
    Capability,
    Completed,
    Failed,
    FailureCode,
    InferenceEvent,
    InferenceRequest,
    InferenceService,
    Interrupted,
    ModelConfiguration,
    ModelRegistry,
    ProviderConfiguration,
    Started,
    TextDelta,
    UnsupportedCapability,
    Usage,
)
from mimir_backend.inference_ollama import OLLAMA_ENDPOINT, OllamaInferenceProvider
from mimir_backend.working_context import (
    ContextInput,
    ContextPolicy,
    CountMode,
    CurrentPrompt,
    MemoryContext,
    MemoryStatus,
    TokenCount,
    WorkingContextAssembler,
)

_NDJSON = {"content-type": "application/x-ndjson"}
_TERMINAL = b'{"response":"","done":true,"done_reason":"stop"}\n'


def _service(
    provider: OllamaInferenceProvider,
    *,
    endpoint: str = OLLAMA_ENDPOINT,
    model: ModelConfiguration | None = None,
    capabilities: frozenset[Capability] = frozenset(Capability),
    model_id: str = "test-model:local",
    context_tokens: int = 2048,
) -> InferenceService:
    configuration = ProviderConfiguration(
        provider_config_id="ollama", endpoint=endpoint
    )
    model = (
        model
        if model is not None
        else ModelConfiguration(
            model_config_id="test",
            provider_config_id="ollama",
            model_id=model_id,
            context_tokens=context_tokens,
            max_output_tokens=32,
            tokenizer_id="test",
            capabilities=capabilities,
        )
    )
    registry = ModelRegistry((configuration,), (model,), default="test")
    return InferenceService(registry, {"ollama": provider})


def _request(**kwargs: object) -> InferenceRequest:
    return InferenceRequest.model_validate(
        {"run_id": uuid4(), "prompt": "fixture", "max_output_tokens": 8, **kwargs}
    )


async def _collect(
    service: InferenceService,
    request: InferenceRequest | None = None,
    cancellation: CancellationToken | None = None,
) -> list[InferenceEvent]:
    return [
        event
        async for event in service.stream(
            request or _request(), cancellation or CancellationToken()
        )
    ]


class _Body(httpx.AsyncByteStream):
    def __init__(self, *chunks: bytes, block: bool = False, tail: bytes = b"") -> None:
        self.chunks = chunks
        self.block = block
        self.tail = tail
        self.waiting = asyncio.Event()
        self.closed = asyncio.Event()
        self.release = asyncio.Event()

    async def __aiter__(self) -> AsyncIterator[bytes]:
        for chunk in self.chunks:
            yield chunk
        if self.block:
            self.waiting.set()
            await self.release.wait()
        if self.tail:
            yield self.tail

    async def aclose(self) -> None:
        self.closed.set()


def _installed() -> httpx.Response:
    return httpx.Response(200, json={"capabilities": ["completion"]})


class _CharacterTokenCounter:
    """Synthetic tokenizer with one token per Unicode scalar."""

    def count(self, tokenizer_id: str, text: str) -> TokenCount:
        assert tokenizer_id == "fixture-characters"
        return TokenCount(len(text), CountMode.EXACT)


@pytest.mark.asyncio
async def test_accepts_in_budget_assembled_prompt_above_canonical_message_byte_cap() -> (
    None
):
    model = ModelConfiguration(
        model_config_id="test",
        provider_config_id="ollama",
        model_id="test-model:local",
        context_tokens=263_000,
        max_output_tokens=32,
        tokenizer_id="fixture-characters",
        capabilities=frozenset(Capability),
    )
    message = "🌱" * (MAX_TEXT_BYTES // 4)
    assert len(message.encode("utf-8")) == MAX_TEXT_BYTES
    context = WorkingContextAssembler(
        "Static fixture guidance.",
        ContextPolicy(0, 0, 0, 2, 1),
        _CharacterTokenCounter(),
    ).assemble(
        ContextInput(CurrentPrompt(message), MemoryContext(MemoryStatus.BYPASSED)),
        model,
        reserved_output_tokens=8,
    )
    assert len(context.prompt.encode("utf-8")) > MAX_TEXT_BYTES
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        if request.url.path == "/api/show":
            return _installed()
        assert request.url.path == "/api/generate"
        payload = json.loads(request.content)
        assert payload["prompt"].encode("utf-8") == context.prompt.encode("utf-8")
        assert payload["options"] == {"num_ctx": model.context_tokens, "num_predict": 8}
        assert payload["truncate"] is False
        return httpx.Response(200, headers=_NDJSON, content=_TERMINAL)

    provider = OllamaInferenceProvider(httpx.MockTransport(handler))
    try:
        events = await _collect(
            _service(provider, model=model), _request(prompt=context.prompt)
        )
        assert calls == ["/api/show", "/api/generate"]
        assert [event.payload for event in events] == [Started(), Completed()]
    finally:
        await provider.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize("prompt", ["", "\x00", "\ud800"])
async def test_rejects_invalid_assembled_prompt_before_http(prompt: str) -> None:
    def unexpected(request: httpx.Request) -> httpx.Response:
        pytest.fail(f"Unexpected upstream path {request.url.path}")

    provider = OllamaInferenceProvider(httpx.MockTransport(unexpected))
    try:
        events = await _collect(_service(provider), _request(prompt=prompt))
        assert [event.payload for event in events] == [
            Started(),
            Failed(error_code=FailureCode.INVALID_REQUEST),
        ]
    finally:
        await provider.aclose()


def _fixture_provider(
    generation: httpx.Response,
) -> OllamaInferenceProvider:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/show":
            return _installed()
        assert request.url.path == "/api/generate"
        return generation

    return OllamaInferenceProvider(httpx.MockTransport(handler))


@pytest.mark.asyncio
async def test_maps_raw_request_and_preserves_fragmented_deltas_and_usage() -> None:
    prompt = "test → \n<fixture>"
    text = "α ☃"
    wire = json.dumps({"response": text, "done": False}, ensure_ascii=False).encode()
    cut = wire.index("α".encode()) + 1
    body = _Body(
        wire[:cut],
        wire[cut:] + b'\r\n{"response":"!","done":true,"done_reason":"length",'
        b'"prompt_eval_count":9,"eval_count":8}\n',
        block=True,
    )
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert (request.url.scheme, request.url.host, request.url.port) == (
            "http",
            "ollama",
            11434,
        )
        assert request.headers.get("authorization") is None
        assert request.headers.get("cookie") is None
        payload = json.loads(request.content)
        calls.append(request.url.path)
        if request.url.path == "/api/show":
            assert payload == {"model": "test-model:local"}
            return httpx.Response(
                200,
                json={"capabilities": ["completion", "vision"]},
                headers={"set-cookie": "upstream=test"},
            )
        assert payload == {
            "model": "test-model:local",
            "prompt": prompt,
            "stream": True,
            "raw": True,
            "think": False,
            "truncate": False,
            "shift": False,
            "options": {"num_ctx": 2048, "num_predict": 8},
        }
        return httpx.Response(200, headers=_NDJSON, stream=body)

    provider = OllamaInferenceProvider(httpx.MockTransport(handler))
    request = _request(prompt=prompt)
    try:
        async with asyncio.timeout(2):
            events = await _collect(_service(provider), request)
        assert calls == ["/api/show", "/api/generate"]
        assert [event.payload for event in events] == [
            Started(),
            TextDelta(text=text),
            TextDelta(text="!"),
            Usage(input_tokens=9, output_tokens=8),
            Completed(),
        ]
        assert [event.sequence for event in events] == [1, 2, 3, 4, 5]
        assert all(event.run_id == request.run_id for event in events)
        assert body.closed.is_set()
    finally:
        await provider.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("wire", "outcome"),
    [
        (b'{"response":"part","done":false}\n', Interrupted()),
        (b'{"response":"","done":true,"done_reason":"stop"}', Interrupted()),
        (b"invalid json\n", Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE)),
        (
            b'{"response":"\xff","done":false}\n',
            Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE),
        ),
        (
            b'{"response":"\\u0000","done":false}\n',
            Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE),
        ),
        (
            b'{"response":"x","done":1}\n',
            Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE),
        ),
        (
            b'{"response":"","done":true,"done_reason":"load"}\n',
            Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE),
        ),
        (
            b'{"response":"","done":true,"done_reason":"stop","eval_count":9}\n',
            Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE),
        ),
        (
            b'{"response":"x","done":true,"done_reason":"stop","prompt_eval_count":2041}\n',
            Failed(error_code=FailureCode.CONTEXT_BUDGET_EXCEEDED),
        ),
        (
            b'{"response":"part","done":false}\n'
            b'{"error":"the input length exceeds the context length"}\n',
            Failed(error_code=FailureCode.CONTEXT_BUDGET_EXCEEDED),
        ),
        (
            b'{"error":"untrusted upstream diagnostic"}\n',
            Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE),
        ),
        pytest.param(
            b"x" * (8 * 1024 * 1024 + 1),
            Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE),
            id="oversized-frame",
        ),
    ],
)
async def test_rejects_failed_truncated_or_malformed_streams(
    wire: bytes, outcome: Failed | Interrupted
) -> None:
    body = _Body(wire)
    provider = _fixture_provider(httpx.Response(200, headers=_NDJSON, stream=body))
    try:
        events = await _collect(_service(provider))
        assert events[-1].payload == outcome
        assert not any(isinstance(event.payload, Completed) for event in events)
        assert body.closed.is_set()
    finally:
        await provider.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("status", "error", "expected"),
    [
        (302, "", FailureCode.DEPENDENCY_UNAVAILABLE),
        (400, "bad request", FailureCode.INVALID_REQUEST),
        (
            400,
            "the prompt is longer than the context length currently available to the model",
            FailureCode.CONTEXT_BUDGET_EXCEEDED,
        ),
        (401, "upstream credential required", FailureCode.DEPENDENCY_UNAVAILABLE),
        (403, "access denied", FailureCode.DEPENDENCY_UNAVAILABLE),
        (404, "model was removed", FailureCode.DEPENDENCY_UNAVAILABLE),
        (413, "request too large", FailureCode.PAYLOAD_TOO_LARGE),
        (
            413,
            "the input length exceeds the context length",
            FailureCode.CONTEXT_BUDGET_EXCEEDED,
        ),
        (503, "overloaded", FailureCode.DEPENDENCY_UNAVAILABLE),
        (504, "inference timed out", FailureCode.BACKEND_TIMEOUT),
    ],
)
async def test_http_errors_are_redacted_and_never_follow_redirects(
    status: int, error: str, expected: FailureCode, caplog: pytest.LogCaptureFixture
) -> None:
    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        if request.url.path == "/api/show":
            return _installed()
        return httpx.Response(
            status,
            headers={"location": "https://remote.invalid"},
            json={"error": error},
        )

    provider = OllamaInferenceProvider(httpx.MockTransport(handler))
    try:
        events = await _collect(_service(provider))
        assert [event.payload for event in events] == [
            Started(),
            Failed(error_code=expected),
        ]
        assert calls == [
            f"{OLLAMA_ENDPOINT}/api/show",
            f"{OLLAMA_ENDPOINT}/api/generate",
        ]
        if error:
            assert error not in repr(events)
            assert error not in caplog.text
    finally:
        await provider.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("details", "expected"),
    [
        ({"capabilities": ["embedding"]}, FailureCode.INVALID_REQUEST),
        ({"capabilities": ["completion", "image"]}, FailureCode.INVALID_REQUEST),
        (
            {"capabilities": ["completion"], "remote_host": "remote.invalid"},
            FailureCode.DEPENDENCY_UNAVAILABLE,
        ),
        (
            {"capabilities": ["completion"], "remote_model": "remote"},
            FailureCode.DEPENDENCY_UNAVAILABLE,
        ),
        ({"capabilities": "completion"}, FailureCode.DEPENDENCY_UNAVAILABLE),
        (
            {
                "capabilities": ["completion"],
                "model_info": {
                    "general.architecture": "llama",
                    "llama.context_length": 1024,
                },
            },
            FailureCode.CONTEXT_BUDGET_EXCEEDED,
        ),
    ],
)
async def test_rejects_incompatible_models_before_sending_prompt(
    details: dict[str, object], expected: FailureCode
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/show"
        assert "prompt" not in json.loads(request.content)
        return httpx.Response(200, json=details)

    provider = OllamaInferenceProvider(httpx.MockTransport(handler))
    try:
        events = await _collect(_service(provider))
        assert [event.payload for event in events] == [
            Started(),
            Failed(error_code=expected),
        ]
    finally:
        await provider.aclose()


@pytest.mark.asyncio
async def test_admission_and_local_endpoint_guard_make_no_request() -> None:
    def unexpected(request: httpx.Request) -> httpx.Response:
        pytest.fail(f"Unexpected upstream path {request.url.path}")

    provider = OllamaInferenceProvider(httpx.MockTransport(unexpected))
    try:
        request = _request(required_capabilities=frozenset({Capability.USAGE}))
        with pytest.raises(UnsupportedCapability):
            await _collect(
                _service(provider, capabilities=frozenset({Capability.STREAMING})),
                request,
            )
        events = await _collect(
            _service(provider, endpoint="http://ollama:11434@remote.invalid")
        )
        assert events[-1].payload == Failed(
            error_code=FailureCode.DEPENDENCY_UNAVAILABLE
        )
        cancellation = CancellationToken()
        cancellation.cancel()
        events = await _collect(_service(provider), cancellation=cancellation)
        assert events[-1].payload == Cancelled()
    finally:
        await provider.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize("cancel_consumer", [False, True])
async def test_cancellation_closes_pending_response_without_affecting_other_run(
    cancel_consumer: bool,
) -> None:
    blocked = _Body(b'{"response":"part","done":false}\n', block=True)
    unaffected = _Body(block=True, tail=_TERMINAL)

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/show":
            return _installed()
        if json.loads(request.content)["prompt"] == "reserved fixture":
            return httpx.Response(200, headers=_NDJSON, stream=blocked)
        return httpx.Response(200, headers=_NDJSON, stream=unaffected)

    provider = OllamaInferenceProvider(httpx.MockTransport(handler))
    service = _service(provider)
    token = CancellationToken()
    async with asyncio.TaskGroup() as runs:
        async with asyncio.timeout(2):
            pending = runs.create_task(
                _collect(service, _request(prompt="reserved fixture"), token)
            )
            survivor = runs.create_task(_collect(service))
            await blocked.waiting.wait()
            await unaffected.waiting.wait()
            if cancel_consumer:
                pending.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await pending
            else:
                token.cancel()
                assert [event.payload for event in await pending] == [
                    Started(),
                    TextDelta(text="part"),
                    Cancelled(),
                ]
            assert blocked.closed.is_set()
            assert not unaffected.closed.is_set()
            unaffected.release.set()
            assert [event.payload for event in await survivor] == [
                Started(),
                Completed(),
            ]
    await provider.aclose()


@pytest.mark.asyncio
async def test_cancellation_while_awaiting_model_details_stops_io() -> None:
    entered = asyncio.Event()
    left = asyncio.Event()

    async def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/show"
        entered.set()
        try:
            await asyncio.Event().wait()
        finally:
            left.set()
        return _installed()

    provider = OllamaInferenceProvider(httpx.MockTransport(handler))
    token = CancellationToken()
    async with asyncio.TaskGroup() as runs:
        async with asyncio.timeout(2):
            pending = runs.create_task(_collect(_service(provider), cancellation=token))
            await entered.wait()
            token.cancel()
            assert (await pending)[-1].payload == Cancelled()
            assert left.is_set()
    await provider.aclose()


@pytest.mark.asyncio
async def test_closing_consumer_releases_response_without_waiting_for_more_bytes() -> (
    None
):
    body = _Body(b'{"response":"part","done":false}\n', block=True)
    provider = _fixture_provider(httpx.Response(200, headers=_NDJSON, stream=body))
    try:
        async with aclosing(
            _service(provider).stream(_request(), CancellationToken())
        ) as stream:
            assert (await anext(stream)).payload == Started()
            assert (await anext(stream)).payload == TextDelta(text="part")
        assert body.closed.is_set()
        assert not body.waiting.is_set()
    finally:
        await provider.aclose()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("error_type", "expected"),
    [
        (httpx.ConnectError, FailureCode.DEPENDENCY_UNAVAILABLE),
        (httpx.ReadTimeout, FailureCode.BACKEND_TIMEOUT),
    ],
)
async def test_transport_errors_are_typed(
    error_type: type[httpx.RequestError], expected: FailureCode
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise error_type("upstream diagnostic", request=request)

    provider = OllamaInferenceProvider(httpx.MockTransport(handler))
    try:
        events = await _collect(_service(provider))
        assert [event.payload for event in events] == [
            Started(),
            Failed(error_code=expected),
        ]
    finally:
        await provider.aclose()


@pytest.mark.asyncio
@pytest.mark.skipif(
    not os.getenv("MIMIR_OLLAMA_SMOKE_MODEL"), reason="no local smoke model configured"
)
async def test_live_ollama_small_model() -> None:
    provider = OllamaInferenceProvider()
    try:
        events = await _collect(
            _service(provider, model_id=os.environ["MIMIR_OLLAMA_SMOKE_MODEL"]),
            _request(prompt="The next number after one is", max_output_tokens=16),
        )
        assert any(isinstance(event.payload, TextDelta) for event in events)
        assert events[-1].payload == Completed()
    finally:
        await provider.aclose()
