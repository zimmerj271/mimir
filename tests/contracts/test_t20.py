"""Guard the scoped T20 development contract corrections."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from check_contracts import ContractChecker, ContractError  # noqa: E402

# This table is scoped to operations corrected in T20.
STATUSES = {
    "login": "201 400 401 403 422 503",
    "getSession": "200 400 401 403 503",
    "logout": "204 400 401 403 503",
    "patchMe": "200 400 401 403 404 422 503",
    "createProject": "201 400 401 403 404 409 410 422 503",
    "getProject": "200 400 401 403 404 422 503",
    "patchProject": "200 400 401 403 404 422 503",
    "createConversation": "201 400 401 403 404 409 410 422 503",
    "getConversation": "200 400 401 403 404 422 503",
    "patchConversation": "200 400 401 403 404 409 422 503",
    "submitMessage": "201 400 401 403 404 409 410 413 422 503",
    "createBranch": "201 400 401 403 404 409 410 422 503",
}


class T20ContractTests(unittest.TestCase):
    def setUp(self):
        self.checker = ContractChecker(ROOT / "contracts")
        self.checker.load()

    def test_corrected_operation_response_sets(self):
        operations = self.checker.operations()
        for name, statuses in STATUSES.items():
            with self.subTest(operation=name):
                method, path = operations[name]
                route = self.checker.api["paths"][path][method]
                self.assertEqual(set(route["responses"]), set(statuses.split()))
                for code, response in route["responses"].items():
                    if int(code) >= 400:
                        self.assertEqual(
                            response["content"]["application/json"]["schema"]["$ref"],
                            "#/components/schemas/Error",
                        )
        self.assertEqual(self.checker.errors["codes"]["rate_limited"], 429)
        self.assertEqual(
            {
                name
                for name, (method, path) in operations.items()
                if "429" in self.checker.api["paths"][path][method]["responses"]
            },
            {"deleteProject", "deleteConversation", "submitStandalone"},
        )

    def test_profile_nul_exclusion_is_request_local_and_byte_policy_preserved(self):
        ref = "#/components/schemas/UserPatch"
        for payload in (
            {},
            {"display_name": None},
            {"display_name": "Synthetic é 世界 😀"},
        ):
            self.checker.validate(payload, ref)
        with self.assertRaises(ContractError):
            self.checker.validate({"display_name": "Synthetic\x00profile"}, ref)
        patch = self.checker.pointer(self.checker.api, ref)
        text = patch["properties"]["display_name"]["oneOf"][0]
        self.assertEqual(text["maxLength"], 1_048_576)
        self.assertIn("at most 1,048,576 encoded bytes", text["description"])
        self.assertNotIn("pattern", text)
        # Schema counts characters. The HTTP producer checks UTF-8 bytes.
        self.checker.validate({"display_name": "é" * 524_289}, ref)
        user = self.checker.pointer(self.checker.api, "#/components/schemas/User")
        self.assertEqual(user["properties"]["display_name"]["oneOf"][0], text)
        self.assertNotIn("pattern", user["properties"]["display_name"])
