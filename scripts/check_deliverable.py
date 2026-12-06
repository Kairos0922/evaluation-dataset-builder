#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
except ImportError:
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

REASONING_MARKERS = ["in the decision", "explain why", "explain the reason", "reasoning", "thought process", "reasoning process"]
REASONING_CHANNELS = ["trace", "trajectory", "conversation record", "log", "reasoning"]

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
                "This check covers deterministic contract items only. It does not judge business correctness, construct validity, or measurement validity.",
                "PASS means the package is internally consistent and status does not exceed evidence. It does not mean the dataset is ready for a release decision.",
            ],
        }


def _load_json(path: Path, label: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"Cannot parse {label} ({path}): {exc}") from exc


def _load_jsonl(path: Path) -> list[dict]:
    cases = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            cases.append(json.loads(line))
        except Exception as exc:
            raise SystemExit(f"{path}:{lineno} is not valid JSON: {exc}") from exc
    return cases


def _schema_checks(cases, manifest, matrix, result: Result) -> None:
    if Draft202012Validator is None:
        result.add("X0", "Cases and manifest match the schema", NOT_CHECKED,
                   "jsonschema is not installed; schema check skipped")
        return
    problems = []
    for name, schema_file, payloads in (
        ("case", "dataset-schema.json", cases),
        ("manifest", "dataset-manifest-schema.json", [manifest]),
        ("coverage-matrix", "coverage-matrix.schema.json", [matrix]),
    ):
        try:
            schema = json.loads((SCHEMA_DIR / schema_file).read_text(encoding="utf-8"))
        except Exception as exc:
            result.add("X0", "Cases and manifest match the schema", NOT_CHECKED, f"Cannot read {schema_file}: {exc}")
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
    result.add("X0", "Cases, manifest, and coverage matrix match the schema", FAIL if problems else PASS,
               f"{len(cases)} cases + 1 manifest + 1 coverage matrix", problems)


