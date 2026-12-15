"""Authenticated REST and SSE transport for durable runs."""

import asyncio
import json
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import aclosing
from dataclasses import dataclass
from typing import Annotated, Protocol, cast
from uuid import UUID

from fastapi import APIRouter, Depends, FastAPI, Path, Request, Response
from fastapi.responses import StreamingResponse
from starlette.types import Receive, Scope, Send

from mimir_backend.api_schema import SESSION_MUTATION, SESSION_SECURITY
from mimir_backend.archive_http import error_responses
from mimir_backend.auth import AuthenticationRejected, AuthStorageError, Session
from mimir_backend.conversations import ArchiveNotFound, ArchiveStorageError
from mimir_backend.event_bus import (
    RunEvent,
    RunEventSubscriber,
    RunEventSubscription,
    SubscriptionOverflow,
)
from mimir_backend.inference import Completed, Failed, Started, TextDelta, Usage
from mimir_backend.run_snapshots import RunResource, RunSnapshot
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
    async def require_visible(
        self, session: Session, run_id: UUID
    ) -> RunSnapshot | None: ...


class RunControl(Protocol):
    async def get_run(self, session: Session, run_id: UUID) -> RunResource: ...
    async def request_cancellation(
        self, session: Session, run_id: UUID
    ) -> RunResource: ...


class RunControlHTTP:
    def __init__(self, runs: RunControl, guard: SessionGuard) -> None:
        self._runs = runs
        self._guard = guard

    def install(self, app: FastAPI) -> None:
        router = APIRouter(
            prefix="/api/v1/runs",
            responses=error_responses(400, 401, 403, 404, 422, 503),
        )
        principal = Depends(self._guard.authenticate)

        @router.get("/{run_id}", operation_id="getRun", openapi_extra=SESSION_SECURITY)
        async def get_run(
            run_id: _RunID, response: Response, actor: Principal = principal
        ) -> RunResource:
            run = await self._runs.get_run(actor.session, UUID(run_id))
            response.headers["Cache-Control"] = "no-store"
            return run

        @router.post(
            "/{run_id}/cancel",
            operation_id="cancelRun",
            openapi_extra=SESSION_MUTATION,
            responses={202: {"model": RunResource}},
        )
        async def cancel_run(
            run_id: _RunID, response: Response, actor: Principal = principal
        ) -> RunResource:
            run = await self._runs.request_cancellation(actor.session, UUID(run_id))
            response.status_code = 200 if run.terminal else 202
            response.headers["Cache-Control"] = "no-store"
            return run

        app.include_router(router)


class RunStreamUnavailable(Exception):
    """Live delivery became unavailable before the response started."""


class _EventStreamResponse(StreamingResponse):
    media_type = "text/event-stream"

    def __init__(
        self, content: AsyncGenerator[bytes], subscription: RunEventSubscription
    ) -> None:
        super().__init__(content, headers={"Cache-Control": "no-store"})
        self._content = content
        self._subscription = subscription

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        # A disconnect during send can bypass the generator's next pull.
        # Explicitly close it so any pending visibility check is cancelled.
        async with aclosing(self._content):
            if self._subscription.closed:
                raise RunStreamUnavailable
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
    live: RunEventSubscription
    closed: asyncio.Task[None]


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
        router = APIRouter(responses=error_responses(400, 401, 403, 404, 422, 503))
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
                closed = asyncio.create_task(live.wait_closed())
                try:
                    snapshot = await self._preflight(actor, identity, live, closed)
                    yield _Attachment(
                        identity, actor, _Frames(identity, snapshot), live, closed
                    )
                finally:
                    await self._cancel_task(closed)

        attachment_dependency = Depends(attach, scope="request")

        @router.get(
            "/api/v1/runs/{run_id}/events",
            operation_id="subscribeRun",
            openapi_extra=SESSION_SECURITY,
            response_class=Response,
            status_code=200,
            responses={
                200: {
                    "content": {
                        "text/event-stream": {
                            "schema": {
                                "type": "string",
                                "description": "Frame types are defined by the canonical sse.schema.json.",
                            }
                        }
                    }
                }
            },
        )
        async def subscribe_run(
            attachment: _Attachment = attachment_dependency,
        ) -> _EventStreamResponse:
            return _EventStreamResponse(self._stream(attachment), attachment.live)

        app.include_router(router)

    async def _stream(self, attachment: _Attachment) -> AsyncGenerator[bytes]:
        frames = attachment.frames
        loop = asyncio.get_running_loop()
        visibility: asyncio.Task[RunSnapshot | None] | None = None
        try:
            if attachment.live.closed:
                return
            yield frames.snapshot()
            heartbeat = loop.time() + self._heartbeat_seconds
            while not frames.terminal and not attachment.live.closed:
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
                if attachment.live.closed:
                    return
                if frame is None:
                    heartbeat = loop.time() + self._heartbeat_seconds
                    yield _HEARTBEAT
                    if attachment.live.closed:
                        return

                # Keep one read in flight. Heartbeats have no protected data,
                # so a pending read does not delay their scheduled writes.
                visibility = asyncio.create_task(
                    self._require_visible(attachment.actor, attachment.run_id)
                )
                while not visibility.done() and not attachment.live.closed:
                    remaining = heartbeat - loop.time()
                    if remaining > 0:
                        await asyncio.wait(
                            {visibility, attachment.closed},
                            timeout=remaining,
                            return_when=asyncio.FIRST_COMPLETED,
                        )
                    else:
                        heartbeat = loop.time() + self._heartbeat_seconds
                        yield _HEARTBEAT
                # Closure wins even when authorization completed in the same
                # loop turn and the closure waiter has yet to be scheduled.
                if attachment.live.closed:
                    return
                expired_checkpoint = visibility.result()
                visibility = None
                if expired_checkpoint is not None:
                    # Buffered frames may contain data that has since expired.
                    # Reattachment returns the current terminal snapshot.
                    return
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
                await self._cancel_task(visibility)

    async def _preflight(
        self,
        actor: Principal,
        run_id: UUID,
        live: RunEventSubscription,
        closed: asyncio.Task[None],
    ) -> RunSnapshot:
        capture = asyncio.create_task(self._capture(actor, run_id))
        try:
            await asyncio.wait({capture, closed}, return_when=asyncio.FIRST_COMPLETED)
            if not capture.done():
                raise RunStreamUnavailable
            snapshot = capture.result()
            if live.closed:
                raise RunStreamUnavailable
            return snapshot
        finally:
            await self._cancel_task(capture)

    async def _capture(self, actor: Principal, run_id: UUID) -> RunSnapshot:
        session = await self._guard.revalidate(actor)
        snapshot = await self._snapshots.read(session, run_id)
        # Recheck access and checkpoint retention after the initial read.
        expired_checkpoint = await self._require_visible(actor, run_id)
        return expired_checkpoint if expired_checkpoint is not None else snapshot

    @staticmethod
    async def _cancel_task(task: asyncio.Task[object]) -> None:
        if task.done():
            if not task.cancelled():
                task.exception()
            return
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)

    async def _require_visible(
        self, actor: Principal, run_id: UUID
    ) -> RunSnapshot | None:
        session = await self._guard.revalidate(actor)
        return await self._snapshots.require_visible(session, run_id)
