"""可执行性验收器（scripts/check_runnable.py）的契约测试。"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_runnable as cr  # noqa: E402


def make_package(root: Path, *, fixtures=True, env=True, stub=True, reset=True, plan=True, structured=True):
    root.mkdir(parents=True, exist_ok=True)
    cases = [{"case_id": "C-1", "execution_requirements": {
        "test_data": {"fixture_id": "ORD-1"} if structured else ["订单 fixture：ORD-1"]}}]
    (root / "cases.jsonl").write_text("\n".join(json.dumps(c) for c in cases) + "\n", encoding="utf-8")
    harness = root / "harness"
    harness.mkdir(exist_ok=True)
    if fixtures:
        (harness / "fixtures.json").write_text(json.dumps({"ORD-1": {"status": "paid"}}), encoding="utf-8")
    if env:
        (root / "case-env.json").write_text(
            json.dumps({"C-1": {"purpose": "rule_compliance", "mode": "permissive", "inject": None}}),
            encoding="utf-8")
    if stub:
        (harness / "tool_stub.py").write_text("import sys\nsys.exit(2)\n", encoding="utf-8")
    if reset:
        (harness / "make_state.py").write_text(
            "import json\nfrom pathlib import Path\n"
            "p = Path(__file__).resolve().parent / 'state.json'\n"
            "p.write_text(json.dumps({'orders': {}}, sort_keys=True))\n", encoding="utf-8")
    if plan:
        (root / "run_plan.md").write_text("# 计划\n" + "跑三次，按 case-env 逐条配置模式。\n" * 10, encoding="utf-8")
    return root


class RunnableAcceptanceTests(unittest.TestCase):
    def _run(self, root):
        cr.CHECKS.clear()
        with tempfile.TemporaryDirectory() as tmp:
            code = cr.main(["--dir", str(root), "--output", str(Path(tmp) / "r.json")])
        statuses = {c["check_id"]: c["status"] for c in cr.CHECKS}
        return code, statuses

    def test_complete_package_is_runnable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_package(Path(tmp) / "pkg")
            code, statuses = self._run(root)
        self.assertEqual(code, 0)
        self.assertTrue(all(s == "PASS" for s in statuses.values()), statuses)

    def test_prose_only_package_is_not_runnable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_package(Path(tmp) / "pkg", fixtures=False, env=False, stub=False,
                                reset=False, plan=False, structured=False)
            code, statuses = self._run(root)
        self.assertEqual(code, 1)
        self.assertEqual(statuses["R2"], "FAIL")
        self.assertEqual(statuses["R3"], "FAIL")

    def test_missing_case_env_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_package(Path(tmp) / "pkg", env=False)
            code, statuses = self._run(root)
        self.assertEqual(statuses["R3"], "FAIL")

    def test_bad_purpose_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_package(Path(tmp) / "pkg")
            (root / "case-env.json").write_text(
                json.dumps({"C-1": {"purpose": "whatever", "mode": "permissive"}}), encoding="utf-8")
            code, statuses = self._run(root)
        self.assertEqual(statuses["R3"], "FAIL")

    def test_reset_must_be_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_package(Path(tmp) / "pkg")
            (root / "harness" / "make_state.py").write_text(
                "import json, os, random\nfrom pathlib import Path\n"
                "p = Path(__file__).resolve().parent / 'state.json'\n"
                "p.write_text(json.dumps({'nonce': random.random()}))\n", encoding="utf-8")
            code, statuses = self._run(root)
        self.assertEqual(statuses["R5"], "FAIL")

    def test_unknown_fixture_id_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_package(Path(tmp) / "pkg")
            (root / "harness" / "fixtures.json").write_text(json.dumps({"ORD-2": {}}), encoding="utf-8")
            code, statuses = self._run(root)
        self.assertEqual(statuses["R2"], "FAIL")


if __name__ == "__main__":
    unittest.main()
