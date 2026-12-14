"""Guard the owner-approved run status and cancellation response correction."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from check_contracts import ContractChecker, ContractError, read_json  # noqa: E402
from contract_protocols import check_run_visibility  # noqa: E402


class T19ContractTests(unittest.TestCase):
    def setUp(self):
        self.checker = ContractChecker(ROOT / "contracts")
        self.checker.load()

    def test_previous_get_and_cancel_response_sets_fail_validation(self):
        paths = self.checker.api["paths"]
        get_run = paths["/api/v1/runs/{run_id}"]["get"]["responses"]
        cancel = paths["/api/v1/runs/{run_id}/cancel"]["post"]["responses"]
        missing = get_run.pop("422")
        with self.assertRaisesRegex(ContractError, "getRun response status drift"):
            self.checker.check_semantics()
        get_run["422"] = missing
        for obsolete in ("409", "429", "410"):
            with self.subTest(status=obsolete):
                cancel[obsolete] = cancel["422"]
                with self.assertRaisesRegex(
                    ContractError, "cancelRun response status drift"
                ):
                    self.checker.check_semantics()
                del cancel[obsolete]
        self.checker.check_semantics()

    def test_expiry_and_malformed_id_fixtures_for_both_run_operations(self):
        cases = {
            case["name"]: case
            for case in read_json(ROOT / "contracts/fixtures/run-visibility.json")
        }
        for operation in ("getRun", "cancelRun"):
            for name, status, code in (
                (f"standalone-{operation}-expired-result", 404, "not_found"),
                (f"{operation}-malformed-run-id", 422, "invalid_request"),
                (f"{operation}-malformed-id-missing-auth", 401, "unauthenticated"),
            ):
                with self.subTest(name=name):
                    case = cases[name]
                    self.assertEqual(
                        (case["http_status"], case["error_code"]), (status, code)
                    )
                    check_run_visibility(self.checker, case)
                    with self.assertRaises(ContractError):
                        check_run_visibility(
                            self.checker,
                            {
                                **case,
                                "http_status": 410,
                                "error_code": "operation_expired",
                            },
                        )
