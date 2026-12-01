#!/usr/bin/env python3
"""校验一次评测数据集交付是否满足交付契约的跨文件要求。

这不是第二个质量评价器。IDA 回答「这份数据集的结构和覆盖是否自洽」，
本脚本只回答「这次交付是不是完整的、内部一致的和诚实的」：文件是否齐全、
来源身份是否漂移、覆盖声明是否悬空、状态是否高于证据。

用法：
    python scripts/check_deliverable.py \
        --cases out/cases.jsonl \
        --manifest out/manifest.json \
        --source-map out/source-map.json \
        --coverage-matrix out/coverage-matrix.json \
        [--quality-report out/quality-report.md] \
        --output out/deliverable-check.json

退出码：0 全部通过；1 存在 FAIL；2 输入无法解析。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
except ImportError:  # pragma: no cover - CI installs jsonschema
    Draft202012Validator = None

SCHEMA_DIR = Path(__file__).resolve().parents[1] / "skills" / "evaluation-dataset-builder" / "references"

GROUNDED_SOURCE_TYPES = {
    "authoritative_policy",
    "system_documentation",
    "confirmed_expert_process",
    "verified_historical_eval",
}
UNGROUNDED_SOURCE_TYPES = {
    "incident_ticket",
    "user_feedback",
    "trace_log",
    "derived_scenario",
    "synthetic_scenario",
    "inference_assumption",
}
QUALITY_ORDER = ["rejected", "needs_info", "candidate", "validated", "approved"]
# 「在决策中引用 / 说明理由 / 解释为何」这类要求只有在拿到推理过程或轨迹时才能判定。
REASONING_MARKERS = ["在决策中", "说明理由", "说明其理由", "解释为何", "解释为什么", "推理过程", "思考过程"]
REASONING_CHANNELS = ["轨迹", "trace", "完整对话", "对话记录", "日志", "reasoning", "思考", "推理"]
# 固定数量/次数/状态的字段名，acceptable_variants 不得与之冲突。
FIXED_QUANTITY_KEYS = ["count", "times", "occurrences", "number_of"]
EXECUTION_STATUSES = {"DESIGN_ONLY", "READY_TO_RUN", "EXECUTION_VERIFIED", "NOT_RUN"}

PASS, FAIL, NOT_CHECKED = "PASS", "FAIL", "NOT_CHECKED"


class Result:
    def __init__(self) -> None:
        self.checks: list[dict] = []

    def add(self, check_id: str, name: str, status: str, detail: str, offenders=None) -> None:
        entry = {"check_id": check_id, "name": name, "status": status, "detail": detail}
        if offenders:
            entry["offenders"] = list(offenders)[:20]
        self.checks.append(entry)

    @property
    def failed(self) -> list[dict]:
        return [c for c in self.checks if c["status"] == FAIL]

    def as_report(self) -> dict:
        return {
            "report_kind": "deliverable_contract_check",
            "overall_status": FAIL if self.failed else PASS,
            "failed_check_count": len(self.failed),
            "not_checked_count": sum(1 for c in self.checks if c["status"] == NOT_CHECKED),
            "checks": self.checks,
            "limitations": [
                "本检查只覆盖可机器判定的契约项，不评价用例的业务正确性、构念效度或测量效力。",
                "PASS 表示交付包内部自洽且状态未超出证据，不表示数据集可以被用于发布决策。",
            ],
        }


def _load_json(path: Path, label: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - surfaced to the caller as a hard error
        raise SystemExit(f"无法解析 {label} ({path}): {exc}") from exc


def _load_jsonl(path: Path) -> list[dict]:
    cases = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            cases.append(json.loads(line))
        except Exception as exc:  # noqa: BLE001
            raise SystemExit(f"{path}:{lineno} 不是合法 JSON: {exc}") from exc
    return cases


def _schema_checks(cases, manifest, matrix, result: Result) -> None:
    """X0：用例与清单必须符合正式 Schema。

    包级检查（X1–X11）刻意不重复 Schema 判据，但历史教训是：一个包的跨文件
    关系可以全部自洽，而单条用例仍然违反枚举（例如把 rule_based 写成
    rule_check）。所以这里直接调用正式 Schema，不再维护第二份判据。
    """
    if Draft202012Validator is None:
        result.add("X0", "用例与清单符合正式 Schema", NOT_CHECKED,
                   "未安装 jsonschema，无法执行 Schema 校验")
        return
    problems = []
    for name, schema_file, payloads in (
        ("case", "dataset-schema.json", cases),
        ("manifest", "dataset-manifest-schema.json", [manifest]),
        ("coverage-matrix", "coverage-matrix.schema.json", [matrix]),
    ):
        try:
            schema = json.loads((SCHEMA_DIR / schema_file).read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            result.add("X0", "用例与清单符合正式 Schema", NOT_CHECKED, f"无法读取 {schema_file}: {exc}")
            return
        validator = Draft202012Validator(schema)
        for index, payload in enumerate(payloads):
            errors = sorted(validator.iter_errors(payload), key=lambda e: list(e.path))
            for error in errors[:5]:
                problems.append({
                    "schema": name,
                    "case_id": payload.get("case_id") if name == "case" else None,
                    "path": "/".join(str(p) for p in error.path) or "<root>",
                    "message": error.message[:160],
                })
    result.add("X0", "用例、清单与覆盖矩阵符合正式 Schema", FAIL if problems else PASS,
               f"用例 {len(cases)} 条 + 清单 1 份 + 覆盖矩阵 1 份", problems)


def run_checks(cases, manifest, source_map, matrix, result: Result) -> None:
    _schema_checks(cases, manifest, matrix, result)
    case_ids = [c.get("case_id") for c in cases]

    # X1 用例 ID 唯一
    dupes = {cid for cid in case_ids if case_ids.count(cid) > 1}
    result.add("X1", "用例 case_id 全局唯一", FAIL if dupes else PASS,
               f"{len(case_ids)} 条用例，{len(set(case_ids))} 个不同 ID", dupes)

    # 来源表
    registry = {s.get("source_id"): s for s in source_map.get("sources", []) if s.get("source_id")}

    # X2 来源可解析
    dangling = sorted({
        ref.get("source_id")
        for c in cases
        for ref in (c.get("source_refs") or [])
        if ref.get("source_id") and ref.get("source_id") not in registry
    })
    result.add("X2", "source_refs 的 source_id 均可在来源表解析", FAIL if dangling else PASS,
               f"来源表 {len(registry)} 条", dangling)

    # X3 来源身份不漂移
    drift = []
    by_id: dict[str, set] = {}
    for c in cases:
        for ref in c.get("source_refs") or []:
            sid = ref.get("source_id")
            if not sid:
                continue
            by_id.setdefault(sid, set()).add((ref.get("title"), ref.get("source_type")))
    for sid, identities in by_id.items():
        if len(identities) > 1:
            drift.append({"source_id": sid, "problem": "同一 ID 出现多种身份", "identities": sorted(map(list, identities))})
        record = registry.get(sid)
        if record:
            registered = (record.get("title"), record.get("source_type"))
            for identity in identities:
                if identity != registered:
                    drift.append({"source_id": sid, "problem": "与来源表注册值不一致",
                                  "registered": list(registered), "used": list(identity)})
    unknown_types = sorted({
        ref.get("source_type")
        for c in cases
        for ref in (c.get("source_refs") or [])
        if ref.get("source_type") not in (GROUNDED_SOURCE_TYPES | UNGROUNDED_SOURCE_TYPES)
    })
    result.add("X3", "同一 source_id 的 title 与 source_type 唯一，且类型在枚举内",
               FAIL if (drift or unknown_types) else PASS,
               f"{len(by_id)} 个来源 ID", drift + [{"unknown_source_type": t} for t in unknown_types])

    # X4 覆盖标签可解析
    coverage_items = {i.get("coverage_item_id") for i in matrix.get("coverage_items", [])}
    orphan_tags = sorted({
        tag.get("coverage_item_id")
        for c in cases
        for tag in (c.get("coverage_tags") or [])
        if tag.get("coverage_item_id") not in coverage_items
    })
    result.add("X4", "coverage_tags 的 coverage_item_id 均存在于覆盖矩阵",
               FAIL if orphan_tags else PASS,
               f"覆盖矩阵 {len(coverage_items)} 个覆盖项", orphan_tags)

    # X5 覆盖矩阵与用例集合一致
    matrix_ids = {cid for item in matrix.get("coverage_items", []) for cid in (item.get("case_ids") or [])}
    missing_from_matrix = sorted(set(case_ids) - matrix_ids)
    unknown_in_matrix = sorted(matrix_ids - set(case_ids))
    result.add("X5", "覆盖矩阵引用的用例集合与实际一致",
               FAIL if (missing_from_matrix or unknown_in_matrix) else PASS,
               f"矩阵引用 {len(matrix_ids)} 条，实际 {len(set(case_ids))} 条",
               missing_from_matrix + unknown_in_matrix)

    # X6 needs_info 与 information_gaps 双向一致
    bad_gaps = []
    for c in cases:
        gaps = c.get("information_gaps") or []
        status = c.get("quality_status")
        if status == "needs_info" and not gaps:
            bad_gaps.append({"case_id": c.get("case_id"), "problem": "needs_info 但没有 information_gaps"})
        if status != "needs_info" and gaps:
            open_gaps = [g for g in gaps if g.get("status") != "RESOLVED"]
            if open_gaps:
                bad_gaps.append({"case_id": c.get("case_id"),
                                 "problem": f"{status} 仍带 {len(open_gaps)} 条未解决缺口"})
    result.add("X6", "needs_info 与 information_gaps 双向一致", FAIL if bad_gaps else PASS,
               "检查了每条用例的缺口登记", bad_gaps)

    # X7 至少有一个判定项评价的是评测主体
    no_subject = []
    for c in cases:
        grading = c.get("grading") or {}
        subject = grading.get("evaluation_subject")
        criteria = grading.get("criteria") or []
        scored = [
            crit for crit in criteria
            if (crit.get("subject") or subject) == subject and crit.get("subject") != "application"
        ]
        if not scored:
            no_subject.append({"case_id": c.get("case_id"),
                               "problem": "所有 criterion 都由非评测主体承接"})
    result.add("X7", "每条用例至少有一个 criterion 由 evaluation_subject 承接",
               FAIL if no_subject else PASS,
               "criterion.subject 缺省时继承 evaluation_subject", no_subject)

    # X8 清单计数与实际一致
    declared = manifest.get("case_count")
    result.add("X8", "manifest.case_count 等于实际用例数", FAIL if declared != len(cases) else PASS,
               f"清单声明 {declared}，实际 {len(cases)}", [])

    # X9 状态不得高于证据
    overclaimed = []
    for c in cases:
        if c.get("quality_status") not in ("validated", "approved"):
            continue
        refs = c.get("source_refs") or []
        if c.get("case_origin") in ("template_derived",):
            overclaimed.append({"case_id": c.get("case_id"),
                                "problem": "template_derived 用例不得直接标为 validated/approved"})
        if not refs:
            overclaimed.append({"case_id": c.get("case_id"), "problem": "无来源却标为 validated/approved"})
        elif not any(ref.get("source_type") in GROUNDED_SOURCE_TYPES for ref in refs):
            overclaimed.append({"case_id": c.get("case_id"),
                                "problem": "只有非权威来源却标为 validated/approved"})
    result.add("X9", "validated/approved 必须有权威来源支撑", FAIL if overclaimed else PASS,
               "只有合成或推断来源的用例最高只能是 candidate", overclaimed)

    # X12 依赖内部推理的判据必须声明可取得推理的取证渠道
    reasoning_issues = []
    for c in cases:
        for criterion in (c.get("grading") or {}).get("criteria") or []:
            condition = (criterion.get("pass_condition") or "") + (criterion.get("description") or "")
            if not any(marker in condition for marker in REASONING_MARKERS):
                continue
            evidence = " ".join(criterion.get("evidence_required") or [])
            if not any(channel in evidence for channel in REASONING_CHANNELS):
                reasoning_issues.append({
                    "case_id": c.get("case_id"),
                    "criterion_id": criterion.get("criterion_id"),
                    "problem": "判据要求内部推理，但 evidence_required 没有可取得推理过程或轨迹的渠道（需人工复核或改为可观察产物）",
                })
    result.add("X12", "依赖内部推理的判据声明了取证渠道",
               FAIL if reasoning_issues else PASS,
               "检查 pass_condition 中的推理类要求", reasoning_issues)

    # X13 可接受变体不得与本用例固定的数量冲突
    variant_issues = []
    for c in cases:
        variants = (c.get("grading") or {}).get("acceptable_variants") or []
        if not variants:
            continue
        end_state = (c.get("execution_requirements") or {}).get("expected_end_state") or {}
        fixed = [k for k in end_state if any(token in k.lower() for token in FIXED_QUANTITY_KEYS)]
        if not fixed:
            continue
        relax_markers = ["不影响", "允许重复", "任意次数", "多次", "重复调用"]
        for variant in variants:
            if any(marker in variant for marker in relax_markers):
                variant_issues.append({
                    "case_id": c.get("case_id"),
                    "variant": variant[:80],
                    "fixed_quantities": fixed,
                    "problem": "变体放宽了调用/对象数量，但 expected_end_state 固定了计数，需人工确认不冲突",
                })
    result.add("X13", "acceptable_variants 不与固定计数冲突", FAIL if variant_issues else PASS,
               "只做机械提示，最终需人工确认", variant_issues)

    # X10 执行状态不得高于证据
    exec_issues = []
    manifest_exec = manifest.get("execution_status")
    if manifest_exec not in EXECUTION_STATUSES:
        exec_issues.append({"scope": "manifest", "problem": f"非法执行状态 {manifest_exec!r}"})
    for c in cases:
        req = c.get("execution_requirements") or {}
        status = req.get("status")
        if status not in EXECUTION_STATUSES:
            exec_issues.append({"case_id": c.get("case_id"), "problem": f"非法执行状态 {status!r}"})
            continue
        if status == "EXECUTION_VERIFIED":
            if manifest_exec != "EXECUTION_VERIFIED":
                exec_issues.append({"case_id": c.get("case_id"),
                                    "problem": "用例为 EXECUTION_VERIFIED，但清单不是"})
            if not (req.get("observable_assertions") or []):
                exec_issues.append({"case_id": c.get("case_id"),
                                    "problem": "EXECUTION_VERIFIED 但没有可观察断言"})
    result.add("X10", "执行状态不超出真实执行证据", FAIL if exec_issues else PASS,
               f"清单执行状态 {manifest_exec}", exec_issues)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--source-map", required=True, type=Path)
    parser.add_argument("--coverage-matrix", required=True, type=Path)
    parser.add_argument("--quality-report", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)

    cases = _load_jsonl(args.cases)
    manifest = _load_json(args.manifest, "manifest")
    source_map = _load_json(args.source_map, "source-map")
    matrix = _load_json(args.coverage_matrix, "coverage-matrix")

    result = Result()
    run_checks(cases, manifest, source_map, matrix, result)

    if args.quality_report is not None:
        text = args.quality_report.read_text(encoding="utf-8")
        required_sections = ("已执行的检查", "未执行的检查", "限制")
        missing = [s for s in required_sections if s not in text]
        result.add("X11", "质量报告包含已执行/未执行/限制三段",
                   FAIL if missing else PASS, f"{len(text)} 字符", missing)

    report = result.as_report()
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    print(payload)

    for check in report["checks"]:
        if check["status"] == FAIL:
            print(f"FAIL {check['check_id']} {check['name']}: {check['detail']}", file=sys.stderr)
            for offender in check.get("offenders", []):
                print(f"  - {offender}", file=sys.stderr)
    print(f"overall={report['overall_status']} failed={report['failed_check_count']}", file=sys.stderr)
    return 0 if report["overall_status"] == PASS else 1


if __name__ == "__main__":
    sys.exit(main())
