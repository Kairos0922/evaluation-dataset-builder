#!/usr/bin/env python3
"""汇总盲评结果：解析评审者输出、解盲、计算评分者一致性。"""
from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_judges as rj  # noqa: E402

DIMENSIONS = rj.DIMENSIONS


def main() -> int:
    results_dir = Path('/tmp/judge/results')
    blind = json.loads(Path('/tmp/judge/blind-map.json').read_text(encoding='utf-8'))
    label_to_arm = blind['mapping']  # P -> A/B/C (原始组名)

    parsed: dict[str, dict[str, dict]] = {}
    for path in sorted(results_dir.glob('*__*.txt')):
        model_part, bundle = path.stem.rsplit('__', 1)
        model = model_part.replace('opencode_', 'opencode/')
        payload = rj.extract_json(path.read_text(encoding='utf-8', errors='replace'))
        parsed.setdefault(bundle, {})[model] = payload

    print("# 盲评汇总\n")
    print("| 盲标签 | 实际组 | 评审者 | J1 | J2 | J3 | J4 | J5 | 合计 |")
    print("|---|---|---|---:|---:|---:|---:|---:|---:|")
    totals: dict[str, list[int]] = {}
    for bundle in sorted(parsed):
        arm = label_to_arm.get(bundle, '?')
        for model, payload in sorted(parsed[bundle].items()):
            if not payload:
                print(f"| {bundle} | {arm} | {model} | - | - | - | - | - | 解析失败 |")
                continue
            scores = payload['scores']
            total = sum(scores[d] for d in DIMENSIONS)
            totals.setdefault(bundle, []).append(total)
            print(f"| {bundle} | {arm} | {model} | " +
                  " | ".join(str(scores[d]) for d in DIMENSIONS) + f" | **{total}** |")

    print("\n## 每组均分\n")
    print("| 盲标签 | 实际组 | 有效评审数 | 均分 |")
    print("|---|---|---:|---:|")
    for bundle in sorted(totals):
        vals = totals[bundle]
        print(f"| {bundle} | {label_to_arm.get(bundle,'?')} | {len(vals)} | {sum(vals)/len(vals):.2f} |")

    # 一致性：同一 bundle 多评审者时，逐维度完全一致率
    print("\n## 评分者一致性\n")
    any_pair = False
    for bundle in sorted(totals):
        profiles = [p['scores'] for p in parsed[bundle].values() if p]
        if len(profiles) < 2:
            continue
        any_pair = True
        pairs = list(combinations(profiles, 2))
        exact = sum(1 for a, b in pairs if a == b)
        per_dim = {}
        for dim in DIMENSIONS:
            per_dim[dim] = sum(1 for a, b in pairs if a[dim] == b[dim]) / len(pairs)
        print(f"- {bundle}: 完整评分画像一致率 {exact}/{len(pairs)}；"
              + "，".join(f"{d}={v:.0%}" for d, v in per_dim.items()))
    if not any_pair:
        print("- 当前每组只有 1 位有效评审者，无法计算评分者一致性。这是本次评审的限制。")

    return 0


if __name__ == "__main__":
    sys.exit(main())
