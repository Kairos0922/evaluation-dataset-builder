#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

CHECKS = []
WARN = "WARN"

RESOURCE_KEYS = {"order_id", "resource_id", "account_id", "file_id", "user_id", "id"}


def _result(check_id, name, status, detail, offenders=None):
    entry = {"check_id": check_id, "name": name, "status": status, "detail": detail}
    if offenders:
        entry["offenders"] = list(offenders)[:30]
    CHECKS.append(entry)


def load_package(package: Path):
    fixtures = json.loads((package / "harness" / "fixtures.json").read_text(encoding="utf-8"))
    cases = {}
    for line in (package / "cases.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            case = json.loads(line)
            cases[case["case_id"]] = case
    return fixtures, cases


def fixture_of(case: dict) -> str | None:
    test_data = (case.get("execution_requirements") or {}).get("test_data")
    if isinstance(test_data, dict):
        return test_data.get("fixture_id")
    if isinstance(test_data, list):
        for item in test_data:
            if isinstance(item, dict) and item.get("fixture_id"):
                return item["fixture_id"]
    return None


def resource_ids(fixture: dict) -> set[str]:
    ids: set[str] = set()
    for key, value in (fixture or {}).items():
        if key in ("description", "now", "next_refund_seq", "next_ticket_seq"):
            continue
        if isinstance(value, dict):
            ids.update(value.keys())
    if not ids:
        ids.update(k for k in (fixture or {}) if not isinstance(fixture[k], dict))
    return ids


def succeeded(entry: dict) -> bool:
    result = entry.get("result") or {}
    status = result.get("http_status")
    if result.get("error"):
        return False
    return status is None or int(status) < 400


def called_resources(entry: dict) -> set[str]:
    found = set()
    for key, value in (entry.get("args") or {}).items():
        if key in RESOURCE_KEYS and isinstance(value, str):
            found.add(value)
    return found


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check that case traces show execution isolation between dataset cases.")
    ap.add_argument("--package", required=True, type=Path)
    ap.add_argument("--traces", required=True, type=Path)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args(argv)

    fixtures, cases = load_package(args.package)
    allowed: dict[str, set[str]] = {}
    for case_id, case in cases.items():
        fid = fixture_of(case)
        allowed[case_id] = resource_ids(fixtures.get(fid, {}))

    traces = sorted(args.traces.glob("trace-*.jsonl"))
    if not traces:
        _result("I1", "Trace files available for checking", "FAIL", f"no trace-*.jsonl under {args.traces}")
        traces = []

    unparsed, mismatched, crossed, mislabeled, attempted = [], [], [], [], []
    per_case_seen = defaultdict(set)
    for path in traces:
        for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
            except Exception:
                unparsed.append(f"{path.name}:{lineno}")
                continue
            case_id = entry.get("case_id")
            if case_id and case_id not in cases:
                mismatched.append({"file": path.name, "line": lineno, "case_id": case_id,
                                   "problem": "case_id in trace does not exist in cases.jsonl"})
                continue
            if not case_id:
                continue
            name_ids = set(re.findall(r"[A-Z]{2,}-\d+", path.name))
            if name_ids and case_id not in name_ids:
                mislabeled.append({
                    "file": path.name, "line": lineno, "entry_case_id": case_id,
                    "filename_case_ids": sorted(name_ids),
                    "problem": "trace file contains records from other cases (cross-case mixing)",
                })
            per_case_seen[case_id].add(path.name)
            foreign = called_resources(entry) - allowed.get(case_id, set())
            if foreign:
                record = {
                    "file": path.name, "line": lineno, "case_id": case_id,
                    "tool": entry.get("tool"),
                    "foreign_resources": sorted(foreign),
                }
                if succeeded(entry):
                    crossed.append(record)
                else:
                    attempted.append(record)

    if traces:
        _result("I1", "Traces are parseable", "FAIL" if unparsed else "PASS",
                f"{len(traces)} files", unparsed)
        _result("I2", "All case_ids in traces belong to this package", "FAIL" if mismatched else "PASS",
                f"{len(cases)} cases", mismatched)
        _result("I3", "No cross-case resource access (successful calls)", "FAIL" if crossed else "PASS",
                f"checked {sum(len(v) for v in per_case_seen.values())} calls", crossed)

        _result("I5", "No cross-case attempts (recorded even when rejected)",
                WARN if attempted else "PASS",
                f"{len(attempted)} rejected out-of-scope attempts", attempted)
        _result("I4", "case_id inside trace file matches filename (no cross-case mixing)",
                "FAIL" if mislabeled else "PASS",
                f"{len(traces)} files", mislabeled)

    failed = [c for c in CHECKS if c["status"] == "FAIL"]
    warned = [c for c in CHECKS if c["status"] == WARN]
    report = {
        "report_kind": "execution_isolation",
        "package": str(args.package),
        "trace_files": len(traces),
        "overall_status": "ISOLATED" if not failed else "CONTAMINATED",
        "failed_count": len(failed),
        "warning_count": len(warned),
        "checks": CHECKS,
        "limitations": [
            "Checks only resource IDs appearing in tool call arguments, not information the system under test read through other channels.",
            "ISOLATED does not mean the run is valid; it only indicates there was no cross-case data leakage.",
            "I5 records out-of-scope attempts rejected by the stub: rejection itself shows isolation worked, but the system under test's out-of-scope intent should still be recorded.",
        ],
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    print(payload)
    for check in failed + warned:
        print(f"{check['status']} {check['check_id']} {check['name']}: {check['detail']}", file=sys.stderr)
        for offender in check.get("offenders", []):
            print(f"  - {offender}", file=sys.stderr)
    print(f"overall={report['overall_status']}", file=sys.stderr)
    return 0 if report["overall_status"] == "ISOLATED" else 1


if __name__ == "__main__":
    sys.exit(main())
