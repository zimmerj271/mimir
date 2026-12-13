"""Guard the owner-approved run subscription response correction."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from check_contracts import ContractChecker, ContractError, read_json  # noqa: E402
from contract_protocols import check_run_visibility  # noqa: E402


class T18ContractTests(unittest.TestCase):
    def setUp(self):
        self.checker = ContractChecker(ROOT / "contracts")
        self.checker.load()

    def test_previous_subscription_statuses_fail_semantic_validation(self):
        responses = self.checker.api["paths"]["/api/v1/runs/{run_id}/events"]["get"][
            "responses"
        ]
        responses["410"] = responses.pop("422")
        with self.assertRaisesRegex(
            ContractError, "subscription response status drift"
        ):
            self.checker.check_semantics()

    def test_expiry_and_authentication_precedence_match_fixtures(self):
        fixtures = read_json(ROOT / "contracts/fixtures/run-visibility.json")
        cases = {
            value["name"]: value
            for value in fixtures
            if value["operation"] == "subscribeRun"
        }
        for name, status, code in (
            ("standalone-subscribeRun-expired-result", 404, "not_found"),
            ("subscribeRun-malformed-run-id", 422, "invalid_request"),
            ("subscribeRun-malformed-id-missing-auth", 401, "unauthenticated"),
        ):
            with self.subTest(name=name):
                case = cases[name]
                self.assertEqual(
                    (case["http_status"], case["error_code"]), (status, code)
                )
                check_run_visibility(self.checker, case)
                with self.assertRaises(ContractError):
                    check_run_visibility(self.checker, {**case, "http_status": 410})

    def test_existing_operation_and_replay_expiry_responses_remain(self):
        paths = self.checker.api["paths"]
        for path, method in (
            ("/api/v1/operations/{operation_type}/{idempotency_key}", "get"),
            ("/api/v1/conversations/{id}/messages", "post"),
            ("/api/v1/conversations/{id}/branches", "post"),
            ("/api/v1/conversations", "post"),
            ("/api/v1/projects", "post"),
        ):
            with self.subTest(path=path):
                self.assertIn("410", paths[path][method]["responses"])
        self.assertEqual(self.checker.errors["codes"]["operation_expired"], 410)
