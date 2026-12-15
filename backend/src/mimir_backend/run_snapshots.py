"""Owner-visible run projections and cancellation requests using the API role."""

from datetime import datetime
from typing import Literal, Self
from uuid import UUID

from pydantic import ConfigDict, Field, field_validator, model_validator

from mimir_backend.auth import Clock, Session
from mimir_backend.canonical_text import (
    CanonicalText,
    CanonicalTextTooLarge,
    InvalidCanonicalText,
)
from mimir_backend.conversation_postgres import ArchiveDatabase, ArchiveSQL
from mimir_backend.conversations import ArchiveModel, ArchiveStorageError
from mimir_backend.inference import FailureCode
from mimir_backend.run_executor import RunState
from mimir_backend.wire_schema import TextLength

_VISIBLE_RUN = (
    "r.user_id=:owner AND r.run_id=:run AND r.artifacts_purged_at IS NULL "
    "AND (r.result_expires_at IS NULL OR r.result_expires_at>:now) "
    "AND (r.conversation_id IS NULL OR EXISTS (SELECT FROM archive.visible_conversations c "
    "WHERE c.user_id=r.user_id AND c.conversation_id=r.conversation_id))"
)
_ASSISTANT_REVISION = (
    "LEFT JOIN archive.messages m ON m.user_id=r.user_id AND m.message_id=r.assistant_message_id "
    "LEFT JOIN archive.message_revisions rev ON rev.user_id=m.user_id "
    "AND rev.message_id=m.message_id AND rev.revision_id=m.current_revision_id "
)
_FINAL_TEXT = (
    "CASE WHEN r.kind='standalone' THEN r.final_text ELSE rev.content_text END"
)
_CHECKPOINT_EXPIRED = (
    "r.kind='standalone' AND r.status IN ('failed','cancelled','interrupted') "
    "AND r.completed_at + interval '168 hours' <= :now"
)
_CHECKPOINT_TEXT = f"CASE WHEN {_CHECKPOINT_EXPIRED} THEN '' ELSE r.checkpoint_text END"


class RunSnapshot(ArchiveModel):
    status: RunState
    sequence: int = Field(ge=0)
    text: str = Field(repr=False)


class RunResource(ArchiveModel):
    model_config = ConfigDict(
        json_schema_extra={
            "allOf": [
                {
                    "if": {"properties": {"status": {"const": "completed"}}},
                    "then": {"properties": {"final_text": {"type": "string"}}},
                    "else": {"properties": {"final_text": {"type": "null"}}},
                },
                {
                    "if": {
                        "properties": {
                            "status": {
                                "enum": [
                                    "completed",
                                    "failed",
                                    "cancelled",
                                    "interrupted",
                                ]
                            }
                        }
                    },
                    "then": {
                        "properties": {"cancellation_requested": {"const": False}}
                    },
                },
            ]
        }
    )
    run_id: UUID
    kind: Literal["conversation", "standalone"]
    status: RunState
    checkpoint_text: TextLength = Field(repr=False)
    checkpoint_sequence: int = Field(ge=0)
    final_text: TextLength | None = Field(repr=False)
    error_code: TextLength | None
    created_at: datetime
    completed_at: datetime | None
    cancellation_requested: bool

    @field_validator("checkpoint_text", "final_text")
    @classmethod
    def stored_text(cls, value: str | None) -> str | None:
        if value is not None:
            try:
                CanonicalText.validate(value)
            except InvalidCanonicalText, CanonicalTextTooLarge:
                raise ValueError("Invalid stored run text") from None
        return value

    @field_validator("error_code")
    @classmethod
    def stored_error(cls, value: str | None) -> str | None:
        # The executor persists only these stable failure codes.
        return FailureCode(value).value if value is not None else None

    @property
    def terminal(self) -> bool:
        return self.status not in ("pending", "running")

    @model_validator(mode="after")
    def canonical_outcome(self) -> Self:
        if (self.status == "completed") != (self.final_text is not None):
            raise ValueError("Invalid stored final result")
        if self.terminal and self.cancellation_requested:
            raise ValueError("Invalid stored terminal cancellation flag")
        return self


