"""Standalone admission and the search boundary for the shared executor."""

from dataclasses import dataclass, field
from hashlib import sha256
from json import dumps
from re import fullmatch
from typing import Protocol
from uuid import UUID

from mimir_backend.canonical_text import CanonicalText, InvalidCanonicalText
from mimir_backend.conversations import IDs
from mimir_backend.message_submit import SubmissionModels
from mimir_backend.working_context import MemoryResult


class StandaloneQuotaExceeded(Exception):
    """The owner already has the configured maximum outstanding standalone runs."""


class InvalidStandaloneKey(Exception):
    """The operation key does not meet the frozen syntax."""


class MemoryUnavailable(Exception):
    """The memory service cannot answer, with no indication of tenant ambiguity."""


class MemoryIsolationError(Exception):
    """The memory service cannot establish isolation for this search."""


class StandaloneMemorySearch(Protocol):
    async def search(
        self, *, owner_id: UUID, prompt: str, project_hint: UUID | None
    ) -> tuple[MemoryResult, ...]: ...


@dataclass(frozen=True, slots=True)
class StandaloneSubmission:
    prompt: str = field(repr=False)
    model_config_id: str | None = None
    memory_project_hint: UUID | None = None

    def __post_init__(self) -> None:
        if not self.prompt:
            raise InvalidCanonicalText
        CanonicalText.validate(self.prompt)

    def fingerprint(self) -> bytes:
        body = {
            "prompt": self.prompt,
            "model_config_id": self.model_config_id,
            "memory_project_hint": (
                str(self.memory_project_hint) if self.memory_project_hint else None
            ),
        }
        return sha256(
            dumps(
                body, sort_keys=True, separators=(",", ":"), ensure_ascii=True
            ).encode()
        ).digest()


class StandaloneAdmissions(Protocol):
    async def lock_owner(self) -> None: ...
    async def replay(self, key: str, fingerprint: bytes) -> UUID | None: ...
    async def require_project(self, project: UUID) -> None: ...
    async def at_capacity(self, limit: int) -> bool: ...
    async def accept(
        self,
        run_id: UUID,
        key: str,
        fingerprint: bytes,
        model: str,
        command: StandaloneSubmission,
    ) -> None: ...


class StandaloneAdmission:
    """Application rules for one authenticated, caller-owned transaction."""

    def __init__(
        self,
        admissions: StandaloneAdmissions,
        models: SubmissionModels,
        ids: IDs,
        max_outstanding: int,
    ) -> None:
        if max_outstanding <= 0:
            raise ValueError("Standalone admission limit must be positive")
        self._admissions = admissions
        self._models = models
        self._ids = ids
        self._max_outstanding = max_outstanding

    async def submit(self, key: str, command: StandaloneSubmission) -> UUID:
        if not fullmatch(r"[A-Za-z0-9._-]{8,128}", key):
            raise InvalidStandaloneKey
        fingerprint = command.fingerprint()
        # Distinct keys and model configurations share the same owner's limit.
        await self._admissions.lock_owner()
        previous = await self._admissions.replay(key, fingerprint)
        if previous is not None:
            return previous
        if command.memory_project_hint is not None:
            await self._admissions.require_project(command.memory_project_hint)
        model = self._models.resolve(command.model_config_id)
        if await self._admissions.at_capacity(self._max_outstanding):
            raise StandaloneQuotaExceeded
        run_id = self._ids.new()
        await self._admissions.accept(run_id, key, fingerprint, model, command)
        return run_id
