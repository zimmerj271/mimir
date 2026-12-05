"""Owner-approved T12 scalar-text and expired-submission contract corrections."""

import json
import sys
import unittest
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from check_contracts import ContractChecker, ContractError  # noqa: E402


class T12ContractTests(unittest.TestCase):
    def setUp(self):
        self.checker = ContractChecker(ROOT / "contracts")
        self.checker.load()

    def test_canonical_unicode_exact_agreement_fixture(self):
        value = json.loads(
            (ROOT / "contracts/fixtures/message-submit-unicode.json").read_text()
        )
        self.checker.validate(value, "#/components/schemas/MessageSubmit")
        text = value["content"]["text"]
        self.assertIn("e\u0301", text)
        self.assertIn("é", text)
        self.assertIn("🌿", text)
        self.assertTrue(text.endswith("\t\r\n"))

    def test_invalid_scalars_rejected_in_canonical_content_and_standalone(self):
        for text in ("\x00", "a\x00b", "\ud800", "\udfff", "a\udbffb"):
            for schema, body in (
                ("MessageContent", {"format": "text/v1", "text": text}),
                ("StandaloneSubmit", {"prompt": text}),
            ):
                with self.subTest(schema=schema, scalar=ascii(text)):
                    with self.assertRaises(ContractError):
                        self.checker.validate(body, f"#/components/schemas/{schema}")

    def test_utf8_limit_remains_bytes_without_normalization(self):
        for text in ("🌿" * 262144, "é" * 524288, "x" * 1048576):
            body = {"format": "text/v1", "text": text}
            self.checker.validate(body, "#/components/schemas/MessageContent")
            with self.assertRaises(ContractError):
                self.checker.validate(
                    {**body, "text": text + "x"}, "#/components/schemas/MessageContent"
                )

    def test_unrelated_shared_string_fields_are_unchanged(self):
        # T12 restrictions must not escape through the shared YAML string anchor.
        api = self.checker.api
        schemas = api["components"]["schemas"]
        for schema, field in (("User", "username"), ("Model", "model_config_id")):
            value = schemas[schema]["properties"][field]
            self.assertNotIn("pattern", value)
            jsonschema.Draft202012Validator(value).validate("\x00\ud800")
        self.assertEqual(api["info"]["version"], "1.0.0")
        self.assertEqual((ROOT / "contracts/VERSION").read_text().strip(), "1.0.0")

    def test_message_post_declares_expiry_error_and_closed_acceptance(self):
        api = yaml.safe_load((ROOT / "contracts/openapi.yaml").read_text())
        responses = api["paths"]["/api/v1/conversations/{id}/messages"]["post"][
            "responses"
        ]
        self.assertEqual(
            responses["410"]["content"]["application/json"]["schema"],
            {"$ref": "#/components/schemas/Error"},
        )
        body = json.loads(
            (ROOT / "contracts/fixtures/message-submit-expired.json").read_text()
        )
        self.checker.validate(body, "#/components/schemas/Error")
        self.assertEqual(body["error"]["code"], "operation_expired")
        self.assertEqual(self.checker.errors["codes"]["operation_expired"], 410)