class PostgresRunSnapshots:
    def __init__(self, database: ArchiveDatabase, clock: Clock) -> None:
        self._database = database
        self._clock = clock

    async def get_run(self, session: Session, run_id: UUID) -> RunResource:
        async with self._database.transaction(session) as unit:
            return await self._resource(
                ArchiveSQL(unit.connection, session.user_id), run_id
            )

    async def request_cancellation(self, session: Session, run_id: UUID) -> RunResource:
        async with self._database.transaction(session, write=True) as unit:
            sql = ArchiveSQL(unit.connection, session.user_id)
            # This predicate is rechecked after any conflicting worker update.
            # Repeats and terminal rows cause no write or publication. A worker
            # that claims pending work sees the flag under the same row lock.
            await sql.rows(
                "UPDATE runtime.model_runs r SET cancellation_requested=true "
                f"WHERE {_VISIBLE_RUN} AND r.status IN ('pending','running') "
                "AND NOT r.cancellation_requested RETURNING r.run_id",
                {"run": run_id, "now": self._clock.now()},
            )
            # READ COMMITTED takes a fresh visible snapshot after a lock wait.
            # If access was lost, the exception rolls back this request's write.
            resource = await self._resource(sql, run_id)
            if not resource.terminal and not resource.cancellation_requested:
                raise ArchiveStorageError("Cancellation request was not persisted")
            return resource

    async def _resource(self, sql: ArchiveSQL, run_id: UUID) -> RunResource:
        row = await sql.one(
            f"SELECT r.run_id,r.kind,r.status,{_CHECKPOINT_TEXT} AS checkpoint_text,r.checkpoint_sequence,"
            f"{_FINAL_TEXT} AS final_text,r.error_code,r.created_at,r.completed_at,"
            "r.cancellation_requested FROM runtime.model_runs r "
            f"{_ASSISTANT_REVISION}WHERE {_VISIBLE_RUN}",
            {"run": run_id, "now": self._clock.now()},
        )
        return sql.model(RunResource, row)

    async def read(self, session: Session, run_id: UUID) -> RunSnapshot:
        async with self._database.transaction(session) as unit:
            sql = ArchiveSQL(unit.connection, session.user_id)
            # Terminal conversational text comes from the committed assistant
            # revision. Both it and the checkpoint high-water share this snapshot.
            row = await sql.one(
                "SELECT r.status,r.checkpoint_sequence AS sequence,"
                f"CASE WHEN r.status='completed' THEN {_FINAL_TEXT} ELSE {_CHECKPOINT_TEXT} END AS text "
                "FROM runtime.model_runs r "
                f"{_ASSISTANT_REVISION}WHERE {_VISIBLE_RUN}",
                {"run": run_id, "now": self._clock.now()},
            )
            snapshot = sql.model(RunSnapshot, row)
            try:
                CanonicalText.validate(snapshot.text)
            except InvalidCanonicalText, CanonicalTextTooLarge:
                raise ArchiveStorageError("Invalid stored run snapshot") from None
            return snapshot

    async def require_visible(
        self, session: Session, run_id: UUID
    ) -> RunSnapshot | None:
        """Require visibility and project terminal metadata after checkpoint expiry."""
        async with self._database.transaction(session) as unit:
            sql = ArchiveSQL(unit.connection, session.user_id)
            row = await sql.one(
                "SELECT r.status,r.checkpoint_sequence AS sequence,"
                f"{_CHECKPOINT_EXPIRED} AS checkpoint_expired "
                f"FROM runtime.model_runs r WHERE {_VISIBLE_RUN}",
                {"run": run_id, "now": self._clock.now()},
            )
            if not row["checkpoint_expired"]:
                return None
            return sql.model(
                RunSnapshot,
                {"status": row["status"], "sequence": row["sequence"], "text": ""},
            )
