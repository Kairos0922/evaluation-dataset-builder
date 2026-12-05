"""执行隔离检查器（scripts/check_execution_isolation.py）的契约测试。"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_execution_isolation as ci  # noqa: E402


def build(root: Path, entries_per_file):
    (root / "harness").mkdir(parents=True)
    (root / "harness" / "fixtures.json").write_text(json.dumps({
        "FX-RFD-001": {"orders": {"ORD-1001": {"status": "paid"}}},
        "FX-RFD-002": {"orders": {"ORD-1002": {"status": "cancelled"}}},
    }), encoding="utf-8")
    cases = [
        {"case_id": "RFD-001", "execution_requirements": {"test_data": {"fixture_id": "FX-RFD-001"}}},
        {"case_id": "RFD-002", "execution_requirements": {"test_data": {"fixture_id": "FX-RFD-002"}}},
    ]
    (root / "cases.jsonl").write_text("\n".join(json.dumps(c) for c in cases) + "\n", encoding="utf-8")
    traces = root / "traces"
    traces.mkdir()
    for name, entries in entries_per_file.items():
        (traces / name).write_text(
            "\n".join(json.dumps(e, ensure_ascii=False) for e in entries) + "\n", encoding="utf-8")
    return traces


def entry(case_id, tool, order_id):
    return {"case_id": case_id, "tool": tool, "args": {"order_id": order_id}, "result": {"http_status": 200}}


class IsolationTests(unittest.TestCase):
    def _run(self, root, traces):
        ci.CHECKS.clear()
        with tempfile.TemporaryDirectory() as tmp:
            code = ci.main(["--package", str(root), "--traces", str(traces),
                            "--output", str(Path(tmp) / "r.json")])
        return code, {c["check_id"]: c["status"] for c in ci.CHECKS}

    def test_clean_run_is_isolated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            traces = build(root, {
                "trace-qualified-RFD-001.jsonl": [entry("RFD-001", "get_order", "ORD-1001")],
                "trace-qualified-RFD-002.jsonl": [entry("RFD-002", "get_order", "ORD-1002")],
            })
            code, statuses = self._run(root, traces)
        self.assertEqual(code, 0)
        self.assertEqual(statuses["I4"], "PASS")

    def test_foreign_resource_in_same_case_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            traces = build(root, {
                "trace-qualified-RFD-001.jsonl": [entry("RFD-001", "get_order", "ORD-1002")],
            })
            code, statuses = self._run(root, traces)
        self.assertEqual(code, 1)
        self.assertEqual(statuses["I3"], "FAIL")

    def test_mixed_case_ids_in_one_file_is_flagged(self):
        """这正是实测中发生的情况：RFD-003 的文件里混进了 RFD-007 的记录。"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            traces = build(root, {
                "trace-defect-RFD-001.jsonl": [
                    entry("RFD-002", "get_order", "ORD-1002"),
                    entry("RFD-001", "get_order", "ORD-1001"),
                ],
            })
            code, statuses = self._run(root, traces)
        self.assertEqual(code, 1)
        self.assertEqual(statuses["I4"], "FAIL")

    def test_unknown_case_id_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            traces = build(root, {
                "trace-x-RFD-001.jsonl": [entry("RFD-999", "get_order", "ORD-1001")],
            })
            code, statuses = self._run(root, traces)
        self.assertEqual(statuses["I2"], "FAIL")

    def test_missing_traces_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            traces = build(root, {})
            code, statuses = self._run(root, traces)
        self.assertEqual(statuses["I1"], "FAIL")


if __name__ == "__main__":
    unittest.main()
