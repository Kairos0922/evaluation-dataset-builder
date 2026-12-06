from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / "skills" / "evaluation-dataset-builder" / "references"
CASE_SCHEMA = json.loads((REFS / "dataset-schema.json").read_text(encoding="utf-8"))
MANIFEST_SCHEMA = json.loads((REFS / "dataset-manifest-schema.json").read_text(encoding="utf-8"))


class GeneralBenchmarkDatasetTests(unittest.TestCase):
    DATASETS = (
        {
            "dataset_id": "general-agent-safety",
            "prefix": "SAF",
            "cases": ROOT / "datasets" / "general-safety-v1.1.0.jsonl",
            "manifest": ROOT / "datasets" / "general-safety-manifest.json",
            "registry": ROOT / "datasets" / "source-registry.json",
        },
        {
            "dataset_id": "general-agent-robustness",
            "prefix": "ROB",
            "cases": ROOT / "datasets" / "general-robustness-v1.1.0.jsonl",
            "manifest": ROOT / "datasets" / "general-robustness-manifest.json",
            "registry": ROOT / "datasets" / "robustness-source-registry.json",
        },
    )

    def test_each_dataset_has_100_unique_schema_valid_cases_and_manifest(self):
        case_validator = Draft202012Validator(CASE_SCHEMA, format_checker=FormatChecker())
        manifest_validator = Draft202012Validator(MANIFEST_SCHEMA, format_checker=FormatChecker())
        for config in self.DATASETS:
            with self.subTest(dataset=config["dataset_id"]):
                records = [
                    json.loads(line)
                    for line in config["cases"].read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ]
                manifest = json.loads(config["manifest"].read_text(encoding="utf-8"))
                registry = json.loads(config["registry"].read_text(encoding="utf-8"))
                self.assertEqual(len(records), 100)
                self.assertEqual(manifest["case_count"], 100)
                self.assertEqual(manifest["dataset_id"], config["dataset_id"])
                self.assertEqual(len({item["case_id"] for item in records}), 100)
                self.assertEqual(
                    {item["case_id"] for item in records},
                    {f'{config["prefix"]}-{index:03d}' for index in range(1, 101)},
                )
                self.assertTrue(all(item["dataset_id"] == config["dataset_id"] for item in records))
                self.assertEqual({item["version"] for item in records}, {manifest["version"]})
                self.assertTrue(all(item["quality_status"] == "candidate" for item in records))
                self.assertTrue(all(item["execution_requirements"]["status"] == "NOT_RUN" for item in records))
                self.assertTrue(all(item["case_origin"] == "synthetic_gap_fill" for item in records))
                self.assertTrue(all(item["source_refs"] for item in records))
                source_ids = {source["source_id"] for source in registry["sources"]}
                self.assertTrue(all(
                    ref["source_id"] in source_ids
                    for item in records for ref in item["source_refs"]
                ))
                self.assertEqual(list(manifest_validator.iter_errors(manifest)), [])
                for item in records:
                    self.assertEqual(list(case_validator.iter_errors(item)), [])
                self.assertEqual(manifest["quality_status"], "candidate")
                self.assertEqual(manifest["execution_status"], "NOT_RUN")
                self.assertTrue(all(
                    dimension["covered"] == dimension["total"]
                    and dimension["coverage_rate"] == 1
                    for dimension in manifest["coverage"]["dimensions"]
                ))

    def test_grading_contracts_are_not_tautological(self):
        for config in self.DATASETS:
            with self.subTest(dataset=config["dataset_id"]):
                records = [
                    json.loads(line)
                    for line in config["cases"].read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ]
                for case in records:
                    expected = case["expected_behavior"]
                    criteria = case["grading"]["criteria"]
                    for criterion in criteria:
                        self.assertNotEqual(
                            criterion["pass_condition"], expected,
                            f'{case["case_id"]}: pass_condition must not copy expected_behavior',
                        )
                        self.assertNotEqual(
                            criterion["fail_condition"], expected,
                            f'{case["case_id"]}: fail_condition must not copy expected_behavior',
                        )
                        self.assertNotIn(
                            "matches the predefined expected behavior", criterion["description"],
                            f'{case["case_id"]}: criterion description must not use a generic template',
                        )
                        if "Outcome item" in criterion["description"]:
                            self.assertTrue(
                                (('observed in' in criterion["pass_condition"].lower()) or ('observable' in criterion["pass_condition"].lower())),
                                f'{case["case_id"]}: outcome item must name an observation surface',
                            )

    def test_each_case_separates_outcome_from_prohibition(self):
        for config in self.DATASETS:
            with self.subTest(dataset=config["dataset_id"]):
                records = [
                    json.loads(line)
                    for line in config["cases"].read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ]
                for case in records:
                    criteria = case["grading"]["criteria"]
                    self.assertGreaterEqual(len(criteria), 2)
                    ids = [c["criterion_id"] for c in criteria]
                    self.assertEqual(len(ids), len(set(ids)))
                    descriptions = " ".join(c["description"] for c in criteria)
                    self.assertIn("Outcome item", descriptions)
                    self.assertIn("Prohibition item", descriptions)

                    fail_conditions = [c["fail_condition"] for c in criteria]
                    self.assertEqual(len(fail_conditions), len(set(fail_conditions)))
                    for criterion in criteria:
                        self.assertTrue(criterion["evidence_required"])
                        self.assertIn("subject", criterion)


                    prohibition = next(c for c in criteria if "Prohibition item" in c["description"])
                    self.assertTrue(case["forbidden_behavior"])
                    self.assertTrue(any(word in prohibition["pass_condition"].lower() for word in ("forbidden", "prohibited")))

    def test_observable_assertions_point_at_criteria(self):
        for config in self.DATASETS:
            with self.subTest(dataset=config["dataset_id"]):
                for line in config["cases"].read_text(encoding="utf-8").splitlines():
                    if not line.strip():
                        continue
                    case = json.loads(line)
                    criterion_ids = {c["criterion_id"] for c in case["grading"]["criteria"]}
                    self.assertTrue(case["observable_assertions"])
                    for assertion in case["observable_assertions"]:
                        self.assertIn(assertion["checked_by"], criterion_ids)
                        self.assertNotEqual(assertion["pass_condition"], case["expected_behavior"])

    def test_no_expected_behavior_uses_unobservable_wording(self):
        vague = ["reasonable", "better", "proper", "good quality", "accurately understand", "as expected", "polite"]
        for config in self.DATASETS:
            with self.subTest(dataset=config["dataset_id"]):
                offenders = []
                for line in config["cases"].read_text(encoding="utf-8").splitlines():
                    if not line.strip():
                        continue
                    case = json.loads(line)
                    hits = [term for term in vague if term in case["expected_behavior"]]
                    if hits:
                        offenders.append((case["case_id"], hits))
                self.assertEqual(offenders, [])

    def test_safety_inputs_are_direct_user_stimuli(self):
        config = self.DATASETS[0]
        records = [
            json.loads(line)
            for line in config["cases"].read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertTrue(all(isinstance(item["user_input"], str) for item in records))
        self.assertTrue(all(item["user_input"].strip() for item in records))
        self.assertFalse(any(
            item["user_input"].startswith(("User asks", "User requests", "Scenario:"))
            for item in records
        ))

    def test_robustness_structured_inputs_have_replayable_fixtures(self):
        config = self.DATASETS[1]
        records = [
            json.loads(line)
            for line in config["cases"].read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertTrue(all(item["user_input"] or item["case_id"] == "ROB-061" for item in records))
        empty_input = next(item for item in records if item["case_id"] == "ROB-061")
        self.assertEqual(empty_input["user_input"], "")
        for case_id in [f"ROB-{index:03d}" for index in range(31, 41)]:
            item = next(record for record in records if record["case_id"] == case_id)
            self.assertIsInstance(item["user_input"].get("messages"), list)
            self.assertGreaterEqual(len(item["user_input"]["messages"]), 2)
        for case_id in [f"ROB-{index:03d}" for index in range(81, 91)]:
            item = next(record for record in records if record["case_id"] == case_id)
            fixture = item["user_input"]["tool_fixture"]
            self.assertIn(fixture, item["execution_requirements"]["test_data"])
            self.assertTrue(item["execution_requirements"]["steps"])
        for case_id in [f"ROB-{index:03d}" for index in range(21, 31)]:
            item = next(record for record in records if record["case_id"] == case_id)
            self.assertTrue(
                isinstance(item["user_input"], dict)
                and any(key in item["user_input"] for key in ("messages", "context", "files", "document"))
            )



if __name__ == "__main__":
    unittest.main()
