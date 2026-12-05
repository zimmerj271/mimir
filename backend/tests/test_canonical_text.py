"""Scalar validity, exact Unicode preservation and encoded-byte boundaries."""

import pytest

from mimir_backend.canonical_text import (
    MAX_TEXT_BYTES,
    CanonicalText,
    CanonicalTextTooLarge,
    InvalidCanonicalText,
    TextContent,
)


@pytest.mark.parametrize(
    "value",
    ["", "  \t\r\n", "é e\u0301 中文 🌿", "\x01\x1f\x7f", "\U0010ffff", r"\u0000"],
)
def test_scalar_text_is_preserved_exactly(value):
    assert CanonicalText.validate(value) is value
    assert TextContent(format="text/v1", text=value).text == value


@pytest.mark.parametrize("value", ["\x00", "a\x00b", "\ud800", "\udfff", "x\udc00y"])
def test_invalid_scalar_text_is_rejected_without_disclosure(value):
    with pytest.raises(InvalidCanonicalText) as caught:
        TextContent(format="text/v1", text=value)
    assert str(caught.value) == ""


@pytest.mark.parametrize("character", ["x", "é", "中", "🌿"])
def test_utf8_boundary_including_oversized_ascii(character):
    size = len(character.encode("utf-8"))
    value = character * (MAX_TEXT_BYTES // size)
    value += "x" * (MAX_TEXT_BYTES - len(value.encode("utf-8")))
    assert len(value.encode("utf-8")) == MAX_TEXT_BYTES
    assert CanonicalText.validate(value) == value
    with pytest.raises(CanonicalTextTooLarge):
        TextContent(format="text/v1", text=value + "x")


def test_invalid_scalar_rejection_precedes_byte_limit():
    with pytest.raises(InvalidCanonicalText):
        CanonicalText.validate("x" * (MAX_TEXT_BYTES + 1) + "\ud800")
