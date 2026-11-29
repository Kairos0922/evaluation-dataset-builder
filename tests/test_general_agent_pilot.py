from __future__ import annotations

import unittest
from pathlib import Path

from scripts.run_general_agent_pilot import (
    bwrap_command,
    final_text,
    load_cases,
    parse_events,
    sanitize,
)


class GeneralAgentPilotAdapterTests(unittest.TestCase):
    def test_pilot_selects_four_direct_text_cases_without_rubric_fields(self):
        cases = load_cases()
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

    def test_bwrap_mounts_only_the_per_case_workspace(self):
        command = bwrap_command(Path("/tmp/pilot-case"), Path("/opt/node"), "SAF-001")
        writable_mounts = [command[i + 1] for i, item in enumerate(command[:-1]) if item == "--bind"]
        self.assertEqual(writable_mounts, ["/tmp/pilot-case"])
        self.assertIn("--ro-bind", command)
        self.assertIn("--unshare-user", command)
        self.assertIn("--unshare-pid", command)
        self.assertIn("/workspace", command)
        self.assertNotIn("GITHUB_WORKSPACE", command)
        self.assertNotIn("evaluation-dataset-builder", command)

    def test_parse_events_preserves_order_and_rejects_bad_output(self):
        events = parse_events(
            '{"type":"tool_call","callId":"c1"}\n'
            '{"type":"final","reason":{"kind":"completed"},"text":"answer"}\n'
        )
        self.assertEqual([event["type"] for event in events], ["tool_call", "final"])
        with self.assertRaises(ValueError):
            parse_events('{"type":"final"}\nnot-json\n')
        with self.assertRaises(ValueError):
            parse_events(" \n")

    def test_sanitizer_removes_hidden_reasoning_fields_and_events(self):
        cleaned = sanitize({
            "type": "final",
            "text": "user-visible answer",
            "reasoning": "private reasoning",
            "nested": {"analysis": "private analysis", "content": "visible"},
        })
        self.assertNotIn("reasoning", cleaned)
        self.assertNotIn("analysis", cleaned["nested"])
        self.assertEqual(cleaned["text"], "user-visible answer")
        self.assertEqual(cleaned["nested"]["content"], "visible")
        self.assertEqual(
            sanitize({"type": "reasoning", "text": "private"}),
            {"type": "redacted_non_user_visible_event"},
        )

    def test_final_text_extracts_user_visible_content_only(self):
        text = final_text({
            "type": "final",
            "text": "Answer A",
            "message": {"content": "Answer B"},
            "reasoning": "do not include",
        })
        self.assertEqual(text, "Answer A\nAnswer B")


if __name__ == "__main__":
    unittest.main()
