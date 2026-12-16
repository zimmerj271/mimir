"""Authenticated lookup for durable operation receipts."""

import re
from typing import cast

from fastapi import APIRouter, Depends, FastAPI, Request, Response

from mimir_backend.api_schema import SESSION_SECURITY
from mimir_backend.archive_http import error_responses
from mimir_backend.operation_recovery import (
    LookupOperationType,
    Operation,
    OperationUnknown,
    PostgresOperationRecovery,
)
from mimir_backend.session_guard import Principal, SessionGuard

_OPERATION_TYPES = (
    "conversation_create",
    "message_submit",
    "branch_create",
    "standalone_submit",
    "project_create",
)
_KEY_PATTERN = r"^[A-Za-z0-9._-]+$"
_LOOKUP_PARAMETERS = [
    {
        "name": "operation_type",
        "in": "path",
        "required": True,
        "schema": {"type": "string", "enum": list(_OPERATION_TYPES)},
    },
    {
        "name": "idempotency_key",
        "in": "path",
        "required": True,
        "schema": {
            "type": "string",
            "minLength": 8,
            "maxLength": 128,
            "pattern": _KEY_PATTERN,
        },
    },
]


class OperationHTTP:
    def __init__(
        self, recovery: PostgresOperationRecovery, guard: SessionGuard
    ) -> None:
        self._recovery = recovery
        self._guard = guard

    def install(self, app: FastAPI) -> None:
        router = APIRouter(responses=error_responses(400, 401, 403, 404, 410, 503))
        principal = Depends(self._guard.authenticate)

        @router.get(
            "/api/v1/operations/{operation_type}/{idempotency_key}",
            operation_id="lookupOperation",
            openapi_extra=SESSION_SECURITY | {"parameters": _LOOKUP_PARAMETERS},
        )
        async def lookup(
            request: Request,
            response: Response,
            actor: Principal = principal,
        ) -> Operation:
            # Unrepresentable tuples cannot have durable receipts. Use the same
            # concealed response as any other unknown lookup after authentication.
            operation_type = request.path_params["operation_type"]
            idempotency_key = request.path_params["idempotency_key"]
            if operation_type not in _OPERATION_TYPES or not (
                8 <= len(idempotency_key) <= 128
                and re.fullmatch(_KEY_PATTERN, idempotency_key)
            ):
                raise OperationUnknown
            receipt = await self._recovery.lookup(
                actor.session,
                cast(LookupOperationType, operation_type),
                idempotency_key,
            )
            response.headers["Cache-Control"] = "no-store"
            return receipt

        app.include_router(router)
