#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

TOKEN_RE = re.compile(r"[a-z0-9]+|[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+", re.I)
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
DEFAULT_THRESHOLD = 0.55


def read_cases(path: Path) -> list[dict]:
    cases = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSONL at line {line_no}: {exc}") from exc
        if not isinstance(item, dict):
            raise ValueError(f"JSONL line {line_no} must be an object")
        cases.append(item)
    return cases


def flatten(value) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return " ".join(f"{key} {flatten(child)}" for key, child in sorted(value.items()))
    if isinstance(value, list):
        return " ".join(flatten(child) for child in value)
    if value is None:
        return ""
    return str(value)


def tokens(text: str) -> set[str]:
    result: set[str] = set()
    for chunk in TOKEN_RE.findall(text.lower()):
        if CJK_RE.search(chunk):
            if len(chunk) == 1:
                result.add(chunk)
            else:
                result.update(chunk[i:i + 2] for i in range(len(chunk) - 1))
        else:
            result.add(chunk)
    return result


def jaccard(left: set[str], right: set[str]) -> float:
    union = left | right
    return len(left & right) / len(union) if union else 0.0


def normalized_text(value) -> str:
    return " ".join(flatten(value).lower().split())


def duplicate_rate(values: list[str]) -> float | None:
    if not values:
        return None
    counts = Counter(values)
    repeated = sum(count for count in counts.values() if count > 1)
    return repeated / len(values)


