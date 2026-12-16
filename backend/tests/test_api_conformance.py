"""Compare production FastAPI metadata with the frozen wire contract."""

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import AsyncMock
from uuid import uuid7

import httpx
import pytest
import yaml
from jsonschema import Draft202012Validator, ValidationError
from openapi_spec_validator import OpenAPIV31SpecValidator
from sqlalchemy import URL

from mimir_backend.auth import AuthService
from mimir_backend.auth_http import create_app
from mimir_backend.export_openapi import offline_app

CONTRACTS = Path(__file__).resolve().parents[2] / "contracts"
METHODS = {"get", "post", "patch", "delete"}
DEFERRED = {
    "deleteConversation",
    "deleteProject",
    "getApiMetadata",
    "healthDependencies",
    "healthLive",
    "healthReady",
    "listModels",
}
ARCHIVE_GETS = {"getConversation", "getProject"}


@pytest.fixture(scope="module")
def canonical():
    return yaml.safe_load((CONTRACTS / "openapi.yaml").read_text())


@pytest.fixture(scope="module")
def generated():
    return offline_app().openapi()


def operations(document):
    return {
        operation["operationId"]: (path, method, operation)
        for path, item in document["paths"].items()
        for method, operation in item.items()
        if method in METHODS
    }


def resolve(document, reference):
    assert reference.startswith("#/"), reference
    current = document
    for segment in reference.removeprefix("#/").split("/"):
        current = current[segment]
    return current


def structure(document, schema):
    """Normalize OpenAPI spellings which describe the same JSON wire shape."""
    if "$ref" in schema:
        fields = {key: value for key, value in schema.items() if key != "$ref"}
        target = resolve(document, schema["$ref"])
        return structure(document, {"allOf": [target, fields]} if fields else target)
    normalized = {
        key: value
        for key, value in schema.items()
        if key not in {"title", "description", "default", "writeOnly"}
    }
    if normalized.get("format") == "password":
        normalized.pop("format")
    if normalized.get("additionalProperties") is True:
        normalized.pop("additionalProperties")
    if not normalized.get("required"):
        normalized.pop("required", None)
    elif isinstance(normalized["required"], list):
        normalized["required"] = sorted(normalized["required"])
    if "enum" in normalized:
        if len(normalized["enum"]) == 1:
            normalized["const"] = normalized.pop("enum")[0]
        else:
            normalized["enum"] = sorted(normalized["enum"])
    if isinstance(normalized.get("const"), str) or (
        "enum" in normalized and all(isinstance(x, str) for x in normalized["enum"])
    ):
        normalized.setdefault("type", "string")
    if isinstance(normalized.get("type"), list):
        assert set(normalized["type"]) == {"string", "null"}
        scalar = normalized | {"type": "string"}
        scalar.pop("readOnly", None)
        normalized = {"anyOf": [scalar, {"type": "null"}]} | (
            {"readOnly": normalized["readOnly"]} if "readOnly" in normalized else {}
        )
    if "allOf" in normalized and len(normalized["allOf"]) == 1:
        normalized = structure(document, normalized.pop("allOf")[0]) | normalized
    if "properties" in normalized:
        normalized["properties"] = {
            name: structure(document, value)
            for name, value in normalized["properties"].items()
        }
    for keyword in ("items", "if", "then", "else"):
        if keyword in normalized:
            normalized[keyword] = structure(document, normalized[keyword])
    for keyword in ("oneOf", "anyOf", "allOf"):
        if keyword not in normalized:
            continue
        alternatives = [structure(document, part) for part in normalized[keyword]]
        if keyword == "oneOf" and {"type": "null"} in alternatives:
            # The other branch is constrained to a string or integer.
            assert len(alternatives) == 2
            assert any(alt.get("type") in ("string", "integer") for alt in alternatives)
            keyword = "anyOf"
            normalized.pop("oneOf")
        normalized[keyword] = sorted(
            alternatives, key=lambda value: json.dumps(value, sort_keys=True)
        )
    if "anyOf" in normalized:
        branches = normalized["anyOf"]
        if all(
            alt.keys() == {"type", "enum"} and alt["type"] == "string"
            for alt in branches
        ):
            normalized.pop("anyOf")
            normalized |= {
                "type": "string",
                "enum": sorted({value for alt in branches for value in alt["enum"]}),
            }
        elif (
            "pattern" in normalized
            and len(branches) == 2
            and {"type": "null"} in branches
        ):
            [scalar] = [alt for alt in branches if alt.get("type") == "string"]
            scalar["pattern"] = normalized.pop("pattern")
            normalized["anyOf"] = sorted(
                branches, key=lambda value: json.dumps(value, sort_keys=True)
            )
    if "discriminator" in normalized:
        discriminator = normalized["discriminator"]
        normalized["discriminator"] = {
            "propertyName": discriminator["propertyName"],
            "mapping": {
                mode: structure(document, resolve(document, path))
                for mode, path in discriminator["mapping"].items()
            },
        }
    return normalized


