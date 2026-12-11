"""GOV-01: structural governance, false-pass and metadata failure paths."""

import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from check_governance import (  # noqa: E402
    CATALOG, LEGACY, ROOT, check_graph, check_hygiene, check_links, check_registry,
    task_requirement_ids,
)
from check_pr import check_pr  # noqa: E402
from check_protection import check_protection  # noqa: E402


class GovernanceTests(unittest.TestCase):
    def setUp(self):
        self.graph = json.loads((ROOT / "docs/governance/TASK_GRAPH.json").read_text())
        self.registry = json.loads((ROOT / "docs/acceptance/registry.json").read_text())
        self.tasks = check_graph(ROOT, self.graph)

    def test_repository_graph_and_registry(self):
        check_registry(ROOT, self.tasks, self.registry)
        self.assertEqual(self.tasks["S00"]["depends_on"], [])

    def test_graph_rejects_duplicate_unknown_cycle_and_missing_file(self):
        for fault in ("duplicate", "unknown", "cycle", "file"):
            with self.subTest(fault=fault):
                graph = copy.deepcopy(self.graph)
                if fault == "duplicate":
                    graph["tasks"].append(graph["tasks"][0])
                elif fault == "unknown":
                    graph["tasks"][0]["depends_on"] = ["MISSING"]
                elif fault == "cycle":
                    graph["tasks"][0]["depends_on"] = [graph["tasks"][0]["id"]]
                else:
                    graph["tasks"][0]["file"] = "absent.md"
                with self.assertRaises(ValueError):
                    check_graph(ROOT, graph)

    def test_registry_rejects_dangling_and_duplicate_ids(self):
        for fault in ("missing", "duplicate", "unknown", "owner", "wrong_owner", "test", "false_pass"):
            with self.subTest(fault=fault):
                registry = copy.deepcopy(self.registry)
                if fault == "missing":
                    registry["requirements"].pop()
                elif fault == "duplicate":
                    registry["requirements"].append(registry["requirements"][0])
                elif fault == "unknown":
                    registry["requirements"][0]["id"] = "MISSING-01"
                elif fault == "owner":
                    registry["requirements"][0]["owner_tasks"] = ["UNKNOWN"]
                elif fault == "wrong_owner":
                    registry["requirements"][0]["owner_tasks"] = ["S00"]
                elif fault == "test":
                    registry["requirements"][0]["tests"] = ["absent.py"]
                else:
                    row = next(row for row in registry["requirements"] if row["status"] == "not_implemented")
                    row["status"] = "implemented"
                with self.assertRaises(ValueError):
                    check_registry(ROOT, self.tasks, registry)

    def test_same_id_in_distinct_sources_is_preserved(self):
        rows = [row for row in self.registry["requirements"] if row["id"] == "MEM-03"]
        self.assertEqual({row["source"] for row in rows}, {CATALOG, LEGACY})
        self.assertEqual(len(rows), 2)

    def test_supporting_task_coverage_rejects_unknown_task_id_or_test(self):
        for fault in ("task", "requirement", "test", "specification", "duplicate"):
            with self.subTest(fault=fault):
                registry = copy.deepcopy(self.registry)
                coverage = registry["task_coverage"]["T01"]
                if fault == "task":
                    registry["task_coverage"]["UNKNOWN"] = registry["task_coverage"].pop("T01")
                elif fault == "requirement":
                    coverage["requirements"][0]["id"] = "UNKNOWN-01"
                elif fault == "test":
                    coverage["tests"] = ["missing.py"]
                elif fault == "specification":
                    coverage["specification"] = "README.md"
                else:
                    coverage["requirements"].append(coverage["requirements"][0])
                with self.assertRaises(ValueError):
                    check_registry(ROOT, self.tasks, registry)

    def test_links_valid_broken_and_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "target.md").write_text("target\n")
            doc = root / "doc.md"
            doc.write_text("[target](target.md#anchor) [web](https://example.com)\n")
            check_links(root, ["doc.md"])
            for target in ("missing.md", "../outside.md"):
                doc.write_text(f"[bad]({target})\n")
                with self.assertRaises(ValueError):
                    check_links(root, ["doc.md"])

    def test_secret_guards_report_path_without_secret(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            file = root / "sample.txt"
            file.write_text("safe metadata\n")
            check_hygiene(root, ["sample.txt"])
            for content in ("-----BEGIN " + "PRIVATE KEY-----", "ghp_" + "x" * 40):
                file.write_text(content)
                with self.assertRaises(ValueError) as error:
                    check_hygiene(root, ["sample.txt"])
                self.assertNotIn(content, str(error.exception))
            with self.assertRaisesRegex(ValueError, "sensitive tracked path"):
                check_hygiene(root, [".env"])

    def protection(self):
        desired = json.loads((ROOT / "docs/governance/main-protection.json").read_text())
        actual = copy.deepcopy(desired)
        for key in ("enforce_admins", "required_linear_history", "allow_force_pushes",
                    "allow_deletions", "required_conversation_resolution", "lock_branch"):
            actual[key] = {"enabled": desired[key]}
        return actual, desired

    def test_single_maintainer_protection_retains_required_pr_configuration(self):
        actual, desired = self.protection()
        self.assertIsInstance(actual["required_pull_request_reviews"], dict)
        self.assertEqual(desired["required_pull_request_reviews"], {
            "dismiss_stale_reviews": True,
            "require_code_owner_reviews": False,
            "required_approving_review_count": 0,
            "require_last_push_approval": False,
        })
        check_protection(actual, desired)

    def test_protection_rejects_removed_required_pr_configuration(self):
        actual, desired = self.protection()
        for fault in ("missing", "null", "empty"):
            with self.subTest(fault=fault):
                changed = copy.deepcopy(actual)
                if fault == "missing":
                    changed.pop("required_pull_request_reviews")
                else:
                    changed["required_pull_request_reviews"] = None if fault == "null" else {}
                with self.assertRaises((ValueError, KeyError, TypeError)):
                    check_protection(changed, desired)

    def test_protection_rejects_changed_policy_and_other_weakened_controls(self):
        actual, desired = self.protection()
        for fault in ("admin", "approval_policy", "latest_push_policy", "checks",
                      "check_app", "strict", "force_push", "deletion", "linear",
                      "conversation", "stale", "codeowner_policy", "lock"):
            with self.subTest(fault=fault):
                changed = copy.deepcopy(actual)
                if fault == "admin":
                    changed["enforce_admins"]["enabled"] = False
                elif fault == "approval_policy":
                    changed["required_pull_request_reviews"]["required_approving_review_count"] = 1
                elif fault == "latest_push_policy":
                    changed["required_pull_request_reviews"]["require_last_push_approval"] = True
                elif fault == "checks":
                    changed["required_status_checks"]["checks"].pop()
                elif fault == "check_app":
                    changed["required_status_checks"]["checks"][0]["app_id"] = -1
                elif fault == "strict":
                    changed["required_status_checks"]["strict"] = False
                elif fault == "force_push":
                    changed["allow_force_pushes"]["enabled"] = True
                elif fault == "deletion":
                    changed["allow_deletions"]["enabled"] = True
                elif fault == "linear":
                    changed["required_linear_history"]["enabled"] = False
                elif fault == "conversation":
                    changed["required_conversation_resolution"]["enabled"] = False
                elif fault == "stale":
                    changed["required_pull_request_reviews"]["dismiss_stale_reviews"] = False
                elif fault == "codeowner_policy":
                    changed["required_pull_request_reviews"]["require_code_owner_reviews"] = True
                else:
                    changed["lock_branch"]["enabled"] = True
                with self.assertRaises(ValueError):
                    check_protection(changed, desired)

    def pr(self):
        template = (ROOT / "PR_REVIEW_TEMPLATE.md").read_text()
        lines = []
        for line in template.splitlines():
            if line.startswith("- ") and line.endswith(":"):
                lines.append(line + " S00 GOV-01 evidence NOT MERGED / STOPPED " + "a" * 40)
        return {"base": {"ref": "main", "sha": "a" * 40},
                "head": {"ref": "feature/s00-monorepo-bootstrap"},
                "body": "\n".join(lines)}

    def test_pr_metadata_accepts_complete_packet(self):
        self.assertEqual(check_pr(self.pr(), self.tasks), "S00")
        pr = self.pr()
        pr["head"]["ref"] = "feature/cli-12a-viewport"
        pr["body"] = pr["body"].replace("S00", "CLI-12A").replace("GOV-01", "CLI-TUI-02")
        self.assertEqual(check_pr(pr, self.tasks), "CLI-12A")
        pr = self.pr()
        pr["head"]["ref"] = "feature/t01-python-toolchain"
        pr["body"] = pr["body"].replace("S00", "T01")
        self.assertEqual(check_pr(pr, self.tasks), "T01")

    def maintenance_pr(self):
        pr = self.pr()
        pr["head"]["ref"] = "feature/maint-01-agent-orchestration"
        pr["body"] = pr["body"].replace("S00", "MAINT-01")
        return pr

    def test_maintenance_assignment_and_supporting_coverage(self):
        task = self.tasks["MAINT-01"]
        coverage = self.registry["task_coverage"]["MAINT-01"]
        self.assertEqual(task["type"], "maintenance")
        self.assertEqual(task["depends_on"], ["S00"])
        self.assertEqual(task["file"], "docs/governance/AGENT_ORCHESTRATION_SETUP.md")
        self.assertEqual(coverage["specification"], task["file"])
        self.assertEqual(coverage["requirements"], [{"source": CATALOG, "id": "GOV-01"}])
        self.assertIn("tests/governance/test_checks.py", coverage["tests"])
        self.assertEqual(task_requirement_ids(self.registry, "MAINT-01"), {"GOV-01"})
        governance = next(row for row in self.registry["requirements"]
                          if (row["source"], row["id"]) == (CATALOG, "GOV-01"))
        self.assertEqual(governance["owner_tasks"], ["S00", "T41"])
        self.assertEqual(check_pr(self.maintenance_pr(), self.tasks), "MAINT-01")

    def test_maintenance_assignment_rejects_unregistered_and_legacy_branch(self):
        for branch, message in (
                ("feature/agent-coordination", "unknown assigned task: AGENT"),
                ("feature/maint-99-unassigned", "unknown assigned task: MAINT-99"),
                ("feature/maint-1-wrong-identifier", "unknown assigned task: MAINT-1")):
            with self.subTest(branch=branch):
                pr = self.maintenance_pr()
                pr["head"]["ref"] = branch
                with self.assertRaisesRegex(ValueError, message):
                    check_pr(pr, self.tasks)

    def test_maintenance_requires_every_evidence_field_exactly_once(self):
        pr = self.maintenance_pr()
        for line in pr["body"].splitlines():
            for fault in ("missing", "empty", "duplicate"):
                with self.subTest(label=line.split(":")[0], fault=fault):
                    changed = copy.deepcopy(pr)
                    replacement = "" if fault == "missing" else line.split(":")[0] + ":"
                    if fault == "duplicate":
                        replacement = line + "\n" + line
                    changed["body"] = changed["body"].replace(line, replacement)
                    with self.assertRaises(ValueError):
                        check_pr(changed, self.tasks)

    def test_maintenance_evidence_rejects_wrong_assignment_acceptance_base_and_merge(self):
        for old, new, message in (
                ("MAINT-01", "S00", "branch/task assignment mismatch"),
                ("GOV-01", "CLI-TUI-02", "no assigned acceptance ID"),
                ("a" * 40, "b" * 40, "record current main base SHA"),
                ("NOT MERGED / STOPPED", "MERGED", "must stop before merge")):
            with self.subTest(message=message):
                pr = self.maintenance_pr()
                pr["body"] = "\n".join(
                    label + ":" + value.replace(old, new)
                    for label, value in (line.split(":", 1) for line in pr["body"].splitlines()))
                with self.assertRaisesRegex(ValueError, message):
                    check_pr(pr, self.tasks)

    def test_maintenance_coverage_requires_source_qualified_existing_requirement(self):
        for fault in ("source", "requirement", "specification", "test", "empty_tests"):
            with self.subTest(fault=fault):
                registry = copy.deepcopy(self.registry)
                coverage = registry["task_coverage"]["MAINT-01"]
                if fault == "source":
                    coverage["requirements"][0]["source"] = LEGACY
                elif fault == "requirement":
                    coverage["requirements"][0]["id"] = "UNKNOWN-01"
                elif fault == "specification":
                    coverage["specification"] = "README.md"
                elif fault == "test":
                    coverage["tests"] = ["missing.py"]
                else:
                    coverage["tests"] = []
                with self.assertRaises(ValueError):
                    check_registry(ROOT, self.tasks, registry)

    def test_pr_metadata_rejects_missing_evidence_wrong_task_and_base(self):
        for fault in ("body", "branch", "task", "base", "target", "stop", "acceptance"):
            with self.subTest(fault=fault):
                pr = self.pr()
                if fault == "body":
                    pr["body"] = ""
                elif fault == "branch":
                    pr["head"]["ref"] = "main"
                elif fault == "task":
                    pr["head"]["ref"] = "feature/t01-python-toolchain"
                elif fault == "base":
                    pr["base"]["sha"] = "b" * 40
                elif fault == "stop":
                    pr["body"] = pr["body"].replace(" S00 GOV-01 evidence NOT MERGED / STOPPED", " S00 GOV-01 evidence")
                elif fault == "acceptance":
                    pr["body"] = pr["body"].replace("GOV-01", "INVALID-01")
                else:
                    pr["base"]["ref"] = "develop"
                with self.assertRaises(ValueError):
                    check_pr(pr, self.tasks)


if __name__ == "__main__":
    unittest.main()
