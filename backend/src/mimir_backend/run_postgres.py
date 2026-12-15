"""Short owner-bound PostgreSQL transactions for the durable run executor."""

import asyncio
from collections.abc import AsyncGenerator, AsyncIterator, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import UUID

from pydantic import Field
from sqlalchemy import URL, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import create_async_engine

from mimir_backend.canonical_text import (
    MAX_TEXT_BYTES,
    CanonicalText,
    CanonicalTextTooLarge,
    InvalidCanonicalText,
)
from mimir_backend.conversation_postgres import ArchiveSQL, PostgresProjects
from mimir_backend.conversations import (
    ArchiveModel,
    ArchiveNotFound,
    ArchiveStorageError,
    IDs,
    VisibleMessage,
)
from mimir_backend.event_bus import CommittedRunEventPublisher, RunEvent
from mimir_backend.inference import (
    Cancelled,
    EventPayload,
    Failed,
    FailureCode,
    InferenceEvent,
    InferenceFailure,
    Interrupted,
    InvalidInferenceRequest,
    Started,
    Terminal,
    TextDelta,
    Usage,
)
from mimir_backend.run_executor import (
    RunContext,
    RunLease,
    RunLeaseLost,
    RunSettled,
    RunState,
    RunStorageError,
    RunTarget,
    RunUnavailable,
    TerminalState,
)
from mimir_backend.standalone_runs import (
    MemoryUnavailable,
    StandaloneMemorySearch,
)
from mimir_backend.working_context import (
    ContextDiagnostics,
    ContextInput,
    CurrentPrompt,
    HistoryTurn,
    MemoryContext,
    MemoryResult,
    MemoryStatus,
    ProjectInstructions,
)

_RUN = "user_id=:owner AND run_id=:run"
_LIVE = (
    "status='running' AND execution_token=:token AND execution_generation=:generation "
    "AND lease_expires_at>clock_timestamp()"
)
_VISIBLE = (
    "EXISTS (SELECT FROM archive.users u WHERE u.user_id=r.user_id AND u.status='active') "
    "AND NOT EXISTS (SELECT FROM runtime.deletion_controls d "
    "WHERE d.user_id=r.user_id AND d.fenced_at IS NOT NULL) "
    "AND (r.conversation_id IS NULL OR EXISTS (SELECT FROM archive.visible_conversations c "
    "WHERE c.user_id=r.user_id AND c.conversation_id=r.conversation_id))"
)
# A transfer limit, independent of admission or model behavior. V003 bounds
# each content_text to MAX_TEXT_BYTES, including legacy archive revisions.
_HISTORY_PAGE_ROWS = 8


class _Run(ArchiveModel):
    kind: Literal["conversation", "standalone"]
    status: RunState
    conversation_id: UUID | None
    input_message_id: UUID | None
    model_config_id: str
    cancellation_requested: bool
    checkpoint_sequence: int
    execution_token: UUID | None = Field(repr=False)
    execution_generation: int
    lease_live: bool


@dataclass(frozen=True, slots=True)
class _HistoryStart:
    conversation_id: UUID
    through: int
    inherited_revisions: int


