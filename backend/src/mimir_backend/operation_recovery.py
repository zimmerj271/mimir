"""Owner-scoped projections of durable operation receipts."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from sqlalchemy import URL, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import create_async_engine

from mimir_backend.archive_operations import OperationExpired
from mimir_backend.auth import Clock, Session
from mimir_backend.conversation_postgres import ArchiveDatabase, ArchiveSQL
from mimir_backend.conversations import ArchiveModel, ArchiveStorageError
from mimir_backend.wire_schema import TextLength

type ExistingOperationType = Literal[
    "conversation_create", "message_submit", "branch_create", "standalone_submit"
]
type LookupOperationType = ExistingOperationType | Literal["project_create"]
type OperationStatus = Literal[
    "accepted", "completed", "failed", "cancelled", "interrupted"
]


class OperationUnknown(Exception):
    """Unknown or inaccessible owner receipt."""


class OperationReceipt(ArchiveModel):
    operation_type: ExistingOperationType
    idempotency_key: TextLength
    run_id: UUID | None
    conversation_id: UUID | None
    status: OperationStatus
    accepted_at: datetime


class ProjectCreateOperation(ArchiveModel):
    operation_type: Literal["project_create"]
    idempotency_key: TextLength
    run_id: None
    conversation_id: None
    status: Literal["accepted"]
    accepted_at: datetime
    project_id: UUID


type Operation = OperationReceipt | ProjectCreateOperation


class PostgresOperationRecovery:
    def __init__(self, database: ArchiveDatabase, clock: Clock) -> None:
        self._database = database
        self._clock = clock

    async def lookup(
        self, session: Session, kind: LookupOperationType, key: str
    ) -> Operation:
        async with self._database.transaction(session) as unit:
            sql = ArchiveSQL(unit.connection, session.user_id)
            # Result/checkpoint expiration does not hide the standalone run's
            # identity. Missing runs and fenced conversations remain concealed.
            rows = await sql.rows(
                "SELECT l.operation_type,l.idempotency_key,l.run_id,l.conversation_id,"
                "l.status,l.accepted_at,l.project_id,l.retained_until "
                "FROM runtime.operation_ledger l "
                "WHERE l.user_id=:owner AND l.operation_type=:kind AND l.idempotency_key=:key "
                "AND (l.project_id IS NULL OR EXISTS (SELECT FROM archive.projects p "
                "WHERE p.user_id=l.user_id AND p.project_id=l.project_id)) "
                "AND (l.conversation_id IS NULL OR EXISTS (SELECT FROM archive.visible_conversations c "
                "WHERE c.user_id=l.user_id AND c.conversation_id=l.conversation_id)) "
                "AND (l.run_id IS NULL OR EXISTS (SELECT FROM runtime.model_runs r "
                "WHERE r.user_id=l.user_id AND r.run_id=l.run_id))",
                {"kind": kind, "key": key},
            )
            if not rows:
                raise OperationUnknown
            row = rows[0]
            retained_until = row["retained_until"]
            if not isinstance(retained_until, datetime):
                raise ArchiveStorageError("Invalid operation receipt retention")
            if retained_until <= self._clock.now():
                raise OperationExpired
            if kind == "project_create":
                return sql.model(
                    ProjectCreateOperation,
                    {name: row[name] for name in ProjectCreateOperation.model_fields},
                )
            return sql.model(
                OperationReceipt,
                {name: row[name] for name in OperationReceipt.model_fields},
            )


class PostgresOperationCleanup:
    """A bounded ledger pass for one known owner by trusted maintenance."""

    def __init__(self, url: URL) -> None:
        if (
            url.drivername != "postgresql+psycopg"
            or url.username != "mimir_maintenance"
        ):
            raise ValueError("Operation cleanup requires the maintenance role")
        self._engine = create_async_engine(url, echo=False, hide_parameters=True)

    async def close(self) -> None:
        await self._engine.dispose()

    async def purge(self, owner_id: UUID, batch_size: int) -> int:
        try:
            async with self._engine.begin() as connection:
                await connection.execute(
                    text("SELECT set_config('app.current_user_id', :actor, true)"),
                    {"actor": str(owner_id)},
                )
                count = await connection.scalar(
                    text("SELECT runtime.purge_operation_ledger(:actor, :batch_size)"),
                    {"actor": owner_id, "batch_size": batch_size},
                )
                if type(count) is not int:
                    raise ArchiveStorageError("Invalid operation cleanup result")
                return count
        except SQLAlchemyError:
            raise ArchiveStorageError("Operation cleanup unavailable") from None