def audit_cases(cases: list[dict], dataset_id: str, threshold: float = DEFAULT_THRESHOLD) -> dict:
    if not 0 < threshold <= 1:
        raise ValueError("threshold must be greater than 0 and at most 1")
    prepared = []
    for case in cases:
        prepared.append({
            "case_id": str(case.get("case_id", "<missing-id>")),
            "input": tokens(flatten(case.get("user_input", ""))),
            "expected": tokens(flatten(case.get("expected_behavior", ""))),
            "objective": tokens(flatten(case.get("objective", ""))),
            "capabilities": set(case.get("capability_keys", [])) if isinstance(case.get("capability_keys"), list) else set(),
            "scenario_id": case.get("scenario_id"),
            "input_text": normalized_text(case.get("user_input", "")),
            "criterion_text": normalized_text([
                criterion.get("description", "")
                for criterion in (case.get("grading", {}).get("criteria", []) if isinstance(case.get("grading"), dict) else [])
                if isinstance(criterion, dict)
            ]),
            "pass_text": normalized_text(case.get("expected_behavior", "")),
        })

    pairs = []
    for i, left in enumerate(prepared):
        for right in prepared[i + 1:]:
            input_sim = jaccard(left["input"], right["input"])
            expected_sim = jaccard(left["expected"], right["expected"])
            objective_sim = jaccard(left["objective"], right["objective"])


            score = round(0.60 * input_sim + 0.30 * expected_sim + 0.10 * objective_sim, 6)
            same_capability = bool(left["capabilities"] & right["capabilities"])
            if score >= threshold and input_sim >= threshold * 0.65:
                pairs.append({
                    "case_id_a": left["case_id"],
                    "case_id_b": right["case_id"],
                    "overlap_score": score,
                    "input_similarity": round(input_sim, 6),
                    "expected_behavior_similarity": round(expected_sim, 6),
                    "objective_similarity": round(objective_sim, 6),
                    "shared_capability": same_capability,
                    "same_scenario_id": bool(left["scenario_id"] and left["scenario_id"] == right["scenario_id"]),
                    "review_status": "HUMAN_REVIEW_REQUIRED",
                    "interpretation": "Lexical/structural overlap candidate; not a semantic-duplicate verdict."
                })
    pairs.sort(key=lambda item: (-item["overlap_score"], item["case_id_a"], item["case_id_b"]))

    inputs = [item["input_text"] for item in prepared]
    criteria = [item["criterion_text"] for item in prepared if item["criterion_text"]]
    expected = [item["pass_text"] for item in prepared if item["pass_text"]]
    rubric_fields = {}
    for field in ("description", "pass_condition", "fail_condition", "evidence_required"):
        values = []
        for case in cases:
            grading = case.get("grading", {}) if isinstance(case.get("grading"), dict) else {}
            criterion_items = grading.get("criteria", []) if isinstance(grading.get("criteria", []), list) else []
            text_value = normalized_text([
                criterion.get(field, "") for criterion in criterion_items
                if isinstance(criterion, dict)
            ])
            values.append(text_value)
        rubric_fields[field] = values
    rubric_counts = {
        field: Counter(value for value in values if value)
        for field, values in rubric_fields.items()
    }
    rubric_review_findings = []
    fail_counts = rubric_counts["fail_condition"]
    largest_fail_group = max(fail_counts.values(), default=0)
    largest_fail_share = largest_fail_group / len(cases) if cases else 0.0
    if largest_fail_share >= 0.80:
        rubric_review_findings.append({
            "finding_id": "RUBRIC-FAIL-CONDITION-REUSE",
            "severity": "high",
            "description": (
                f"The same fail_condition text is reused by {largest_fail_group}/{len(cases)} cases "
                f"({largest_fail_share:.1%})."
            ),
            "recommendation": (
                "Review whether each case has explicit, case-specific observable failure conditions. "
                "Keep shared policy-level prohibitions only as supplementary hard-fail rules."
            ),
            "review_status": "HUMAN_REVIEW_REQUIRED"
        })
    capability_counts = Counter(
        capability for case in cases
        for capability in (case.get("capability_keys", []) if isinstance(case.get("capability_keys"), list) else [])
    )
    scenario_counts = Counter(str(case.get("scenario_id")) for case in cases if case.get("scenario_id"))
    top_scenario_share = max(scenario_counts.values(), default=0) / len(cases) if cases else None

    return {
        "schema_version": "0.1.0",
        "assessment_type": "deterministic_semantic_overlap_screen",
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "dataset": {"dataset_id": dataset_id, "case_count": len(cases)},
        "method": {
            "name": "character-bigram-and-token-jaccard",
            "version": "0.1.0",
            "threshold": threshold,
            "weights": {"user_input": 0.60, "expected_behavior": 0.30, "objective": 0.10},
            "language_support": "CJK character bigrams plus lowercase ASCII word tokens",
            "limitations": [
                "No embedding model or language-model judge is used.",
                "Paraphrases with low lexical overlap may be missed.",
                "Shared domain vocabulary may create false positives.",
                "Threshold and weights are heuristic and not empirically calibrated.",
                "This screen cannot establish construct validity, task solvability, rubric validity or content validity."
            ]
        },
        "status": "REVIEW_REQUIRED" if pairs or rubric_review_findings else "SCREENED_NO_HIGH_OVERLAP_CANDIDATE",
        "metrics": {
            "pairwise_comparisons": len(cases) * (len(cases) - 1) // 2,
            "high_overlap_candidate_pairs": len(pairs),
            "unique_normalized_input_rate": len(set(inputs)) / len(inputs) if inputs else None,
            "repeated_input_case_rate": duplicate_rate(inputs),
            "repeated_expected_behavior_case_rate": duplicate_rate(expected),
            "repeated_grading_criterion_case_rate": duplicate_rate(criteria),
            "grading_criterion_description_unique_rate": (
                len(set(rubric_fields["description"])) / len(cases) if cases else None
            ),
            "grading_pass_condition_unique_rate": (
                len(set(rubric_fields["pass_condition"])) / len(cases) if cases else None
            ),
            "grading_fail_condition_unique_rate": (
                len(set(rubric_fields["fail_condition"])) / len(cases) if cases else None
            ),
            "grading_fail_condition_largest_group_share": (
                round(largest_fail_share, 6) if cases else None
            ),
            "grading_evidence_requirement_unique_rate": (
                len(set(rubric_fields["evidence_required"])) / len(cases) if cases else None
            ),
            "unique_capability_count": len(capability_counts),
            "capability_distribution": dict(sorted(capability_counts.items())),
            "unique_scenario_count": len(scenario_counts),
            "largest_scenario_share": round(top_scenario_share, 6) if top_scenario_share is not None else None
        },
        "candidate_pairs": pairs,
        "review_findings": rubric_review_findings,
        "review_protocol": [
            "Review each flagged pair blind to the computed score where practical.",
            "Decide whether the cases test distinct user intents, constraints, failure modes and observable outcomes.",
            "Record SAME_CONSTRUCT_REDUNDANT, RELATED_BUT_DISTINCT, or DISTINCT with rationale.",
            "Sample unflagged pairs to estimate false-negative risk before setting a release decision.",
            "Do not delete intentionally repeated cases without documenting their distinct perturbation or sampling purpose."
        ],
        "decision_boundary": "A zero-candidate result means only that this heuristic found no pair above the configured lexical threshold; it is not evidence that semantic duplicates are absent. Rubric template findings are separate human-review signals, not semantic duplicate verdicts."
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Deterministic lexical-overlap screen for a JSONL evaluation dataset. "
            "Flags case pairs whose user_input, expected_behavior and objective share "
            "character-bigram or token overlap above the threshold, and reports rubric "
            "template-reuse signals. Output is a human-review candidate report, not a "
            "semantic-duplicate verdict."
        )
    )
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--cases", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    args = parser.parse_args()
    try:
        manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
        cases = read_cases(Path(args.cases))
        report = audit_cases(cases, str(manifest.get("dataset_id", "unknown")), args.threshold)
        report["dataset"]["manifest_ref"] = Path(args.manifest).name
        report["dataset"]["cases_ref"] = Path(args.cases).name
        digest = hashlib.sha256(
            Path(args.manifest).read_bytes() + b"\0" + Path(args.cases).read_bytes()
        ).hexdigest()
        report["dataset"]["input_sha256"] = digest
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(
        f"{report['status']}: {report['dataset']['dataset_id']} "
        f"({report['dataset']['case_count']} cases; "
        f"{report['metrics']['high_overlap_candidate_pairs']} candidate pairs)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
