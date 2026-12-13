"""Authenticated SSE transport for durable run snapshots and committed updates."""

import asyncio
import json
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Protocol, cast
from uuid import UUID

from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.responses import StreamingResponse

from mimir_backend.archive_http import ErrorResponse
from mimir_backend.auth import AuthenticationRejected, AuthStorageError, Session
from mimir_backend.conversations import ArchiveNotFound, ArchiveStorageError
from mimir_backend.event_bus import RunEvent, RunEventSubscriber, SubscriptionOverflow
from mimir_backend.inference import Completed, Failed, Started, TextDelta, Usage
from mimir_backend.run_snapshots import RunSnapshot
from mimir_backend.session_guard import Principal, SessionGuard

_HEARTBEAT_SECONDS = 15.0
_HEARTBEAT = b": heartbeat\n\n"


class RunSnapshots(Protocol):
    async def read(self, session: Session, run_id: UUID) -> RunSnapshot: ...
    async def require_visible(self, session: Session, run_id: UUID) -> None: ...


class _EventStreamResponse(StreamingResponse):
    media_type = "text/event-stream"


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
            request: Request, run_id: UUID, actor: Principal = principal
        ) -> AsyncIterator[_Attachment]:
            # Subscribe first. Every committed change missing from the snapshot
            # is then queued, including one whose commit straddles this read.
            events = cast(RunEventSubscriber, request.app.state.run_events)
            async with events.subscribe(
                user_id=actor.session.user_id, run_id=run_id
            ) as live:
                session = await self._guard.revalidate(actor)
                snapshot = await self._snapshots.read(session, run_id)
                yield _Attachment(run_id, actor, _Frames(run_id, snapshot), live)

        attachment_dependency = Depends(attach, scope="request")

        @router.get(
            "/api/v1/runs/{run_id}/events",
            operation_id="subscribeRun",
            response_class=_EventStreamResponse,
        )
        async def subscribe_run(
            attachment: _Attachment = attachment_dependency,
        ) -> _EventStreamResponse:
            return _EventStreamResponse(
                self._stream(attachment), headers={"Cache-Control": "no-store"}
            )

        app.include_router(router)

    async def _stream(self, attachment: _Attachment) -> AsyncIterator[bytes]:
        frames = attachment.frames
        loop = asyncio.get_running_loop()
        try:
            await self._require_visible(attachment)
            yield frames.snapshot()
            heartbeat = loop.time() + self._heartbeat_seconds
            while not frames.terminal:
                frame: bytes | None
                if loop.time() >= heartbeat:
                    frame = _HEARTBEAT
                else:
                    try:
                        async with asyncio.timeout_at(heartbeat):
                            update = await anext(attachment.live)
                    except TimeoutError:
                        frame = _HEARTBEAT
                    else:
                        frame = frames.live(update)
                if frame is not None:
                    await self._require_visible(attachment)
                    yield frame
                    if frame == _HEARTBEAT:
                        heartbeat = loop.time() + self._heartbeat_seconds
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

    async def _require_visible(self, attachment: _Attachment) -> None:
        session = await self._guard.revalidate(attachment.actor)
        await self._snapshots.require_visible(session, attachment.run_id)
