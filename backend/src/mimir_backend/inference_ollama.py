"""Streaming text generation through the private Compose Ollama service."""

import asyncio
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import aclosing, asynccontextmanager
from typing import Annotated

import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from mimir_backend.canonical_text import CanonicalText, InvalidCanonicalText
from mimir_backend.inference import (
    CancellationToken,
    Cancelled,
    Capability,
    Completed,
    Failed,
    FailureCode,
    InferenceFailure,
    Interrupted,
    ProviderEvent,
    ProviderRequest,
    Terminal,
    TextDelta,
    Usage,
)

OLLAMA_ENDPOINT = "http://ollama:11434"
_MAX_FRAME_BYTES = 8 * 1024 * 1024
_MAX_ERROR_BYTES = 16 * 1024

type _TokenCount = Annotated[int, Field(ge=0)]


class _OllamaPayload(BaseModel):
    model_config = ConfigDict(strict=True, hide_input_in_errors=True)


class _ModelDetails(_OllamaPayload):
    capabilities: list[str]
    remote_host: str = ""
    remote_model: str = ""
    model_info: dict[str, object] = Field(default_factory=dict, repr=False)


class _GenerationFrame(_OllamaPayload):
    response: str | None = Field(default=None, repr=False)
    done: bool | None = None
    done_reason: str | None = None
    prompt_eval_count: _TokenCount | None = None
    eval_count: _TokenCount | None = None
    error: str | None = Field(default=None, repr=False)


class _ErrorFrame(_OllamaPayload):
    error: str = Field(repr=False)