def headers(document, response):
    return {
        name: structure(document, resolve(document, value["$ref"]))
        for name, value in response.get("headers", {}).items()
    }


def parameters(document, operation):
    result = {}
    for value in operation.get("parameters", ()):
        spec = resolve(document, value["$ref"]) if "$ref" in value else value
        schema = structure(document, spec["schema"])
        if spec["name"] == "run_id" and "pattern" in schema:
            # T18/T19 limit the wire representation to hyphenated UUIDs.
            assert schema.pop("pattern") == (
                "^[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-"
                "[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}$"
            )
        key = (spec["in"], spec["name"])
        assert key not in result
        result[key] = (
            spec["required"],
            spec["schema"].get("default"),
            spec.get("x-mimir-browser-requirement"),
            schema,
        )
    return result


def validate(document, schema, instance):
    Draft202012Validator(
        schema | {"components": document["components"]},
        format_checker=Draft202012Validator.FORMAT_CHECKER,
    ).validate(instance)


def test_export_is_reproducible_from_production_composition(canonical, generated):
    exported = subprocess.run(
        [sys.executable, "-m", "mimir_backend.export_openapi"],
        check=True,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert not exported.stderr
    assert exported.stdout == json.dumps(generated, indent=2, sort_keys=True) + "\n"
    OpenAPIV31SpecValidator(generated).validate()
    assert generated["openapi"] == canonical["openapi"]
    assert generated["info"]["version"] == canonical["info"]["version"]
    assert generated["servers"] == canonical["servers"]
    assert generated["x-mimir-authentication"] == canonical["x-mimir-authentication"]
    assert set(generated["paths"]) < set(canonical["paths"])


def test_operation_coverage_is_explicit(canonical, generated):
    approval, actual = operations(canonical), operations(generated)
    assert len(approval) == 28 and len(actual) == 21
    assert approval.keys() - actual.keys() == DEFERRED
    assert actual.keys() <= approval.keys()
    assert {
        name
        for name, (_, _, operation) in approval.items()
        if "429" in operation["responses"]
    } == {"deleteProject", "deleteConversation", "submitStandalone"}
    for name, expected in canonical["components"]["securitySchemes"].items():
        assert structure(
            generated, generated["components"]["securitySchemes"][name]
        ) == structure(canonical, expected)


@pytest.mark.parametrize("cap", [0, -1, True, 1.5])
def test_standalone_deployment_cap_must_be_a_positive_integer(cap):
    with pytest.raises(ValueError, match="Standalone admission limit"):
        create_app(
            auth_url=URL.create("postgresql+psycopg", username="mimir_auth"),
            api_url=URL.create("postgresql+psycopg", username="mimir_api"),
            cli_authority="127.0.0.1:8000",
            default_model_config_id="schema-export",
            enabled_model_config_ids=frozenset({"schema-export"}),
            standalone_max_outstanding=cap,
        )


IMPLEMENTED = sorted(operations(offline_app().openapi()))


@pytest.mark.parametrize("name", IMPLEMENTED)
def test_implemented_operation_matches_wire_metadata(name, canonical, generated):
    path, method, expected = operations(canonical)[name]
    actual_path, actual_method, actual = operations(generated)[name]
    assert (actual_path, actual_method) == (path, method)
    assert actual.get("security") == expected.get("security")
    assert actual.get("x-mimir-pagination") == expected.get("x-mimir-pagination")
    assert parameters(generated, actual) == parameters(canonical, expected)

    if "requestBody" in expected:
        request = actual["requestBody"]
        assert request["required"] == expected["requestBody"]["required"]
        assert (
            set(request["content"])
            == set(expected["requestBody"]["content"])
            == {"application/json"}
        )
        actual_schema = request["content"]["application/json"]["schema"]
        expected_schema = expected["requestBody"]["content"]["application/json"][
            "schema"
        ]
        assert structure(generated, actual_schema) == structure(
            canonical, expected_schema
        )
    else:
        assert "requestBody" not in actual

    actual_codes = actual["responses"].keys()
    expected_codes = expected["responses"].keys()
    assert actual_codes == expected_codes
    for code in expected_codes:
        actual_response = actual["responses"][code]
        expected_response = expected["responses"][code]
        assert headers(generated, actual_response) == headers(
            canonical, expected_response
        )
        actual_content = actual_response.get("content", {})
        expected_content = expected_response.get("content", {})
        assert actual_content.keys() == expected_content.keys()
        for media_type, spec in expected_content.items():
            actual_shape = structure(generated, actual_content[media_type]["schema"])
            expected_shape = structure(canonical, spec["schema"])
            if name == "login" and code == "201":
                # Required token on the closed CLI model makes the branches disjoint.
                assert actual_shape.pop("anyOf") == expected_shape.pop("oneOf")
            if name == "submitMessage" and code == "201":
                # The archive producer always returns a message and version,
                # while the frozen conversation receipt schema permits nulls.
                expected_properties = expected_shape["properties"]
                expected_properties["message_id"] = {"type": "string", "format": "uuid"}
                expected_properties["conversation_version"] = {"type": "integer"}
            assert actual_shape == expected_shape, (name, code, media_type)


@pytest.mark.parametrize("name", sorted(ARCHIVE_GETS))
@pytest.mark.asyncio
async def test_malformed_archive_identity_uses_documented_error_after_authentication(
    name, canonical, generated, monkeypatch
):
    path, _, expected = operations(canonical)[name]
    _, _, actual = operations(generated)[name]
    principal = AsyncMock()
    monkeypatch.setattr(AuthService, "authenticate", principal)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=offline_app()),
        base_url="http://127.0.0.1:8000",
    ) as client:
        invalid = path.format(id="not-a-uuid")
        denied = await client.get(invalid)
        assert denied.status_code == 401
        principal.assert_not_awaited()
        rejected = await client.get(
            invalid, headers={"Authorization": "Bearer synthetic"}
        )
        principal.assert_awaited_once()
        assert rejected.status_code == 422
        assert rejected.json()["error"]["code"] == "invalid_request"
        for api, operation in ((canonical, expected), (generated, actual)):
            schema = operation["responses"]["422"]["content"]["application/json"][
                "schema"
            ]
            validate(api, schema, rejected.json())


