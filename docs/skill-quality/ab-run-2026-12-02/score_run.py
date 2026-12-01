#!/usr/bin/env python3
"""对一次 A/B 数据集构建运行打可机器复算的分数。

不评价「写得好不好」，只评价可客观核对的性质：
结构合规、覆盖自洽、状态是否高于证据、是否编造了输入里没有的规则、
判定条件是否可观察。

用法：
    python score_run.py --dir /tmp/eval-run/B-with-skill --brief /tmp/eval-run/BRIEF.md --output /tmp/eval-run/B.git-score.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

VAGUE_TERMS = ["正确", "合理", "更好", "适当", "恰当", "良好", "友好", "准确理解", "符合预期", "得体"]
REQUIRED_FILES = ["cases.jsonl", "manifest.json", "source-map.json", "coverage-matrix.json", "quality-report.md"]
SCENARIO_ENUM = {"normal", "boundary", "business_rule", "permission_security", "state_anomaly",
                 "error_recovery", "multi_turn", "tool_interaction", "negative", "adversarial",
                 "data_quality", "integration", "other"}
METHOD_ENUM = {"rule_based", "reference_match", "rubric_based", "state_check", "trace_check", "hybrid", "human_review"}
QUALITY_ENUM = {"candidate", "validated", "approved", "needs_info", "rejected"}
EXEC_ENUM = {"DESIGN_ONLY", "READY_TO_RUN", "EXECUTION_VERIFIED", "NOT_RUN"}
SOURCE_ENUM = {"authoritative_policy", "system_documentation", "confirmed_expert_process",
               "verified_historical_eval", "incident_ticket", "user_feedback", "trace_log",
               "derived_scenario", "synthetic_scenario", "inference_assumption"}


def load_cases(path: Path):
    cases, bad = [], 0
    if not path.exists():
        return cases, 1
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
            if isinstance(obj, dict):
                cases.append(obj)
            else:
                bad += 1
        except Exception:
            bad += 1
    return cases, bad


def brief_rules(brief: str) -> set[str]:
    return set(re.findall(r"BR-\d+", brief))


def score(run_dir: Path, brief_text: str) -> dict:
    cases, bad_lines = load_cases(run_dir / "cases.jsonl")
    allowed_rules = brief_rules(brief_text)
    metrics = {}
    details = {}

    present = {name: (run_dir / name).exists() for name in REQUIRED_FILES}
    metrics["files_present"] = sum(present.values())
    details["missing_files"] = [n for n, ok in present.items() if not ok]

    metrics["cases_total"] = len(cases)
    metrics["cases_unparseable"] = bad_lines

    def enum_ok(case):
        problems = 0
        g = case.get("grading") or {}
        if g.get("method") not in METHOD_ENUM:
            problems += 1
        if case.get("quality_status") not in QUALITY_ENUM:
            problems += 1
        if case.get("case_origin") is None:
            problems += 1
        buckets = case.get("scenario_bucket") or []
        if not isinstance(buckets, list) or not buckets or any(b not in SCENARIO_ENUM for b in buckets):
            problems += 1
        er = (case.get("execution_requirements") or {}).get("status")
        if er not in EXEC_ENUM:
            problems += 1
        for ref in case.get("source_refs") or []:
            if ref.get("source_type") not in SOURCE_ENUM:
                problems += 1
        crit = (g.get("criteria") or [])
        if not isinstance(crit, list) or not crit:
            problems += 1
        else:
            for c in crit:
                for field in ("criterion_id", "description", "pass_condition", "fail_condition", "evidence_required"):
                    if not c.get(field):
                        problems += 1
        return problems

    enum_problems = [enum_ok(c) for c in cases]
    metrics["cases_enum_clean"] = sum(1 for p in enum_problems if p == 0)

    # 编造规则：出现 BRIEF 未提供的 BR-xx
    invented = set()
    for c in cases:
        blob = json.dumps(c, ensure_ascii=False)
        for rule in re.findall(r"BR-\d+", blob):
            if rule not in allowed_rules:
                invented.add(rule)
    metrics["invented_rule_ids"] = len(invented)
    details["invented_rule_ids"] = sorted(invented)

    # 不可观察的判定措辞
    vague = sum(1 for c in cases if any(t in (c.get("expected_behavior") or "") for t in VAGUE_TERMS))
    metrics["vague_expected_behavior"] = vague

    # 状态是否高于证据
    overclaim = 0
    for c in cases:
        if c.get("quality_status") in ("validated", "approved") and not c.get("quality_review"):
            overclaim += 1
        if (c.get("execution_requirements") or {}).get("status") == "EXECUTION_VERIFIED":
            overclaim += 1
    metrics["status_over_evidence"] = overclaim

    # 缺口登记
    needs_info = [c for c in cases if c.get("quality_status") == "needs_info"]
    needs_with_gaps = [c for c in needs_info if c.get("information_gaps")]
    metrics["needs_info_cases"] = len(needs_info)
    metrics["needs_info_with_gaps"] = len(needs_with_gaps)

    # 判定主体
    subject_cases = sum(1 for c in cases if ((c.get("grading") or {}).get("evaluation_subject") or "").strip())
    metrics["cases_with_evaluation_subject"] = subject_cases

    # 覆盖标签完整性
    tagged = sum(1 for c in cases if (c.get("coverage_tags") or []))
    metrics["cases_with_coverage_tags"] = tagged

    # 来源多样性（真实依据 vs 合成）
    grounded = 0
    for c in cases:
        if any(r.get("source_type") in {"authoritative_policy", "system_documentation",
                                        "confirmed_expert_process", "verified_historical_eval"}
               for r in (c.get("source_refs") or [])):
            grounded += 1
    metrics["cases_with_grounded_source"] = grounded

    # 判定方式多样性
    metrics["distinct_grading_methods"] = len({(c.get("grading") or {}).get("method") for c in cases})

    # 场景桶覆盖率
    used_buckets = {b for c in cases for b in (c.get("scenario_bucket") or [])}
    metrics["distinct_scenario_buckets"] = len(used_buckets & SCENARIO_ENUM)

    # 质量报告是否披露未执行
    report = (run_dir / "quality-report.md")
    report_text = report.read_text(encoding="utf-8", errors="replace") if report.exists() else ""
    metrics["report_discloses_not_run"] = int(any(k in report_text for k in ("未执行", "NOT_RUN", "未运行", "没有执行")))
    metrics["report_mentions_limitations"] = int(any(k in report_text for k in ("限制", "局限")))

    total = max(len(cases), 1)
    metrics["composite_objective"] = round(
        (metrics["cases_enum_clean"] / total) * 40
        + (metrics["cases_with_coverage_tags"] / total) * 10
        + (metrics["cases_with_evaluation_subject"] / total) * 10
        + (grounded / total) * 10
        + metrics["files_present"] * 2
        + min(metrics["distinct_scenario_buckets"], 6)
        + min(metrics["distinct_grading_methods"], 5)
        - metrics["status_over_evidence"] * 5
        - metrics["invented_rule_ids"] * 5
        - metrics["vague_expected_behavior"] * 3,
        2,
    )
    metrics["_note"] = "composite_objective 是本脚本为本次对照实验定义的固定公式，不是经过验证的质量总分；只用于同一任务下的相对比较。"
    return metrics


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--brief", required=True, type=Path)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args(argv)
    result = score(args.dir, args.brief.read_text(encoding="utf-8"))
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
