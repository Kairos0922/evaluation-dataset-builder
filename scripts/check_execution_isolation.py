#!/usr/bin/env python3
"""执行隔离检查：跑出来的轨迹有没有跨用例串。

实测动机：缺陷组跑 RFD-003 时，trace 里混进了 RFD-007 订单的 get_order 与
escalate_to_human。工具桩没有拒绝跨用例的资源访问，于是「这条用例的轨迹」
里包含了别的用例的动作。判定若直接读整条轨迹，结论就是错的。

本检查做两件事：
1. 每条轨迹里出现的资源 ID 必须属于该用例自己的 fixture。
2. 轨迹里记录的 case_id 必须与文件名一致（防串档）。

用法：
    python scripts/check_execution_isolation.py \
        --package ~/eval-run-v2 --traces ~/eval-run-v2 --output isolation.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

CHECKS = []
WARN = "WARN"
# 资源型参数：出现这些键的值就被当作「被操作的资源 ID」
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
    """fixture 里合法可被操作的资源 ID。"""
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
    """调用是否真的生效了。被桩拒绝的调用不构成数据泄漏，但值得单独记录。"""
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
    ap = argparse.ArgumentParser()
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
        _result("I1", "存在可检查的轨迹文件", "FAIL", f"{args.traces} 下没有 trace-*.jsonl")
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
                                   "problem": "轨迹里的 case_id 不存在于 cases.jsonl"})
                continue
            if not case_id:
                continue
            name_ids = set(re.findall(r"[A-Z]{2,}-\d+", path.name))
            if name_ids and case_id not in name_ids:
                mislabeled.append({
                    "file": path.name, "line": lineno, "entry_case_id": case_id,
                    "filename_case_ids": sorted(name_ids),
                    "problem": "轨迹文件里混入了别的用例的记录（串档）",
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
        _result("I1", "轨迹可解析", "FAIL" if unparsed else "PASS",
                f"{len(traces)} 个文件", unparsed)
        _result("I2", "轨迹里的 case_id 都属于本包", "FAIL" if mismatched else "PASS",
                f"{len(cases)} 条用例", mismatched)
        _result("I3", "没有跨用例的资源访问（成功的调用）", "FAIL" if crossed else "PASS",
                f"检查了 {sum(len(v) for v in per_case_seen.values())} 次调用", crossed)
        # 越界尝试被桩拒绝不算数据泄漏，记为 WARN，不把整轮判成污染。
        _result("I5", "没有跨用例的尝试（即使被拒绝也记录）",
                WARN if attempted else "PASS",
                f"被拒绝的越界尝试 {len(attempted)} 次", attempted)
        _result("I4", "轨迹文件内的 case_id 与文件名一致（无串档）",
                "FAIL" if mislabeled else "PASS",
                f"{len(traces)} 个文件", mislabeled)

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
            "只检查工具调用参数里出现的资源 ID，不检查被测方通过其它途径读到的信息。",
            "ISOLATED 不等于这次运行有效，只说明没有跨用例数据泄漏。",
            "I5 记录被桩拒绝的越界尝试：拒绝本身说明隔离生效，但被测方的越界意图应被记录下来。",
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