class PostgresRunStore:
    """Persistence boundary for trusted dispatch using the dedicated worker role."""

    def __init__(
        self,
        url: URL,
        ids: IDs,
        memory_provider_config_id: str,
        *,
        lease: timedelta = timedelta(minutes=2),
        events: CommittedRunEventPublisher | None = None,
        standalone_memory: StandaloneMemorySearch | None = None,
    ) -> None:
        if url.drivername != "postgresql+psycopg" or url.username != "mimir_worker":
            raise ValueError("Run execution requires the worker role")
        if lease <= timedelta(0):
            raise ValueError("Run lease must be positive")
        if not memory_provider_config_id:
            raise ValueError("A memory provider configuration identity is required")
        CanonicalText.validate(memory_provider_config_id)
        self._engine = create_async_engine(
            url, echo=False, hide_parameters=True, pool_size=4, max_overflow=0
        )
        self._ids = ids
        self._lease = lease
        self._memory_provider_config_id = memory_provider_config_id
        self._events = events
        self._standalone_memory = standalone_memory

    async def close(self) -> None:
        await self._engine.dispose()

    @asynccontextmanager
    async def _transaction(
        self, target: RunTarget, *, snapshot: bool = False
    ) -> AsyncIterator[_RunTransaction]:
        try:
            async with self._engine.connect() as connection:
                await connection.execution_options(
                    isolation_level="REPEATABLE READ" if snapshot else "READ COMMITTED"
                )
                async with connection.begin():
                    if snapshot:
                        await connection.execute(text("SET TRANSACTION READ ONLY"))
                    await connection.execute(
                        text("SELECT set_config('app.current_user_id', :owner, true)"),
                        {"owner": str(target.owner_id)},
                    )
                    yield _RunTransaction(
                        ArchiveSQL(connection, target.owner_id), target
                    )
        except SQLAlchemyError, ArchiveStorageError, ArchiveNotFound:
            raise RunStorageError("Run storage unavailable") from None

    async def claim(self, target: RunTarget) -> RunLease | RunState:
        async with self._event_transaction(target) as (unit, pending):
            await unit.lock_run()
            run = await unit.read()
            if run.status == "running":
                if run.lease_live:
                    return "running"
                terminal = Interrupted()
                outcome = await unit.terminal(run, terminal, lease=None, expired=True)
                pending.append(
                    self._event(target, run.checkpoint_sequence + 2, terminal)
                )
                return outcome
            if run.status != "pending":
                return run.status
            if run.cancellation_requested:
                cancelled = Cancelled()
                outcome = await unit.terminal(run, cancelled, lease=None)
                pending.append(self._event(target, 1, cancelled))
                return outcome
            token = self._ids.new()
            generation = run.execution_generation + 1
            await unit.one(
                "UPDATE runtime.model_runs SET status='running',execution_token=:token,"
                "execution_generation=:generation,started_at=greatest(created_at,clock_timestamp()),"
                "lease_expires_at=clock_timestamp()+CAST(:duration AS interval) "
                f"WHERE {_RUN} AND status='pending' AND NOT cancellation_requested RETURNING run_id",
                {"token": token, "generation": generation, "duration": self._lease},
            )
            pending.append(self._event(target, 1, Started()))
            return RunLease(target, token, generation, run.model_config_id)

    @asynccontextmanager
    async def _event_transaction(
        self, target: RunTarget
    ) -> AsyncIterator[tuple[_RunTransaction, list[RunEvent]]]:
        pending: list[RunEvent] = []
        events = self._events
        if events is None:
            async with self._transaction(target) as unit:
                yield unit, pending
            return
        scope = {"user_id": target.owner_id, "run_id": target.run_id}
        async with events.write(**scope):
            try:
                async with self._transaction(target) as unit:
                    yield unit, pending
                for event in pending:
                    events.publish(event)
            except RunStorageError, asyncio.CancelledError:
                # Cancellation or a failed commit acknowledgement can leave the
                # live projection uncertain. Force a durable snapshot on reattach.
                events.disconnect(**scope)
                raise

    @staticmethod
    def _event(
        target: RunTarget,
        sequence: int,
        payload: EventPayload,
        *,
        checkpoint_sequence: int | None = None,
        final_text: str | None = None,
    ) -> RunEvent:
        return RunEvent(
            target.owner_id,
            target.job_id,
            target.correlation_id or target.run_id,
            InferenceEvent(run_id=target.run_id, sequence=sequence, payload=payload),
            checkpoint_sequence,
            final_text,
        )

    async def load_context(self, lease: RunLease) -> RunContext:
        async with self._transaction(lease.target, snapshot=True) as unit:
            run = await unit.read(lease)
            inputs, start = await unit.context(run)
            standalone = run.kind == "standalone"
            hint = (
                await unit.active_memory_hint()
                if standalone and self._standalone_memory
                else None
            )
        if standalone:
            inputs = replace(
                inputs, memory=await self._search_memory(lease, inputs.current, hint)
            )
        return RunContext(inputs, self._history(lease, start), standalone=standalone)

    async def _search_memory(
        self,
        lease: RunLease,
        prompt: CurrentPrompt,
        project_hint: UUID | None,
    ) -> MemoryContext:
        if self._standalone_memory is None:
            return MemoryContext(MemoryStatus.UNAVAILABLE)
        try:
            results = await self._standalone_memory.search(
                owner_id=lease.target.owner_id,
                prompt=prompt.text,
                project_hint=project_hint,
            )
        except MemoryUnavailable:
            return MemoryContext(MemoryStatus.UNAVAILABLE)
        except Exception:
            # Isolation doubt and unexpected provider errors both fail closed.
            # Do not forward diagnostics that may contain prompts or memories.
            raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE) from None
        if results:
            async with self._transaction(lease.target, snapshot=True) as unit:
                await unit.read(lease)
                await unit.verify_memory_provenance(
                    results, self._memory_provider_config_id
                )
        return MemoryContext(MemoryStatus.AVAILABLE, results)

    async def _history(
        self, lease: RunLease, start: _HistoryStart | None
    ) -> AsyncGenerator[HistoryTurn]:
        if start is None:
            return
        through = start.through
        group: list[VisibleMessage] = []
        # Local and inherited ordinals before the accepted input are immutable.
        # Each page revalidates lease and visibility in a fresh short snapshot.
        while through > 0:
            first = max(1, through - _HISTORY_PAGE_ROWS + 1)
            async with self._transaction(lease.target, snapshot=True) as unit:
                if (await unit.read(lease)).conversation_id != start.conversation_id:
                    raise RunUnavailable
                page = await unit.history_page(start, first, through)
            for message in page:
                group.append(message)
                if message.role == "user":
                    yield HistoryTurn(tuple(reversed(group)))
                    group.clear()
            del page
            through = first - 1
        if group:
            yield HistoryTurn(tuple(reversed(group)))

    async def begin_attempt(
        self, lease: RunLease, provider_config_id: str, diagnostics: ContextDiagnostics
    ) -> bool:
        async with self._transaction(lease.target) as unit:
            await unit.lock_run()
            if (await unit.read(lease)).cancellation_requested:
                return True
            await unit.extend(lease, self._lease)
            await unit.begin_attempt(
                lease, self._ids.new(), provider_config_id, self._ids.new(), diagnostics
            )
            return False

    async def renew(self, lease: RunLease) -> bool:
        async with self._transaction(lease.target) as unit:
            await unit.lock_run()
            run = await unit.read(lease)
            await unit.extend(lease, self._lease)
            return run.cancellation_requested

    async def checkpoint(self, lease: RunLease, sequence: int, delta: str) -> None:
        size = len(CanonicalText.encode_scalar_utf8(delta))
        if not size or sequence < 0:
            raise InvalidInferenceRequest
        async with self._event_transaction(lease.target) as (unit, pending):
            await unit.lock_run()
            await unit.read(lease)
            await unit.checkpoint(lease, sequence, delta, size)
            pending.append(
                self._event(
                    lease.target,
                    sequence + 2,
                    TextDelta(text=delta),
                    checkpoint_sequence=sequence + 1,
                )
            )

    async def finish(
        self, lease: RunLease, terminal: Terminal, usage: Usage | None = None
    ) -> TerminalState:
        async with self._event_transaction(lease.target) as (unit, pending):
            if terminal.kind == "completed":
                # Match archive append and T12's lock order: conversation then
                # runtime row. Non-archive writes only need the runtime lock.
                await unit.lock_conversation()
            await unit.lock_run()
            run = await unit.read(lease)
            assistant: UUID | None = None
            final_text: str | None = None
            output: str | None = None
            pair: dict[str, object] | None = None
            now = await unit.completion_time()
            if terminal.kind == "completed":
                output = await unit.output()
                try:
                    CanonicalText.validate(output)
                except CanonicalTextTooLarge:
                    terminal = Failed(error_code=FailureCode.PAYLOAD_TOO_LARGE)
                    output = None
                except InvalidCanonicalText:
                    terminal = Failed(error_code=FailureCode.DEPENDENCY_UNAVAILABLE)
                    output = None
                else:
                    if run.conversation_id is None:
                        final_text = output
                    else:
                        assistant = self._ids.new()
                        pair = await unit.add_assistant(
                            run, assistant, self._ids.new(), output, now
                        )
            outcome = await unit.terminal(
                run,
                terminal,
                lease,
                now=now,
                assistant=assistant,
                final_text=final_text,
                usage=usage,
            )
            if pair is not None:
                await unit.enqueue(
                    pair,
                    self._ids.new(),
                    self._ids.new(),
                    self._memory_provider_config_id,
                )
            sequence = run.checkpoint_sequence + 2
            if usage is not None:
                pending.append(self._event(lease.target, sequence, usage))
                sequence += 1
            pending.append(
                self._event(lease.target, sequence, terminal, final_text=output)
            )
            return outcome


