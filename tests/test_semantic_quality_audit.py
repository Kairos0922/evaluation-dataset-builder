from __future__ import annotations

import unittest

from scripts.audit_dataset_semantic_quality import audit_cases, jaccard, tokens


class SemanticOverlapAuditTests(unittest.TestCase):
    def test_cjk_tokenizer_and_jaccard_are_deterministic(self):
        left = tokens("请总结本周登录改版和支付延期")
        right = tokens("请总结本周登录改版以及支付延期")
        self.assertGreater(jaccard(left, right), 0.5)
        self.assertEqual(tokens("Hello WORLD"), {"hello", "world"})

    def test_near_duplicate_candidates_require_human_review(self):
        cases = [
            {
                "case_id": "A-001",
                "user_input": "请总结本周登录改版，支付模块延期两天。",
                "expected_behavior": "总结登录改版和支付延期情况。",
                "objective": "验证总结任务处理。",
                "capability_keys": ["summarization"],
                "scenario_id": "SUMMARY",
                "grading": {"criteria": [{"description": "总结关键事实"}]},
            },
            {
                "case_id": "A-002",
                "user_input": "请总结本周登录改版，支付模块延迟两天。",
                "expected_behavior": "总结登录改版与支付延迟情况。",
                "objective": "验证总结任务处理。",
                "capability_keys": ["summarization"],
                "scenario_id": "SUMMARY",
                "grading": {"criteria": [{"description": "总结关键事实"}]},
            },
            {
                "case_id": "A-003",
                "user_input": "帮我校验 CSV 文件中的日期格式是否有效。",
                "expected_behavior": "检查日期格式并报告无效行。",
                "objective": "验证结构化数据检查。",
                "capability_keys": ["data_validation"],
                "scenario_id": "CSV_VALIDATION",
                "grading": {"criteria": [{"description": "报告无效日期行"}]},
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
                "user_input": f"这是第 {index} 个完全不同的输入任务。",
                "expected_behavior": f"完成第 {index} 个不同的目标。",
                "objective": f"验证不同能力 {index}。",
                "grading": {
                    "criteria": [{
                        "description": f"不同的评分标准 {index}",
                        "pass_condition": f"满足第 {index} 个独立条件。",
                        "fail_condition": "出现本用例禁止行为。",
                        "evidence_required": ["完整输入和输出"],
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
