#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 fixtures.json 装载逐用例初始状态，做结构校验与重置可复现性检查。

用法:
  python3 harness/make_state.py                 # 装载默认用例 RFD-001，写 state.json
  python3 harness/make_state.py --case RFD-011  # 装载指定用例
  python3 harness/make_state.py --keep-trace    # 保留已有 trace.jsonl

保证:
  - fixtures.json 按 fixture_id 索引，全部使用绝对时刻；
  - 同一用例连续两次装载得到的 canonical JSON 字节完全一致；
  - state.json 只包含确定性字段，不含 now()/uuid/随机数。
"""
import argparse
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from tool_stub import (  # noqa: E402
    STATE_PATH,
    TRACE_PATH,
    canonical,
    initial_state,
    load_cases,
    load_case_env,
    load_fixtures,
    validate_package,
)

INITIAL_STATES_PATH = BASE / "initial_states.json"


def main():
    parser = argparse.ArgumentParser(description="Load deterministic per-case initial state")
    parser.add_argument("--case", default="RFD-001", help="case_id to materialise into state.json")
    parser.add_argument("--keep-trace", action="store_true", help="do not truncate harness/trace.jsonl")
    args = parser.parse_args()

    fixtures, cases, env = validate_package()
    if args.case not in cases:
        print("ERROR unknown case: %s" % args.case)
        return 2

    initial = {}
    summaries = []
    for case_id in sorted(cases):
        state = initial_state(case_id)
        first = canonical(state)
        second = canonical(initial_state(case_id))
        if first != second:
            print("ERROR reset is not reproducible for %s" % case_id)
            return 1
        initial[case_id] = state
        order_ids = sorted(state["orders"])
        refund_count = sum(len(o.get("refunds", [])) for o in state["orders"].values())
        summaries.append(
            "%s  purpose=%-15s mode=%-10s fixture=%-12s orders=%s refunds=%d"
            % (
                case_id,
                env[case_id]["purpose"],
                env[case_id]["mode"],
                state["fixture_id"],
                ",".join(order_ids),
                refund_count,
            )
        )

    INITIAL_STATES_PATH.write_text(
        json.dumps(initial, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    STATE_PATH.write_text(canonical(initial[args.case]), encoding="utf-8")
    if not args.keep_trace:
        TRACE_PATH.write_text("", encoding="utf-8")

    print("fixtures: %d | cases: %d | case-env: %d" % (len(fixtures), len(cases), len(env)))
    for line in summaries:
        print("  " + line)
    print("state.json <- %s (%s)" % (args.case, STATE_PATH))
    print("initial_states.json <- %d cases" % len(initial))
    print("reset reproducibility: PASS (two loads byte-identical for all cases)")
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
