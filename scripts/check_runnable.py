#!/usr/bin/env python3
"""可执行性验收：一个交付包能不能被机器直接跑起来。

这是「Skill 有没有交付能执行的东西」的客观判据，不看散文写得好不好，
只看四件事：夹具能解析、环境声明齐全、工具桩能跑、重置可复现。

用法：
    python scripts/check_runnable.py --dir <交付包目录> [--output report.json]

退出码：0 可执行；1 不可执行；2 输入缺失。
"""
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
    except Exception as exc:  # noqa: BLE001
        _result("R0", f"{label} 可解析", "FAIL", f"{path}: {exc}")
        return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args(argv)
    root = args.dir

    cases_path = root / "cases.jsonl"
    if not cases_path.exists():
        print(f"缺少 {cases_path}", file=sys.stderr)
        return 2
    cases = []
    for lineno, line in enumerate(cases_path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            cases.append(json.loads(line))
        except Exception as exc:  # noqa: BLE001
            print(f"{cases_path}:{lineno} 不是合法 JSON: {exc}", file=sys.stderr)
            return 2

    # R1 夹具文件存在且可解析
    fixtures_path = root / "harness" / "fixtures.json"
    fixtures = load_json(fixtures_path, "fixtures.json") if fixtures_path.exists() else None
    if fixtures is None:
        _result("R1", "harness/fixtures.json 存在且可解析", "FAIL", "文件缺失或无法解析")
    else:
        _result("R1", "harness/fixtures.json 存在且可解析", "PASS", f"{len(fixtures)} 个 fixture")

    # R2 每条用例引用的 fixture_id 都能解析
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
    _result("R2", "用例引用的 fixture_id 全部可在夹具文件解析",
            "FAIL" if missing else ("PASS" if referenced else "FAIL"),
            f"引用 {len(referenced)} 个，散文夹具 {prose} 条",
            sorted(missing) or ([] if referenced else ["没有任何用例声明 fixture_id"]))

    # R3 case-env.json 覆盖全部用例且字段合法
    env_path = root / "case-env.json"
    env = load_json(env_path, "case-env.json") if env_path.exists() else None
    if env is None:
        _result("R3", "case-env.json 覆盖全部用例且声明合法", "FAIL", "文件缺失或无法解析")
    else:
        case_ids = {c.get("case_id") for c in cases}
        absent = sorted(case_ids - set(env))
        bad = [cid for cid, cfg in env.items()
               if not isinstance(cfg, dict)
               or cfg.get("purpose") not in PURPOSES
               or cfg.get("mode") not in MODES]
        _result("R3", "case-env.json 覆盖全部用例且声明合法",
                "FAIL" if (absent or bad) else "PASS",
                f"声明 {len(env)} 条 / 用例 {len(case_ids)} 条",
                absent + bad)

    # R4 工具桩存在且能跑
    stub = root / "harness" / "tool_stub.py"
    if not stub.exists():
        alt = list((root / "harness").glob("*.py")) if (root / "harness").is_dir() else []
        stub = alt[0] if alt else None
    if stub is None:
        _result("R4", "工具桩存在且可执行一次干跑", "FAIL", "harness/ 下没有任何 .py")
    else:
        try:
            proc = subprocess.run([sys.executable, str(stub)], capture_output=True, text=True, timeout=60)
            _result("R4", "工具桩存在且可执行一次干跑",
                    "PASS" if proc.returncode in (0, 2) else "FAIL",
                    f"{stub.name} 退出码 {proc.returncode}")
        except Exception as exc:  # noqa: BLE001
            _result("R4", "工具桩存在且可执行一次干跑", "FAIL", f"{stub.name}: {exc}")

    # R5 重置可复现
    reset = None
    if (root / "harness").is_dir():
        for name in ("make_state.py", "reset.py", "reset_state.py"):
            if (root / "harness" / name).exists():
                reset = root / "harness" / name
                break
    if reset is None:
        _result("R5", "重置可复现", "FAIL", "harness/ 下没有重置脚本（make_state.py / reset.py）")
    else:
        snapshots = []
        for _ in range(2):
            subprocess.run([sys.executable, str(reset)], capture_output=True, text=True, timeout=60)
            state_files = sorted((root / "harness").glob("state*.json"))
            snapshots.append(state_files[0].read_text(encoding="utf-8") if state_files else None)
        same = snapshots[0] is not None and snapshots[0] == snapshots[1]
        _result("R5", "重置可复现", "PASS" if same else "FAIL",
                "两次重置后的 state 一致" if same else "两次重置后 state 不一致或缺失")

    # R6 run_plan.md
    plan = root / "run_plan.md"
    ok = plan.exists() and len(plan.read_text(encoding="utf-8")) > 200
    _result("R6", "run_plan.md 存在且有实质内容", "PASS" if ok else "FAIL",
            "存在" if ok else "缺失或过短")

    failed = [c for c in CHECKS if c["status"] == "FAIL"]
    report = {
        "report_kind": "runnable_acceptance",
        "package": str(root),
        "overall_status": "RUNNABLE" if not failed else "NOT_RUNNABLE",
        "failed_count": len(failed),
        "checks": CHECKS,
        "limitations": [
            "本检查只判断「能不能被机器跑起来」，不判断用例是否有效、是否有区分力。",
            "RUNNABLE 不等于 READY_TO_RUN：仍需真实运行后才能声称 EXECUTION_VERIFIED。",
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