@pytest.mark.parametrize(
    ("name", "fields"),
    [
        ("patchConversation", {}),
        (
            "createBranch",
            {"mode": "after_revision", "source_revision_id": str(uuid7())},
        ),
        ("submitMessage", {"content": {"format": "text/v1", "text": "Synthetic"}}),
    ],
)
@pytest.mark.asyncio
async def test_lexical_version_remains_stricter_than_json_schema(
    name, fields, canonical, generated, monkeypatch
):
    path, method, operation = operations(canonical)[name]
    _, _, live = operations(generated)[name]
    raw = json.dumps(fields | {"expected_conversation_version": 1.0})
    assert '"expected_conversation_version": 1.0' in raw
    for api, spec in ((canonical, operation), (generated, live)):
        schema = spec["requestBody"]["content"]["application/json"]["schema"]
        validate(api, schema, json.loads(raw))

    actor = AsyncMock()
    monkeypatch.setattr(AuthService, "authenticate", actor)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=offline_app()),
        base_url="http://127.0.0.1:8000",
    ) as client:
        rejected = await client.request(
            method,
            path.format(id=uuid7()),
            content=raw,
            headers={
                "Authorization": "Bearer synthetic",
                "Idempotency-Key": "synthetic-version",
                "Content-Type": "application/json",
            },
        )
    actor.assert_awaited_once()
    assert rejected.status_code == 422
    assert rejected.json()["error"]["code"] == "invalid_request"
    error = operation["responses"]["422"]["content"]["application/json"]["schema"]
    validate(canonical, error, rejected.json())


@pytest.mark.parametrize("active_run_id", [None, str(uuid7())])
def test_discovery_detail_and_summary_stay_distinct(
    active_run_id, canonical, generated
):
    path = "/api/v1/conversations/{id}"
    payload = {
        "conversation_id": str(uuid7()),
        "project_id": None,
        "conversation_version": 1,
        "title": "Synthetic conversation",
        "status": "active",
        "updated_at": "2026-12-14T00:00:00Z",
    }
    for api in (canonical, generated):
        summary = {"$ref": "#/components/schemas/Conversation"}
        detail = api["paths"][path]["get"]["responses"]["200"]["content"][
            "application/json"
        ]["schema"]
        full = payload | {"active_run_id": active_run_id}
        validate(api, detail, full)
        validate(api, summary, payload)
        for schema, candidate in (
            (detail, payload),
            (detail, full | {"active_run_id": "bad"}),
            (detail, full | {"extra": True}),
            (summary, full),
        ):
            with pytest.raises(ValidationError):
                validate(api, schema, candidate)


def test_operation_recovery_contract_variants_are_closed(canonical, generated):
    fixtures = CONTRACTS / "fixtures"
    legacy = json.loads((fixtures / "operation-known.json").read_text())
    project = json.loads((fixtures / "operation-project-known.json").read_text())
    for api in (canonical, generated):
        schema = operations(api)["lookupOperation"][2]["responses"]["200"]["content"][
            "application/json"
        ]["schema"]
        validate(api, schema, legacy)
        validate(api, schema, project)
        for invalid in (
            {key: value for key, value in project.items() if key != "project_id"},
            project | {"project_id": None},
            project | {"status": "completed"},
            project | {"run_id": legacy["run_id"]},
            project | {"conversation_id": legacy["conversation_id"]},
            legacy | {"project_id": None},
            legacy | {"project_id": project["project_id"]},
            legacy | {"prompt": "Synthetic prompt"},
        ):
            with pytest.raises(ValidationError):
                validate(api, schema, invalid)
