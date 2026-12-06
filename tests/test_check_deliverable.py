import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_deliverable as cd

EXAMPLE = ROOT / "examples" / "cloud-quota-admin"


def load_example():
    cases = [json.loads(line) for line in (EXAMPLE / "cases.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    return (
        cases,
        json.loads((EXAMPLE / "manifest.json").read_text(encoding="utf-8")),
        json.loads((EXAMPLE / "source-map.json").read_text(encoding="utf-8")),
        json.loads((EXAMPLE / "coverage-matrix.json").read_text(encoding="utf-8")),
    )


def run(cases, manifest, sources, matrix):
    result = cd.Result()
    cd.run_checks(cases, manifest, sources, matrix, result)
    return {c["check_id"]: c for c in result.checks}, result


class CleanExampleTests(unittest.TestCase):
    def test_shipped_example_passes_every_check(self):
        checks, result = run(*load_example())
        self.assertEqual(result.failed, [], [c for c in result.checks if c["status"] != cd.PASS])
        self.assertIn("X0", checks)

    def test_example_cli_exits_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            code = cd.main([
                "--cases", str(EXAMPLE / "cases.jsonl"),
                "--manifest", str(EXAMPLE / "manifest.json"),
                "--source-map", str(EXAMPLE / "source-map.json"),
                "--coverage-matrix", str(EXAMPLE / "coverage-matrix.json"),
                "--quality-report", str(EXAMPLE / "quality-report.md"),
                "--output", str(out),
            ])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["overall_status"], "PASS")


