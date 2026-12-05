"""Atomic message/revision/run/ledger writes using the caller's transaction."""

from datetime import datetime
from hashlib import sha256
from hmac import compare_digest
from uuid import UUID

from sqlalchemy.exc import IntegrityError

from mimir_backend.archive_operations import IdempotencyConflict, OperationExpired
from mimir_backend.auth import Clock
from mimir_backend.conversation_postgres import ArchiveSQL
from mimir_backend.conversations import ArchiveStorageError
from mimir_backend.message_submit import AcceptedRun, ActiveRunConflict, MessageSubmit


class PostgresMessageSubmissions:
    def __init__(self, sql: ArchiveSQL, clock: Clock) -> None:
        self._sql = sql
        self._clock = clock

    async def lock_key(self, key: str) -> None:
        # Same namespace/algorithm as T11. Serialize absent keys as well as rows;
        # the exact owner/type/key remains authoritative if hashes collide.
        lock = int.from_bytes(
            sha256(f"{self._sql.owner_id}:message_submit:{key}".encode()).digest()[:8],
            signed=True,
        )
        await self._sql.rows("SELECT pg_advisory_xact_lock(:lock)", {"lock": lock})

    async def replay(self, key: str, fingerprint: bytes) -> AcceptedRun | None:
        rows = await self._sql.rows(
            "SELECT request_fingerprint,run_id,message_id,conversation_version,retained_until "
            "FROM runtime.operation_ledger WHERE user_id=:owner "
            "AND operation_type='message_submit' AND idempotency_key=:key",
            {"key": key},
        )
        if not rows:
            return None
        row = rows[0]
        stored = row["request_fingerprint"]
        if not isinstance(stored, bytes):
            raise ArchiveStorageError("Invalid accepted operation fingerprint")
        if not compare_digest(stored, fingerprint):
            raise IdempotencyConflict
        expiry = row["retained_until"]
        if not isinstance(expiry, datetime):
            raise ArchiveStorageError("Invalid accepted operation retention")
        if expiry <= self._clock.now():
            raise OperationExpired
        return self._sql.model(
            AcceptedRun,
            {name: row[name] for name in AcceptedRun.model_fields},
        )

    async def has_active_run(self, conversation: UUID) -> bool:
        rows = await self._sql.rows(
            "SELECT run_id FROM runtime.model_runs WHERE user_id=:owner "
            "AND conversation_id=:conversation AND status IN ('pending','running')",
            {"conversation": conversation},
        )
        return bool(rows)

    async def create(
        self,
        conversation: UUID,
        command: MessageSubmit,
        model: str,
        result: AcceptedRun,
        revision: UUID,
        now: datetime,
    ) -> None:
        params: dict[str, object] = {
            "conversation": conversation,
            "message": result.message_id,
            "revision": revision,
            "run": result.run_id,
            "model": model,
            "content": command.content.text,
            "now": now,
            "expected": command.expected_conversation_version,
        }
        # Local ordinals start at one even on branches. V004 adds the frozen
        # inherited prefix length when exposing visible history.
        await self._sql.rows(
            "INSERT INTO archive.messages(message_id,user_id,conversation_id,ordinal,role,"
            "current_revision_id,created_at) SELECT :message,:owner,:conversation,"
            "coalesce(max(ordinal),0)+1,'user',:revision,:now FROM archive.messages "
            "WHERE user_id=:owner AND conversation_id=:conversation RETURNING message_id",
            params,
        )
        await self._sql.rows(
            "INSERT INTO archive.message_revisions(revision_id,user_id,message_id,"
            "revision_number,content_format,content_text,created_at) "
            "VALUES (:revision,:owner,:message,1,'text/v1',:content,:now) RETURNING revision_id",
            params,
        )
        try:
            await self._sql.rows(
                "INSERT INTO runtime.model_runs(run_id,user_id,kind,conversation_id,"
                "input_message_id,model_config_id,created_at) "
                "VALUES (:run,:owner,'conversation',:conversation,:message,:model,:now) RETURNING run_id",
                params,
            )
        except IntegrityError as error:
            # Preserve the domain conflict even if another runtime writer races
            # the active-run check. Other integrity failures remain storage errors.
            diag = getattr(error.orig, "diag", None)
            if (
                getattr(diag, "constraint_name", None)
                == "model_runs_one_active_conversation"
            ):
                raise ActiveRunConflict from None
            raise
        await self._sql.one(
            "UPDATE archive.conversations SET conversation_version=conversation_version+1,"
            "updated_at=greatest(updated_at,:now) WHERE user_id=:owner "
            "AND conversation_id=:conversation AND conversation_version=:expected "
            "RETURNING conversation_version",
            params,
        )

    async def accept(
        self, conversation: UUID, key: str, fingerprint: bytes, result: AcceptedRun
    ) -> None:
        await self._sql.rows(
            "INSERT INTO runtime.operation_ledger(user_id,operation_type,idempotency_key,"
            "request_fingerprint,run_id,conversation_id,message_id,conversation_version,"
            "retained_until,tombstone_until) VALUES (:owner,'message_submit',:key,"
            ":fingerprint,:run,:conversation,:message,:version,"
            "CURRENT_TIMESTAMP+interval '720 hours',CURRENT_TIMESTAMP+interval '1440 hours') RETURNING run_id",
            {
                "key": key,
                "fingerprint": fingerprint,
                "run": result.run_id,
                "conversation": conversation,
                "message": result.message_id,
                "version": result.conversation_version,
            },
        )
