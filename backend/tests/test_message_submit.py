"""Submission ordering and HTTP rejection boundaries with deterministic collaborators."""

from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from json import dumps
from pathlib import Path
from secrets import token_urlsafe
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import uuid7

import httpx
import jsonschema
import pytest
import yaml
from fastapi import FastAPI

from mimir_backend.archive_operations import IdempotencyConflict, OperationExpired
from mimir_backend.auth import AuthService, ClientType, Session, SystemClock
from mimir_backend.auth_http import AuthHTTP, JSONRequestRoute
from mimir_backend.conversations import (
    ArchiveNotFound,
    ArchiveStorageError,
    Conversation,
    Conversations,
    ConversationVersionConflict,
    UUID7IDs,
)
from mimir_backend.message_http import MessageHTTP
from mimir_backend.message_submit import (
    AcceptedRun,
    ActiveRunConflict,
    ConfiguredSubmissionModels,
    InvalidSubmissionModel,
    MessageSubmissions,
    MessageSubmissionService,
    MessageSubmit,
    SubmissionModels,
)
from mimir_backend.session_guard import COOKIE, SessionGuard


def command(**changes):
    return MessageSubmit.model_validate(
        {
            "content": {"format": "text/v1", "text": "Synthetic é e\u0301 🌿\t\r\n"},
            "expected_conversation_version": 1,
            **changes,
        }
    )


def service_harness():
    current = Conversation(
        conversation_id=uuid7(),
        project_id=None,
        title="Synthetic",
        status="active",
        conversation_version=1,
        updated_at=datetime.now(UTC),
    )
    conversations = AsyncMock(spec=Conversations)
    conversations.lock.return_value = current
    store = AsyncMock(spec=MessageSubmissions)
    store.replay.return_value = None
    store.has_active_run.return_value = False
    models = Mock(spec=SubmissionModels)
    models.resolve.return_value = "synthetic-model"
    service = MessageSubmissionService(
        conversations, store, models, SystemClock(), UUID7IDs()
    )
    return SimpleNamespace(
        service=service,
        current=current,
        conversations=conversations,
        store=store,
        models=models,
    )


@pytest.mark.parametrize(
    "default,enabled",
    [
        ("missing", frozenset({"enabled"})),
        ("default", frozenset()),
        ("", frozenset({""})),
        ("bad\x00id", frozenset({"bad\x00id"})),
        ("\ud800", frozenset({"\ud800"})),
        ("x" * 1048577, frozenset({"x" * 1048577})),
    ],
    ids=["missing-default", "no-enabled", "empty", "nul", "surrogate", "overflow"],
)
def test_invalid_deployment_models_fail_startup(default, enabled):
    with pytest.raises(ValueError):
        ConfiguredSubmissionModels(default, enabled)


def test_configured_model_selection_and_invalid_overrides():
    models = ConfiguredSubmissionModels(
        "default", frozenset({"default", "override-🌿"})
    )
    assert models.resolve(None) == "default"
    assert models.resolve("override-🌿") == "override-🌿"
    for identity in ("", "disabled", "unknown", "\x00", "\ud800"):
        with pytest.raises(InvalidSubmissionModel):
            models.resolve(identity)


@pytest.mark.asyncio
async def test_new_submission_and_fingerprint_bind_path_body_and_model_omission():
    h = service_harness()
    body = command()
    identity = h.current.conversation_id
    result = await h.service.submit(identity, "synthetic-key", body)
    assert result.conversation_version == 2
    assert result.run_id.version == result.message_id.version == 7
    args = h.store.create.call_args.args
    assert args[:4] == (identity, body, "synthetic-model", result)
    assert args[4].version == 7
    assert len({args[4], result.run_id, result.message_id}) == 3
    h.store.accept.assert_awaited_once_with(
        identity, "synthetic-key", h.store.replay.call_args.args[1], result
    )
    fingerprints = [h.store.replay.call_args.args[1]]
    for target, new in (
        (uuid7(), body),
        (identity, command(expected_conversation_version=2)),
        (identity, command(model_config_id="synthetic-model")),
    ):
        h.conversations.lock.return_value = h.current.model_copy(
            update={"conversation_version": new.expected_conversation_version}
        )
        await h.service.submit(target, "synthetic-key", new)
        fingerprints.append(h.store.replay.call_args.args[1])
    assert len(set(fingerprints)) == 4


