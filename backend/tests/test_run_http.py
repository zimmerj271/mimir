"""Exercise the ASGI streaming producer against the canonical wire contracts."""

import asyncio
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from secrets import token_urlsafe
from unittest.mock import AsyncMock, Mock
from uuid import uuid7

import httpx
import jsonschema
import pytest
import yaml
from fastapi import FastAPI

from mimir_backend.auth import (
    AuthenticationRejected,
    AuthService,
    ClientType,
    Session,
)
from mimir_backend.auth_http import AuthHTTP
from mimir_backend.conversations import ArchiveNotFound, ArchiveStorageError
from mimir_backend.event_bus import InProcessRunEventBus, RunEvent
from mimir_backend.inference import (
    Cancelled,
    Completed,
    Failed,
    FailureCode,
    InferenceEvent,
    Interrupted,
    Started,
    TextDelta,
    Usage,
)
from mimir_backend.profile import Profiles
from mimir_backend.run_http import RunControl, RunControlHTTP, RunHTTP, RunSnapshots
from mimir_backend.run_snapshots import RunResource, RunSnapshot
from mimir_backend.session_guard import COOKIE, SessionGuard

pytestmark = pytest.mark.asyncio
CONTRACTS = Path(__file__).resolve().parents[2] / "contracts"
CLI = "127.0.0.1:8000"
BROWSER = "https://browser.invalid"
JSON_VALIDATOR = jsonschema.Draft202012Validator(
    json.loads((CONTRACTS / "sse.schema.json").read_text()),
    format_checker=jsonschema.Draft202012Validator.FORMAT_CHECKER,
)
HTTP_SCHEMAS = yaml.safe_load((CONTRACTS / "openapi.yaml").read_text())["components"][
    "schemas"
]
ERROR_SCHEMA = HTTP_SCHEMAS["Error"]


class Harness:
    def __init__(self, *, heartbeat=15):
        self.owner, self.foreign, self.run = (uuid7() for _ in range(3))
        now = datetime.now(UTC)
        self.cli_token, self.web_token = token_urlsafe(32), token_urlsafe(32)
        self.sessions = {
            token: Session(
                self.owner,
                uuid7(),
                kind,
                now,
                now + timedelta(days=30),
                now + timedelta(days=90),
                None,
                "active",
            )
            for token, kind in (
                (self.cli_token, ClientType.CLI),
                (self.web_token, ClientType.WEB),
            )
        }
        self.auth = AsyncMock(spec=AuthService)
        self.auth.authenticate.side_effect = self.authenticate
        self.auth.validate_session.side_effect = self.authenticate
        self.store = AsyncMock(spec=RunSnapshots)
        self.store.read.return_value = RunSnapshot(
            status="pending", sequence=0, text=""
        )
        self.store.require_visible.return_value = None
        self.controls = AsyncMock(spec=RunControl)
        self.bus = InProcessRunEventBus()
        self.app = FastAPI()
        self.app.state.run_events = self.bus
        guard = SessionGuard(self.auth, CLI, BROWSER)
        AuthHTTP(self.auth, AsyncMock(spec=Profiles), Mock(), guard).install(self.app)
        RunControlHTTP(self.controls, guard).install(self.app)
        RunHTTP(self.store, guard, heartbeat_seconds=heartbeat).install(self.app)

    def authenticate(self, token, kind):
        session = self.sessions.get(token)
        if session is None or session.client_type != kind:
            raise AuthenticationRejected
        return session

    def client(self, *, browser=False):
        return httpx.AsyncClient(
            base_url=(BROWSER if browser else f"http://{CLI}"),
            transport=httpx.ASGITransport(app=self.app),
            headers=(
                {"Cookie": f"{COOKIE}={self.web_token}"}
                if browser
                else {"Authorization": f"Bearer {self.cli_token}"}
            ),
        )

    def publish(self, payload, *, sequence=1, checkpoint=None, final=None, user=None):
        self.bus.publish(
            RunEvent(
                user or self.owner,
                None,
                self.run,
                InferenceEvent(run_id=self.run, sequence=sequence, payload=payload),
                checkpoint,
                final,
            )
        )

    def path(self, run=None):
        return f"/api/v1/runs/{run or self.run}/events"

    async def call_asgi(self, receive, send, *, spec="2.0"):
        path = self.path()
        await self.app(
            {
                "type": "http",
                "asgi": {"version": "3.0", "spec_version": spec},
                "http_version": "1.1",
                "method": "GET",
                "scheme": "http",
                "path": path,
                "raw_path": path.encode(),
                "root_path": "",
                "query_string": b"",
                "headers": [
                    (b"host", CLI.encode()),
                    (b"authorization", f"Bearer {self.cli_token}".encode()),
                ],
            },
            receive,
            send,
        )


