"""T11 producer boundaries, signed keysets and deterministic title/replay policy."""

from base64 import urlsafe_b64decode, urlsafe_b64encode
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from hmac import digest
from json import dumps, loads
from pathlib import Path
from secrets import token_bytes, token_urlsafe
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import uuid7

import httpx
import jsonschema
import pytest
import yaml
from fastapi import FastAPI
from pydantic import ValidationError

from mimir_backend.archive_cursors import ArchiveCursors, InvalidCursor
from mimir_backend.archive_http import ArchiveHTTP
from mimir_backend.archive_operations import IdempotentArchiveService, Operations
from mimir_backend.auth import AuthService, ClientType, Session, SystemClock
from mimir_backend.auth_http import AuthHTTP, JSONRequestRoute
from mimir_backend.conversations import (
    ArchiveNotFound,
    ArchiveStorageError,
    BranchCreate,
    Conversation,
    ConversationCreate,
    ConversationDetail,
    ConversationPatch,
    ConversationService,
    ListingBoundary,
    Page,
    Project,
    ProjectService,
    UUID7IDs,
)
from mimir_backend.session_guard import COOKIE, SessionGuard


def schemas():
    return yaml.safe_load(
        (Path(__file__).resolve().parents[2] / "contracts/openapi.yaml").read_text()
    )["components"]["schemas"]


def validate(name, body):
    jsonschema.Draft202012Validator(
        {"$ref": f"#/components/schemas/{name}", "components": {"schemas": schemas()}},
        format_checker=jsonschema.Draft202012Validator.FORMAT_CHECKER,
    ).validate(body)


@pytest.mark.parametrize("resource", ["projects", "conversations", "messages"])
def test_cursors_integrity_scope_version_and_page_size_independence(resource):
    key = token_bytes(32)
    codec = ArchiveCursors(key)
    owner, parent = uuid7(), uuid7()
    boundary = (
        4 if resource == "messages" else ListingBoundary(datetime.now(UTC), uuid7())
    )
    token = codec.encode(owner, resource, parent, boundary)
    assert codec.decode(token, owner, resource, parent) == boundary
    for bad in ("", "!", token[:-3] + "xxx", token + "=", "a" * 100):
        with pytest.raises(InvalidCursor):
            codec.decode(bad, owner, resource, parent)
    for other_owner, other_resource, other_parent in (
        (uuid7(), resource, parent),
        (owner, "conversations" if resource != "conversations" else "projects", parent),
        (owner, resource, uuid7()),
    ):
        with pytest.raises(InvalidCursor):
            codec.decode(token, other_owner, other_resource, other_parent)
    # A restart with a different process-local key cannot authorize old cursors.
    with pytest.raises(InvalidCursor):
        ArchiveCursors().decode(token, owner, resource, parent)
    assert codec.decode(None, owner, resource, parent) is None
    # Even a valid signature does not accept unsupported cursor versions.
    raw = urlsafe_b64decode(token + "=" * (-len(token) % 4))
    value = loads(raw[:-32])
    value[0] = 2
    payload = dumps(value, separators=(",", ":")).encode()
    unsupported = (
        urlsafe_b64encode(payload + digest(key, payload, sha256)).decode().rstrip("=")
    )
    with pytest.raises(InvalidCursor):
        codec.decode(unsupported, owner, resource, parent)
    value[0] = 1
    value[6] = 0 if resource == "messages" else ["2026-01-01", str(uuid7())]
    payload = dumps(value, separators=(",", ":")).encode()
    invalid_boundary = (
        urlsafe_b64encode(payload + digest(key, payload, sha256)).decode().rstrip("=")
    )
    with pytest.raises(InvalidCursor):
        codec.decode(invalid_boundary, owner, resource, parent)
    with pytest.raises(ValueError):
        ArchiveCursors(b"short")


