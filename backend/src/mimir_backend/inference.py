"""Internal inference port; these events are not the public SSE wire format."""

import asyncio
from collections.abc import AsyncGenerator, AsyncIterator, Mapping
from enum import StrEnum
from typing import Annotated, Literal, Protocol
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from mimir_backend.canonical_text import (
    MAX_TEXT_BYTES,
    CanonicalText,
    CanonicalTextTooLarge,
    InvalidCanonicalText,
)


class InferenceValue(BaseModel):
    model_config = ConfigDict(
        extra="forbid", strict=True, frozen=True, hide_input_in_errors=True
    )


class Capability(StrEnum):
    STREAMING = "streaming"
    CANCELLATION = "cancellation"
    USAGE = "usage"


type ModelConfigurationID = Annotated[
    str, Field(min_length=1), AfterValidator(CanonicalText.validate)
]


class ProviderConfiguration(InferenceValue):
    provider_config_id: str = Field(min_length=1)
    # Configuration only: constructing the registry never connects to this endpoint.
    endpoint: str = Field(min_length=1, repr=False)


class ModelConfiguration(InferenceValue):
    model_config_id: ModelConfigurationID
    provider_config_id: str = Field(min_length=1)
    model_id: str = Field(min_length=1)
    context_tokens: int = Field(gt=0)
    max_output_tokens: int = Field(gt=0)
    tokenizer_id: str = Field(min_length=1)
    capabilities: frozenset[Capability]
    enabled: bool = True


class UnknownModel(Exception):
    """The requested deployment model is unknown or disabled."""


class UnsupportedCapability(Exception):
    """The configured model cannot satisfy this request."""


class InvalidInferenceRequest(Exception):
    """The requested output exceeds the configured model capacity."""


class ModelRegistry:
    """Immutable deployment configuration, separate from runtime adapters."""

    def __init__(
        self,
        providers: tuple[ProviderConfiguration, ...],
        models: tuple[ModelConfiguration, ...],
        default: str,
    ) -> None:
        self._providers = {item.provider_config_id: item for item in providers}
        self._models = {item.model_config_id: item for item in models}
        if len(self._providers) != len(providers) or len(self._models) != len(models):
            raise ValueError("Duplicate inference configuration identity")
        for model in models:
            if (
                model.provider_config_id not in self._providers
                or model.max_output_tokens > model.context_tokens
            ):
                raise ValueError("Invalid inference model configuration")
        self._default = default
        try:
            self.model(default)
        except UnknownModel:
            raise ValueError("An enabled default inference model is required") from None

    def model(self, requested: str | None = None) -> ModelConfiguration:
        model = self._models.get(self._default if requested is None else requested)
        if model is None or not model.enabled:
            raise UnknownModel
        return model

    def provider(self, identity: str) -> ProviderConfiguration:
        return self._providers[identity]

    def enabled(self) -> tuple[ModelConfiguration, ...]:
        return tuple(model for model in self._models.values() if model.enabled)


class InferenceRequest(InferenceValue):
    run_id: UUID
    model_config_id: str | None = None
    # Already assembled by the caller. Context assembly/token counting is T14.
    prompt: str = Field(repr=False)
    max_output_tokens: int = Field(gt=0)
    required_capabilities: frozenset[Capability] = frozenset()


class ProviderRequest(InferenceValue):
    request: InferenceRequest
    model: ModelConfiguration
    provider: ProviderConfiguration


class FailureCode(StrEnum):
    DEPENDENCY_UNAVAILABLE = "dependency_unavailable"
    BACKEND_TIMEOUT = "backend_timeout"
    INVALID_REQUEST = "invalid_request"
    PAYLOAD_TOO_LARGE = "payload_too_large"
    CONTEXT_BUDGET_EXCEEDED = "context_budget_exceeded"


class InferenceFailure(Exception):
    """Adapter-normalized failure; never accepts raw provider diagnostics."""

    def __init__(self, code: FailureCode) -> None:
        super().__init__(code.value)
        self.code = code


class Started(InferenceValue):
    kind: Literal["started"] = "started"


class TextDelta(InferenceValue):
    kind: Literal["text_delta"] = "text_delta"
    text: str = Field(min_length=1, repr=False)


class Usage(InferenceValue):
    kind: Literal["usage"] = "usage"
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)


class Completed(InferenceValue):
    kind: Literal["completed"] = "completed"


class Failed(InferenceValue):
    kind: Literal["failed"] = "failed"
    error_code: FailureCode


class Cancelled(InferenceValue):
    kind: Literal["cancelled"] = "cancelled"


class Interrupted(InferenceValue):
    kind: Literal["interrupted"] = "interrupted"