@pytest.mark.parametrize(
    "method,suffix,storage_call",
    [("GET", "", "get_run"), ("POST", "/cancel", "request_cancellation")],
)
async def test_t19_control_authentication_precedes_id_validation(
    method, suffix, storage_call
):
    h = Harness()
    path = f"/api/v1/runs/not-a-uuid{suffix}"
    async with h.client() as cli, h.client(browser=True) as browser:
        missing = await cli.request(method, path, headers={"Authorization": ""})
        ambiguous = await browser.request(
            method, path, headers={"Authorization": f"Bearer {h.cli_token}"}
        )
        blocked = await browser.request(
            method, path, headers={"Origin": "https://foreign.invalid"}
        )
        valid_cli = await cli.request(method, path)
        valid_browser = await browser.request(
            method, path, headers={"Origin": BROWSER, "X-Mimir-CSRF": "1"}
        )
    for response, status, code in (
        (missing, 401, "unauthenticated"),
        (ambiguous, 400, "ambiguous_credentials"),
        (blocked, 403, "forbidden"),
        (valid_cli, 422, "invalid_request"),
        (valid_browser, 422, "invalid_request"),
    ):
        assert response.status_code == status
        jsonschema.validate(response.json(), ERROR_SCHEMA)
        assert response.json()["error"]["code"] == code
    getattr(h.controls, storage_call).assert_not_awaited()


@pytest.mark.parametrize("terminal", [False, True])
async def test_t19_control_snapshot_selects_http_status_and_wire_body(terminal):
    h = Harness()
    now = datetime.now(UTC)
    snapshot = RunResource(
        run_id=h.run,
        kind="conversation",
        status="completed" if terminal else "running",
        checkpoint_text="é e\u0301",
        checkpoint_sequence=1,
        final_text="é e\u0301" if terminal else None,
        error_code=None,
        created_at=now,
        completed_at=now if terminal else None,
        cancellation_requested=not terminal,
    )
    h.controls.get_run.return_value = snapshot
    h.controls.request_cancellation.return_value = snapshot
    path = f"/api/v1/runs/{h.run}"
    async with h.client() as cli, h.client(browser=True) as browser:
        status = await cli.get(path)
        cancellation = await browser.post(
            f"{path}/cancel", headers={"Origin": BROWSER, "X-Mimir-CSRF": "1"}
        )
    assert status.status_code == 200
    assert cancellation.status_code == (200 if terminal else 202)
    for response in (status, cancellation):
        assert response.headers["cache-control"] == "no-store"
        jsonschema.validate(response.json(), HTTP_SCHEMAS["Run"])
        assert response.json() == snapshot.model_dump(mode="json")
    h.controls.get_run.assert_awaited_once_with(h.sessions[h.cli_token], h.run)
    h.controls.request_cancellation.assert_awaited_once_with(
        h.sessions[h.web_token], h.run
    )


@pytest.mark.parametrize(
    "method,suffix,storage_call",
    [
        ("GET", "", "get_run"),
        ("POST", "/cancel", "request_cancellation"),
    ],
)
async def test_t19_control_dependency_failure_uses_redacted_typed_error(
    method, suffix, storage_call
):
    h = Harness()
    getattr(h.controls, storage_call).side_effect = ArchiveStorageError(
        "synthetic sensitive detail"
    )
    async with h.client() as cli:
        response = await cli.request(method, f"/api/v1/runs/{h.run}{suffix}")
    assert response.status_code == 503
    jsonschema.validate(response.json(), ERROR_SCHEMA)
    assert response.json()["error"]["code"] == "dependency_unavailable"
    assert b"synthetic sensitive detail" not in response.content


