"""Thin authenticated POST adapter; transaction commits before the 201 response."""

from uuid import UUID

from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.routing import APIRoute

from mimir_backend.api_schema import SESSION_MUTATION
from mimir_backend.archive_http import ArchiveHTTP, IdempotencyKey, error_responses
from mimir_backend.auth import Clock
from mimir_backend.conversation_postgres import (
    ArchiveDatabase,
    ArchiveRepositories,
    ArchiveSQL,
)
from mimir_backend.conversations import UUID7IDs
from mimir_backend.message_postgres import PostgresMessageSubmissions
from mimir_backend.message_submit import (
    AcceptedRun,
    MessageSubmissionService,
    MessageSubmit,
    SubmissionModels,
)
from mimir_backend.session_guard import Principal, SessionGuard


class MessageHTTP:
    def __init__(
        self,
        database: ArchiveDatabase,
        clock: Clock,
        guard: SessionGuard,
        models: SubmissionModels,
        route_class: type[APIRoute],
    ) -> None:
        self._database = database
        self._clock = clock
        self._guard = guard
        self._models = models
        self._route_class = route_class

    def service(
        self, unit: ArchiveRepositories, owner: UUID
    ) -> MessageSubmissionService:
        return MessageSubmissionService(
            unit.conversations,
            PostgresMessageSubmissions(ArchiveSQL(unit.connection, owner), self._clock),
            self._models,
            self._clock,
            UUID7IDs(),
        )

    def install(self, app: FastAPI) -> None:
        router = APIRouter(
            route_class=self._route_class,
            responses=error_responses(400, 401, 403, 404, 409, 410, 413, 422, 429, 503),
        )
        principal = Depends(self._guard.authenticate)

        @router.post(
            "/api/v1/conversations/{id}/messages",
            status_code=201,
            operation_id="submitMessage",
            openapi_extra=SESSION_MUTATION,
        )
        async def submit_message(
            id: UUID,
            body: MessageSubmit,
            request: Request,
            idempotency_key: IdempotencyKey,
            actor: Principal = principal,
        ) -> AcceptedRun:
            key = ArchiveHTTP.key(request, idempotency_key)
            async with self._database.transaction(actor.session, write=True) as unit:
                return await self.service(unit, actor.session.user_id).submit(
                    id, key, body
                )

        app.include_router(router)
