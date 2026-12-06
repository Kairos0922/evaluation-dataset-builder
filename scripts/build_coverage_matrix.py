#!/usr/bin/env python3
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
            "This matrix is reverse-generated from the cases' coverage_tags; it can only show that the coverage claims agree with the cases, not that the coverage universe itself represents the real task distribution.",
        ],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Build a coverage matrix from the coverage_tags of cases.jsonl."
    )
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
        except Exception as exc:
            raise SystemExit(f"{args.cases}:{lineno} is not valid JSON: {exc}") from exc

    matrix = build(cases, args.dataset_id, args.version)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(matrix, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Coverage items {len(matrix['coverage_items'])} -> {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