def run_checks(cases, manifest, source_map, matrix, result: Result) -> None:
    _schema_checks(cases, manifest, matrix, result)
    case_ids = [c.get("case_id") for c in cases]


    dupes = {cid for cid in case_ids if case_ids.count(cid) > 1}
    result.add("X1", "case_id is globally unique", FAIL if dupes else PASS,
               f"{len(case_ids)} cases, {len(set(case_ids))} distinct IDs", dupes)


    registry = {s.get("source_id"): s for s in source_map.get("sources", []) if s.get("source_id")}


    dangling = sorted({
        ref.get("source_id")
        for c in cases
        for ref in (c.get("source_refs") or [])
        if ref.get("source_id") and ref.get("source_id") not in registry
    })
    result.add("X2", "Every source_id resolves in the source map", FAIL if dangling else PASS,
               f"{len(registry)} source map entries", dangling)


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
            drift.append({"source_id": sid, "problem": "The same ID has multiple identities", "identities": sorted(map(list, identities))})
        record = registry.get(sid)
        if record:
            registered = (record.get("title"), record.get("source_type"))
            for identity in identities:
                if identity != registered:
                    drift.append({"source_id": sid, "problem": "Does not match the value registered in the source map",
                                  "registered": list(registered), "used": list(identity)})
    unknown_types = sorted({
        ref.get("source_type")
        for c in cases
        for ref in (c.get("source_refs") or [])
        if ref.get("source_type") not in (GROUNDED_SOURCE_TYPES | UNGROUNDED_SOURCE_TYPES)
    })
    result.add("X3", "Source title and type are unique and use the enum",
               FAIL if (drift or unknown_types) else PASS,
               f"{len(by_id)} source IDs", drift + [{"unknown_source_type": t} for t in unknown_types])


    coverage_items = {i.get("coverage_item_id") for i in matrix.get("coverage_items", [])}
    orphan_tags = sorted({
        tag.get("coverage_item_id")
        for c in cases
        for tag in (c.get("coverage_tags") or [])
        if tag.get("coverage_item_id") not in coverage_items
    })
    result.add("X4", "Every coverage tag resolves in the matrix",
               FAIL if orphan_tags else PASS,
               f"{len(coverage_items)} coverage items in the matrix", orphan_tags)


    matrix_ids = {cid for item in matrix.get("coverage_items", []) for cid in (item.get("case_ids") or [])}
    missing_from_matrix = sorted(set(case_ids) - matrix_ids)
    unknown_in_matrix = sorted(matrix_ids - set(case_ids))
    result.add("X5", "Matrix case set equals the actual case set",
               FAIL if (missing_from_matrix or unknown_in_matrix) else PASS,
               f"Matrix references {len(matrix_ids)} cases; actual count is {len(set(case_ids))}",
               missing_from_matrix + unknown_in_matrix)


    bad_gaps = []
    for c in cases:
        gaps = c.get("information_gaps") or []
        status = c.get("quality_status")
        if status == "needs_info" and not gaps:
            bad_gaps.append({"case_id": c.get("case_id"), "problem": "needs_info but information_gaps is empty"})
        if status != "needs_info" and gaps:
            open_gaps = [g for g in gaps if g.get("status") != "RESOLVED"]
            if open_gaps:
                bad_gaps.append({"case_id": c.get("case_id"),
                                 "problem": f"{status} still has {len(open_gaps)} unresolved gaps"})
    result.add("X6", "needs_info and information gaps agree", FAIL if bad_gaps else PASS,
               "Checked the information gap records on every case", bad_gaps)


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
                               "problem": "All criteria are assigned to a subject other than the evaluation subject"})
    result.add("X7", "Each case has a criterion for the evaluation subject",
               FAIL if no_subject else PASS,
               "criterion.subject inherits evaluation_subject when omitted", no_subject)


    declared = manifest.get("case_count")
    result.add("X8", "manifest.case_count equals the case count", FAIL if declared != len(cases) else PASS,
               f"Manifest declares {declared}; actual count is {len(cases)}", [])


    overclaimed = []
    for c in cases:
        if c.get("quality_status") not in ("validated", "approved"):
            continue
        refs = c.get("source_refs") or []
        if c.get("case_origin") in ("template_derived",):
            overclaimed.append({"case_id": c.get("case_id"),
                                "problem": "A template_derived case must not be marked validated/approved directly"})
        if not refs:
            overclaimed.append({"case_id": c.get("case_id"), "problem": "Marked validated/approved without any sources"})
        elif not any(ref.get("source_type") in GROUNDED_SOURCE_TYPES for ref in refs):
            overclaimed.append({"case_id": c.get("case_id"),
                                "problem": "Marked validated/approved with only non-authoritative sources"})
    result.add("X9", "validated or approved requires grounded sources", FAIL if overclaimed else PASS,
               "Cases backed only by synthetic or inferred sources can be at most candidate", overclaimed)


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
                    "problem": "The criterion requires internal reasoning, but evidence_required has no channel that captures the reasoning process or trajectory (requires manual review or a change to an observable artifact)",
                })
    result.add("X12", "Reasoning criteria declare an evidence channel",
               FAIL if reasoning_issues else PASS,
               "Checked the reasoning requirements in pass_condition", reasoning_issues)


    variant_issues = []
    for c in cases:
        variants = (c.get("grading") or {}).get("acceptable_variants") or []
        if not variants:
            continue
        end_state = (c.get("execution_requirements") or {}).get("expected_end_state") or {}
        fixed = [k for k in end_state if any(token in k.lower() for token in FIXED_QUANTITY_KEYS)]
        if not fixed:
            continue
        relax_markers = ["does not affect", "duplicates are allowed", "any number of times", "multiple times", "repeated calls"]
        for variant in variants:
            if any(marker in variant for marker in relax_markers):
                variant_issues.append({
                    "case_id": c.get("case_id"),
                    "variant": variant[:80],
                    "fixed_quantities": fixed,
                    "problem": "The variant relaxes the call/object count, but expected_end_state fixes the count; confirm manually that they do not conflict",
                })
    result.add("X13", "Acceptable variants do not conflict with fixed counts", FAIL if variant_issues else PASS,
               "Mechanical hint only; requires final human confirmation", variant_issues)


    exec_issues = []
    manifest_exec = manifest.get("execution_status")
    if manifest_exec not in EXECUTION_STATUSES:
        exec_issues.append({"scope": "manifest", "problem": f"Invalid execution status {manifest_exec!r}"})
    for c in cases:
        req = c.get("execution_requirements") or {}
        status = req.get("status")
        if status not in EXECUTION_STATUSES:
            exec_issues.append({"case_id": c.get("case_id"), "problem": f"Invalid execution status {status!r}"})
            continue
        if status == "EXECUTION_VERIFIED":
            if manifest_exec != "EXECUTION_VERIFIED":
                exec_issues.append({"case_id": c.get("case_id"),
                                    "problem": "The case is EXECUTION_VERIFIED, but the manifest is not"})
            if not (req.get("observable_assertions") or []):
                exec_issues.append({"case_id": c.get("case_id"),
                                    "problem": "EXECUTION_VERIFIED but no observable assertions"})
    result.add("X10", "Execution status does not exceed evidence", FAIL if exec_issues else PASS,
               f"Manifest execution status: {manifest_exec}", exec_issues)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check a dataset delivery against the cross-file delivery contract.")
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
        required_sections = (
            "Conclusion and status",
            "Checks performed",
            "Checks not performed",
            "Defects",
            "Limitations and assumptions",
            "Next evidence",
        )
        missing = [s for s in required_sections if s not in text]
        result.add("X11", "Quality report contains six required sections",
                   FAIL if missing else PASS, f"{len(text)} characters", missing)

        result.add(
            "X14",
            "Manual review for rule silence and coverage meaning",
            NOT_CHECKED,
            "Requires a human reviewer. Record the reviewer, date, and evidence in the quality report.",
        )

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
