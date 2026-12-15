"""PostgreSQL admission and maintenance boundaries for standalone runs."""

from datetime import datetime
from hashlib import sha256
from hmac import compare_digest
from uuid import UUID

from sqlalchemy import URL, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import create_async_engine

from mimir_backend.archive_operations import IdempotencyConflict, OperationExpired
from mimir_backend.auth import Clock, Session
from mimir_backend.conversation_postgres import ArchiveDatabase, ArchiveSQL
from mimir_backend.conversations import ArchiveStorageError, IDs
from mimir_backend.message_submit import SubmissionModels
from mimir_backend.standalone_runs import StandaloneAdmission, StandaloneSubmission

_MAX_POSTGRES_OFFSET = (1 << 63) - 1


class PostgresStandaloneRuns:
    def __init__(
        self,
        database: ArchiveDatabase,
        models: SubmissionModels,
        clock: Clock,
        ids: IDs,
        *,
        max_outstanding: int,
    ) -> None:
        if max_outstanding <= 0:
            raise ValueError("Standalone admission limit must be positive")
        self._database = database
        self._models = models
        self._clock = clock
        self._ids = ids
        self._max_outstanding = max_outstanding

    async def submit(
        self, session: Session, key: str, command: StandaloneSubmission
    ) -> UUID:
        async with self._database.transaction(session, write=True) as unit:
            admissions = _Admissions(
                ArchiveSQL(unit.connection, session.user_id), self._clock
            )
            service = StandaloneAdmission(
                admissions, self._models, self._ids, self._max_outstanding
            )
            return await service.submit(key, command)


class _Admissions:
    def __init__(self, sql: ArchiveSQL, clock: Clock) -> None:
        self._sql = sql
        self._clock = clock

    async def lock_owner(self) -> None:
        lock = int.from_bytes(
            sha256(f"{self._sql.owner_id}:standalone-admission".encode()).digest()[:8],
            signed=True,
        )
        await self._sql.rows("SELECT pg_advisory_xact_lock(:lock)", {"lock": lock})

    async def replay(self, key: str, fingerprint: bytes) -> UUID | None:
        rows = await self._sql.rows(
            "SELECT request_fingerprint,run_id,retained_until FROM runtime.operation_ledger "
            "WHERE user_id=:owner AND operation_type='standalone_submit' AND idempotency_key=:key",
            {"key": key},
        )
        if not rows:
            return None
        row = rows[0]
        stored, run_id, expiry = (
            row["request_fingerprint"],
            row["run_id"],
            row["retained_until"],
        )
        if not (
            isinstance(stored, bytes)
            and isinstance(run_id, UUID)
            and isinstance(expiry, datetime)
        ):
            raise ArchiveStorageError("Invalid standalone operation evidence")
        if not compare_digest(stored, fingerprint):
            raise IdempotencyConflict
        if expiry <= self._clock.now():
            raise OperationExpired
        return run_id

    async def require_project(self, project: UUID) -> None:
        await self._sql.one(
            "SELECT project_id FROM archive.projects "
            "WHERE user_id=:owner AND project_id=:project AND status='active' FOR SHARE",
            {"project": project},
        )

    async def at_capacity(self, limit: int) -> bool:
        boundary = limit - 1
        if boundary > _MAX_POSTGRES_OFFSET:
            # OFFSET takes a signed bigint. A PostgreSQL table cannot hold
            # enough outstanding runs to reach a limit beyond this range.
            return False
        return bool(
            await self._sql.rows(
                "SELECT 1 FROM runtime.model_runs WHERE user_id=:owner AND kind='standalone' "
                "AND status IN ('pending','running') LIMIT 1 OFFSET :boundary",
                {"boundary": boundary},
            )
        )

    async def accept(
        self,
        run_id: UUID,
        key: str,
        fingerprint: bytes,
        model: str,
        command: StandaloneSubmission,
    ) -> None:
        await self._sql.rows(
            "INSERT INTO runtime.model_runs"
            "(run_id,user_id,kind,model_config_id,input_text,memory_project_hint) "
            "VALUES (:run,:owner,'standalone',:model,:prompt,:hint) RETURNING run_id",
            {
                "run": run_id,
                "model": model,
                "prompt": command.prompt,
                "hint": command.memory_project_hint,
            },
        )
        await self._sql.rows(
            "INSERT INTO runtime.operation_ledger (user_id,operation_type,idempotency_key,"
            "request_fingerprint,run_id,retained_until,tombstone_until) "
            "VALUES (:owner,'standalone_submit',:key,:fingerprint,:run,"
            "CURRENT_TIMESTAMP+interval '720 hours',CURRENT_TIMESTAMP+interval '1440 hours') RETURNING run_id",
            {"key": key, "fingerprint": fingerprint, "run": run_id},
        )


class PostgresStandaloneCleanup:
    """Clear eligible artifacts for a trusted maintenance caller's known owner/run."""

    def __init__(self, url: URL) -> None:
        if (
            url.drivername != "postgresql+psycopg"
            or url.username != "mimir_maintenance"
        ):
            raise ValueError("Standalone cleanup requires the maintenance role")
        self._engine = create_async_engine(
            url, echo=False, hide_parameters=True, pool_size=4, max_overflow=0
        )

    async def close(self) -> None:
        await self._engine.dispose()

    async def purge(self, owner_id: UUID, run_id: UUID) -> bool:
        try:
            async with self._engine.begin() as connection:
                await connection.execute(
                    text("SELECT set_config('app.current_user_id', :actor, true)"),
                    {"actor": str(owner_id)},
                )
                cleared = await connection.scalar(
                    text("SELECT runtime.purge_standalone_artifacts(:owner, :run)"),
                    {"owner": owner_id, "run": run_id},
                )
                if not isinstance(cleared, bool):
                    raise ArchiveStorageError("Invalid standalone cleanup result")
                return cleared
        except SQLAlchemyError:
            raise ArchiveStorageError("Standalone cleanup unavailable") from None
