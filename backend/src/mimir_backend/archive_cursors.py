"""Versioned, integrity-protected opaque owner/resource-bound keysets.

A process-local random key is the default. Deployments may inject a protected
stable key at composition time to retain cursors across restarts. Cursors carry
no authorization and are always evaluated inside the current T10 transaction.
"""

from base64 import b64decode, urlsafe_b64encode
from datetime import datetime
from hashlib import sha256
from hmac import compare_digest, digest
from json import dumps, loads
from secrets import token_bytes
from typing import Literal
from uuid import UUID

from mimir_backend.conversations import ListingBoundary

CursorResource = Literal["projects", "conversations", "messages"]


class InvalidCursor(Exception):
    pass


class ArchiveCursors:
    # HMAC-authenticated opaque tokens; no encryption requirement or user content.
    def __init__(self, key: bytes | None = None) -> None:
        self._key = key if key is not None else token_bytes(32)
        if len(self._key) < 32:
            raise ValueError("Cursor integrity key must contain at least 32 bytes")

    def encode(
        self,
        owner: UUID,
        resource: CursorResource,
        parent: UUID | None,
        boundary: ListingBoundary | int,
    ) -> str:
        value: object = (
            [boundary.timestamp.isoformat(), str(boundary.identity)]
            if isinstance(boundary, ListingBoundary)
            else boundary
        )
        payload = dumps(
            [
                1,
                str(owner),
                resource,
                str(parent) if parent else None,
                {},
                "ordinal_desc" if resource == "messages" else "timestamp_uuid_desc",
                value,
            ],
            separators=(",", ":"),
        ).encode()
        return (
            urlsafe_b64encode(payload + digest(self._key, payload, sha256))
            .decode()
            .rstrip("=")
        )

    def decode(
        self,
        cursor: str | None,
        owner: UUID,
        resource: CursorResource,
        parent: UUID | None = None,
    ) -> ListingBoundary | int | None:
        if cursor is None:
            return None
        try:
            raw = b64decode(
                cursor + "=" * (-len(cursor) % 4), altchars=b"-_", validate=True
            )
            if urlsafe_b64encode(raw).decode().rstrip("=") != cursor:
                raise InvalidCursor
            payload, signature = raw[:-32], raw[-32:]
            if not compare_digest(signature, digest(self._key, payload, sha256)):
                raise InvalidCursor
            value = loads(payload)
            scope = [
                1,
                str(owner),
                resource,
                str(parent) if parent else None,
                {},
                "ordinal_desc" if resource == "messages" else "timestamp_uuid_desc",
            ]
            if not isinstance(value, list) or len(value) != 7 or value[:6] != scope:
                raise InvalidCursor
            boundary = value[6]
            if resource == "messages":
                if type(boundary) is not int or boundary < 1:
                    raise InvalidCursor
                return boundary
            if not isinstance(boundary, list) or len(boundary) != 2:
                raise InvalidCursor
            timestamp = datetime.fromisoformat(boundary[0])
            return ListingBoundary(timestamp, UUID(boundary[1]))
        except ValueError, TypeError, OverflowError, UnicodeDecodeError:
            raise InvalidCursor from None
