"""Atomic archive creation/replay using the caller's T10 transaction."""

from collections.abc import Awaitable, Callable
from hashlib import sha256
from hmac import compare_digest
from json import dumps
from typing import Literal, Protocol
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from mimir_backend.auth import Clock
from mimir_backend.conversations import (
    ArchiveModel,
    ArchiveStorageError,
    BranchCreate,
    Conversation,
    ConversationCreate,
    ConversationService,
    Project,
    ProjectCreate,
    ProjectService,
)

OperationType = Literal["project_create", "conversation_create", "branch_create"]


class IdempotencyConflict(Exception):
    """A retained key already identifies a different request."""


class OperationExpired(Exception):
    """Retained identity has expired; never silently create a replacement."""


class Operations(Protocol):
    async def replay(
        self, kind: OperationType, key: str, fingerprint: bytes
    ) -> UUID | None: ...
    async def accept(
        self,
        kind: OperationType,
        key: str,
        fingerprint: bytes,
        result: Project | Conversation,
    ) -> None: ...


class PostgresOperations:
    def __init__(self, connection: AsyncConnection, owner: UUID, clock: Clock) -> None:
        self._connection = connection
        self._owner = owner
        self._clock = clock

    async def replay(
        self, kind: OperationType, key: str, fingerprint: bytes
    ) -> UUID | None:
        # Transaction-level lock also serializes a key whose row does not exist.
        # Hash collisions merely serialize unrelated requests; identity matching
        # still uses the full owner/kind/key under FORCE RLS.
        lock = int.from_bytes(
            sha256(f"{self._owner}:{kind}:{key}".encode()).digest()[:8],
            signed=True,
        )
        await self._connection.execute(
            text("SELECT pg_advisory_xact_lock(:lock)"), {"lock": lock}
        )
        row = (
            (
                await self._connection.execute(
                    text(
                        "SELECT request_fingerprint,project_id,conversation_id,retained_until "
                        "FROM runtime.operation_ledger WHERE user_id=:owner "
                        "AND operation_type=:kind AND idempotency_key=:key"
                    ),
                    {"owner": self._owner, "kind": kind, "key": key},
                )
            )
            .mappings()
            .one_or_none()
        )
        if row is None:
            return None
        if not compare_digest(bytes(row["request_fingerprint"]), fingerprint):
            raise IdempotencyConflict
        if row["retained_until"] <= self._clock.now():
            raise OperationExpired
        identity = row["project_id" if kind == "project_create" else "conversation_id"]
        if not isinstance(identity, UUID):
            raise ArchiveStorageError("Invalid accepted operation identity")
        return identity

    async def accept(
        self,
        kind: OperationType,
        key: str,
        fingerprint: bytes,
        result: Project | Conversation,
    ) -> None:
        project_id = result.project_id if isinstance(result, Project) else None
        conversation_id = (
            result.conversation_id if isinstance(result, Conversation) else None
        )
        version = (
            result.conversation_version if isinstance(result, Conversation) else None
        )
        await self._connection.execute(
            text(
                "INSERT INTO runtime.operation_ledger(user_id,operation_type,idempotency_key,"
                "request_fingerprint,project_id,conversation_id,conversation_version,"
                "retained_until,tombstone_until,resolved_at) VALUES (:owner,:kind,:key,:fingerprint,"
                ":project,:conversation,:version,CURRENT_TIMESTAMP+interval '720 hours',"
                "CURRENT_TIMESTAMP+interval '1440 hours',CURRENT_TIMESTAMP)"
            ),
            {
                "owner": self._owner,
                "kind": kind,
                "key": key,
                "fingerprint": fingerprint,
                "project": project_id,
                "conversation": conversation_id,
                "version": version,
            },
        )


class IdempotentArchiveService:
    def __init__(
        self,
        projects: ProjectService,
        conversations: ConversationService,
        operations: Operations,
    ) -> None:
        self._projects = projects
        self._conversations = conversations
        self._operations = operations

    async def project(self, key: str, command: ProjectCreate) -> Project:
        return await self._perform(
            "project_create",
            key,
            command,
            None,
            lambda: self._projects.create(command),
            self._projects.get,
        )

    async def conversation(self, key: str, command: ConversationCreate) -> Conversation:
        return await self._perform(
            "conversation_create",
            key,
            command,
            None,
            lambda: self._conversations.create(command),
            self._conversations.get,
        )

    async def branch(
        self, key: str, parent: UUID, command: BranchCreate
    ) -> Conversation:
        # Check accessibility before resolving replay; the ledger is historical
        # evidence, never authority to disclose a fenced/foreign parent or branch.
        await self._conversations.get(parent)
        return await self._perform(
            "branch_create",
            key,
            command,
            parent,
            lambda: self._conversations.branch(parent, command),
            self._conversations.get,
        )

    async def _perform[T: (Project, Conversation)](
        self,
        kind: OperationType,
        key: str,
        command: ArchiveModel,
        parent: UUID | None,
        create: Callable[[], Awaitable[T]],
        get: Callable[[UUID], Awaitable[T]],
    ) -> T:
        payload = dumps(
            {
                "parent": str(parent) if parent else None,
                "body": command.model_dump(mode="json", exclude_unset=True),
            },
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        ).encode()
        fingerprint = sha256(payload).digest()
        identity = await self._operations.replay(kind, key, fingerprint)
        if identity is not None:
            return await get(identity)
        result = await create()
        await self._operations.accept(kind, key, fingerprint, result)
        return result