class OllamaInferenceProvider:
    """Stateless request handling with an application-owned HTTP connection pool."""

    def __init__(
        self,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        # The transport alone does not process redirects, proxies, cookies or auth.
        self._transport = (
            transport
            if transport is not None
            else httpx.AsyncHTTPTransport(trust_env=False)
        )
        self._timeout = httpx.Timeout(connect=5, read=120, write=30, pool=5)

    async def aclose(self) -> None:
        await self._transport.aclose()

    async def stream(
        self, request: ProviderRequest, cancellation: CancellationToken
    ) -> AsyncGenerator[ProviderEvent]:
        if cancellation.requested:
            yield Cancelled()
            return

        cancelled = asyncio.create_task(cancellation.wait())
        terminal: Terminal = Interrupted()
        try:
            async with aclosing(self._generate(request)) as events:
                while not cancellation.requested:
                    pending = asyncio.create_task(anext(events))
                    try:
                        await asyncio.wait(
                            (pending, cancelled), return_when=asyncio.FIRST_COMPLETED
                        )
                        if cancellation.requested:
                            break
                        event = pending.result()
                    finally:
                        if not pending.done():
                            pending.cancel()
                        await asyncio.gather(pending, return_exceptions=True)
                    if isinstance(event, (Completed, Failed, Cancelled, Interrupted)):
                        terminal = event
                        break
                    yield event
        except StopAsyncIteration:
            terminal = Interrupted()
        except InferenceFailure as error:
            terminal = Failed(error_code=error.code)
        except httpx.TimeoutException, TimeoutError:
            terminal = Failed(error_code=FailureCode.BACKEND_TIMEOUT)
        except httpx.HTTPError, ValidationError:
            terminal = Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE)
        finally:
            cancelled.cancel()
            await asyncio.gather(cancelled, return_exceptions=True)
        yield Cancelled() if cancellation.requested else terminal

    async def _generate(
        self, request: ProviderRequest
    ) -> AsyncGenerator[ProviderEvent]:
        model = request.model
        prompt = request.request.prompt
        if request.provider.endpoint not in (OLLAMA_ENDPOINT, f"{OLLAMA_ENDPOINT}/"):
            raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
        # Assembled context includes framing and other text blocks. Its size is
        # governed by the model's token budget, independent of canonical messages.
        try:
            CanonicalText.encode_scalar_utf8(prompt)
        except InvalidCanonicalText:
            raise InferenceFailure(FailureCode.INVALID_REQUEST) from None
        if not prompt:
            raise InferenceFailure(FailureCode.INVALID_REQUEST)

        # The installed model must be local and support text generation. Deployment
        # configuration supplies the narrower Mimir capability/admission policy.
        await self._check_model(model.model_id, model.context_tokens)
        limit = request.request.max_output_tokens
        async with self._post(
            "/api/generate",
            {
                "model": model.model_id,
                "prompt": prompt,
                "raw": True,
                "stream": True,
                "think": False,
                "truncate": False,
                "shift": False,
                "options": {"num_ctx": model.context_tokens, "num_predict": limit},
            },
        ) as response:
            if (
                response.headers.get("content-type", "").split(";")[0]
                != "application/x-ndjson"
            ):
                raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
            async for line in self._lines(response):
                frame = _GenerationFrame.model_validate_json(line)
                if frame.error is not None:
                    raise InferenceFailure(self._failure_code(None, frame.error))
                if frame.response is None or frame.done is None:
                    raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
                if frame.done:
                    self._check_terminal(frame, model.context_tokens, limit)
                if frame.response:
                    yield TextDelta(text=frame.response)
                if frame.done:
                    if (
                        Capability.USAGE in model.capabilities
                        and frame.prompt_eval_count is not None
                        and frame.eval_count is not None
                    ):
                        yield Usage(
                            input_tokens=frame.prompt_eval_count,
                            output_tokens=frame.eval_count,
                        )
                    yield Completed()
                    return

    async def _check_model(self, model_id: str, context_tokens: int) -> None:
        async with self._post("/api/show", {"model": model_id}) as response:
            details = _ModelDetails.model_validate_json(
                await self._read_body(response, _MAX_FRAME_BYTES)
            )
        if details.remote_host or details.remote_model:
            raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
        if "completion" not in details.capabilities or "image" in details.capabilities:
            raise InferenceFailure(FailureCode.INVALID_REQUEST)
        # Ollama clamps a GGUF runner to the training window reported in /api/show.
        architecture = details.model_info.get("general.architecture")
        if isinstance(architecture, str):
            capacity = details.model_info.get(f"{architecture}.context_length")
            if type(capacity) is int and 0 < capacity < context_tokens:
                raise InferenceFailure(FailureCode.CONTEXT_BUDGET_EXCEEDED)

    def _check_terminal(
        self, frame: _GenerationFrame, context_tokens: int, output_limit: int
    ) -> None:
        if frame.done_reason not in {"stop", "length"}:
            raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
        if frame.eval_count is not None and frame.eval_count > output_limit:
            raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
        if (
            frame.prompt_eval_count is not None
            and frame.prompt_eval_count + output_limit > context_tokens
        ):
            raise InferenceFailure(FailureCode.CONTEXT_BUDGET_EXCEEDED)

    @asynccontextmanager
    async def _post(
        self, path: str, payload: dict[str, object]
    ) -> AsyncIterator[httpx.Response]:
        request = httpx.Request(
            "POST",
            f"{OLLAMA_ENDPOINT}{path}",
            json=payload,
            headers={"Accept-Encoding": "identity"},
            extensions={"timeout": self._timeout.as_dict()},
        )
        response = await self._transport.handle_async_request(request)
        try:
            if response.headers.get("content-encoding", "identity") != "identity":
                raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
            if response.status_code != 200:
                message = ""
                if path == "/api/generate" and response.status_code in {400, 413}:
                    try:
                        body = await self._read_body(response, _MAX_ERROR_BYTES)
                        message = _ErrorFrame.model_validate_json(body).error
                    except ValidationError:
                        pass  # Classify by status if the upstream body is malformed.
                raise InferenceFailure(
                    self._failure_code(response.status_code, message)
                )
            yield response
        finally:
            await response.aclose()

    async def _read_body(self, response: httpx.Response, limit: int) -> bytearray:
        body = bytearray()
        async for chunk in response.aiter_bytes():
            if len(body) + len(chunk) > limit:
                raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
            body.extend(chunk)
        return body

    async def _lines(self, response: httpx.Response) -> AsyncIterator[bytearray]:
        line = bytearray()
        async for chunk in response.aiter_bytes():
            for index, part in enumerate(chunk.split(b"\n")):
                if index:
                    yield line
                    line = bytearray()
                if len(line) + len(part) > _MAX_FRAME_BYTES:
                    raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
                line.extend(part)

    def _failure_code(self, status: int | None, message: str) -> FailureCode:
        if status in {None, 400, 413}:
            message = message.lower()
            if "context" in message and any(
                length_error in message
                for length_error in ("exceeds", "too long", "longer than")
            ):
                return FailureCode.CONTEXT_BUDGET_EXCEEDED
        match status:
            case 400:
                return FailureCode.INVALID_REQUEST
            case 408 | 504:
                return FailureCode.BACKEND_TIMEOUT
            case 413:
                return FailureCode.PAYLOAD_TOO_LARGE
            case _:
                return FailureCode.DEPENDENCY_UNAVAILABLE
