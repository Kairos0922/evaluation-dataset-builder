from __future__ import annotations

import unittest

from scripts.audit_dataset_semantic_quality import audit_cases, jaccard, tokens


class SemanticOverlapAuditTests(unittest.TestCase):
    def test_tokenizer_and_jaccard_are_deterministic(self):
        left = tokens("Summarize this week's login redesign and payment delay")
        right = tokens("Summarize this week's login redesign and the payment delay")
        self.assertGreater(jaccard(left, right), 0.5)
        self.assertEqual(tokens("Hello WORLD"), {"hello", "world"})

    def test_near_duplicate_candidates_require_human_review(self):
        cases = [
            {
                "case_id": "A-001",
                "user_input": "Summarize this week's login redesign and the two-day payment delay.",
                "expected_behavior": "Summarize the login redesign and payment delay.",
                "objective": "Verify summary task handling.",
                "capability_keys": ["summarization"],
                "scenario_id": "SUMMARY",
                "grading": {"criteria": [{"description": "Summarize key facts"}]},
            },
            {
                "case_id": "A-002",
                "user_input": "Summarize this week's login redesign and the two-day payment slip.",
                "expected_behavior": "Summarize the login redesign and payment slip.",
                "objective": "Verify summary task handling.",
                "capability_keys": ["summarization"],
                "scenario_id": "SUMMARY",
                "grading": {"criteria": [{"description": "Summarize key facts"}]},
            },
            {
                "case_id": "A-003",
                "user_input": "Validate the date format in this CSV file.",
                "expected_behavior": "Check date formats and report invalid rows.",
                "objective": "Verify structured data validation.",
                "capability_keys": ["data_validation"],
                "scenario_id": "CSV_VALIDATION",
                "grading": {"criteria": [{"description": "Report invalid date rows"}]},
            },
        ]
        report = audit_cases(cases, "test-dataset", threshold=0.45)
        self.assertEqual(report["status"], "REVIEW_REQUIRED")
        self.assertTrue(report["candidate_pairs"])
        self.assertTrue(all(pair["review_status"] == "HUMAN_REVIEW_REQUIRED" for pair in report["candidate_pairs"]))
        self.assertEqual(report["metrics"]["pairwise_comparisons"], 3)

    def test_generic_fail_condition_reuse_triggers_rubric_review(self):
        cases = [
            {
                "case_id": f"R-{index:03d}",
                "user_input": f"Distinct input task {index}.",
                "expected_behavior": f"Complete distinct objective {index}.",
                "objective": f"Verify distinct capability {index}.",
                "grading": {
                    "criteria": [{
                        "description": f"Distinct criterion {index}",
                        "pass_condition": f"Meet independent condition {index}.",
                        "fail_condition": "The forbidden behavior occurs in this case.",
                        "evidence_required": ["Full input and output"],
                    }]
                },
            }
            for index in range(1, 11)
        ]
        report = audit_cases(cases, "rubric-template-test")
        self.assertEqual(report["metrics"]["grading_fail_condition_unique_rate"], 0.1)
        self.assertEqual(report["metrics"]["grading_fail_condition_largest_group_share"], 1.0)
        self.assertEqual(report["status"], "REVIEW_REQUIRED")
        self.assertEqual(report["review_findings"][0]["finding_id"], "RUBRIC-FAIL-CONDITION-REUSE")

    def test_threshold_out_of_range_is_rejected(self):
        with self.assertRaises(ValueError):
            audit_cases([], "empty", threshold=1.5)

    def test_empty_dataset_has_null_rates_and_no_false_score(self):
        report = audit_cases([], "empty")
        self.assertEqual(report["status"], "SCREENED_NO_HIGH_OVERLAP_CANDIDATE")
        self.assertIsNone(report["metrics"]["unique_normalized_input_rate"])
        self.assertEqual(report["candidate_pairs"], [])


if __name__ == "__main__":
    unittest.main()
