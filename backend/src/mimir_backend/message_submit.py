"""T12 submission values; inference and operation cleanup belong to later tasks."""

from datetime import datetime
from hashlib import sha256
from json import dumps
from typing import Protocol
from uuid import UUID

from pydantic import Field, model_validator
from pydantic.json_schema import SkipJsonSchema

from mimir_backend.auth import Clock
from mimir_backend.canonical_text import TextContent
from mimir_backend.conversations import (
    ArchiveModel,
    Conversations,
    ConversationVersionConflict,
    IDs,
)
from mimir_backend.wire_schema import TextLength


class ActiveRunConflict(Exception):
    """A conversation already has a pending or running run."""


class MessageSubmit(ArchiveModel):
    content: TextContent
    expected_conversation_version: int = Field(ge=1)
    # None is an internal omission sentinel, never an accepted explicit JSON null.
    model_config_id: TextLength | SkipJsonSchema[None] = None

    @model_validator(mode="after")
    def nonnullable_model(self) -> MessageSubmit:
        if "model_config_id" in self.model_fields_set and self.model_config_id is None:
            raise ValueError("Model configuration cannot be null")
        return self


class AcceptedRun(ArchiveModel):
    run_id: UUID
    message_id: UUID
    conversation_version: int


class SubmissionModels(Protocol):
    def resolve(self, requested: str | None) -> str: ...


class InvalidSubmissionModel(Exception):
    """The requested configuration is not an enabled deployment model."""


class ConfiguredSubmissionModels:
    """T12 acceptance policy; provider capabilities and registry remain T13."""

    def __init__(self, default: str, enabled: frozenset[str]) -> None:
        if not enabled or default not in enabled:
            raise ValueError("An enabled default model configuration is required")
        for identity in enabled:
            try:
                encoded = identity.encode("utf-8", errors="strict")
            except UnicodeEncodeError:
                raise ValueError("Invalid deployment model configuration") from None
            if not identity or "\x00" in identity or len(encoded) > 1_048_576:
                raise ValueError("Invalid deployment model configuration")
        self._default = default
        self._enabled = enabled

    def resolve(self, requested: str | None) -> str:
        if requested is None:
            return self._default
        if requested not in self._enabled:
            raise InvalidSubmissionModel
        return requested


class MessageSubmissions(Protocol):
    async def lock_key(self, key: str) -> None: ...
    async def replay(self, key: str, fingerprint: bytes) -> AcceptedRun | None: ...
    async def has_active_run(self, conversation: UUID) -> bool: ...
    async def create(
        self,
        conversation: UUID,
        command: MessageSubmit,
        model: str,
        result: AcceptedRun,
        revision: UUID,
        now: datetime,
    ) -> None: ...
    async def accept(
        self, conversation: UUID, key: str, fingerprint: bytes, result: AcceptedRun
    ) -> None: ...


class MessageSubmissionService:
    def __init__(
        self,
        conversations: Conversations,
        submissions: MessageSubmissions,
        models: SubmissionModels,
        clock: Clock,
        ids: IDs,
    ) -> None:
        self._conversations = conversations
        self._submissions = submissions
        self._models = models
        self._clock = clock
        self._ids = ids

    async def submit(
        self, conversation: UUID, key: str, command: MessageSubmit
    ) -> AcceptedRun:
        # Accessibility precedes ledger evidence. Lock ordering is account (the
        # transaction boundary), operation key, then conversation. Recheck current
        # visibility after any waits, before replay or new acceptance.
        await self._conversations.get(conversation)
        await self._submissions.lock_key(key)
        current = await self._conversations.lock(conversation)
        fingerprint = sha256(
            dumps(
                {
                    "conversation": str(conversation),
                    "body": command.model_dump(mode="json", exclude_unset=True),
                },
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=True,
                allow_nan=False,
            ).encode()
        ).digest()
        accepted = await self._submissions.replay(key, fingerprint)
        if accepted is not None:
            return accepted
        if current.conversation_version != command.expected_conversation_version:
            raise ConversationVersionConflict
        if await self._submissions.has_active_run(conversation):
            raise ActiveRunConflict
        model = self._models.resolve(command.model_config_id)
        result = AcceptedRun(
            run_id=self._ids.new(),
            message_id=self._ids.new(),
            conversation_version=current.conversation_version + 1,
        )
        await self._submissions.create(
            conversation, command, model, result, self._ids.new(), self._clock.now()
        )
        await self._submissions.accept(conversation, key, fingerprint, result)
        return result