def frames(raw):
    assert raw.endswith(b"\n\n")
    result = []
    for chunk in raw.decode().strip().split("\n\n"):
        assert "\nid:" not in chunk
        if chunk.startswith(":"):
            assert chunk == ": heartbeat"
            continue
        event, data = chunk.split("\n")
        assert event.startswith("event: ") and data.startswith("data: ")
        payload = json.loads(data.removeprefix("data: "))
        JSON_VALIDATOR.validate(payload)
        assert payload["event"] == event.removeprefix("event: ")
        assert len(payload.get("text", "").encode()) <= 1048576
        result.append(payload)
    return result


async def test_openapi_preserves_the_uuid_parameter_and_stream_success():
    h = Harness()
    operation = h.app.openapi()["paths"]["/api/v1/runs/{run_id}/events"]["get"]
    [parameter] = operation["parameters"]
    assert parameter["in"] == "path"
    assert parameter["name"] == "run_id" and parameter["required"]
    assert parameter["schema"]["format"] == "uuid"
    assert "text/event-stream" in operation["responses"]["200"]["content"]
    assert "422" in operation["responses"]


@pytest.mark.parametrize(
    "terminal",
    [
        Completed(),
        Failed(error_code=FailureCode.BACKEND_TIMEOUT),
        Cancelled(),
        Interrupted(),
    ],
)
async def test_producer_validates_all_frames_and_keeps_controls_out_of_text_sequence(
    terminal,
):
    h = Harness()
    text = "é e\u0301 中文 🌿\r\n: event: false\n\t"

    async def read(*_):
        # Simulate commits on the live side of the captured pending snapshot.
        h.publish(Started())
        h.publish(TextDelta(text=text), sequence=2, checkpoint=1)
        h.publish(TextDelta(text="!"), sequence=3, checkpoint=2, user=h.foreign)
        h.publish(TextDelta(text="."), sequence=3, checkpoint=2)
        h.publish(Usage(input_tokens=9, output_tokens=2), sequence=4)
        h.publish(
            terminal,
            sequence=5,
            final=text + "." if terminal.kind == "completed" else None,
        )
        return h.store.read.return_value

    h.store.read.side_effect = read
    async with asyncio.timeout(3), h.client() as client:
        response = await client.get(h.path(str(h.run).upper()))
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.headers["cache-control"] == "no-store"
    events = frames(response.content)
    assert [item["event"] for item in events] == [
        "run.snapshot",
        "run.started",
        "message.delta",
        "message.delta",
        "run.usage",
        f"run.{terminal.kind}",
    ]
    assert all(item["run_id"] == str(h.run) for item in events)
    assert events[0]["snapshot_sequence"] == 0
    assert [events[2]["sequence"], events[3]["sequence"]] == [1, 2]
    assert [events[2]["text"], events[3]["text"]] == [text, "."]
    if terminal.kind == "completed":
        assert events[-1]["final_text"] == text + "."
    if terminal.kind == "failed":
        assert events[-1]["error_code"] == "backend_timeout"
    assert h.auth.authenticate.await_count == 1
    assert h.auth.validate_session.await_count > 1
    assert not h.bus._subscriptions


async def test_reconnect_replaces_snapshot_and_discards_queued_checkpoint_overlap():
    h = Harness()

    async def read(*_):
        h.publish(Started())
        h.publish(TextDelta(text="new"), sequence=2, checkpoint=1)
        h.publish(TextDelta(text="✨"), sequence=3, checkpoint=2)
        h.publish(Completed(), sequence=4, final="new✨")
        return RunSnapshot(status="running", sequence=1, text="new")

    h.store.read.side_effect = read
    async with asyncio.timeout(3), h.client(browser=True) as client:
        response = await client.get(
            h.path(), headers={"Origin": BROWSER, "Last-Event-ID": "50"}
        )
    assert response.status_code == 200
    initial, delta, terminal = frames(response.content)
    assert initial["status"] == "running"
    assert initial["text"] == "new"
    assert initial["snapshot_sequence"] == 1
    assert delta["sequence"] == 2
    assert initial["text"] + delta["text"] == terminal["final_text"] == "new✨"


