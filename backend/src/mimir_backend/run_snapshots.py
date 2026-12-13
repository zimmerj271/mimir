"""Owner-visible run projections using short API-role transactions."""

from uuid import UUID

from pydantic import Field

from mimir_backend.auth import Clock, Session
from mimir_backend.canonical_text import (
    CanonicalText,
    CanonicalTextTooLarge,
    InvalidCanonicalText,
)
from mimir_backend.conversation_postgres import ArchiveDatabase, ArchiveSQL
from mimir_backend.conversations import ArchiveModel, ArchiveStorageError
from mimir_backend.run_executor import RunState

_VISIBLE_RUN = (
    "r.user_id=:owner AND r.run_id=:run AND r.artifacts_purged_at IS NULL "
    "AND (r.result_expires_at IS NULL OR r.result_expires_at>:now) "
    "AND (r.conversation_id IS NULL OR EXISTS (SELECT FROM archive.visible_conversations c "
    "WHERE c.user_id=r.user_id AND c.conversation_id=r.conversation_id))"
)


class RunSnapshot(ArchiveModel):
    status: RunState
    sequence: int = Field(ge=0)
    text: str = Field(repr=False)


class PostgresRunSnapshots:
    def __init__(self, database: ArchiveDatabase, clock: Clock) -> None:
        self._database = database
        self._clock = clock

    async def read(self, session: Session, run_id: UUID) -> RunSnapshot:
        async with self._database.transaction(session) as unit:
            sql = ArchiveSQL(unit.connection, session.user_id)
            # Terminal conversational text comes from the committed assistant
            # revision. Both it and the checkpoint high-water share this snapshot.
            row = await sql.one(
                "SELECT r.status,r.checkpoint_sequence AS sequence,"
                "CASE WHEN r.status<>'completed' THEN r.checkpoint_text "
                "WHEN r.kind='standalone' THEN r.final_text ELSE rev.content_text END AS text "
                "FROM runtime.model_runs r "
                "LEFT JOIN archive.messages m ON m.user_id=r.user_id AND m.message_id=r.assistant_message_id "
                "LEFT JOIN archive.message_revisions rev ON rev.user_id=m.user_id "
                "AND rev.message_id=m.message_id AND rev.revision_id=m.current_revision_id "
                f"WHERE {_VISIBLE_RUN}",
                {"run": run_id, "now": self._clock.now()},
            )
            snapshot = sql.model(RunSnapshot, row)
            try:
                CanonicalText.validate(snapshot.text)
            except InvalidCanonicalText, CanonicalTextTooLarge:
                raise ArchiveStorageError("Invalid stored run snapshot") from None
            return snapshot

    async def require_visible(self, session: Session, run_id: UUID) -> None:
        async with self._database.transaction(session) as unit:
            sql = ArchiveSQL(unit.connection, session.user_id)
            await sql.one(
                f"SELECT 1 FROM runtime.model_runs r WHERE {_VISIBLE_RUN}",
                {"run": run_id, "now": self._clock.now()},
            )
