"""Authenticated SSE transport for durable run snapshots and committed updates."""

import asyncio
import json
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import aclosing
from dataclasses import dataclass
from typing import Annotated, Protocol, cast
from uuid import UUID

from fastapi import APIRouter, Depends, FastAPI, Path, Request
from fastapi.responses import StreamingResponse
from starlette.types import Receive, Scope, Send

from mimir_backend.archive_http import ErrorResponse
from mimir_backend.auth import AuthenticationRejected, AuthStorageError, Session
from mimir_backend.conversations import ArchiveNotFound, ArchiveStorageError
from mimir_backend.event_bus import RunEvent, RunEventSubscriber, SubscriptionOverflow
from mimir_backend.inference import Completed, Failed, Started, TextDelta, Usage
from mimir_backend.run_snapshots import RunSnapshot
from mimir_backend.session_guard import Principal, SessionGuard

_HEARTBEAT_SECONDS = 15.0
_HEARTBEAT = b": heartbeat\n\n"
_UUID_WIRE_PATTERN = (
    r"^[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-"
    r"[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}$"
)
_RunID = Annotated[
    str, Path(pattern=_UUID_WIRE_PATTERN, json_schema_extra={"format": "uuid"})
]


class RunSnapshots(Protocol):
    async def read(self, session: Session, run_id: UUID) -> RunSnapshot: ...
    async def require_visible(self, session: Session, run_id: UUID) -> None: ...


class _EventStreamResponse(StreamingResponse):
    media_type = "text/event-stream"

    def __init__(self, content: AsyncGenerator[bytes]) -> None:
        super().__init__(content, headers={"Cache-Control": "no-store"})
        self._content = content

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        # A disconnect during send can bypass the generator's next pull.
        # Explicitly close it so any pending visibility check is cancelled.
        async with aclosing(self._content):
            await super().__call__(scope, receive, send)


class _InvalidLiveUpdate(Exception):
    """End this attachment and let the client recover an authoritative snapshot."""


class _Frames:
    def __init__(self, run_id: UUID, snapshot: RunSnapshot) -> None:
        self._run_id = run_id
        self._snapshot = snapshot
        self._sequence = snapshot.sequence
        self._status = snapshot.status
        self._seen_start = False

    @property
    def terminal(self) -> bool:
        return self._status not in ("pending", "running")

    def snapshot(self) -> bytes:
        return self._encode(
            "run.snapshot",
            snapshot_sequence=self._sequence,
            text=self._snapshot.text,
            status=self._status,
        )

    def live(self, update: RunEvent) -> bytes | None:
        payload = update.event.payload
        if isinstance(payload, Started):
            if self._seen_start:
                raise _InvalidLiveUpdate
            self._seen_start = True
            if self._status == "running":
                # This publication can be queued while the attachment snapshot
                # already observes the committed claim.
                return None
            self._status = "running"
            return self._encode("run.started")
        if isinstance(payload, TextDelta):
            sequence = update.checkpoint_sequence
            if sequence is None or self._status != "running":
                raise _InvalidLiveUpdate
            if sequence <= self._snapshot.sequence:
                return None
            if sequence != self._sequence + 1:
                raise _InvalidLiveUpdate
            self._sequence = sequence
            return self._encode("message.delta", sequence=sequence, text=payload.text)
        if isinstance(payload, Usage):
            if self._status != "running":
                raise _InvalidLiveUpdate
            return self._encode(
                "run.usage",
                input_tokens=payload.input_tokens,
                output_tokens=payload.output_tokens,
            )
        if isinstance(payload, Completed):
            if self._status != "running" or update.final_text is None:
                raise _InvalidLiveUpdate
            self._status = "completed"
            return self._encode("run.completed", final_text=update.final_text)
        self._status = payload.kind
        if isinstance(payload, Failed):
            return self._encode("run.failed", error_code=payload.error_code)
        return self._encode(f"run.{payload.kind}")

    def _encode(self, name: str, **fields: object) -> bytes:
        data = json.dumps(
            {
                "run_id": str(self._run_id),
                "event_version": 1,
                "event": name,
                **fields,
            },
            separators=(",", ":"),
        )
        return f"event: {name}\ndata: {data}\n\n".encode()


