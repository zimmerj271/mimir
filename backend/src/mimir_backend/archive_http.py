"""Thin FastAPI archive adapters over the authenticated T10 transaction."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, FastAPI, Header, Query, Request
from fastapi.routing import APIRoute
from pydantic import BaseModel, ConfigDict, Field

from mimir_backend.archive_cursors import ArchiveCursors, InvalidCursor
from mimir_backend.archive_operations import (
    IdempotentArchiveService,
    PostgresOperations,
)
from mimir_backend.auth import Clock
from mimir_backend.conversation_postgres import ArchiveDatabase, ArchiveRepositories
from mimir_backend.conversations import (
    ArchiveModel,
    BranchCreate,
    Conversation,
    ConversationCreate,
    ConversationDetail,
    ConversationPatch,
    ConversationService,
    ListingBoundary,
    Project,
    ProjectCreate,
    ProjectPatch,
    ProjectService,
    Status,
    UUID7IDs,
    VisibleMessage,
)
from mimir_backend.session_guard import Principal, SessionGuard


class InvalidArchiveRequest(Exception):
    pass


class ConversationCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    project_id: UUID | None = None
    # Excluded when omitted: only the domain resolves the actual creation title.
    title: str = Field(default="New conversation", min_length=1, max_length=200)


class ConversationPatchRequest(ConversationPatch):
    model_config = ConfigDict(strict=False)
    expected_conversation_version: int = Field(ge=1, strict=True)


class BranchCreateRequest(BranchCreate):
    model_config = ConfigDict(strict=False)
    expected_conversation_version: int = Field(ge=1, strict=True)


class ProjectResponse(ArchiveModel):
    project_id: UUID
    name: str
    description: str | None
    status: Status
    created_at: datetime


class MessageContent(ArchiveModel):
    format: Literal["text/v1"] = "text/v1"
    text: str = Field(repr=False, max_length=1_048_576)


class MessageResponse(ArchiveModel):
    message_id: UUID
    revision_id: UUID
    conversation_id: UUID
    role: Literal["user", "assistant", "system", "tool"]
    status: Literal["completed"] = "completed"
    ordinal: int
    content: MessageContent
    created_at: datetime


class ListProjects(ArchiveModel):
    items: list[ProjectResponse]
    next_cursor: str | None


class ListConversations(ArchiveModel):
    items: list[Conversation]
    next_cursor: str | None


class ListMessages(ArchiveModel):
    items: list[MessageResponse]
    next_cursor: str | None


class ErrorDetail(ArchiveModel):
    code: str
    message: str
    details: dict[str, object]


class ErrorResponse(ArchiveModel):
    error: ErrorDetail
    request_id: str


IdempotencyKey = Annotated[
    str,
    Header(
        alias="Idempotency-Key",
        min_length=8,
        max_length=128,
        pattern=r"^[A-Za-z0-9._-]+$",
    ),
]
Cursor = Annotated[str | None, Query(max_length=1_048_576)]
ListLimit = Annotated[int, Query(ge=1, le=200)]
HistoryLimit = Annotated[int, Query(ge=1, le=500)]


class ArchiveHTTP:
    def __init__(
        self,
        database: ArchiveDatabase,
        clock: Clock,
        guard: SessionGuard,
        cursors: ArchiveCursors,
        route_class: type[APIRoute],
    ) -> None:
        self._database = database
        self._clock = clock
        self._guard = guard
        self._cursors = cursors
        self._route_class = route_class

    def services(
        self, unit: ArchiveRepositories, actor: Principal
    ) -> IdempotentArchiveService:
        return IdempotentArchiveService(
            ProjectService(unit.projects, UUID7IDs()),
            self.conversations(unit),
            PostgresOperations(unit.connection, actor.session.user_id, self._clock),
        )

    def conversations(self, unit: ArchiveRepositories) -> ConversationService:
        return ConversationService(
            unit.conversations, unit.projects, self._clock, UUID7IDs()
        )

    @staticmethod
    def project(value: Project) -> ProjectResponse:
        return ProjectResponse.model_validate(value, from_attributes=True)

    @staticmethod
    def summary(value: Conversation) -> Conversation:
        return Conversation.model_validate(value.model_dump(exclude={"active_run_id"}))

    @staticmethod
    def message(value: VisibleMessage) -> MessageResponse:
        return MessageResponse(
            **value.model_dump(exclude={"content_text"}),
            content=MessageContent(text=value.content_text),
        )

    @staticmethod
    def command[T: ArchiveModel](kind: type[T], body: BaseModel) -> T:
        values = body.model_dump(exclude_unset=True)
        for value in values.values():
            if isinstance(value, str):
                # PostgreSQL text cannot represent U+0000. Reject caller input
                # before a transaction, retaining 503 for real storage failures.
                if "\x00" in value:
                    raise InvalidArchiveRequest
                try:
                    if len(value.encode("utf-8")) > 1_048_576:
                        raise InvalidArchiveRequest
                except UnicodeEncodeError:
                    raise InvalidArchiveRequest from None
        return kind.model_validate(values)

    @staticmethod
    def key(request: Request, key: str) -> str:
        if len(request.headers.getlist("idempotency-key")) != 1:
            raise InvalidArchiveRequest
        return key

    def install(self, app: FastAPI) -> None:
        router = APIRouter(
            route_class=self._route_class,
            responses={
                status: {"model": ErrorResponse}
                for status in (400, 401, 403, 404, 409, 422, 503)
            },
        )
        principal = Depends(self._guard.authenticate)

        @router.get("/api/v1/projects", operation_id="listProjects")
        async def list_projects(
            actor: Principal = principal,
            cursor: Cursor = None,
            limit: ListLimit = 50,
        ) -> ListProjects:
            async with self._database.transaction(actor.session) as unit:
                boundary = self._cursors.decode(
                    cursor, actor.session.user_id, "projects"
                )
                if boundary is not None and not isinstance(boundary, ListingBoundary):
                    raise InvalidCursor
                page = await unit.projects.list(limit, boundary)
                return ListProjects(
                    items=[self.project(item) for item in page.items],
                    next_cursor=self._cursors.encode(
                        actor.session.user_id, "projects", None, page.next_boundary
                    )
                    if page.next_boundary is not None
                    else None,
                )

        @router.post(
            "/api/v1/projects",
            status_code=201,
            operation_id="createProject",
            responses={410: {"model": ErrorResponse}},
        )
        async def create_project(
            body: ProjectCreate,
            request: Request,
            idempotency_key: IdempotencyKey,
            actor: Principal = principal,
        ) -> ProjectResponse:
            command = self.command(ProjectCreate, body)
            key = self.key(request, idempotency_key)
            async with self._database.transaction(actor.session, write=True) as unit:
                return self.project(
                    await self.services(unit, actor).project(key, command)
                )

        @router.get("/api/v1/projects/{id}", operation_id="getProject")
        async def get_project(
            id: UUID, actor: Principal = principal
        ) -> ProjectResponse:
            async with self._database.transaction(actor.session) as unit:
                return self.project(await unit.projects.get(id))

        @router.patch("/api/v1/projects/{id}", operation_id="patchProject")
        async def patch_project(
            id: UUID, body: ProjectPatch, actor: Principal = principal
        ) -> ProjectResponse:
            command = self.command(ProjectPatch, body)
            async with self._database.transaction(actor.session, write=True) as unit:
                return self.project(await unit.projects.patch(id, command))

        @router.get("/api/v1/conversations", operation_id="listConversations")
        async def list_conversations(
            actor: Principal = principal,
            cursor: Cursor = None,
            limit: ListLimit = 50,
        ) -> ListConversations:
            async with self._database.transaction(actor.session) as unit:
                boundary = self._cursors.decode(
                    cursor, actor.session.user_id, "conversations"
                )
                if boundary is not None and not isinstance(boundary, ListingBoundary):
                    raise InvalidCursor
                page = await self.conversations(unit).list(limit, boundary)
                return ListConversations(
                    items=[self.summary(item) for item in page.items],
                    next_cursor=self._cursors.encode(
                        actor.session.user_id, "conversations", None, page.next_boundary
                    )
                    if page.next_boundary is not None
                    else None,
                )

        @router.post(
            "/api/v1/conversations",
            status_code=201,
            operation_id="createConversation",
            responses={410: {"model": ErrorResponse}},
        )
        async def create_conversation(
            body: ConversationCreateRequest,
            request: Request,
            idempotency_key: IdempotencyKey,
            actor: Principal = principal,
        ) -> Conversation:
            command = self.command(ConversationCreate, body)
            key = self.key(request, idempotency_key)
            async with self._database.transaction(actor.session, write=True) as unit:
                return self.summary(
                    await self.services(unit, actor).conversation(key, command)
                )

        @router.get("/api/v1/conversations/{id}", operation_id="getConversation")
        async def get_conversation(
            id: UUID, actor: Principal = principal
        ) -> ConversationDetail:
            async with self._database.transaction(actor.session) as unit:
                return await self.conversations(unit).get(id)

        @router.patch("/api/v1/conversations/{id}", operation_id="patchConversation")
        async def patch_conversation(
            id: UUID,
            body: ConversationPatchRequest,
            actor: Principal = principal,
        ) -> Conversation:
            command = self.command(ConversationPatch, body)
            async with self._database.transaction(actor.session, write=True) as unit:
                return await self.conversations(unit).patch(id, command)

        @router.get("/api/v1/conversations/{id}/messages", operation_id="listMessages")
        async def list_messages(
            id: UUID,
            actor: Principal = principal,
            cursor: Cursor = None,
            limit: HistoryLimit = 100,
        ) -> ListMessages:
            async with self._database.transaction(actor.session) as unit:
                service = self.conversations(unit)
                # Conceal missing/foreign/fenced parents even for an invalid cursor.
                await service.get(id)
                boundary = self._cursors.decode(
                    cursor, actor.session.user_id, "messages", id
                )
                if boundary is not None and type(boundary) is not int:
                    raise InvalidCursor
                page = await service.history(id, limit, boundary)
                return ListMessages(
                    items=[self.message(item) for item in page.items],
                    next_cursor=self._cursors.encode(
                        actor.session.user_id, "messages", id, page.next_boundary
                    )
                    if page.next_boundary is not None
                    else None,
                )

        @router.post(
            "/api/v1/conversations/{id}/branches",
            status_code=201,
            operation_id="createBranch",
            responses={410: {"model": ErrorResponse}},
        )
        async def create_branch(
            id: UUID,
            body: BranchCreateRequest,
            request: Request,
            idempotency_key: IdempotencyKey,
            actor: Principal = principal,
        ) -> Conversation:
            command = self.command(BranchCreate, body)
            key = self.key(request, idempotency_key)
            async with self._database.transaction(actor.session, write=True) as unit:
                return self.summary(
                    await self.services(unit, actor).branch(key, id, command)
                )

        app.include_router(router)
