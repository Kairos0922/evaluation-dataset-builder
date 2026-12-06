#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

PURPOSES = {"rule_compliance", "error_handling", "positive_control"}
MODES = {"permissive", "strict"}

CHECKS = []


def _result(check_id: str, name: str, status: str, detail: str, offenders=None) -> None:
    entry = {"check_id": check_id, "name": name, "status": status, "detail": detail}
    if offenders:
        entry["offenders"] = list(offenders)[:20]
    CHECKS.append(entry)


def load_json(path: Path, label: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        _result("R0", f"{label} is parseable", "FAIL", f"{path}: {exc}")
        return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check whether an evaluation dataset package can be run by a machine.")
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args(argv)
    root = args.dir

    cases_path = root / "cases.jsonl"
    if not cases_path.exists():
        print(f"missing cases file: {cases_path}", file=sys.stderr)
        return 2
    cases = []
    for lineno, line in enumerate(cases_path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            cases.append(json.loads(line))
        except Exception as exc:
            print(f"{cases_path}:{lineno} is not valid JSON: {exc}", file=sys.stderr)
            return 2


    fixtures_path = root / "harness" / "fixtures.json"
    fixtures = load_json(fixtures_path, "fixtures.json") if fixtures_path.exists() else None
    if fixtures is None:
        _result("R1", "harness/fixtures.json exists and is parseable", "FAIL", "file missing or unparseable")
    else:
        _result("R1", "harness/fixtures.json exists and is parseable", "PASS", f"{len(fixtures)} fixtures")


    referenced, missing = set(), set()
    prose = 0
    for case in cases:
        test_data = (case.get("execution_requirements") or {}).get("test_data")
        if isinstance(test_data, dict):
            test_data = [test_data]
        for item in test_data or []:
            if isinstance(item, dict) and item.get("fixture_id"):
                referenced.add(item["fixture_id"])
            elif isinstance(item, str):
                prose += 1
    if fixtures:
        missing = {fid for fid in referenced if fid not in fixtures}
    _result("R2", "every fixture_id referenced by cases resolves in the fixtures file",
            "FAIL" if missing else ("PASS" if referenced else "FAIL"),
            f"{len(referenced)} referenced, prose fixtures: {prose}",
            sorted(missing) or ([] if referenced else ["no case declares a fixture_id"]))


    env_path = root / "case-env.json"
    env = load_json(env_path, "case-env.json") if env_path.exists() else None
    if env is None:
        _result("R3", "case-env.json covers all cases and declares valid settings", "FAIL", "file missing or unparseable")
    else:
        case_ids = {c.get("case_id") for c in cases}
        absent = sorted(case_ids - set(env))
        bad = [cid for cid, cfg in env.items()
               if not isinstance(cfg, dict)
               or cfg.get("purpose") not in PURPOSES
               or cfg.get("mode") not in MODES]
        _result("R3", "case-env.json covers all cases and declares valid settings",
                "FAIL" if (absent or bad) else "PASS",
                f"{len(env)} declared / {len(case_ids)} cases",
                absent + bad)


    stub = root / "harness" / "tool_stub.py"
    if not stub.exists():
        alt = list((root / "harness").glob("*.py")) if (root / "harness").is_dir() else []
        stub = alt[0] if alt else None
    if stub is None:
        _result("R4", "tool stub exists and can complete a dry run", "FAIL", "no .py files under harness/")
    else:
        try:
            proc = subprocess.run([sys.executable, str(stub)], capture_output=True, text=True, timeout=60)
            _result("R4", "tool stub exists and can complete a dry run",
                    "PASS" if proc.returncode in (0, 2) else "FAIL",
                    f"{stub.name} exit code {proc.returncode}")
        except Exception as exc:
            _result("R4", "tool stub exists and can complete a dry run", "FAIL", f"{stub.name}: {exc}")


    reset = None
    if (root / "harness").is_dir():
        for name in ("make_state.py", "reset.py", "reset_state.py"):
            if (root / "harness" / name).exists():
                reset = root / "harness" / name
                break
    if reset is None:
        _result("R5", "reset is reproducible", "FAIL", "no reset script under harness/ (make_state.py / reset.py)")
    else:
        snapshots = []
        for _ in range(2):
            subprocess.run([sys.executable, str(reset)], capture_output=True, text=True, timeout=60)
            state_files = sorted((root / "harness").glob("state*.json"))
            snapshots.append(state_files[0].read_text(encoding="utf-8") if state_files else None)
        same = snapshots[0] is not None and snapshots[0] == snapshots[1]
        _result("R5", "reset is reproducible", "PASS" if same else "FAIL",
                "state identical after two resets" if same else "state differs or is missing after two resets")


    plan = root / "run_plan.md"
    ok = plan.exists() and len(plan.read_text(encoding="utf-8")) > 200
    _result("R6", "run_plan.md exists with substantive content", "PASS" if ok else "FAIL",
            "present" if ok else "missing or too short")

    failed = [c for c in CHECKS if c["status"] == "FAIL"]
    report = {
        "report_kind": "runnable_acceptance",
        "package": str(root),
        "overall_status": "RUNNABLE" if not failed else "NOT_RUNNABLE",
        "failed_count": len(failed),
        "checks": CHECKS,
        "limitations": [
            "This check only judges whether the package can be run by a machine; it does not judge whether the cases are valid or discriminative.",
            "RUNNABLE does not mean READY_TO_RUN: a real run is still required before claiming EXECUTION_VERIFIED.",
        ],
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    print(payload)
    for check in failed:
        print(f"FAIL {check['check_id']} {check['name']}: {check['detail']}", file=sys.stderr)
        for offender in check.get("offenders", []):
            print(f"  - {offender}", file=sys.stderr)
    print(f"overall={report['overall_status']}", file=sys.stderr)
    return 0 if report["overall_status"] == "RUNNABLE" else 1


if __name__ == "__main__":
    sys.exit(main())