@dataclass(frozen=True, slots=True)
class _Attachment:
    run_id: UUID
    actor: Principal
    frames: _Frames
    live: AsyncIterator[RunEvent]


class RunHTTP:
    """Authorize and capture the snapshot before sending HTTP success."""

    def __init__(
        self,
        snapshots: RunSnapshots,
        guard: SessionGuard,
        *,
        heartbeat_seconds: float = _HEARTBEAT_SECONDS,
    ) -> None:
        self._snapshots = snapshots
        self._guard = guard
        self._heartbeat_seconds = heartbeat_seconds

    def install(self, app: FastAPI) -> None:
        router = APIRouter(
            responses={
                status: {"model": ErrorResponse}
                for status in (400, 401, 403, 404, 422, 503)
            }
        )
        principal = Depends(self._guard.authenticate)

        async def attach(
            request: Request, run_id: _RunID, actor: Principal = principal
        ) -> AsyncIterator[_Attachment]:
            identity = UUID(run_id)
            # Subscribe first. Every committed change missing from the snapshot
            # is then queued, including one whose commit straddles this read.
            events = cast(RunEventSubscriber, request.app.state.run_events)
            async with events.subscribe(
                user_id=actor.session.user_id, run_id=identity
            ) as live:
                session = await self._guard.revalidate(actor)
                snapshot = await self._snapshots.read(session, identity)
                attachment = _Attachment(
                    identity, actor, _Frames(identity, snapshot), live
                )
                # The snapshot may have crossed an expiry or visibility boundary.
                # Raise the typed HTTP error before the response starts.
                await self._require_visible(attachment)
                yield attachment

        attachment_dependency = Depends(attach, scope="request")

        @router.get(
            "/api/v1/runs/{run_id}/events",
            operation_id="subscribeRun",
            response_class=_EventStreamResponse,
            status_code=200,
        )
        async def subscribe_run(
            attachment: _Attachment = attachment_dependency,
        ) -> _EventStreamResponse:
            return _EventStreamResponse(self._stream(attachment))

        app.include_router(router)

    async def _stream(self, attachment: _Attachment) -> AsyncGenerator[bytes]:
        frames = attachment.frames
        loop = asyncio.get_running_loop()
        visibility: asyncio.Task[None] | None = None
        try:
            yield frames.snapshot()
            heartbeat = loop.time() + self._heartbeat_seconds
            while not frames.terminal:
                frame = None
                if loop.time() < heartbeat:
                    try:
                        async with asyncio.timeout_at(heartbeat):
                            update = await anext(attachment.live)
                    except TimeoutError:
                        pass
                    else:
                        frame = frames.live(update)
                        if frame is None:
                            continue
                if frame is None:
                    heartbeat = loop.time() + self._heartbeat_seconds
                    yield _HEARTBEAT

                # Keep one read in flight. Heartbeats have no protected data,
                # so a pending read does not delay their scheduled writes.
                visibility = asyncio.create_task(self._require_visible(attachment))
                while not visibility.done():
                    remaining = heartbeat - loop.time()
                    if remaining > 0:
                        await asyncio.wait({visibility}, timeout=remaining)
                    else:
                        heartbeat = loop.time() + self._heartbeat_seconds
                        yield _HEARTBEAT
                visibility.result()
                visibility = None
                if frame is not None:
                    yield frame
        except (
            ArchiveNotFound,
            ArchiveStorageError,
            AuthenticationRejected,
            AuthStorageError,
            StopAsyncIteration,
            SubscriptionOverflow,
            _InvalidLiveUpdate,
        ):
            # HTTP headers are already committed. Reattach for a fresh snapshot;
            # transport or authorization failures do not terminate the run.
            return
        finally:
            if visibility is not None:
                visibility.cancel()
                await asyncio.gather(visibility, return_exceptions=True)

    async def _require_visible(self, attachment: _Attachment) -> None:
        session = await self._guard.revalidate(attachment.actor)
        await self._snapshots.require_visible(session, attachment.run_id)
