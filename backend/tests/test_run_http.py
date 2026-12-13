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
from mimir_backend.run_http import RunHTTP, RunSnapshots
from mimir_backend.run_snapshots import RunSnapshot
from mimir_backend.session_guard import COOKIE, SessionGuard

pytestmark = pytest.mark.asyncio
CONTRACTS = Path(__file__).resolve().parents[2] / "contracts"
CLI = "127.0.0.1:8000"
BROWSER = "https://browser.invalid"
JSON_VALIDATOR = jsonschema.Draft202012Validator(
    json.loads((CONTRACTS / "sse.schema.json").read_text()),
    format_checker=jsonschema.Draft202012Validator.FORMAT_CHECKER,
)
ERROR_SCHEMA = yaml.safe_load((CONTRACTS / "openapi.yaml").read_text())["components"][
    "schemas"
]["Error"]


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
        self.bus = InProcessRunEventBus()
        self.app = FastAPI()
        self.app.state.run_events = self.bus
        guard = SessionGuard(self.auth, CLI, BROWSER)
        AuthHTTP(self.auth, AsyncMock(spec=Profiles), Mock(), guard).install(self.app)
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
        response = await client.get(h.path())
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
        response = await client.get(path, headers=headers)
    assert response.status_code == expected_status
    assert response.headers["content-type"].startswith("application/json")
    assert response.headers["cache-control"] == "no-store"
    jsonschema.validate(response.json(), ERROR_SCHEMA)
    assert response.json()["error"]["code"] == code
    assert h.store.read.await_count == (case in {"storage", "inaccessible"})
    assert not h.bus._subscriptions


@pytest.mark.parametrize("reason", ["overflow", "gap", "revoked", "fenced"])
async def test_live_update_failure_ends_transport_and_reattach_recovers(reason):
    h = Harness()

    async def read(*_):
        h.publish(Started())
        if reason == "overflow":
            for sequence in range(1, 257):
                h.publish(
                    TextDelta(text="x"), sequence=sequence + 1, checkpoint=sequence
                )
        else:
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

    path = h.path()
    async with asyncio.timeout(3):
        await h.app(
            {
                "type": "http",
                "asgi": {"version": "3.0", "spec_version": "2.0"},
                "http_version": "1.1",
                "method": "GET",
                "scheme": "http",
                "path": path,
                "raw_path": path.encode(),
                "root_path": "",
                "query_string": b"",
                "headers": [
                    (b"host", CLI.encode()),
                    (b"authorization", f"Bearer {h.cli_token}".encode()),
                ],
            },
            receive,
            send,
        )
    assert sent[0]["status"] == 200
    assert frames(sent[1]["body"])[0]["event"] == "run.snapshot"
    assert sent[2]["body"] == b": heartbeat\n\n"
    assert not h.bus._subscriptions
