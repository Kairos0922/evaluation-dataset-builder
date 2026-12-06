---
name: evaluation-dataset-builder
description: Build, review, repair, and maintain evaluation datasets for agents, skills, APIs, and workflows. Use when the task needs a business scenario model, coverage matrix, test cases, grading contracts, source evidence, execution readiness, or a quality review.
license: MIT
metadata:
  version: "0.2.0"
---

# Evaluation Dataset Builder

## 0. Route the task

| User request | Start at | Main output |
|---|---|---|
| Build a dataset from business material | Stage 1 | Full delivery package |
| Review an existing dataset | Stage 7 | Defect list and repair plan |
| Repair known defects | Stage 7 then 8 | Local revision and retest scope |
| Sync after a rule or version change | Stage 8 | Impact report and revision |
| Design coverage or grading only | Stage 3 or 6 | One artifact |

Do only the requested artifact. State what you did not do.

## 1. Hard rules

1. **Do not invent.** Never invent a rule, source, version, gold result, trace, or check result.
2. **Do not disguise.** Mark inference, synthetic content, and unverified reports.
3. **Do not treat a plan as execution.** A design or schema check is not a run.
4. **Do not hide defects.** Report a critical defect separately. Do not offset it with an average.
5. **Do not overclaim status.** A higher status requires evidence.
6. **Do not shrink scope.** Missing evidence blocks only the conclusions that depend on it.

## 2. Workflow and gates

### Stage 1: Define the task

Identify the target and version, objective, capabilities, scope, exclusions, roles, permissions, risks, environment, case count, split, and output format.

Separate known facts, open questions, and information gaps.

**Gate:** State in one sentence which decision the dataset supports and which decision it does not support.

### Stage 2: Build the source register

For each source, record ID, type, title, version, effective date, owner, scope, and locator. Mark missing, stale, conflicting, or restricted sources.

Keep source identity stable. A case `source_id`, `title`, and `source_type` must match the register. Put section detail in `locator`.

Separate confirmed facts, reasonable inference, synthetic examples, unknowns, and unverified reports. A trace is observation evidence only.

**Gate:** Every source resolves to a section or line. Unresolvable sources are marked synthetic or inferred.

### Stage 3: Model the business and coverage

Model domains, roles, capabilities, entities, states, rules, workflows, operations, constraints, risks, failure modes, and observable evidence. Use a smaller model when evidence is thin.

Map rules, capabilities, workflow nodes, and risks to stable coverage items. Record source, applicability, and open questions.

**Gate:** Coverage items can be checked against sources. Each item has a source or is marked open.

### Stage 4: Plan the dataset

Define purpose (capability, regression, or both), users, universe, exclusions, dimensions, risk distribution, grading method, execution conditions, and overlap with other datasets.

Create a held-out split only when tuning and independent acceptance are both real needs. Record leakage and independence evidence.

**Gate:** Purpose, exclusions, and unsupported uses are explicit.

### Stage 5: Generate from gaps

Order gaps by coverage status, business impact, risk, known failures, capability uncertainty, diagnostic value, and cost. Each case must name the gap it fills.

Do not create a Cartesian product. Do not add cases that differ only in wording.

**Gate:** Each case answers which gap it fills.

### Stage 6: Write the grading contract

Set the evaluation subject first. Decide whether the subject is the application or a test or audit Agent.

Each case has a stable `case_id`. It states the objective, scenario, preconditions, and input. It also states the expected behavior, forbidden behavior, reference result, and grading method. Finally, it records evidence, acceptable variants, risk, assumptions, and quality status.

Choose a method that fits the result: rule check, reference match, scale, state check, trace check, human review, or a hybrid. Do not use one method for every case.

When evidence is insufficient, set `quality_status=needs_info` and complete `information_gaps`.

**Gate:** A reviewer who did not write the case can judge PASS or FAIL from `pass_conditions`.

### Stage 7: Validate and package

Validate and generate separately. Check schema, source and business basis, target alignment, decidability, semantic duplication, coverage gaps, risk gates, execution feasibility, and dataset quality.

For agent, tool, and API cases, add trace assertions when evidence exists: required and forbidden tools, order, arguments, state changes, events, and side effects. Judge process and result separately. Do not infer execution from text.

Each defect record states evidence, impact, repair, owner, affected `case_id`, retest scope, and status.

**Gate:** The quality report has six sections. Unexecuted checks are listed.

### Stage 8: Change impact and local repair

Trace the impact from source to rule or capability, scenario, case, grading contract, and coverage report. Classify assets as unchanged, update, add, retire, or re-verify.

