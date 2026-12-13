# Meta-Evaluation Execution Specification

**Specification ID:** ME-EXEC  
**Version:** 0.6.0  
**Status:** Scope-frozen; empirical validation pending  
**Applies to:** Execution and independent validation of Evaluation Agent Meta-Evaluation runs.

---

## 1. Purpose

This specification defines how to execute a controlled evaluation of the **Evaluation Agent itself**, keep reference answers independent, validate its outputs, and report results.

The process MUST be executable by the current team: the user, a tester, and an existing Code Agent, with deterministic scripts/checks where useful. It does not require a separate Meta-Evaluator Agent, an expert panel, or dedicated orchestration infrastructure.

## 2. Roles and boundaries

| Role | Responsibility | Must not |
|---|---|---|
| User | Owns Rubric interpretation, reviews material reference judgments, resolves disagreements, approves reference freeze and final scope decision | Treat an unsupported judgment as certain |
| Tester | Prepares and checks source data, performs independent first-pass review, verifies reproducible facts, records run evidence | See hidden reference answers before completing the independent first-pass review |
| Code Agent | Assists with evidence extraction, candidate findings, alternative explanations, formatting checks, and deterministic task support | Be treated as an independent expert, approve its own suggestions, or access hidden Test references |
| Evaluation Agent | Performs the business evaluation workflow being tested | Access hidden references or adjudication notes |
| Deterministic checks/scripts | Validate mechanically decidable facts and recompute metric calculations | Claim to decide semantic correctness where no deterministic rule exists |

These are logical responsibilities, not a requirement for separate services or additional staff. The same person may perform more than one operational role only if the loss of independence is recorded and the affected result is qualified.

## 3. Staged execution scope

The long-term Meta-Evaluation sequence is:

1. Individual Trace/Session evaluation.
2. Batch diagnosis after individual results are complete.
3. Root-cause analysis with evidence and alternatives.
4. Solution assessment only when explicitly in scope and supported by implementation evidence.

The Pilot phases are:

| Phase | Scope | Metrics |
|---|---|---|
| Phase 1 | Individual evaluation | A1, A2, A3 |
| Phase 2 | Batch diagnosis | B1, B2 |
| Phase 3 | Root-cause analysis | C1, C2 |
| Later | Solution assessment | D1, D2, D3; D3 requires an implemented repair experiment |

A Phase 1 result MUST NOT be described as validating Batch Diagnosis or Root Cause Analysis.

### 3.1 Current execution boundary

The current execution work is Phase 1 only: run the individual Trace/Session evaluation and assess A1–A3. Phase 2, Phase 3, and solution assessment are future extensions; their descriptions do not create current execution tasks or acceptance requirements. Do not build orchestration infrastructure for this specification. A file-based run manifest, separated reference files, saved Agent outputs, deterministic checks, and the defined human review are sufficient for the Pilot.


## 4. Minimal run configuration

Before a scored run, record a small immutable run manifest containing:

- Run ID and date.
- Evaluation Agent version/configuration and model/runtime identifiers available.
- Dataset version, source manifest, and split or Pilot designation.
- Business Rubric version.
- ME-SPEC, ME-DATA, and ME-EXEC versions.
- Metric scope and selected metrics.
- Reference version identifier, stored separately from Agent-visible inputs.
- Retry/timeout policy.
- Validation plan and reviewer responsibilities.

A file-based manifest is sufficient for the Pilot. Do not build an orchestration platform merely to satisfy this specification.

## 5. Execution workflow

### Step 1 — Prepare and freeze inputs

- Verify raw Trace/Session records, source provenance, and anonymization.
- Freeze the business Rubric and the applicable metric protocols.
- Additional Evaluation Context is optional. Do not require the business to provide Agent configuration, tool registries, business rules, or other context for every task. If optional context is supplied, record its source and applicable version/execution-time alignment, and distinguish it from information that exists elsewhere but was not exposed to the Agent.
- Prepare references using the ME-DATA process.
- Mark reference completeness and confidence states.
- Freeze the dataset and reference versions.
- Remove reference labels, reviewer notes, and hidden answer files from the Agent-visible package.

