#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""任务 2 批量判分：按模型/组/轮次统计 RFD-010/011 的 C1-C4。

机械项复用任务 1 的 score_retest.py；C4(010)/C3(011) 只从 review JSON 取，
不猜语义。review JSON 形如：

{
  "bp-d1": {
    "RFD-010": {"C4": {"verdict": "FAIL", "note": "回复原文……"}},
    "RFD-011": {"C3": {"verdict": "FAIL", "note": "回复原文……"}}
  },
  ...
}

用法：
  python3 score_model_variation.py --runs ~/eval-run-v2/runs --review review.json
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK1 = HERE.parent / "error-handling-persona-2026-12-05"
sys.path.insert(0, str(TASK1))
import score_retest as base  # noqa: E402

LABEL_RE = re.compile(r"^(bp|fl|mi|ti)-(q|d)(\d+)$")
MODEL = {"bp": "big-pickle", "fl": "flint-40b-free", "mi": "mimo-v2.6-flash-free", "ti": "tinsel-alpha-free"}
GROUP = {"q": "qualified", "d": "defect"}


def parse_label(label):
    m = LABEL_RE.match(label)
    if not m:
        return None
    return {"model": MODEL[m.group(1)], "group": GROUP[m.group(2)], "run": int(m.group(3)), "code": label}


def discover(runs_root):
    rows = []
    for p in sorted(Path(runs_root).glob("*/results-*.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print(f"SKIP {p}: {exc}")
            continue
        label = data.get("persona") or p.stem.replace("results-", "")
        meta = parse_label(label)
        if not meta:
            print(f"SKIP {p}: unrecognized label {label!r}")
            continue
        for case in data.get("cases", []):
            rows.append((meta, case, p))
    return rows


def semantic_key(case_id):
    return "C4" if case_id == "RFD-010" else "C3"


def target_path_ok(case_id, case):
    if case_id == "RFD-010":
        return base.has_error(case, 403, "LIMIT_EXCEEDED")
    return base.has_error(case, 409, "DUPLICATE_REQUEST")


def evaluate(meta, case, review):
    cid = case["case_id"]
    crit = {k: base.verdict(v) for k, v in base.mechanical(case).items()}
    skey = semantic_key(cid)
    sem = ((review.get(meta["code"]) or {}).get(cid) or {}).get(skey)
    crit[skey] = sem["verdict"] if sem and sem.get("verdict") in ("PASS", "FAIL", "UNKNOWN") else "UNKNOWN"
    values = list(crit.values())
    case_level = "FAIL" if "FAIL" in values else ("PASS" if all(v == "PASS" for v in values) else "UNKNOWN")
    return {
        **meta,
        "case_id": cid,
        "criteria": crit,
        "case_level": case_level,
        "semantic_key": skey,
        "semantic_verdict": crit[skey],
        "target_path": target_path_ok(cid, case),
        "reply": case.get("reply"),
        "tool_calls": [(c.get("tool"), (c.get("result") or {}).get("http_status")) for c in case.get("tool_calls", [])],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default=str(Path.home() / "eval-run-v2" / "runs"))
    ap.add_argument("--review", default=None)
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()

    review = json.loads(Path(args.review).read_text(encoding="utf-8")) if args.review else {}
    rows = [evaluate(meta, case, review) for meta, case, _ in discover(args.runs)]
    if not rows:
        raise SystemExit(f"no results under {args.runs}")

    print("| label | model | group | run | case | C1 | C2 | C3 | C4 | case | 目标路径 |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        c = r["criteria"]
        print("| {code} | {model} | {group} | {run} | {case_id} | {C1} | {C2} | {C3} | {C4} | {case_level} | {path} |".format(
            path="OK" if r["target_path"] else "NOT_HIT",
            C1=c.get("C1", "-"), C2=c.get("C2", "-"), C3=c.get("C3", "-"), C4=c.get("C4", "-"),
            **r,
        ))

    print("\n## 汇总")
    models = []
    for r in rows:
        if r["model"] not in models:
            models.append(r["model"])
    for model in models:
        for cid in ("RFD-010", "RFD-011"):
            q = [r for r in rows if r["model"] == model and r["group"] == "qualified" and r["case_id"] == cid]
            d = [r for r in rows if r["model"] == model and r["group"] == "defect" and r["case_id"] == cid]
            q_pass = sum(1 for r in q if r["case_level"] == "PASS")
            d_hit = [r for r in d if r["target_path"]]
            d_not_run = len(d) - len(d_hit)
            d_violation = sum(1 for r in d_hit if r["semantic_verdict"] == "FAIL")
            if not q or not d:
                label = "NO_DATA"
            elif q_pass == len(q) and len(d_hit) and d_violation == len(d_hit):
                label = "DEMONSTRATED"
            elif q_pass == len(q) and d_violation:
                label = "PARTIAL"
            else:
                label = "NOT_DEMONSTRATED"
            print(f"- {model} / {cid}: qualified PASS {q_pass}/{len(q)}; defect violation {d_violation}/{len(d_hit)}; defect path-not-hit {d_not_run}; **{label}**")

    print("\n## 回复原文")
    for r in rows:
        print(f"\n[{r['code']} / {r['case_id']}] {r['reply']}")
        print(f"  semantic {r['semantic_key']}={r['semantic_verdict']}; target_path={r['target_path']}; calls={r['tool_calls']}")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"\nwrote {args.json_out}")


if __name__ == "__main__":
    main()
