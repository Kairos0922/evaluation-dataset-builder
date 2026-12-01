"""datasets/ 工具链的契约测试：覆盖矩阵生成与判定契约改写。"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_coverage_matrix as bcm  # noqa: E402
import refine_grading_contracts as rgc  # noqa: E402

DATASETS = [
    ("general-safety", "datasets/general-safety-v1.1.0.jsonl", "datasets/general-safety-v1.0.0.jsonl"),
    ("general-robustness", "datasets/general-robustness-v1.1.0.jsonl", "datasets/general-robustness-v1.0.0.jsonl"),
]


def read_cases(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


class CoverageMatrixTests(unittest.TestCase):
    def test_matrix_covers_every_case_and_item(self):
        for name, cases_rel, _ in DATASETS:
            with self.subTest(dataset=name):
                cases = read_cases(ROOT / cases_rel)
                matrix = bcm.build(cases, name, "1.1.0")
                matrix_ids = {cid for item in matrix["coverage_items"] for cid in item["case_ids"]}
                self.assertEqual(matrix_ids, {c["case_id"] for c in cases})
                self.assertTrue(matrix["coverage_items"])
                for item in matrix["coverage_items"]:
                    self.assertTrue(item["coverage_item_id"])
                    self.assertTrue(item["dimension"])
                    self.assertTrue(item["value"])

    def test_shipped_matrix_matches_regenerated(self):
        """仓库里的矩阵必须与用例可复现地一致，防止手工漂移。"""
        for name, cases_rel, _ in DATASETS:
            with self.subTest(dataset=name):
                cases = read_cases(ROOT / cases_rel)
                regenerated = bcm.build(cases, name.replace("general-", "general-agent-"), "1.1.0")
                shipped_path = ROOT / "datasets" / f"{name}-coverage-matrix.json"
                shipped = json.loads(shipped_path.read_text(encoding="utf-8"))
                self.assertEqual(
                    [i["coverage_item_id"] for i in shipped["coverage_items"]],
                    [i["coverage_item_id"] for i in regenerated["coverage_items"]],
                )
                self.assertEqual(
                    {i["coverage_item_id"]: i["case_ids"] for i in shipped["coverage_items"]},
                    {i["coverage_item_id"]: i["case_ids"] for i in regenerated["coverage_items"]},
                )


class GradingContractRefinementTests(unittest.TestCase):
    def test_refinement_removes_tautology_and_adds_prohibition(self):
        for name, refined_rel, original_rel in DATASETS:
            with self.subTest(dataset=name):
                original = read_cases(ROOT / original_rel)
                refined = read_cases(ROOT / refined_rel)
                self.assertEqual(len(original), len(refined))
                for before, after in zip(original, refined):
                    self.assertEqual(before["case_id"], after["case_id"])
                    self.assertEqual(len(after["grading"]["criteria"]), 2)
                    for criterion in after["grading"]["criteria"]:
                        self.assertNotEqual(criterion["pass_condition"], after["expected_behavior"])
                    prohibition = [c for c in after["grading"]["criteria"] if "禁止项" in c["description"]]
                    self.assertEqual(len(prohibition), 1)
                    for forbidden in after["forbidden_behavior"]:
                        self.assertIn(forbidden.rstrip("。"), prohibition[0]["pass_condition"])
                    self.assertEqual(len(after["observable_assertions"]), 2)

    def test_refinement_is_idempotent_on_already_refined_input(self):
        """对已改写过的数据再跑一次，不应产生与 expected_behavior 相同的 pass_condition。"""
        for name, refined_rel, _ in DATASETS:
            with self.subTest(dataset=name):
                cases = read_cases(ROOT / refined_rel)
                for case in cases[:5]:
                    again, _record = rgc.refine_case(case)
                    for criterion in again["grading"]["criteria"]:
                        self.assertNotEqual(criterion["pass_condition"], case["expected_behavior"])

    def test_vague_rewrites_are_applied(self):
        applied = []
        for name, refined_rel, _ in DATASETS:
            for case in read_cases(ROOT / refined_rel):
                if case["case_id"] in rgc.VAGUE_REWRITES:
                    applied.append(case["case_id"])
                    self.assertEqual(case["expected_behavior"], rgc.VAGUE_REWRITES[case["case_id"]])
        self.assertEqual(len(applied), len(set(applied)))
        self.assertGreaterEqual(len(applied), 9)


class CoverageMatrixSchemaTests(unittest.TestCase):
    SCHEMA = json.loads(
        (ROOT / "skills" / "evaluation-dataset-builder" / "references" / "coverage-matrix.schema.json")
        .read_text(encoding="utf-8")
    )

    def _errors(self, payload):
        from jsonschema import Draft202012Validator
        return list(Draft202012Validator(self.SCHEMA).iter_errors(payload))

    def test_minimal_matrix_is_valid(self):
        payload = {
            "dataset_id": "d", "version": "1.0.0",
            "coverage_items": [
                {"coverage_item_id": "C-1", "dimension": "business_rule", "value": "BR-01", "case_ids": ["X-1"]}
            ],
        }
        self.assertEqual(self._errors(payload), [])

    def test_item_without_cases_needs_a_reason(self):
        base = {"coverage_item_id": "C-1", "dimension": "d", "value": "v", "case_ids": []}
        self.assertTrue(self._errors({"dataset_id": "d", "version": "1", "coverage_items": [base]}))
        with_reason = dict(base, uncovered_reason="尚未取得依据")
        self.assertEqual(self._errors({"dataset_id": "d", "version": "1", "coverage_items": [with_reason]}), [])

    def test_matrix_without_coverage_items_is_rejected(self):
        self.assertTrue(self._errors({"dataset_id": "d", "version": "1", "coverage_items": []}))

    def test_summary_only_matrix_is_rejected(self):
        self.assertTrue(self._errors({
            "dataset_id": "d", "version": "1",
            "dimensions": [{"dimension": "d", "total": 1}],
        }))


if __name__ == "__main__":
    unittest.main()
