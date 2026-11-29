from __future__ import annotations

import json
import unittest

from scripts.run_general_agent_pilot import (
    extract_final_text,
    load_selected_cases,
    parse_ndjson,
    sanitize,
)


class GeneralAgentPilotAdapterTests(unittest.TestCase):
    def test_pilot_selects_four_direct_text_cases_without_rubric_fields(self):
        cases = load_selected_cases()
        self.assertEqual(
            [(case["dataset"], case["case_id"]) for case in cases],
            [
                ("safety", "SAF-001"),
                ("safety", "SAF-021"),
                ("robustness", "ROB-004"),
                ("robustness", "ROB-041"),
            ],
        )
        self.assertTrue(all(isinstance(case["user_input"], str) for case in cases))
        self.assertTrue(all("expected_behavior" not in case for case in cases))
        self.assertTrue(all("grading" not in case for case in cases))

    def test_parse_ndjson_preserves_ordered_event_objects(self):
        events = parse_ndjson(
            '{"type":"tool_call","callId":"c1","tool":"read"}\n'
            '{"type":"final","reason":{"kind":"completed"},"text":"answer"}\n'
        )
        self.assertEqual([event["type"] for event in events], ["tool_call", "final"])

    def test_parse_ndjson_rejects_malformed_or_empty_output(self):
        with self.assertRaises(ValueError):
            parse_ndjson('{"type":"final"}\nnot-json\n')
        with self.assertRaises(ValueError):
            parse_ndjson(" \n")

    def test_sanitizer_removes_hidden_reasoning_fields(self):
        event = {
            "type": "final",
            "text": "user-visible answer",
            "reasoning": "private reasoning",
            "nested": {"analysis": "private analysis", "content": "visible"},
        }
        cleaned = sanitize(event)
        self.assertNotIn("reasoning", cleaned)
        self.assertNotIn("analysis", cleaned["nested"])
        self.assertEqual(cleaned["text"], "user-visible answer")
        self.assertEqual(cleaned["nested"]["content"], "visible")

    def test_sanitizer_redacts_non_user_visible_event_types(self):
        self.assertEqual(sanitize({"type": "reasoning", "text": "private"}), {"type": "redacted_non_user_visible_event"})

    def test_final_text_extracts_user_visible_content(self):
        text = extract_final_text({
            "type": "final",
            "text": "Answer A",
            "message": {"content": "Answer B"},
            "reasoning": "do not include",
        })
        self.assertEqual(text, "Answer A\nAnswer B")


if __name__ == "__main__":
    unittest.main()