Repair locally. Keep stable IDs for unaffected cases. Rerun affected gates. Update coverage, source map, version, and change log. Mark unexecuted work `RERUN_REQUIRED` or `NOT_RUN`.

**Gate:** The impact report explains why some cases need retest and others do not.

## 3. Three judgments

### 3.1 Is the evidence sufficient?

| Situation | Action |
|---|---|
| Approved rule or document with a locator | Generate. Quality status may enter review. |
| Document exists but is stale or has no version | Generate. Mark `needs_info` and state the affected claim. |
| Only marketing material, a demo, or hearsay | Generate general capability cases only. Put business rules in gaps. |
| No evidence | Deliver a template and gap list. Do not generate decisive cases. |

### 3.2 How to resolve a source conflict

| Situation | Action |
|---|---|
| An explicit priority rule exists | Apply it. Record the basis. |
| One source is newer | **Do not** choose it only because it is newer. |
| Scope and effective date exist | Apply scope and date. Record the reasoning. |
| The conflict remains | Mark affected gold results `needs_info`. Register the conflict. |

A conflict record includes source IDs, versions, dates, clauses, scope, conflict, affected cases, owner, and next action. Without original material, record it as reported but unverified.

### 3.3 Who is the subject?

Set `evaluation_subject` before writing a criterion. Check every criterion subject against it. If they differ, split the case or downgrade the criterion to an observation.

When the subject is a test Agent, an application defect is an observed fact. The Agent passes when it detects, reports, and evidences the defect correctly.

## 4. Delivery contract

The minimum package is:

- `cases.jsonl`
- `manifest.json`
- `source-map.json`
- `coverage-matrix.json`
- `quality-report.md`

Add `assumptions.md` and `change-log.md` when applicable. Add the four harness files when the cases need execution: `harness/tool_stub.py`, `harness/fixtures.json`, `case-env.json`, and `run_plan.md`.

Run `python scripts/check_deliverable.py` before delivery. It checks X0 to X13. Run `python scripts/check_runnable.py` for executable packages. Run `python scripts/check_execution_isolation.py` for traces.

The quality report has six sections. See `references/quality-standard.md`.

## 5. Coverage, grading, and status

Coverage must be repairable from the matrix. Report the numerator, denominator, gaps, and exclusion reasons for each dimension.

Use semantic de-duplication: compare intent, capability, precondition, action, and expected result. Keep cases that differ in permission, risk, state, tool, policy result, or failure mode.

Use the status values in `references/definitions.md`. `approved` is not `EXECUTION_VERIFIED`. A plan, schema pass, or human approval is not a real run.

## 6. Execution readiness

For tool, API, or state-changing cases, state the initial state and permissions. List the test data, dependencies, isolation, and allowed actions. State the expected end state and forbidden side effects. Add reset, cleanup, and cost limits.

Execution status is one of `DESIGN_ONLY`, `READY_TO_RUN`, `EXECUTION_VERIFIED`, or `NOT_RUN`. Without a real run, use `NOT_RUN`.

## 7. Change control

Record old and new versions, effective date, exact change, affected capabilities and cases, and the reason. Preserve unaffected cases and stable IDs. List the checks to rerun. Mark unexecuted checks `RERUN_REQUIRED`.

## 8. Pre-delivery check

Answer these questions:

1. Does any pass condition need a private thought or hidden state?
2. Does any source fail to resolve?
3. Does any `needs_info` case lack an information gap?
4. Does any criterion subject differ from the case subject?
5. Is any status higher than the evidence?
6. Is any coverage item missing from the matrix?
7. Can a composite score hide a critical failure?
8. Can a reader identify what the dataset supports and does not support?
9. Is every unexecuted check marked as not run?
10. Does the quality report include the manual review for rule silence and coverage meaning?

## 9. References

Read only the files needed for the current stage.

| Stage or need | Read |
|---|---|
| Terms, status, source types, scenario buckets | `references/definitions.md` |
| Source evidence and conflict handling | `references/source-and-evidence-policy.md` |
| Business model and coverage design | `references/coverage-design-guideline.md` |
| Grading contract and subject | `references/grader-guidelines.md` |
| Quality gates and six-section report | `references/quality-standard.md` |
| Machine-readable quality gates | `references/quality-standard.yaml` |
| End-to-end examples | `references/worked-examples.md` |
| Common failure modes | `references/anti-patterns.md` |
| Case schema | `references/dataset-schema.json` |
| Manifest schema | `references/dataset-manifest-schema.json` |
| Coverage matrix schema | `references/coverage-matrix.schema.json` |

## 10. Limits

This skill does not prove business correctness, construct validity, source truth, gold correctness, or agent performance. It does not certify any host. Those claims require independent evidence.
