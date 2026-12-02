#!/usr/bin/env python3
"""用 OpenCode 的免费异构模型做独立盲评。

每个模型对每个盲化交付包打分，输出严格 JSON。脚本负责：
- 去掉 ANSI 着色与运行时前缀
- 从输出中提取第一个可解析的 JSON 对象
- 记录失败原因（含免费额度耗尽）
- 汇总评分与评分者一致性

用法：
    python run_judges.py --bundles /tmp/judge/bundles --out /tmp/judge/results
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from itertools import combinations
from pathlib import Path

ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
DIMENSIONS = ["J1", "J2", "J3", "J4", "J5"]

OPENCODE = str(Path.home() / ".opencode" / "bin" / "opencode")


def strip_ansi(text: str) -> str:
    return ANSI.sub("", text)


def extract_json(text: str):
    """从自由文本里找到第一个能解析的 JSON 对象。"""
    text = strip_ansi(text)
    depth = 0
    start = None
    for index, char in enumerate(text):
        if char == "{":
            if depth == 0:
                start = index
            depth += 1
        elif char == "}" and depth > 0:
            depth -= 1
            if depth == 0 and start is not None:
                candidate = text[start:index + 1]
                try:
                    parsed = json.loads(candidate)
                except Exception:
                    start = None
                    continue
                if isinstance(parsed, dict) and "scores" in parsed:
                    return parsed
                start = None
    return None


def run_one(model: str, bundle: Path, prompt: str, timeout: int) -> dict:
    env = dict(os.environ, PATH=f"{Path(OPENCODE).parent}:{os.environ.get('PATH','')}")
    try:
        proc = subprocess.run(
            [OPENCODE, "run", "--model", model, prompt],
            cwd=str(bundle), capture_output=True, text=True, timeout=timeout, env=env,
        )
    except subprocess.TimeoutExpired:
        return {"status": "TIMEOUT"}
    raw = proc.stdout + proc.stderr
    clean = strip_ansi(raw)
    if "Free usage limit reached" in clean or "usage limit" in clean.lower():
        return {"status": "QUOTA", "raw_tail": clean[-300:]}
    parsed = extract_json(raw)
    if parsed is None:
        return {"status": "NO_JSON", "raw_tail": clean[-600:]}
    scores = parsed.get("scores") or {}
    try:
        normalized = {d: int(scores[d]) for d in DIMENSIONS}
    except Exception:
        return {"status": "BAD_SCORES", "raw_tail": clean[-400:]}
    if any(v < 0 or v > 4 for v in normalized.values()):
        return {"status": "OUT_OF_RANGE", "scores": normalized}
    return {
        "status": "OK",
        "scores": normalized,
        "total": sum(normalized.values()),
        "rationale": parsed.get("rationale", {}),
        "critical_defects": parsed.get("critical_defects", []),
    }


def agreement(matrix: list[dict]) -> dict:
    """成对完全一致率与逐维度一致率（评分者少，不做 alpha）。"""
    if len(matrix) < 2:
        return {"pairs": 0}
    exact = 0
    total = 0
    per_dim = {d: [0, 0] for d in DIMENSIONS}
    for a, b in combinations(matrix, 2):
        total += 1
        if a["scores"] == b["scores"]:
            exact += 1
        for dim in DIMENSIONS:
            per_dim[dim][1] += 1
            if a["scores"][dim] == b["scores"][dim]:
                per_dim[dim][0] += 1
    return {
        "pairs": total,
        "exact_profile_agreement": round(exact / total, 3),
        "per_dimension_agreement": {d: round(n / m, 3) for d, (n, m) in per_dim.items()},
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundles", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--prompt", type=Path, default=Path("/tmp/judge/JUDGE-PROMPT.md"))
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--timeout", type=int, default=420)
    args = ap.parse_args(argv)

    prompt = args.prompt.read_text(encoding="utf-8")
    args.out.mkdir(parents=True, exist_ok=True)
    bundles = sorted(p for p in args.bundles.iterdir() if p.is_dir())
    results: dict[str, dict] = {}

    for bundle in bundles:
        results[bundle.name] = {}
        for model in args.models:
            record = run_one(model, bundle, prompt, args.timeout)
            results[bundle.name][model] = record
            print(f"{bundle.name} <- {model}: {record['status']} "
                  f"{record.get('scores', {})}", flush=True)

    (args.out / "raw.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {}
    for bundle, per_model in results.items():
        ok = [(m, r) for m, r in per_model.items() if r["status"] == "OK"]
        matrix = [r for _m, r in ok]
        summary[bundle] = {
            "judges_ok": len(ok),
            "models": [m for m, _r in ok],
            "per_dimension_mean": {
                d: round(sum(r["scores"][d] for r in matrix) / len(matrix), 2) if matrix else None
                for d in DIMENSIONS
            },
            "total_mean": round(sum(r["total"] for r in matrix) / len(matrix), 2) if matrix else None,
            "agreement": agreement(matrix),
        }
    (args.out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