@pytest.mark.parametrize("status", ["completed", "failed", "cancelled", "interrupted"])
async def test_terminal_attachment_closes_after_the_durable_snapshot(status):
    h = Harness()
    h.store.read.return_value = RunSnapshot(
        status=status, sequence=4, text="already committed"
    )
    async with asyncio.timeout(3), h.client() as client:
        response = await client.get(h.path())
    assert response.status_code == 200
    [snapshot] = frames(response.content)
    assert snapshot["status"] == status
    assert snapshot["text"] == "already committed"
    assert snapshot["snapshot_sequence"] == 4
    assert not h.bus._subscriptions


@pytest.mark.parametrize(
    "case,expected_status,code",
    [
        ("bad-host", 403, "forbidden"),
        ("unauthenticated-malformed", 401, "unauthenticated"),
        ("browser-foreign-origin", 403, "forbidden"),
        ("mixed", 400, "ambiguous_credentials"),
        ("malformed", 422, "invalid_request"),
        ("compact-uuid", 422, "invalid_request"),
        ("braced-uuid", 422, "invalid_request"),
        ("urn-uuid", 422, "invalid_request"),
        ("inaccessible", 404, "not_found"),
        ("storage", 503, "dependency_unavailable"),
    ],
)
async def test_preflight_returns_typed_json_before_response_starts(
    case, expected_status, code
):
    h = Harness()
    h.store.read.side_effect = (
        ArchiveStorageError if case == "storage" else ArchiveNotFound
    )
    async with h.client(browser=case == "browser-foreign-origin") as client:
        headers = {}
        path = h.path()
        if case == "bad-host":
            headers["Host"] = "foreign.invalid"
        elif case == "unauthenticated-malformed":
            del client.headers["Authorization"]
            path = h.path("not-a-uuid")
        elif case == "browser-foreign-origin":
            headers["Origin"] = "https://foreign.invalid"
            path = h.path("not-a-uuid")
        elif case == "mixed":
            headers["Cookie"] = f"{COOKIE}={h.web_token}"
        elif case == "malformed":
            path = h.path("not-a-uuid")
        elif case == "compact-uuid":
            path = h.path(h.run.hex)
        elif case == "braced-uuid":
            path = h.path("{" + str(h.run) + "}")
        elif case == "urn-uuid":
            path = h.path(h.run.urn)
        response = await client.get(path, headers=headers)
    assert response.status_code == expected_status
    assert response.headers["content-type"].startswith("application/json")
    assert response.headers["cache-control"] == "no-store"
    jsonschema.validate(response.json(), ERROR_SCHEMA)
    assert response.json()["error"]["code"] == code
    assert h.store.read.await_count == (case in {"storage", "inaccessible"})
    assert not h.bus._subscriptions


async def test_snapshot_becoming_inaccessible_during_preflight_has_no_sse_success():
    h = Harness()
    captured = asyncio.Event()

    async def read(*_):
        captured.set()
        return RunSnapshot(status="completed", sequence=1, text="synthetic result")

    async def inaccessible(*_):
        assert captured.is_set()
        assert (h.owner, h.run) in h.bus._subscriptions
        raise ArchiveNotFound

    h.store.read.side_effect = read
    h.store.require_visible.side_effect = inaccessible
    async with asyncio.timeout(3), h.client() as client:
        response = await client.get(h.path())
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/json")
    jsonschema.validate(response.json(), ERROR_SCHEMA)
    assert response.json()["error"]["code"] == "not_found"
    assert b"synthetic result" not in response.content
    assert not h.bus._subscriptions


@pytest.mark.parametrize("reason", ["gap", "revoked", "fenced"])
async def test_live_update_failure_ends_transport_and_reattach_recovers(reason):
    h = Harness()

    async def read(*_):
        h.publish(Started())
        h.publish(
            TextDelta(text="x"), sequence=2, checkpoint=2 if reason == "gap" else 1
        )
        return RunSnapshot(status="pending", sequence=0, text="")

    h.store.read.side_effect = read
    if reason == "revoked":

        async def check(token, kind):
            if h.auth.validate_session.await_count > 2:
                raise AuthenticationRejected
            return h.authenticate(token, kind)

        h.auth.validate_session.side_effect = check
    elif reason == "fenced":
        h.store.require_visible.side_effect = [None, ArchiveNotFound()]

    async with asyncio.timeout(3), h.client() as client:
        ended = await client.get(h.path())
        events = frames(ended.content)
        expected = (
            ["run.snapshot", "run.started"] if reason == "gap" else ["run.snapshot"]
        )
        assert [event["event"] for event in events] == expected
        assert events[0]["status"] == "pending"
        assert not h.bus._subscriptions
        h.store.read.side_effect = None
        h.store.read.return_value = RunSnapshot(
            status="completed", sequence=2, text="durable"
        )
        h.store.require_visible.side_effect = None
        h.auth.validate_session.side_effect = h.authenticate
        reattached = await client.get(h.path())
    [snapshot] = frames(reattached.content)
    assert snapshot["text"] == "durable"
    assert snapshot["snapshot_sequence"] == 2