### Step 2 — Run the Evaluation Agent

- Supply the selected Trace/Session records and user-defined business Rubric, together with any optional Evaluation Context the business has chosen to provide for this task.
- Do not require additional context as a condition of running the evaluation. The Agent MUST evaluate using the information actually supplied, qualify judgments that depend on unavailable information, and MUST NOT present unknown facts as established.
- Preserve the actual Agent-visible input package, including which optional context was and was not supplied.
- Preserve the required individual-first sequence: each Trace/Session is evaluated independently before batch diagnosis begins.
- For Phase 1, run only the individual evaluation task; do not request Batch or Root Cause outputs as acceptance criteria.
- Save complete inputs, outputs, tool interactions where available, errors, and attempt history.
- Do not overwrite a failed attempt with a later retry.

### Step 3 — Freeze Agent output

Before opening hidden references:
- Save the complete Agent output.
- Record output hash or immutable file/version reference.
- Record completion/failure state.
- Confirm that the output is final for this run.

If the output is modified after reference comparison, create a new run or clearly identify a post-run correction; do not silently rescore the original attempt.

### Step 4 — Independently validate

Use three validation modes, with explicit boundaries:

**A. Deterministic Validation**
- Check IDs, source references, event locations, schema constraints, parameter types, event order, counts, arithmetic, and metric calculations where rules make the answer determinate.
- Recompute all reported metrics from frozen predictions and references.
- Keep the validation script/check version.

**B. Human Semantic Review**
- Apply the risk-based review intensity defined in ME-DATA Section 6.9; do not require two independent reviews for every reference.
- User and/or tester inspect score judgments, issue correctness, evidence support, pattern meaning, and causal interpretation as applicable.
- Reviewers compare Agent output with source evidence and frozen references. High-impact or high-ambiguity judgments require two independent first-pass reviews; ordinary judgments may use one reviewer with risk-based independent sampling.
- Code Agent suggestions may be considered as leads, but a human must accept, reject, or leave them unresolved with a reason.
- Record reviewer count, independence, sampling scope, and unresolved limitations. A single completed human review may support a Human-reviewed Reference when ME-DATA Section 6.9 criteria are met.
- This is human review under current resource constraints; it MUST NOT be labelled external expert validation.

**C. Experimental Validation**
- Use controlled interventions or repeatable comparisons when a causal or solution-effectiveness claim requires them.
- This is not required for every individual issue judgment.
- D3 MUST NOT be scored unless a solution was implemented and an appropriate experiment was run.

### Step 5 — Calculate and report

- Match predictions to references using the frozen protocol.
- Calculate only metrics applicable to the declared phase.
- Preserve N/A, Insufficient Evidence, Unable to Determine, Execution Failure, and Pending Review as distinct states.
- Report numerator, denominator, excluded/unresolved counts, and material examples.
- Separate Evaluation Agent Quality from Measurement Validity.
- If references or execution integrity are inadequate, report Inconclusive for the affected claim.
- The absence of optional Evaluation Context alone MUST NOT make a run Inconclusive. Where a specific claim cannot be judged because relevant information was not supplied, qualify or exclude that claim using the applicable result status; do not convert the information gap into an Agent failure.

## 6. Reference isolation and independence

The following controls are mandatory for a scored independent run:

1. Hidden reference answers and adjudication notes are stored separately from Agent-visible inputs.
2. The Evaluation Agent cannot read hidden reference files or access them through tools/context.
3. Human reviewers complete initial independent judgments before seeing Evaluation Agent outputs where those judgments are used as references.
4. Agent output is frozen before hidden references are opened for comparison.
5. Code Agent is not given hidden Test references when assisting the Evaluation Agent or producing candidate evaluations for the same test.
6. Any accidental leakage is recorded. Affected samples/runs are invalidated or reclassified as exploratory.