type ProviderEvent = TextDelta | Usage | Completed | Failed | Cancelled | Interrupted
type EventPayload = Started | ProviderEvent
type Terminal = Completed | Failed | Cancelled | Interrupted


class InferenceEvent(InferenceValue):
    run_id: UUID
    # Counts ALL internal events. T18 owns the distinct public text-only sequence.
    sequence: int = Field(ge=1)
    payload: Annotated[EventPayload, Field(discriminator="kind")]


class CancellationToken:
    """Request-local cooperative signal, never an authoritative durable outcome."""

    def __init__(self) -> None:
        self._event = asyncio.Event()

    def cancel(self) -> None:
        self._event.set()

    @property
    def requested(self) -> bool:
        return self._event.is_set()

    async def wait(self) -> None:
        await self._event.wait()


class InferenceProvider(Protocol):
    def stream(
        self, request: ProviderRequest, cancellation: CancellationToken
    ) -> InferenceStream: ...


class InferenceStream(Protocol):
    def __aiter__(self) -> AsyncIterator[ProviderEvent]: ...
    async def __anext__(self) -> ProviderEvent: ...
    async def aclose(self) -> None: ...


class InferenceService:
    """Normalize one stream, without retries, persistence, HTTP or fallback."""

    def __init__(
        self, registry: ModelRegistry, providers: Mapping[str, InferenceProvider]
    ) -> None:
        self._registry = registry
        self._providers = dict(providers)
        if any(
            model.provider_config_id not in self._providers
            for model in registry.enabled()
        ):
            raise ValueError("An enabled inference model has no runtime adapter")

    async def stream(
        self, request: InferenceRequest, cancellation: CancellationToken
    ) -> AsyncGenerator[InferenceEvent]:
        # Admission failures are typed exceptions, before any provider invocation.
        model = self._registry.model(request.model_config_id)
        required = request.required_capabilities | {Capability.STREAMING}
        if not required <= model.capabilities:
            raise UnsupportedCapability
        if request.max_output_tokens > model.max_output_tokens:
            raise InvalidInferenceRequest
        sequence = 1
        yield InferenceEvent(
            run_id=request.run_id, sequence=sequence, payload=Started()
        )
        if cancellation.requested:
            yield InferenceEvent(
                run_id=request.run_id, sequence=sequence + 1, payload=Cancelled()
            )
            return
        provider_request = ProviderRequest(
            request=request,
            model=model,
            provider=self._registry.provider(model.provider_config_id),
        )
        stream: InferenceStream | None = None
        text_bytes = 0
        usage_seen = False
        terminal: Terminal = Interrupted()
        try:
            stream = self._providers[model.provider_config_id].stream(
                provider_request, cancellation
            )
            async for payload in stream:
                if cancellation.requested:
                    terminal = Cancelled()
                    break
                if isinstance(payload, TextDelta):
                    if usage_seen:
                        raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
                    CanonicalText.validate(payload.text)
                    text_bytes += len(payload.text.encode("utf-8"))
                    if text_bytes > MAX_TEXT_BYTES:
                        raise CanonicalTextTooLarge
                elif isinstance(payload, Usage):
                    if usage_seen or Capability.USAGE not in model.capabilities:
                        raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
                    usage_seen = True
                elif isinstance(payload, (Completed, Failed, Cancelled, Interrupted)):
                    terminal = payload
                    break
                else:
                    raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
                sequence += 1
                yield InferenceEvent(
                    run_id=request.run_id, sequence=sequence, payload=payload
                )
            if cancellation.requested:
                terminal = Cancelled()
        except CanonicalTextTooLarge:
            terminal = Failed(error_code=FailureCode.PAYLOAD_TOO_LARGE)
        except InvalidCanonicalText:
            terminal = Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE)
        except InferenceFailure as error:
            terminal = Failed(error_code=error.code)
        except TimeoutError:
            terminal = Failed(error_code=FailureCode.BACKEND_TIMEOUT)
        except asyncio.CancelledError:
            task = asyncio.current_task()
            if task is not None and task.cancelling():
                raise
            # A producer can report interruption by cancelling its own pending
            # operation. Preserve genuine consumer task cancellation instead.
            terminal = Interrupted()
        except Exception:
            # External adapter boundary: redact unexpected exception text/args.
            terminal = Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE)
        finally:
            # Closing releases adapter resources on terminal, failure or consumer
            # closure. Cleanup failures are normalized at the same boundary.
            if stream is not None:
                try:
                    await stream.aclose()
                except asyncio.CancelledError:
                    task = asyncio.current_task()
                    if task is not None and task.cancelling():
                        raise
                    terminal = Interrupted()
                except Exception:
                    terminal = Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE)
        yield InferenceEvent(
            run_id=request.run_id, sequence=sequence + 1, payload=terminal
        )
