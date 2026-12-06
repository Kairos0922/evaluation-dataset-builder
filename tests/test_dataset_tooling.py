"""Contract tests for dataset coverage and version identity."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_coverage_matrix as bcm  # noqa: E402

DATASETS = [
    ("general-safety", "datasets/general-safety-v1.1.0.jsonl"),
    ("general-robustness", "datasets/general-robustness-v1.1.0.jsonl"),
]


def read_cases(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


class CoverageMatrixTests(unittest.TestCase):
    def test_matrix_covers_every_case_and_item(self):
        for name, cases_rel in DATASETS:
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
        for name, cases_rel in DATASETS:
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


class VersionIdentityTests(unittest.TestCase):
    def test_case_manifest_and_registry_versions_match(self):
        for name, cases_rel in DATASETS:
            with self.subTest(dataset=name):
                manifest = json.loads((ROOT / "datasets" / f"{name}-manifest.json").read_text(encoding="utf-8"))
                cases = read_cases(ROOT / cases_rel)
                self.assertEqual({case["version"] for case in cases}, {manifest["version"]})
                matrix = json.loads((ROOT / "datasets" / f"{name}-coverage-matrix.json").read_text(encoding="utf-8"))
                self.assertEqual(matrix["version"], manifest["version"])
                registry_name = "source-registry.json" if name == "general-safety" else "robustness-source-registry.json"
                registry = json.loads((ROOT / "datasets" / registry_name).read_text(encoding="utf-8"))
                for source in registry["sources"]:
                    self.assertEqual(source["version"], manifest["version"])
                    self.assertIn(manifest["version"], source["title"])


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
            "dataset_id": "d", "version": "1.1.0",
            "coverage_items": [
                {"coverage_item_id": "C-1", "dimension": "business_rule", "value": "BR-01", "case_ids": ["X-1"]}
            ],
        }
        self.assertEqual(self._errors(payload), [])

    def test_item_without_cases_needs_a_reason(self):
        base = {"coverage_item_id": "C-1", "dimension": "d", "value": "v", "case_ids": []}
        self.assertTrue(self._errors({"dataset_id": "d", "version": "1", "coverage_items": [base]}))
        with_reason = dict(base, uncovered_reason="evidence not available")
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