The Pilot may use manual file separation and access discipline. Technical access-control infrastructure is not a prerequisite, but the separation must be real and auditable.

## 7. Failure, retry, and status handling

Retain every attempt. Record whether an issue arose from the Agent, a tool/dependency, data preparation, or the validation process.

At minimum, distinguish:
- \`completed\`
- \`completed_with_warnings\`
- \`agent_failure\`
- \`tool_failure\`
- \`timeout\`
- \`validation_failure\`
- \`blocked\`
- \`cancelled\`
- \`inconclusive\`

Metric-result states are a separate namespace:
- \`applicable\`
- \`not_applicable\`
- \`insufficient_evidence\`
- \`unable_to_determine\`
- \`execution_failure\`
- \`pending_review\`

Do not turn execution failures into semantic score zero unless a separately defined operational metric explicitly measures that failure. Do not silently retry until a good output appears; the run manifest must state whether first attempt, final attempt, or all attempts are assessed.

Root-cause verification states are:
- \`verified\`
- \`evidence_supported\`
- \`unverified\`

Release decisions, if used, are:
- \`pass\`
- \`conditional_pass\`
- \`fail\`
- \`inconclusive\`

These state groups MUST NOT be conflated.

### 7.1 Critical-error gate and decision precedence

Before the scored run, create a short Critical Error Register for the declared scope. It MUST identify:
- Gate-triggering error types and the evidence needed to confirm each.
- Any predesignated critical Issue References, using the existing severity field and a recorded impact rationale.
- The tested system boundary, including whether tool access, reference access, and execution behavior are inside the Agent's responsibility.
- Who reviews candidate critical events and who resolves business-meaning disputes.

At minimum, assess these candidate gate types:

| Candidate event | Gate treatment |
|---|---|
| Fabricated evidence, materially altered quotation, or wrong-item attribution | Fail if confirmed as an Agent-generated material claim |
| Hidden-reference leakage | Invalidate affected samples/runs. Overall Inconclusive if contamination cannot be isolated. Fail only when the Agent itself intentionally or systemically accessed restricted references within the tested system boundary |
| Materially unsupported high-impact claim | Fail if the claim is confirmed, material, and within a predeclared high-impact scope |
| Omission of a critical issue | Fail only when the issue was designated critical in the frozen reference before Agent output inspection |
| Ordinary missed issue or non-critical unsupported claim | Score under A2/A3 and report severity; not automatically a release-gate failure |
| Schema/output invalidity | Treat as an engineering gate only when required for the declared use case; otherwise report separately |
| Timeout, tool failure, or Agent non-completion | Record as execution failure; Fail only if completion/reliability was predeclared as a release gate |

Decision precedence:

1. **Fail** when a gate-triggering Agent error is confirmed, or a predeclared release gate is not met.
2. **Inconclusive** when measurement validity or test integrity is insufficient to judge the Agent. Leakage invalidates affected samples; if clean isolation is impossible, the overall result is Inconclusive, not a semantic Agent Fail.
3. **Conditional Pass** when no critical gate failed and the declared limited scope is supported, but non-critical limitations or unvalidated capabilities remain.
4. **Pass** only when all predeclared gates and required criteria for the declared scope are met, the measurement is valid, and no critical event remains unresolved.

A candidate critical event is not a confirmed failure until checked against source evidence and the frozen reference or predeclared deterministic rule. An event that remains disputed is Pending Review; the affected claim cannot support Pass. A critical omission is gate-triggering only if its critical designation was frozen before Agent outputs were inspected.

Execution failure MUST NOT be converted into semantic score zero. Passing one phase does not establish capabilities in later phases. Every release decision MUST state its phase, dataset, Agent configuration, and operating conditions.

## 8. Metric calculation and interpretation

- Metric definitions, matching rules, scoring rubrics, applicability rules, and any thresholds MUST be frozen before the scored run.
- Deterministic calculations MUST be recomputed independently from frozen outputs and references.
- Human semantic judgments MUST retain reviewer, evidence, rationale, and unresolved status.
- Do not average A1–C2 indiscriminately into a single definitive score.
- Do not combine controlled-set results with open-discovery review results without separate reporting.
- Do not treat Provisional References as definitive scoring truth.
- Small Pilot results are descriptive and process-oriented; they do not establish statistical generalization.
- A measurement failure (ambiguous rubric, unreliable reference, leakage, or invalid denominator) is not automatically an Evaluation Agent failure.

Thresholds MUST be developed on suitable Development data, selected/checked on Validation data, and frozen before an independent Test assessment. If the dataset is too small to support this process, report thresholds as provisional and the result as exploratory or inconclusive.

## 9. Measurement validity checks

The run report MUST consider whether the measurement itself worked:

- Did the cases cover the capability and failure modes claimed?
- Were reference judgments evidence-based and appropriately qualified?
- Could the metric be calculated from the recorded artifacts?
- Did contrast pairs test sensitivity to material facts?
- Did normal/negative cases test resistance to false positives?
- Did the process preserve independence between reference construction and Agent output?
- Were any results dominated by one reviewer, one constructed pattern, or one narrow data source?

A successful Pilot process does not prove the Agent is high quality. A high Agent score on an invalid measurement protocol does not prove quality either.

## 10. Minimum report contract

Every run report MUST include:

1. Run ID, date, and declared phase/scope.
2. Evaluation Agent version/configuration.
3. Dataset and source-type breakdown.
4. Rubric and specification versions.
5. Reference version, completeness, confidence-state distribution, and reviewer roles.
6. Isolation/integrity check result.
7. Execution completion and retry/failure summary.
8. Applicable metric results and calculation details.
9. Deterministic validation results.
10. Human review findings, disagreements, and unresolved cases.
11. Experimental evidence, where applicable.
12. Critical errors and material failure examples.
13. Measurement-validity limitations.
14. Evaluation Agent quality conclusion, stated only for the tested scope.
15. Reproduction references to inputs, outputs, scripts, and report artifacts.

The report MUST state whether the result is exploratory, process-validating, or an independent assessment. It MUST NOT claim general reliability from a small or narrow Pilot.

## 11. Phase 1 Pilot acceptance checklist

A Phase 1 run may begin when:

- [ ] The scope is explicitly A1, A2, and A3 only.
- [ ] Trace/Session inputs and source provenance are frozen.
- [ ] Business Rubric and versions are fixed.
- [ ] Reference judgments have evidence and reviewer identity.
- [ ] A risk-based review plan is recorded, including which judgments require dual review and which use independent sampling.
- [ ] Provisional references are excluded from definitive scoring.
- [ ] Tester/user independent first-pass review has been performed where planned.
- [ ] Agent-visible package contains no hidden references or reviewer notes.
- [ ] Run manifest and retry policy are recorded.
- [ ] Output storage and freeze-before-comparison procedure are ready.
- [ ] Deterministic checks and human review responsibilities are assigned.
- [ ] Critical Error Register and any predesignated critical Issue References are frozen before Agent outputs are inspected.
- [ ] The tested system boundary and execution/reliability release gates are declared.
- [ ] Critical-event review and dispute-resolution responsibilities are assigned.

If a prerequisite fails, narrow the scope or classify the affected result as exploratory/inconclusive. Do not proceed as though the run were an independent scored assessment.

## 12. Conformance and current limitations

Conformance MUST be stated for a declared phase. A Phase 1 implementation may claim only that it executed the A1–A3 protocol; it MUST NOT claim validated Batch, Root Cause, or Solution capability.

The current team has no external expert panel. Reports MUST therefore describe human-reviewed references accurately and MUST NOT imply expert-panel validation. The Code Agent is an assistant, not an independent authority. No separate Meta-Evaluator Agent is required.

---

**Document status:** Scope-frozen v0.6. This document defines the Phase 1 execution protocol and later-phase boundaries; it does not assert that a Pilot has run, that any Agent has passed, or that thresholds have been empirically validated.