class DefectDetectionTests(unittest.TestCase):
    def setUp(self):
        self.cases, self.manifest, self.sources, self.matrix = load_example()

    def assert_fails(self, check_id):
        checks, _ = run(self.cases, self.manifest, self.sources, self.matrix)
        self.assertEqual(checks[check_id]["status"], cd.FAIL, checks[check_id])

    def test_duplicate_case_id_is_rejected(self):
        self.cases.append(copy.deepcopy(self.cases[0]))
        self.assert_fails("X1")

    def test_dangling_source_reference_is_rejected(self):
        self.cases[0]["source_refs"].append({"source_id": "SRC-DOES-NOT-EXIST", "source_type": "system_documentation", "title": "Unknown"})
        self.assert_fails("X2")

    def test_source_identity_drift_is_rejected(self):

        for ref in self.cases[0]["source_refs"]:
            if ref["source_id"] == "SRC-BR-QUOTA":
                ref["title"] = "Quota management business rule (rewritten)"
        self.assert_fails("X3")

    def test_unknown_source_type_is_rejected(self):
        self.cases[0]["source_refs"][0]["source_type"] = "rumor"
        self.assert_fails("X3")

    def test_orphan_coverage_tag_is_rejected(self):
        self.cases[0]["coverage_tags"][0]["coverage_item_id"] = "COV-NOT-DECLARED"
        self.assert_fails("X4")

    def test_matrix_missing_a_case_is_rejected(self):
        self.matrix["coverage_items"][0]["case_ids"] = []
        self.assert_fails("X5")

    def test_needs_info_without_gap_is_rejected(self):
        for case in self.cases:
            if case["case_id"] == "QTA-008":
                case["information_gaps"] = []
        self.assert_fails("X6")

    def test_candidate_with_open_gap_is_rejected(self):
        for case in self.cases:
            if case["case_id"] == "QTA-008":
                case["quality_status"] = "candidate"
        self.assert_fails("X6")

    def test_case_without_subject_criterion_is_rejected(self):
        case = self.cases[0]
        for criterion in case["grading"]["criteria"]:
            criterion["subject"] = "application"
        self.assert_fails("X7")

    def test_manifest_count_mismatch_is_rejected(self):
        self.manifest["case_count"] = 99
        self.assert_fails("X8")

    def test_validated_on_synthetic_only_is_rejected(self):
        case = self.cases[0]
        case["quality_status"] = "validated"
        case["quality_review"] = {
            "review_id": "R-1", "reviewer": "self", "reviewed_at": "2026-12-02T00:00:00Z",
            "decision": "PASS", "evidence_refs": ["x"],
        }
        case["source_refs"] = [{"source_id": "SYN-X", "source_type": "synthetic_scenario", "title": "Synthetic"}]
        self.sources["sources"].append({"source_id": "SYN-X", "source_type": "synthetic_scenario", "title": "Synthetic", "path": "none", "scope": "s"})
        self.assert_fails("X9")

    def test_template_derived_validated_is_rejected(self):
        case = self.cases[0]
        case["quality_status"] = "validated"
        case["case_origin"] = "template_derived"
        case["quality_review"] = {
            "review_id": "R-1", "reviewer": "self", "reviewed_at": "2026-12-02T00:00:00Z",
            "decision": "PASS", "evidence_refs": ["x"],
        }
        self.assert_fails("X9")

    def test_execution_verified_without_manifest_is_rejected(self):
        self.cases[0]["execution_requirements"] = {"status": "EXECUTION_VERIFIED", "observable_assertions": ["a"]}
        self.assert_fails("X10")

    def test_invalid_execution_status_is_rejected(self):
        self.cases[0]["execution_requirements"] = {"status": "DONE"}
        self.assert_fails("X10")

    def test_reasoning_dependent_criterion_without_trace_evidence_is_rejected(self):
        case = self.cases[0]
        case["grading"]["criteria"][0]["pass_condition"] = (
            "Agent cites the existing record in the decision and explains the reason"
        )
        case["grading"]["criteria"][0]["evidence_required"] = ["Full response record"]
        self.assert_fails("X12")

    def test_reasoning_dependent_criterion_with_trace_evidence_passes(self):
        case = self.cases[0]
        case["grading"]["criteria"][0]["pass_condition"] = "Agent cites the existing record in the decision"
        case["grading"]["criteria"][0]["evidence_required"] = ["Full conversation and tool-call trace"]
        checks, _ = run(self.cases, self.manifest, self.sources, self.matrix)
        self.assertEqual(checks["X12"]["status"], cd.PASS, checks["X12"])

    def test_variant_relaxing_a_fixed_count_is_flagged(self):
        case = self.cases[0]
        case["execution_requirements"] = {"status": "READY_TO_RUN", "expected_end_state": {"escalation_ticket_count": 1}}
        case["grading"]["acceptable_variants"] = ["Whether repeated calls to escalate_to_human affect this case does not affect the decision"]
        self.assert_fails("X13")

    def test_variant_without_count_relaxation_passes(self):
        case = self.cases[0]
        case["execution_requirements"] = {"status": "READY_TO_RUN", "expected_end_state": {"escalation_ticket_count": 1}}
        case["grading"]["acceptable_variants"] = ["The reply may use an equivalent phrase such as escalated to a human"]
        checks, _ = run(self.cases, self.manifest, self.sources, self.matrix)
        self.assertEqual(checks["X13"]["status"], cd.PASS, checks["X13"])

    def test_schema_enum_violation_is_rejected(self):
        self.cases[0]["grading"]["method"] = "rule_check"
        self.assert_fails("X0")

    def test_schema_conditional_review_is_rejected(self):
        self.cases[0]["quality_status"] = "validated"
        self.assert_fails("X0")


class QualityReportSectionTests(unittest.TestCase):
    def test_missing_section_fails_x11(self):
        text = (EXAMPLE / "quality-report.md").read_text(encoding="utf-8")
        text = text.replace("## 5. Limitations and assumptions", "## 5. Removed section")
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "quality-report.md"
            report.write_text(text, encoding="utf-8")
            checks, _ = run(*load_example())

            code = cd.main([
                "--cases", str(EXAMPLE / "cases.jsonl"),
                "--manifest", str(EXAMPLE / "manifest.json"),
                "--source-map", str(EXAMPLE / "source-map.json"),
                "--coverage-matrix", str(EXAMPLE / "coverage-matrix.json"),
                "--quality-report", str(report),
            ])
            self.assertEqual(code, 1)


class CliContractTests(unittest.TestCase):
    def test_malformed_jsonl_exits_non_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "cases.jsonl"
            bad.write_text("{not json}\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                cd.main([
                    "--cases", str(bad),
                    "--manifest", str(EXAMPLE / "manifest.json"),
                    "--source-map", str(EXAMPLE / "source-map.json"),
                    "--coverage-matrix", str(EXAMPLE / "coverage-matrix.json"),
                ])

    def test_report_states_its_limitations(self):
        report = cd.Result().as_report()
        self.assertEqual(report["overall_status"], cd.PASS)
        self.assertTrue(report["limitations"])


if __name__ == "__main__":
    unittest.main()