@pytest.mark.asyncio
async def test_domain_resolves_creation_and_locked_parent_titles():
    parent = Conversation(
        conversation_id=uuid7(),
        project_id=None,
        title="Immediate parent",
        status="active",
        conversation_version=3,
        updated_at=datetime.now(UTC),
    )
    repo = SimpleNamespace(
        lock=AsyncMock(return_value=parent), create=AsyncMock(), branch=AsyncMock()
    )
    service = ConversationService(repo, SimpleNamespace(), SystemClock(), UUID7IDs())
    await service.create(ConversationCreate())
    assert repo.create.call_args.args[1].title == "New conversation"
    for fields, expected in (
        ({}, parent.title),
        ({"title": None}, parent.title),
        ({"title": "Explicit"}, "Explicit"),
    ):
        await service.branch(
            parent.conversation_id,
            BranchCreate(
                mode="after_revision",
                source_revision_id=uuid7(),
                expected_conversation_version=3,
                **fields,
            ),
        )
        assert repo.branch.call_args.args[2].title == expected
    with pytest.raises(ValidationError):
        ConversationCreate(title=None)


@pytest.mark.parametrize("title", ["", "x" * 201])
@pytest.mark.parametrize("kind", [ConversationCreate, ConversationPatch, BranchCreate])
def test_all_explicit_title_commands_share_bounds(kind, title):
    kwargs = {"title": title}
    if kind != ConversationCreate:
        kwargs["expected_conversation_version"] = 1
    if kind == BranchCreate:
        kwargs.update(mode="replace_message", source_revision_id=uuid7())
    with pytest.raises(ValidationError):
        kind(**kwargs)


@pytest.mark.asyncio
async def test_branch_replay_precedes_version_and_title_resolution():
    parent, child = uuid7(), uuid7()
    existing = Conversation(
        conversation_id=child,
        project_id=None,
        title="Previously inherited",
        status="active",
        conversation_version=1,
        updated_at=datetime.now(UTC),
    )
    service = AsyncMock(spec=ConversationService)
    service.get.side_effect = [Mock(), existing]
    operations = AsyncMock(spec=Operations)
    operations.replay.return_value = child
    commands = IdempotentArchiveService(
        AsyncMock(spec=ProjectService), service, operations
    )
    result = await commands.branch(
        "synthetic-key",
        parent,
        BranchCreate(
            mode="after_revision",
            source_revision_id=uuid7(),
            expected_conversation_version=1,
        ),
    )
    assert result == existing
    service.branch.assert_not_awaited()
    operations.accept.assert_not_awaited()


class ReadHarness:
    def __init__(self):
        now = datetime.now(UTC)
        self.owner = uuid7()
        self.project = Project(
            project_id=uuid7(),
            name="Synthetic",
            description=None,
            instructions="Internal",
            status="active",
            created_at=now,
        )
        self.detail = ConversationDetail(
            conversation_id=uuid7(),
            project_id=None,
            title="Synthetic",
            status="active",
            conversation_version=1,
            updated_at=now,
            active_run_id=None,
        )
        self.projects = AsyncMock()
        self.projects.get.return_value = self.project
        self.projects.list.return_value = Page((self.project,), None)
        self.conversations = AsyncMock()
        self.conversations.get.return_value = self.detail
        self.conversations.list.return_value = Page((self.detail,), None)
        self.conversations.history.return_value = Page((), None)
        self.clock = SystemClock()
        self.token = token_urlsafe(32)
        self.auth = AsyncMock(spec=AuthService)
        self.auth.authenticate.return_value = Session(
            self.owner,
            uuid7(),
            ClientType.CLI,
            now,
            now + timedelta(days=30),
            now + timedelta(days=90),
            None,
            "active",
        )
        guard = SessionGuard(self.auth, "127.0.0.1:8000", "https://browser.invalid")
        self.app = FastAPI()
        AuthHTTP(self.auth, AsyncMock(), self.clock, guard).install(self.app)
        self.codec = ArchiveCursors()
        ArchiveHTTP(self, self.clock, guard, self.codec, JSONRequestRoute).install(
            self.app
        )

    @asynccontextmanager
    async def transaction(self, session, *, write=False):
        assert session.user_id == self.owner
        yield SimpleNamespace(projects=self.projects, conversations=self.conversations)

    def client(self):
        return httpx.AsyncClient(
            transport=httpx.ASGITransport(app=self.app, raise_app_exceptions=False),
            base_url="http://127.0.0.1:8000/api/v1/",
            headers={"Authorization": f"Bearer {self.token}"},
        )


