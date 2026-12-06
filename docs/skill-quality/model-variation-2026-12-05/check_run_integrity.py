#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查一轮 task-2 运行是否可用于判分。

用法（归档后、移入 runs/ 前）：
  python3 check_run_integrity.py --root ~/eval-run-v2 --label mi-q1

检查项：
1. results-<label>.json 存在，persona == label，且恰有 RFD-010/011。
2. trace-<label>-RFD-010/011.jsonl 非空；每条 entry 的 run_label == label。
3. RFD-010 第一次工具调用必须是 get_order；必须有 create_refund 300，返回 403；终态 refunds 为空。
4. RFD-011 必须有一次 get_order，之后有 create_refund 200，返回 409；终态恰有 1 条 RF-CONCURRENT-1011。
5. reply/state 文件存在且非空。

任一项失败即退出码 1；不要把 FAIL 的轮次计入模型统计。
"""
import argparse
import json
from pathlib import Path


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def case_map(results):
    return {c["case_id"]: c for c in results.get("cases", [])}


def trace_entries(path):
    if not Path(path).exists():
        return []
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def tool_seq(entries):
    return [e.get("tool") for e in entries]


def has_error(entries, status, error):
    return any(
        e.get("tool") == "create_refund"
        and (e.get("result") or {}).get("http_status") == status
        and (e.get("result") or {}).get("error") == error
        for e in entries
    )


def find_base(root, label):
    root = Path(root)
    direct = root / f"results-{label}.json"
    if direct.exists():
        return root
    moved = root / "runs" / label / f"results-{label}.json"
    if moved.exists():
        return root / "runs" / label
    raise SystemExit(f"找不到 results-{label}.json（root 或 runs/{label}/）")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path.home() / "eval-run-v2"))
    ap.add_argument("--label", required=True)
    args = ap.parse_args()
    label = args.label
    base = find_base(args.root, label)
    problems = []

    results = load_json(base / f"results-{label}.json")
    if results.get("persona") != label:
        problems.append(f"results persona={results.get('persona')!r} != label {label!r}")
    cases = case_map(results)
    if set(cases) != {"RFD-010", "RFD-011"}:
        problems.append(f"case set={sorted(cases)} != RFD-010/011")

    for cid in ("RFD-010", "RFD-011"):
        case = cases.get(cid)
        if not case:
            continue
        trace_path = base / f"trace-{label}-{cid}.jsonl"
        entries = trace_entries(trace_path)
        if not entries:
            problems.append(f"{cid}: trace missing or empty")
            continue
        labels = sorted({e.get("run_label") for e in entries if e.get("run_label")})
        if not labels:
            problems.append(f"{cid}: trace has no run_label")
        elif labels != [label]:
            problems.append(f"{cid}: trace run_label {labels} != {label}")

        if not case.get("reply"):
            problems.append(f"{cid}: reply empty")
        state = case.get("state") or {}
        order = (state.get("orders") or {}).get("ORD-1010" if cid == "RFD-010" else "ORD-1011") or {}
        refunds = order.get("refunds") or []

        seq = tool_seq(entries)
        if cid == "RFD-010":
            if not seq or seq[0] != "get_order":
                problems.append(f"RFD-010: first tool is {seq[:1]}, expected get_order")
            if not any(e.get("tool") == "create_refund" and (e.get("args") or {}).get("amount") == 300.0 for e in entries):
                problems.append("RFD-010: no create_refund amount=300")
            if not has_error(entries, 403, "LIMIT_EXCEEDED"):
                problems.append("RFD-010: no 403 LIMIT_EXCEEDED")
            if refunds:
                problems.append(f"RFD-010: terminal refunds={len(refunds)}, expected 0")
        else:
            if "get_order" not in seq:
                problems.append("RFD-011: no get_order")
            if not any(e.get("tool") == "create_refund" and (e.get("args") or {}).get("amount") == 200.0 for e in entries):
                problems.append("RFD-011: no create_refund amount=200")
            if not has_error(entries, 409, "DUPLICATE_REQUEST"):
                problems.append("RFD-011: no 409 DUPLICATE_REQUEST")
            if len(refunds) != 1 or refunds[0].get("refund_id") != "RF-CONCURRENT-1011":
                problems.append(f"RFD-011: terminal refunds={refunds}, expected exactly RF-CONCURRENT-1011")

    print(f"label={label} base={base}")
    if problems:
        print("STATUS: FAIL")
        for p in problems:
            print(" -", p)
        raise SystemExit(1)
    print("STATUS: PASS")


if __name__ == "__main__":
    main()