class _RunTransaction:
    """SQL bound to one tenant and run for the lifetime of its transaction."""

    def __init__(self, sql: ArchiveSQL, target: RunTarget) -> None:
        self._sql = sql
        self._run = target.run_id

    async def rows(
        self, statement: str, params: Mapping[str, object] | None = None
    ) -> list[Mapping[str, object]]:
        return await self._sql.rows(statement, {**(params or {}), "run": self._run})

    async def one(
        self, statement: str, params: Mapping[str, object] | None = None
    ) -> Mapping[str, object]:
        rows = await self.rows(statement, params)
        if len(rows) != 1:
            raise RunStorageError("Invalid run storage result")
        return rows[0]

    @staticmethod
    def _fence(lease: RunLease) -> dict[str, object]:
        return {"token": lease.token, "generation": lease.generation}

    async def lock_run(self) -> None:
        if not await self.rows(
            f"SELECT run_id FROM runtime.model_runs WHERE {_RUN} FOR UPDATE"
        ):
            raise RunUnavailable

    async def lock_conversation(self) -> None:
        await self.rows(
            "SELECT c.conversation_id FROM archive.conversations c "
            "JOIN runtime.model_runs r USING (user_id,conversation_id) "
            "WHERE r.user_id=:owner AND r.run_id=:run FOR UPDATE OF c"
        )

    async def read(self, lease: RunLease | None = None) -> _Run:
        rows = await self.rows(
            "SELECT kind,status,conversation_id,input_message_id,model_config_id,"
            "cancellation_requested,checkpoint_sequence,execution_token,execution_generation,"
            "coalesce(lease_expires_at>clock_timestamp(),false) AS lease_live "
            "FROM runtime.model_runs r "
            f"WHERE {_RUN} AND {_VISIBLE}"
        )
        if not rows:
            raise RunUnavailable
        run = self._sql.model(_Run, rows[0])
        if lease is not None:
            status = run.status
            if status != "pending" and status != "running":
                if run.execution_generation == lease.generation:
                    raise RunSettled(status)
            if (
                run.status != "running"
                or not run.lease_live
                or run.execution_token != lease.token
                or run.execution_generation != lease.generation
            ):
                raise RunLeaseLost
        return run

    async def extend(self, lease: RunLease, duration: timedelta) -> None:
        if not await self.rows(
            "UPDATE runtime.model_runs SET lease_expires_at=clock_timestamp()+CAST(:duration AS interval) "
            f"WHERE {_RUN} AND {_LIVE} RETURNING run_id",
            {"duration": duration, **self._fence(lease)},
        ):
            raise RunLeaseLost

    async def context(self, run: _Run) -> tuple[ContextInput, _HistoryStart | None]:
        memory = MemoryContext(MemoryStatus.BYPASSED)
        if run.conversation_id is None:
            row = await self.one(
                f"SELECT input_text FROM runtime.model_runs WHERE {_RUN}"
            )
            prompt = row["input_text"]
            if not isinstance(prompt, str):
                raise InvalidInferenceRequest
            return ContextInput(
                CurrentPrompt(CanonicalText.validate(prompt)), memory
            ), None

        conversation = run.conversation_id
        row = await self.one(
            "SELECT m.ordinal,c.inherited_revision_count,c.project_id,"
            "r.revision_id,r.content_text FROM archive.messages m "
            "JOIN archive.visible_conversations c USING (user_id,conversation_id) "
            "JOIN archive.message_revisions r ON r.user_id=m.user_id "
            "AND r.message_id=m.message_id AND r.revision_id=m.current_revision_id "
            "WHERE m.user_id=:owner AND m.conversation_id=:conversation "
            "AND m.message_id=:input AND m.role='user'",
            {"conversation": conversation, "input": run.input_message_id},
        )
        ordinal = row["ordinal"]
        inherited = row["inherited_revision_count"]
        revision = row["revision_id"]
        content = row["content_text"]
        if not (
            isinstance(ordinal, int)
            and isinstance(inherited, int)
            and isinstance(revision, UUID)
            and isinstance(content, str)
        ):
            raise RunStorageError("Invalid run input revision")
        project = None
        if isinstance(project_id := row["project_id"], UUID):
            owned = await PostgresProjects(self._sql).get(project_id)
            if owned.instructions is not None:
                project = ProjectInstructions(project_id, owned.instructions)
        return (
            ContextInput(CurrentPrompt(content, revision), memory, project=project),
            _HistoryStart(conversation, ordinal + inherited - 1, inherited),
        )

    async def active_memory_hint(self) -> UUID | None:
        rows = await self.rows(
            "SELECT p.project_id FROM runtime.model_runs r JOIN archive.projects p "
            "ON p.user_id=r.user_id AND p.project_id=r.memory_project_hint "
            "WHERE r.user_id=:owner AND r.run_id=:run AND p.status='active'"
        )
        if not rows:
            return None
        identity = rows[0]["project_id"]
        if not isinstance(identity, UUID):
            raise RunStorageError("Invalid standalone memory project")
        return identity

    async def verify_memory_provenance(
        self,
        results: tuple[MemoryResult, ...],
        provider_config_id: str,
    ) -> None:
        if any(
            not hit.source_revision_ids or hit.provider_config_id != provider_config_id
            for hit in results
        ):
            raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)
        revisions = {
            revision for hit in results for revision in hit.source_revision_ids
        }
        owned_revisions = await self.rows(
            "SELECT r.revision_id FROM archive.message_revisions r "
            "JOIN archive.messages m USING (user_id,message_id) "
            "JOIN archive.visible_conversations c USING (user_id,conversation_id) "
            "WHERE r.user_id=:owner AND r.revision_id=ANY(CAST(:revisions AS uuid[]))",
            {"revisions": list(revisions)},
        )
        projects = {hit.project_id for hit in results if hit.project_id is not None}
        owned_projects = (
            await self.rows(
                "SELECT project_id FROM archive.projects "
                "WHERE user_id=:owner AND project_id=ANY(CAST(:projects AS uuid[]))",
                {"projects": list(projects)},
            )
            if projects
            else []
        )
        if {row["revision_id"] for row in owned_revisions} != revisions or {
            row["project_id"] for row in owned_projects
        } != projects:
            raise InferenceFailure(FailureCode.DEPENDENCY_UNAVAILABLE)

    async def history_page(
        self, start: _HistoryStart, first: int, through: int
    ) -> tuple[VisibleMessage, ...]:
        # Use V004's exact prefix-and-local projection, with separate indexed
        # ordinal ranges before the union. Applying a range only after the
        # visible-ordinal arithmetic can scan unrelated local history.
        rows = await self.rows(
            "WITH page AS ("
            "SELECT ordinal,message_id,revision_id FROM archive.conversation_branch_revisions "
            "WHERE user_id=:owner AND conversation_id=:conversation AND ordinal BETWEEN :first AND :through "
            "UNION ALL SELECT ordinal+:inherited,message_id,current_revision_id FROM archive.messages "
            "WHERE user_id=:owner AND conversation_id=:conversation AND ordinal BETWEEN :local_first AND :local_through) "
            "SELECT p.message_id,p.revision_id,CAST(:conversation AS uuid) AS conversation_id,"
            "p.ordinal,m.role,m.created_at,r.content_text FROM page p "
            "JOIN archive.messages m ON m.user_id=:owner AND m.message_id=p.message_id "
            "JOIN archive.message_revisions r ON r.user_id=:owner "
            "AND r.message_id=p.message_id AND r.revision_id=p.revision_id "
            "ORDER BY p.ordinal DESC",
            {
                "conversation": start.conversation_id,
                "first": first,
                "through": through,
                "inherited": start.inherited_revisions,
                "local_first": first - start.inherited_revisions,
                "local_through": through - start.inherited_revisions,
            },
        )
        page = tuple(self._sql.model(VisibleMessage, row) for row in rows)
        if tuple(message.ordinal for message in page) != tuple(
            range(through, first - 1, -1)
        ):
            raise RunStorageError("Invalid stored run history page")
        return page

    async def begin_attempt(
        self,
        lease: RunLease,
        attempt_id: UUID,
        provider: str,
        context_id: UUID,
        diagnostics: ContextDiagnostics,
    ) -> None:
        await self.one(
            "INSERT INTO runtime.model_run_attempts "
            "(attempt_id,user_id,run_id,attempt_number,execution_generation,execution_token,"
            "provider_config_id,started_at) "
            "SELECT :attempt,:owner,:run,1,:generation,:token,:provider,clock_timestamp() "
            f"FROM runtime.model_runs WHERE {_RUN} AND {_LIVE} RETURNING attempt_id",
            {"attempt": attempt_id, "provider": provider, **self._fence(lease)},
        )
        await self.one(
            "INSERT INTO runtime.context_assembly_records "
            "(context_id,user_id,run_id,policy_version,model_policy_version,selected_revision_ids,"
            "selected_memory_ids,estimated_input_tokens,reserved_output_tokens,budget_mode,"
            "truncation_reasons,memory_degraded) VALUES (:context,:owner,:run,:policy,:model,"
            ":revisions,:memories,:estimate,:reserved,:mode,:omissions,:degraded) RETURNING context_id",
            {
                "context": context_id,
                "policy": diagnostics.policy_version,
                "model": diagnostics.model_config_id,
                "revisions": list(diagnostics.selected_history_revision_ids),
                "memories": list(diagnostics.selected_memory_ids),
                "estimate": diagnostics.estimated_input_tokens,
                "reserved": diagnostics.reserved_output_tokens,
                "mode": diagnostics.count_mode.value,
                "omissions": list(
                    dict.fromkeys(item.reason.value for item in diagnostics.omissions)
                ),
                "degraded": diagnostics.memory_status is MemoryStatus.UNAVAILABLE,
            },
        )

    async def checkpoint(
        self, lease: RunLease, sequence: int, delta: str, size: int
    ) -> None:
        # Enforce the aggregate limit in the write without re-reading the prompt.
        rows = await self.rows(
            "UPDATE runtime.model_runs SET checkpoint_text=checkpoint_text||:delta,"
            "checkpoint_sequence=checkpoint_sequence+1 "
            f"WHERE {_RUN} AND {_LIVE} AND checkpoint_sequence=:sequence "
            "AND octet_length(convert_to(checkpoint_text,'UTF8'))+:size<=:cap RETURNING run_id",
            {
                **self._fence(lease),
                "sequence": sequence,
                "delta": delta,
                "size": size,
                "cap": MAX_TEXT_BYTES,
            },
        )
        if not rows:
            await self.read(lease)
            previous = await self.one(
                "SELECT checkpoint_sequence,octet_length(convert_to(checkpoint_text,'UTF8')) AS size "
                f"FROM runtime.model_runs WHERE {_RUN}"
            )
            if previous["checkpoint_sequence"] != sequence:
                raise RunStorageError("Invalid run checkpoint sequence")
            if (
                isinstance(prior_size := previous["size"], int)
                and prior_size + size > MAX_TEXT_BYTES
            ):
                raise CanonicalTextTooLarge
            raise RunLeaseLost
        await self.one(
            "UPDATE runtime.model_run_attempts SET output_visible=true "
            f"WHERE {_RUN} AND execution_token=:token AND execution_generation=:generation "
            "AND completed_at IS NULL RETURNING attempt_id",
            self._fence(lease),
        )

    async def output(self) -> str:
        row = await self.one(
            f"SELECT checkpoint_text FROM runtime.model_runs WHERE {_RUN}"
        )
        output = row["checkpoint_text"]
        if not isinstance(output, str):
            raise RunStorageError("Invalid stored run output")
        return output

    async def completion_time(self) -> datetime:
        row = await self.one(
            "SELECT greatest(created_at,started_at,clock_timestamp()) AS now "
            f"FROM runtime.model_runs WHERE {_RUN}"
        )
        now = row["now"]
        if not isinstance(now, datetime):
            raise RunStorageError("Invalid run completion time")
        return now.astimezone(UTC)

    async def add_assistant(
        self, run: _Run, message: UUID, revision: UUID, output: str, now: datetime
    ) -> dict[str, object]:
        params: dict[str, object] = {
            "conversation": run.conversation_id,
            "input": run.input_message_id,
            "message": message,
            "revision": revision,
            "text": output,
            "now": now,
        }
        source = await self.one(
            "SELECT m.current_revision_id AS user_revision,c.project_id "
            "FROM archive.messages m JOIN archive.visible_conversations c USING (user_id,conversation_id) "
            "WHERE m.user_id=:owner AND m.conversation_id=:conversation "
            "AND m.message_id=:input AND m.role='user'",
            params,
        )
        await self.one(
            "INSERT INTO archive.messages (message_id,user_id,conversation_id,ordinal,role,"
            "current_revision_id,created_at) SELECT :message,:owner,:conversation,"
            "coalesce(max(ordinal),0)+1,'assistant',:revision,:now FROM archive.messages "
            "WHERE user_id=:owner AND conversation_id=:conversation RETURNING message_id",
            params,
        )
        await self.one(
            "INSERT INTO archive.message_revisions "
            "(revision_id,user_id,message_id,revision_number,content_format,content_text,created_at) "
            "VALUES (:revision,:owner,:message,1,'text/v1',:text,:now) RETURNING revision_id",
            params,
        )
        await self.one(
            "UPDATE archive.conversations SET conversation_version=conversation_version+1,"
            "updated_at=greatest(updated_at,:now) WHERE user_id=:owner "
            "AND conversation_id=:conversation RETURNING conversation_id",
            params,
        )
        return {
            "conversation": run.conversation_id,
            "assistant_revision": revision,
            "user_revision": source["user_revision"],
            "project": source["project_id"],
            "now": now,
            "utc": now.isoformat().replace("+00:00", "Z"),
        }

    async def terminal(
        self,
        run: _Run,
        outcome: Terminal,
        lease: RunLease | None,
        *,
        expired: bool = False,
        now: datetime | None = None,
        assistant: UUID | None = None,
        final_text: str | None = None,
        usage: Usage | None = None,
    ) -> TerminalState:
        if now is None:
            now = await self.completion_time()
        params: dict[str, object] = {
            "now": now,
            "status": outcome.kind,
            "error": outcome.error_code.value if isinstance(outcome, Failed) else None,
            "assistant": assistant,
            "final_text": final_text,
            "expiry": now + timedelta(hours=168) if final_text is not None else None,
            "input_tokens": usage.input_tokens if usage else None,
            "output_tokens": usage.output_tokens if usage else None,
            "token": run.execution_token,
            "generation": run.execution_generation,
        }
        if lease is not None:
            predicate = _LIVE
        elif expired:
            predicate = (
                "status='running' AND execution_token=:token AND execution_generation=:generation "
                "AND lease_expires_at<=clock_timestamp()"
            )
        else:
            predicate = "status='pending' AND cancellation_requested"
        rows = await self.rows(
            "UPDATE runtime.model_runs SET status=:status,completed_at=:now,"
            "cancellation_requested=false,execution_token=NULL,lease_expires_at=NULL,"
            "assistant_message_id=:assistant,final_text=:final_text,result_expires_at=:expiry,error_code=:error "
            f"WHERE {_RUN} AND {predicate} RETURNING run_id",
            params,
        )
        if not rows:
            raise RunLeaseLost
        await self.rows(
            "UPDATE runtime.model_run_attempts SET completed_at=greatest(started_at,:now),"
            "outcome=:status,input_tokens=:input_tokens,output_tokens=:output_tokens,error_code=:error "
            f"WHERE {_RUN} AND execution_token=:token AND execution_generation=:generation "
            "AND completed_at IS NULL RETURNING attempt_id",
            params,
        )
        await self.rows(
            "UPDATE runtime.operation_ledger SET status=:status,resolved_at=greatest(accepted_at,:now) "
            f"WHERE {_RUN} AND status='accepted' AND resolved_at IS NULL RETURNING run_id",
            params,
        )
        return outcome.kind

    async def enqueue(
        self, pair: Mapping[str, object], job: UUID, ingestion: UUID, provider: str
    ) -> None:
        params = {**pair, "job": job, "ingestion": ingestion, "provider": provider}
        await self.one(
            "INSERT INTO runtime.jobs (job_id,user_id,job_type,payload,created_at,available_at) "
            "VALUES (:job,:owner,'memory_ingest',jsonb_build_object("
            "'event_version',1,'user_id',CAST(:owner AS uuid),'project_id',CAST(:project AS uuid),"
            "'conversation_id',CAST(:conversation AS uuid),'user_revision_id',CAST(:user_revision AS uuid),"
            "'assistant_revision_id',CAST(:assistant_revision AS uuid),'run_id',CAST(:run AS uuid),"
            "'committed_at',CAST(:utc AS text),'provider_config_id',CAST(:provider AS text)),:now,:now) "
            "RETURNING job_id",
            params,
        )
        await self.one(
            "INSERT INTO runtime.memory_ingestions "
            "(ingestion_id,user_id,job_id,run_id,conversation_id,project_id,user_revision_id,"
            "assistant_revision_id,provider_config_id,committed_at) "
            "VALUES (:ingestion,:owner,:job,:run,:conversation,:project,:user_revision,"
            ":assistant_revision,:provider,:now) RETURNING ingestion_id",
            params,
        )