async def test_live_recheck_discards_buffered_expired_checkpoint():
    h = Harness()
    h.store.require_visible.side_effect = [
        None,
        RunSnapshot(status="interrupted", sequence=1, text=""),
    ]

    async def read(*_):
        h.publish(TextDelta(text="expired synthetic checkpoint"), checkpoint=1)
        return RunSnapshot(status="running", sequence=0, text="")

    h.store.read.side_effect = read
    async with asyncio.timeout(3), h.client() as client:
        response = await client.get(h.path())
    [snapshot] = frames(response.content)
    assert snapshot["status"] == "running" and snapshot["text"] == ""
    assert h.store.require_visible.await_count == 2
    assert not h.bus._subscriptions


async def test_keepalive_comment_and_client_disconnect_unregister_attachment():
    h = Harness(heartbeat=0.005)
    sent = []
    closed = asyncio.Event()

    async def send(message):
        sent.append(message)
        if message.get("body") == b": heartbeat\n\n":
            closed.set()

    async def receive():
        await closed.wait()
        return {"type": "http.disconnect"}

    async with asyncio.timeout(3):
        await h.call_asgi(receive, send)
    assert sent[0]["status"] == 200
    assert frames(sent[1]["body"])[0]["event"] == "run.snapshot"
    assert sent[2]["body"] == b": heartbeat\n\n"
    assert not h.bus._subscriptions


@pytest.mark.parametrize("queued", [False, True], ids=["idle", "protected_update"])
async def test_keepalive_deadlines_continue_while_visibility_read_is_unresolved(queued):
    from starlette.requests import ClientDisconnect

    h = Harness(heartbeat=0.01)
    visibility_started = asyncio.Event()
    visibility_cancelled = asyncio.Event()
    comments = []
    data = []

    async def read(*_):
        if queued:
            h.publish(Started())
        return h.store.read.return_value

    async def verify(*_):
        if h.store.require_visible.await_count == 1:
            return
        visibility_started.set()
        try:
            await asyncio.Event().wait()
        finally:
            visibility_cancelled.set()

    h.store.read.side_effect = read
    h.store.require_visible.side_effect = verify

    async def send(message):
        body = message.get("body")
        if body is None:
            return
        if body == b": heartbeat\n\n":
            comments.append(asyncio.get_running_loop().time())
            if len(comments) == 3:
                assert visibility_started.is_set()
                assert not visibility_cancelled.is_set()
                raise OSError("synthetic peer disconnect")
        else:
            data.extend(frames(body))

    async def receive():
        pytest.fail("ASGI 2.4 observes disconnect through send")

    async with asyncio.timeout(3):
        with pytest.raises(ClientDisconnect):
            await h.call_asgi(receive, send, spec="2.4")
    assert len(comments) == 3
    assert [event["event"] for event in data] == ["run.snapshot"]
    assert h.store.require_visible.await_count == 2
    assert visibility_cancelled.is_set()
    assert not h.bus._subscriptions


async def test_overflow_during_initial_check_closes_before_sse_success():
    h = Harness()
    validating = asyncio.Event()
    cancelled = asyncio.Event()
    h.store.read.return_value = RunSnapshot(status="running", sequence=1, text="held")

    async def initial_check(*_):
        validating.set()
        try:
            await asyncio.Event().wait()
        finally:
            cancelled.set()

    h.store.require_visible.side_effect = initial_check
    async with asyncio.timeout(3), h.client() as client, asyncio.TaskGroup() as tasks:
        request = tasks.create_task(client.get(h.path()))
        await validating.wait()
        for sequence in range(2, 259):
            h.publish(TextDelta(text="x"), sequence=sequence + 1, checkpoint=sequence)
        response = await request

    assert response.status_code == 503
    assert response.headers["content-type"].startswith("application/json")
    jsonschema.validate(response.json(), ERROR_SCHEMA)
    assert response.json()["error"]["code"] == "dependency_unavailable"
    assert b"held" not in response.content
    assert cancelled.is_set()
    assert not h.bus._subscriptions