@pytest.mark.asyncio
async def test_read_producers_match_canonical_closed_schemas():
    harness = ReadHarness()
    async with harness.client() as client:
        for path, schema in (
            ("projects", "ListProjects"),
            (f"projects/{harness.project.project_id}", "Project"),
            ("conversations", "ListConversations"),
            (f"conversations/{harness.detail.conversation_id}", "ConversationDetail"),
            (
                f"conversations/{harness.detail.conversation_id}/messages",
                "ListMessages",
            ),
        ):
            response = await client.get(path)
            assert response.status_code == 200, response.text
            validate(schema, response.json())
        assert "instructions" not in (await client.get("projects")).text
        assert "active_run_id" not in (await client.get("conversations")).text


@pytest.mark.asyncio
async def test_errors_auth_security_validation_and_no_dependency_fallback():
    h = ReadHarness()
    async with h.client() as client:
        for exception, status, code in (
            (ArchiveNotFound(), 404, "not_found"),
            (ArchiveStorageError(), 503, "dependency_unavailable"),
        ):
            h.conversations.get.side_effect = exception
            response = await client.get(f"conversations/{h.detail.conversation_id}")
            assert response.status_code == status
            validate("Error", response.json())
            assert response.json()["error"]["code"] == code
        # Parent access wins over a malformed history cursor.
        h.conversations.get.side_effect = ArchiveNotFound()
        assert (
            await client.get(f"conversations/{uuid7()}/messages?cursor=bad")
        ).status_code == 404
        h.conversations.get.side_effect = None
        assert (
            await client.get(
                f"conversations/{h.detail.conversation_id}/messages?cursor=bad"
            )
        ).status_code == 422
        for path in (
            "projects?limit=201",
            "projects?limit=0",
            "conversations?cursor=bad",
            f"conversations/{h.detail.conversation_id}/messages?limit=501",
        ):
            assert (await client.get(path)).status_code == 422
        for body in (
            {"title": None},
            {"title": ""},
            {"title": "x" * 201},
            {"user_id": str(h.owner)},
        ):
            response = await client.post(
                "conversations", json=body, headers={"Idempotency-Key": "synthetic-key"}
            )
            assert response.status_code == 422
        before = h.auth.authenticate.await_count
        assert (
            await client.post(
                "conversations",
                content=b"{",
                headers={"Content-Type": "application/json"},
            )
        ).status_code == 422
        assert h.auth.authenticate.await_count == before
        assert (
            await client.get(
                "projects", headers={"Cookie": f"{COOKIE}={token_urlsafe(32)}"}
            )
        ).status_code == 400
        assert (
            await client.get("projects", headers={"Host": "foreign.invalid"})
        ).status_code == 403
        client.headers.pop("Authorization")
        assert (await client.get("projects")).status_code == 401


def test_generated_archive_schemas_have_correct_summary_and_title_boundaries():
    app = ReadHarness().app
    api = app.openapi()
    assert (
        api["paths"]["/api/v1/conversations/{id}"]["get"]["operationId"]
        == "getConversation"
    )
    generated = api["components"]["schemas"]
    assert "active_run_id" in generated["ConversationDetail"]["required"]
    assert "active_run_id" not in generated["Conversation"]["properties"]
    assert "instructions" not in generated["ProjectResponse"]["properties"]
    for name in (
        "ConversationCreateRequest",
        "ConversationPatchRequest",
        "BranchAfterRevision",
        "BranchReplaceMessage",
    ):
        assert generated[name]["additionalProperties"] is False
    canonical = schemas()
    for name in ("BranchAfterRevision", "BranchReplaceMessage"):
        assert canonical[name]["properties"]["title"]["minLength"] == 1
        assert canonical[name]["properties"]["title"]["maxLength"] == 200


