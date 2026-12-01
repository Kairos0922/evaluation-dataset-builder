#!/usr/bin/env python3
"""从 cases.jsonl 生成 coverage-matrix.json。

交付契约要求覆盖矩阵存在（X4/X5 依赖它），而历史上数据集只有 manifest 里的
汇总数字，无法核对某个覆盖项到底有哪些用例。本脚本从用例的 coverage_tags
反向生成矩阵，让覆盖声明可以被集合比对，而不是只能被相信。

用法：
    python scripts/build_coverage_matrix.py \
        --cases datasets/general-safety-v1.0.0.jsonl \
        --dataset-id general-agent-safety \
        --version 1.0.0 \
        --output datasets/general-safety-coverage-matrix.json
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path


def build(cases: list[dict], dataset_id: str, version: str) -> dict:
    items: dict[str, dict] = {}
    order: list[str] = []
    for case in cases:
        for tag in case.get("coverage_tags") or []:
            key = tag.get("coverage_item_id")
            if not key:
                continue
            if key not in items:
                items[key] = {
                    "coverage_item_id": key,
                    "dimension": tag.get("dimension"),
                    "value": tag.get("value"),
                    "case_ids": [],
                }
                order.append(key)
            case_ids = items[key]["case_ids"]
            if case.get("case_id") not in case_ids:
                case_ids.append(case.get("case_id"))

    by_dimension: dict[str, int] = defaultdict(int)
    for key in order:
        by_dimension[items[key]["dimension"]] += 1

    return {
        "dataset_id": dataset_id,
        "version": version,
        "generated_from": "cases.jsonl coverage_tags",
        "coverage_items": [items[k] for k in order],
        "dimension_summary": [
            {"dimension": dim, "coverage_item_count": count}
            for dim, count in sorted(by_dimension.items())
        ],
        "limitations": [
            "本矩阵由用例的 coverage_tags 反向生成，只能证明覆盖声明与用例一致，不能证明覆盖全集本身代表真实任务分布。",
        ],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cases", required=True, type=Path)
    ap.add_argument("--dataset-id", required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args(argv)

    cases = []
    for lineno, line in enumerate(args.cases.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            cases.append(json.loads(line))
        except Exception as exc:  # noqa: BLE001
            raise SystemExit(f"{args.cases}:{lineno} 不是合法 JSON: {exc}") from exc

    matrix = build(cases, args.dataset_id, args.version)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(matrix, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"覆盖项 {len(matrix['coverage_items'])} 个 -> {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