@pytest.mark.parametrize("held", ["started", "terminal", "idle"])
@pytest.mark.parametrize("authorized_at_overflow", [False, True])
async def test_overflow_ends_attachment_during_authorization(
    held, authorized_at_overflow
):
    h = Harness(heartbeat=0.01 if held == "idle" else 1)
    validating = asyncio.Event()
    authorize = asyncio.Event()
    validation_ended = asyncio.Event()
    authorized = asyncio.Event()
    overflowed = asyncio.Event()
    began = asyncio.Event()
    chunks = []

    def overflow():
        h.publish(TextDelta(text="x"), sequence=258, checkpoint=257)
        overflowed.set()

    async def read(*_):
        if held == "started":
            h.publish(Started())
        elif held == "terminal":
            h.publish(Completed(), sequence=2, final="held terminal")
            return RunSnapshot(status="running", sequence=0, text="")
        return h.store.read.return_value

    async def verify(*_):
        if h.store.require_visible.await_count == 1:
            return
        validating.set()
        try:
            await authorize.wait()
            authorized.set()
            # Authorize and close in the same turn before the consumer
            # can act on the successful visibility result.
            overflow()
        finally:
            validation_ended.set()

    async def send(message):
        if message["type"] == "http.response.start":
            assert message["status"] == 200
            began.set()
        elif body := message["body"]:
            assert not overflowed.is_set()
            chunks.append(body)

    async def receive():
        pytest.fail("ASGI 2.4 observes disconnect through send")

    h.store.read.side_effect = read
    h.store.require_visible.side_effect = verify
    async with (
        asyncio.timeout(3),
        h.bus.subscribe(user_id=h.owner, run_id=h.run) as healthy,
        asyncio.TaskGroup() as tasks,
    ):
        stream = tasks.create_task(h.call_asgi(receive, send, spec="2.4"))
        await began.wait()
        await validating.wait()
        if held != "idle":
            assert (await anext(healthy)).event.payload.kind == (
                "started" if held == "started" else "completed"
            )

        for sequence in range(1, 257):
            h.publish(TextDelta(text="x"), sequence=sequence + 1, checkpoint=sequence)
            assert (await anext(healthy)).checkpoint_sequence == sequence
        assert len(h.bus._subscriptions[(h.owner, h.run)]) == 2
        if authorized_at_overflow:
            authorize.set()
        else:
            overflow()
        await stream
        assert len(h.bus._subscriptions[(h.owner, h.run)]) == 1
        assert (await anext(healthy)).checkpoint_sequence == 257
        assert validation_ended.is_set()
        assert authorized.is_set() == authorized_at_overflow
        assert not healthy.closed

    assert [event["event"] for event in frames(b"".join(chunks))] == ["run.snapshot"]
    if held == "idle":
        assert b": heartbeat\n\n" in chunks
    assert not h.bus._subscriptions

    h.store.read.side_effect = None
    h.store.require_visible.side_effect = None
    h.store.read.return_value = RunSnapshot(
        status="completed", sequence=257, text="new snapshot"
    )
    async with asyncio.timeout(3), h.client() as client:
        reattached = await client.get(h.path())
    assert reattached.status_code == 200
    [snapshot] = frames(reattached.content)
    assert snapshot["text"] == "new snapshot" and snapshot["snapshot_sequence"] == 257


async def test_closed_subscription_during_header_send_discloses_no_snapshot():
    h = Harness()
    chunks = []

    async def send(message):
        if message["type"] == "http.response.start":
            assert message["status"] == 200
            h.bus.disconnect(user_id=h.owner, run_id=h.run)
        elif body := message["body"]:
            chunks.append(body)

    async def receive():
        pytest.fail("ASGI 2.4 observes disconnect through send")

    async with asyncio.timeout(3):
        await h.call_asgi(receive, send, spec="2.4")
    assert chunks == []
    assert not h.bus._subscriptions
