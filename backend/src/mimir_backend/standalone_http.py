"""Authenticated HTTP admission for the existing standalone run service."""

from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.routing import APIRoute
from pydantic import Field, model_validator
from pydantic.json_schema import SkipJsonSchema

from mimir_backend.api_schema import SESSION_MUTATION
from mimir_backend.archive_http import ArchiveHTTP, IdempotencyKey, error_responses
from mimir_backend.canonical_text import SCALAR_TEXT_PATTERN
from mimir_backend.conversations import ArchiveModel
from mimir_backend.session_guard import Principal, SessionGuard
from mimir_backend.standalone_postgres import PostgresStandaloneRuns
from mimir_backend.standalone_runs import StandaloneSubmission
from mimir_backend.wire_schema import MAX_TEXT_BYTES, TextLength


class StandaloneSubmit(ArchiveModel):
    # The domain also checks encoded size, so excess ASCII and multibyte prompts
    # both produce 413. The character bound in OpenAPI is descriptive here.
    prompt: str = Field(
        min_length=1,
        repr=False,
        json_schema_extra={
            "maxLength": MAX_TEXT_BYTES,
            "pattern": SCALAR_TEXT_PATTERN,
            "x-max-utf8-bytes": MAX_TEXT_BYTES,
        },
    )
    model_config_id: TextLength | SkipJsonSchema[None] = None

    @model_validator(mode="after")
    def nonnullable_model(self) -> StandaloneSubmit:
        if "model_config_id" in self.model_fields_set and self.model_config_id is None:
            raise ValueError("Model configuration cannot be null")
        return self


class AcceptedStandaloneRun(ArchiveModel):
    run_id: UUID
    kind: Literal["standalone"]
    status: Literal["pending"]


class StandaloneHTTP:
    def __init__(
        self,
        runs: PostgresStandaloneRuns,
        guard: SessionGuard,
        route_class: type[APIRoute],
    ) -> None:
        self._runs = runs
        self._guard = guard
        self._route_class = route_class

    def install(self, app: FastAPI) -> None:
        router = APIRouter(
            route_class=self._route_class,
            responses=error_responses(400, 401, 403, 409, 410, 413, 422, 429, 503),
        )
        principal = Depends(self._guard.authenticate)

        @router.post(
            "/api/v1/runs/standalone",
            status_code=201,
            operation_id="submitStandalone",
            openapi_extra=SESSION_MUTATION,
        )
        async def submit_standalone(
            body: StandaloneSubmit,
            request: Request,
            idempotency_key: IdempotencyKey,
            actor: Principal = principal,
        ) -> AcceptedStandaloneRun:
            key = ArchiveHTTP.key(request, idempotency_key)
            command = StandaloneSubmission(body.prompt, body.model_config_id)
            run_id = await self._runs.submit(actor.session, key, command)
            return AcceptedStandaloneRun(
                run_id=run_id, kind="standalone", status="pending"
            )

        app.include_router(router)