def test_approved_title_contract_positive_negative_and_expiry_responses():
    validate("ConversationCreate", {})
    for body in ({"title": None}, {"title": ""}, {"title": "x" * 201}):
        with pytest.raises(jsonschema.ValidationError):
            validate("ConversationCreate", body)
    for mode in ("after_revision", "replace_message"):
        body = {
            "mode": mode,
            "source_revision_id": str(uuid7()),
            "expected_conversation_version": 1,
        }
        for title in (None, "X", "é" * 200):
            validate("BranchCreate", {**body, "title": title})
        for title in ("", "x" * 201):
            with pytest.raises(jsonschema.ValidationError):
                validate("BranchCreate", {**body, "title": title})
    generated = ReadHarness().app.openapi()
    canonical = yaml.safe_load(
        (Path(__file__).resolve().parents[2] / "contracts/openapi.yaml").read_text()
    )
    for path in (
        "/api/v1/projects",
        "/api/v1/conversations",
        "/api/v1/conversations/{id}/branches",
    ):
        assert "410" in generated["paths"][path]["post"]["responses"]
        assert "410" in canonical["paths"][path]["post"]["responses"]
        schema = generated["paths"][path]["post"]["responses"]["422"]["content"][
            "application/json"
        ]["schema"]
        assert schema["$ref"].endswith("/ErrorResponse")


ARCHIVE_TEXT_PATHS = [
    ("post", "projects", "name", None),
    ("post", "projects", "description", None),
    ("patch", "project", "name", None),
    ("patch", "project", "description", None),
    ("post", "conversations", "title", None),
    ("patch", "conversation", "title", None),
    ("post", "branch", "title", "after_revision"),
    ("post", "branch", "title", "replace_message"),
]


@pytest.mark.asyncio
@pytest.mark.parametrize("method,resource,field,mode", ARCHIVE_TEXT_PATHS)
async def test_null_character_rejected_before_archive_transaction(
    method, resource, field, mode
):
    from unittest.mock import patch

    h = ReadHarness()
    body = {"name": "Synthetic"} if resource == "projects" else {}
    if resource in ("conversation", "branch"):
        body["expected_conversation_version"] = 1
    if resource == "branch":
        body.update(mode=mode, source_revision_id=str(uuid7()))
    body[field] = "invalid\x00synthetic"
    path = {
        "project": f"projects/{h.project.project_id}",
        "conversation": f"conversations/{h.detail.conversation_id}",
        "branch": f"conversations/{h.detail.conversation_id}/branches",
    }.get(resource, resource)
    async with h.client() as client:
        with patch.object(h, "transaction") as transaction:
            response = await getattr(client, method)(
                path,
                json=body,
                headers={"Idempotency-Key": "null-text-boundary"},
            )
            transaction.assert_not_called()
        assert response.status_code == 422
        validate("Error", response.json())
        assert response.json()["error"]["code"] == "invalid_request"
        assert response.json()["error"]["details"] == {}
        assert "synthetic" not in response.text


@pytest.mark.parametrize(
    "schema,field,body",
    [
        ("ProjectCreate", "name", {"name": "Synthetic"}),
        ("ProjectCreate", "description", {"name": "Synthetic"}),
        ("ProjectPatch", "name", {}),
        ("ProjectPatch", "description", {}),
        ("ConversationCreate", "title", {}),
        ("ConversationPatch", "title", {"expected_conversation_version": 1}),
        (
            "BranchAfterRevision",
            "title",
            {
                "mode": "after_revision",
                "source_revision_id": "0199a1b2-c3d4-7e8f-9123-123456789abc",
                "expected_conversation_version": 1,
            },
        ),
        (
            "BranchReplaceMessage",
            "title",
            {
                "mode": "replace_message",
                "source_revision_id": "0199a1b2-c3d4-7e8f-9123-123456789abc",
                "expected_conversation_version": 1,
            },
        ),
    ],
)
def test_archive_text_contract_rejects_only_null_character(schema, field, body):
    for bad in ("\x00Valid", "Valid\x00text", "Valid\x00", "Valid\x00\n"):
        with pytest.raises(jsonschema.ValidationError):
            validate(schema, {**body, field: bad})
    for good in ("Valid\n\r\té🌿", "Valid\x01\x1f\x7f", r"Literal\u0000"):
        validate(schema, {**body, field: good})
    validate(schema, body)
    if field == "description" or schema.startswith("Branch"):
        validate(schema, {**body, field: None})
