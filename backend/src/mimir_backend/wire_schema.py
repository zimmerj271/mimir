"""Schema-only annotations for public JSON values."""

from typing import Annotated

from pydantic import Field

MAX_TEXT_BYTES = 1_048_576
TextLength = Annotated[str, Field(json_schema_extra={"maxLength": MAX_TEXT_BYTES})]
NUL_FREE_TEXT_PATTERN = r"^[^\u0000]*$"
ArchiveText = Annotated[
    str,
    Field(
        json_schema_extra={
            "maxLength": MAX_TEXT_BYTES,
            "pattern": NUL_FREE_TEXT_PATTERN,
        }
    ),
]

ArchiveName = Annotated[
    str,
    Field(
        min_length=1,
        max_length=200,
        json_schema_extra={"pattern": NUL_FREE_TEXT_PATTERN},
    ),
]