@pytest.mark.asyncio
@pytest.mark.parametrize("outcome", ["accepted", "expired", "mismatch"])
async def test_retained_evidence_precedes_stale_version_active_run_and_model_selection(
    outcome,
):
    h = service_harness()
    h.conversations.lock.return_value = h.current.model_copy(
        update={"conversation_version": 99}
    )
    accepted = AcceptedRun(run_id=uuid7(), message_id=uuid7(), conversation_version=2)
    if outcome == "accepted":
        h.store.replay.return_value = accepted
        assert (
            await h.service.submit(
                h.current.conversation_id, "synthetic-key", command()
            )
            == accepted
        )
    else:
        exception = OperationExpired if outcome == "expired" else IdempotencyConflict
        h.store.replay.side_effect = exception
        with pytest.raises(exception):
            await h.service.submit(
                h.current.conversation_id, "synthetic-key", command()
            )
    h.store.has_active_run.assert_not_awaited()
    h.models.resolve.assert_not_called()
    h.store.create.assert_not_awaited()
    h.store.accept.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("stage", ["get", "lock"])
async def test_visibility_denial_precedes_replay_even_after_lock_wait(stage):
    h = service_harness()
    getattr(h.conversations, stage).side_effect = ArchiveNotFound
    with pytest.raises(ArchiveNotFound):
        await h.service.submit(h.current.conversation_id, "synthetic-key", command())
    h.store.replay.assert_not_awaited()
    h.store.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_new_stale_and_active_conflicts_do_not_create_work():
    h = service_harness()
    with pytest.raises(ConversationVersionConflict):
        await h.service.submit(
            h.current.conversation_id,
            "synthetic-key",
            command(expected_conversation_version=2),
        )
    h.store.has_active_run.assert_not_awaited()
    h.store.has_active_run.return_value = True
    with pytest.raises(ActiveRunConflict):
        await h.service.submit(h.current.conversation_id, "synthetic-key", command())
    h.models.resolve.assert_not_called()
    h.store.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_new_invalid_model_creates_no_work():
    h = service_harness()
    h.models.resolve.side_effect = InvalidSubmissionModel
    with pytest.raises(InvalidSubmissionModel):
        await h.service.submit(
            h.current.conversation_id,
            "synthetic-key",
            command(model_config_id="unknown"),
        )
    h.store.create.assert_not_awaited()
    h.store.accept.assert_not_awaited()


def validate(schema, body):
    schemas = yaml.safe_load(
        (Path(__file__).resolve().parents[2] / "contracts/openapi.yaml").read_text()
    )["components"]["schemas"]
    jsonschema.Draft202012Validator(
        {"$ref": f"#/components/schemas/{schema}", "components": {"schemas": schemas}}
    ).validate(body)


@pytest.fixture
def http_harness():
    now = datetime.now(UTC)
    owner, token = uuid7(), token_urlsafe(32)
    session = Session(
        owner,
        uuid7(),
        ClientType.CLI,
        now,
        now + timedelta(days=30),
        now + timedelta(days=90),
        None,
        "active",
    )
    auth = AsyncMock(spec=AuthService)
    auth.authenticate.return_value = session
    guard = SessionGuard(auth, "127.0.0.1:8000", "https://browser.invalid")
    transaction = Mock()

    @asynccontextmanager
    async def enter(actor, *, write=False):
        transaction(actor, write=write)
        yield Mock()

    app = FastAPI()
    AuthHTTP(auth, AsyncMock(), SystemClock(), guard).install(app)
    adapter = MessageHTTP(
        SimpleNamespace(transaction=enter),
        SystemClock(),
        guard,
        Mock(spec=SubmissionModels),
        JSONRequestRoute,
    )
    service = AsyncMock(spec=MessageSubmissionService)
    result = AcceptedRun(run_id=uuid7(), message_id=uuid7(), conversation_version=2)
    service.submit.return_value = result
    adapter.service = Mock(return_value=service)
    adapter.install(app)
    return SimpleNamespace(
        app=app,
        token=token,
        owner=owner,
        auth=auth,
        transaction=transaction,
        service=service,
        result=result,
    )


