"""Lossless text/v1 validation shared by archive and future inference inputs."""

from typing import Literal

from pydantic import Field, field_validator

from mimir_backend.conversations import ArchiveModel
from mimir_backend.wire_schema import MAX_TEXT_BYTES as MAX_TEXT_BYTES

SCALAR_TEXT_PATTERN = r"^[^\u0000\uD800-\uDFFF]*$"


class InvalidCanonicalText(Exception):
    """Text contains NUL or cannot be encoded as Unicode scalar UTF-8."""


class CanonicalTextTooLarge(Exception):
    """Valid scalar text exceeds the canonical encoded-byte limit."""


class CanonicalText:
    """Validate without normalizing, replacing, stripping or truncating text."""

    @staticmethod
    def encode_scalar_utf8(value: str) -> bytes:
        """Encode scalar text for callers with their own size boundary."""
        if "\x00" in value:
            raise InvalidCanonicalText
        try:
            return value.encode("utf-8", errors="strict")
        except UnicodeEncodeError:
            raise InvalidCanonicalText from None

    @classmethod
    def validate(cls, value: str) -> str:
        if len(cls.encode_scalar_utf8(value)) > MAX_TEXT_BYTES:
            raise CanonicalTextTooLarge
        return value


class TextContent(ArchiveModel):
    format: Literal["text/v1"]
    # The byte validator must run for oversized ASCII too, preserving HTTP 413.
    # maxLength documents the equivalent necessary character bound in OpenAPI;
    # Pydantic max_length would reject first with the generic HTTP 422 response.
    text: str = Field(
        repr=False,
        json_schema_extra={
            "maxLength": MAX_TEXT_BYTES,
            "pattern": SCALAR_TEXT_PATTERN,
            "x-max-utf8-bytes": MAX_TEXT_BYTES,
        },
    )

    @field_validator("text")
    @classmethod
    def canonical_text(cls, value: str) -> str:
        return CanonicalText.validate(value)