def client(h):
    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=h.app, raise_app_exceptions=False),
        base_url="http://127.0.0.1:8000/api/v1/",
        headers={"Authorization": f"Bearer {h.token}"},
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "text,status",
    [
        ("a\x00b", 422),
        ("\ud800", 422),
        ("\udfff", 422),
        ("x" * 1048577, 413),
        ("é" * 524289, 413),
        ("🌿" * 262145, 413),
    ],
    ids=[
        "nul",
        "high-surrogate",
        "low-surrogate",
        "ascii-overflow",
        "unicode-overflow",
        "astral-overflow",
    ],
)
async def test_http_scalar_and_byte_rejection_precedes_persistence(
    http_harness, text, status
):
    h = http_harness
    body = {
        "content": {"format": "text/v1", "text": text},
        "expected_conversation_version": 1,
    }
    async with client(h) as http:
        response = await http.post(
            f"conversations/{uuid7()}/messages",
            content=dumps(body).encode(),
            headers={
                "Content-Type": "application/json",
                "Idempotency-Key": "synthetic-key",
            },
        )
    assert response.status_code == status
    validate("Error", response.json())
    assert response.json()["error"]["code"] == (
        "invalid_request" if status == 422 else "payload_too_large"
    )
    assert response.json()["error"]["details"] == {}
    h.transaction.assert_not_called()
    h.service.submit.assert_not_awaited()


@pytest.mark.asyncio
async def test_http_producer_errors_security_and_request_boundaries(http_harness):
    h = http_harness
    path = f"conversations/{uuid7()}/messages"
    headers = {"Idempotency-Key": "synthetic-key"}
    body = command().model_dump(mode="json", exclude_unset=True)
    async with client(h) as http:
        response = await http.post(path, json=body, headers=headers)
        assert response.status_code == 201
        validate("AcceptedRun", response.json())
        assert response.json() == h.result.model_dump(mode="json")
        for exception, status, code in (
            (ArchiveNotFound, 404, "not_found"),
            (ArchiveStorageError, 503, "dependency_unavailable"),
            (IdempotencyConflict, 409, "idempotency_key_conflict"),
            (ConversationVersionConflict, 409, "conversation_version_conflict"),
            (ActiveRunConflict, 409, "active_run_conflict"),
            (OperationExpired, 410, "operation_expired"),
        ):
            h.service.submit.side_effect = exception
            response = await http.post(path, json=body, headers=headers)
            assert response.status_code == status
            validate("Error", response.json())
            assert response.json()["error"]["code"] == code
        h.service.submit.side_effect = None
        for invalid in (
            {**body, "extra": 1},
            {**body, "model_config_id": None},
            {**body, "expected_conversation_version": True},
            {**body, "expected_conversation_version": 1.0},
            {**body, "expected_conversation_version": 0},
            {**body, "content": {"text": "x"}},
        ):
            assert (
                await http.post(path, json=invalid, headers=headers)
            ).status_code == 422
        for key_headers in (
            {},
            {"Idempotency-Key": "bad"},
            [
                ("Idempotency-Key", "synthetic-key"),
                ("Idempotency-Key", "synthetic-key"),
            ],
        ):
            assert (
                await http.post(path, json=body, headers=key_headers)
            ).status_code == 422
        assert (
            await http.post(
                path,
                content=b"{",
                headers={**headers, "Content-Type": "application/json"},
            )
        ).status_code == 422
        assert (
            await http.post(
                path,
                json=body,
                headers={**headers, "Cookie": f"{COOKIE}={token_urlsafe(32)}"},
            )
        ).status_code == 400
        assert (
            await http.post(
                path, json=body, headers={**headers, "Host": "foreign.invalid"}
            )
        ).status_code == 403
        http.headers.pop("Authorization")
        assert (await http.post(path, json=body, headers=headers)).status_code == 401


def test_generated_submission_schema_and_response_agree_with_canonical(http_harness):
    api = http_harness.app.openapi()
    route = api["paths"]["/api/v1/conversations/{id}/messages"]["post"]
    assert route["operationId"] == "submitMessage"
    assert set(route["responses"]) == {
        "201",
        "400",
        "401",
        "403",
        "404",
        "409",
        "410",
        "413",
        "422",
        "429",
        "503",
    }
    schema = {
        "$ref": "#/components/schemas/MessageSubmit",
        "components": api["components"],
    }
    validator = jsonschema.Draft202012Validator(schema)
    validator.validate(command().model_dump(mode="json", exclude_unset=True))
    with pytest.raises(jsonschema.ValidationError):
        validator.validate(
            {
                **command().model_dump(mode="json", exclude_unset=True),
                "model_config_id": None,
            }
        )
    canonical = yaml.safe_load(
        (Path(__file__).resolve().parents[2] / "contracts/openapi.yaml").read_text()
    )
    assert (
        api["components"]["schemas"]["TextContent"]["properties"]["text"]["pattern"]
        == canonical["components"]["schemas"]["MessageContent"]["properties"]["text"][
            "pattern"
        ]
    )
