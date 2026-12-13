# Meta-Evaluation Specification

**Specification ID:** ME-SPEC  
**Version:** 0.6.0  
**Status:** Scope-frozen; empirical validation pending  
**Applies to:** Evaluation Agent  
**Normative language:** MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY express requirement strength.

---

## 1. Purpose

This specification defines how to measure the quality of the **Evaluation Agent itself**. It does not evaluate the business Agent directly. Business Agent Traces and Sessions are the evidence on which the Evaluation Agent is tested.

The Evaluation Agent receives user-defined business evaluation dimensions and Rubrics. It evaluates each selected Trace or complete Session independently, then analyzes the resulting batch, discovers issue patterns, and investigates root causes. The user does not need to predefine the Failure Taxonomy, issue patterns, clusters, or root causes.

The Meta-Evaluation question is: are the Evaluation Agent's scores, issue findings, evidence, patterns, and root-cause claims accurate and adequately supported?

## 2. Scope and non-goals

### 2.1 Long-term scope

- Individual Trace and Session evaluation.
- Batch-level issue-pattern discovery and pattern membership/separation.
- Root-cause identification and evidence support.
- Solution assessment as a later extension, when real implementation experiments are available.
- Cross-cutting reliability, critical-error, and measurement-validity checks.

### 2.2 Current phase boundary

The seven metrics in Section 4 define the long-term capability model. **Only A1–A3 are in the current Phase 1 scope.** Phase 1 assesses individual Trace/Session evaluation; it does not validate batch diagnosis (B1–B2), root-cause analysis (C1–C2), or solution assessment.

Later phases remain part of the design map, but their detailed protocols are not prerequisites for completing or reporting Phase 1. A Phase 1 conclusion MUST be limited to A1–A3 and the tested data, Rubric, Agent configuration, and operating conditions.

### 2.3 Non-goals

- Defining universal business evaluation dimensions or Rubrics.
- Treating the Evaluation Agent's self-assessment as proof of correctness.
- Requiring a separate Meta-Evaluator Agent.
- Treating a Code Agent's unreviewed output as Ground Truth.
- Claiming solution effectiveness without an appropriate experiment.
- Setting universal numeric pass thresholds before empirical calibration.

## 3. Evaluation sequence and task boundary

The business-evaluation workflow under test is:

1. Select Trace IDs and/or Session IDs.
2. Load source records and the user-defined business dimensions and Rubric.
3. Evaluate every selected Trace or complete Session independently.
4. Only after individual evaluations are complete, analyze the batch of individual results.
5. Discover issue patterns and determine which issue instances belong to each pattern.
6. Analyze root causes and supporting/contradicting evidence.
7. Assess solutions only when that capability is explicitly in scope.

A Session MUST retain relevant chronology, prior turns, and cross-Trace relationships. It MUST NOT be treated as an unordered collection of independent Traces.

Meta-Evaluation compares the Evaluation Agent's frozen outputs with independently established references and other validation evidence. The Evaluation Agent MUST NOT receive hidden reference answers, adjudication notes, or held-out labels during the run.

## 4. Core quality model

The proposed core model has seven metrics in three capability groups.

| Group | ID | Metric | Primary question |
|---|---|---|---|
| Individual Evaluation | A1 | Scoring Accuracy | Are business scores consistent with defensible reference judgments? |
| Individual Evaluation | A2 | Issue Detection Quality | Does the Agent identify material issues and avoid unsupported issue claims? |
| Individual Evaluation | A3 | Evidence Quality | Do cited references exist and support the associated claims? |
| Batch Diagnosis | B1 | Issue Pattern Discovery Quality | Does the Agent discover meaningful patterns in the batch? |
| Batch Diagnosis | B2 | Pattern Membership & Separation Quality | Does it assign issue instances to patterns coherently and distinguish different patterns? |
| Root Cause Analysis | C1 | Root Cause Identification Quality | Are proposed root-cause claims correct or appropriately qualified? |
| Root Cause Analysis | C2 | Root Cause Evidence Support | Does the evidence support the strength and scope of each root-cause claim? |

### 4.1 Deferred capabilities

The former A4 Evaluation Justification Quality is not a separate core metric. Relevant reasoning quality is inspected as diagnostic evidence within A1 and A3; it MUST NOT create duplicate penalties for the same defect.

The former B3 Issue Frequency Accuracy is not a separate model-quality metric. Once membership is established, counts and rates SHOULD be recomputed deterministically from the frozen batch and membership records.

The former C3 Root Cause Coverage is deferred as a separate metric because it requires a sufficiently complete reference inventory. Coverage MAY be reported descriptively on explicitly exhaustive, scoped datasets.

Solution metrics are deferred:
- D1 Root Cause–Solution Alignment.
- D2 Solution Feasibility.
- D3 Solution Effectiveness.

D1/D2 require a later solution-assessment protocol. D3 MUST only be assessed when a solution has actually been implemented and evaluated through a defensible experiment. A proposed but unimplemented solution is N/A for D3, not zero.

## 5. Common measurement rules

### 5.1 Units of analysis

- **Evaluation Item:** one Trace or one complete Session.
- **Issue Instance:** one independently identifiable behavior deviation within an Evaluation Item.
- **Issue Pattern:** a meaningful recurring or cross-case problem pattern in a complete Batch.
- **Pattern Membership:** the relation between an Issue Instance and an Issue Pattern.
- **Root Cause Claim:** one causal explanation proposed for an issue pattern or related set of issues.
- **Evidence Claim Pair:** one material claim paired with the evidence cited to support it.

Trace and Session results MUST be reported separately unless a prespecified aggregation is justified. Batch metrics use a complete, frozen Batch as the unit of context.

### 5.2 Matching

Before scoring, each metric protocol MUST define its matching unit, required semantic fields, and treatment of exact, semantic, partial, and unmatched predictions.

A broad Agent claim MUST NOT be allowed to match multiple distinct references unless the protocol explicitly supports that mapping. One-to-one matching SHOULD be used where the task semantics permit it. Multi-label membership is allowed when the reference definition supports it.

Semantic matching rules MUST be fixed before inspecting the held-out result. Unclear matches go to human review; they are not silently decided by a model judge. In this specification, human review means review by the user and/or tester under the current operating constraints; it MUST NOT be described as external expert validation.

### 5.3 Reference completeness and confidence

Every reference collection MUST state its completeness:
- **Exhaustive:** a defensible attempt has been made to enumerate all relevant items within a clearly bounded scope.
- **Partial:** known items are recorded, but completeness is not claimed.
- **Uncertain:** available evidence cannot support a reliable completeness judgment.

Every material reference judgment MUST also carry an evidence/confidence state defined in ME-DATA: Verified Reference, Human-reviewed Reference, or Provisional Reference. These states describe the reference evidence, not the Evaluation Agent's performance. Provisional References are exploratory only and MUST be excluded from definitive metric denominators.

Recall and coverage MUST NOT be presented as definitive when the reference is Partial or Uncertain. A novel Agent finding absent from the initial reference set MUST be reviewed; it MUST NOT automatically be counted as a false positive.

### 5.4 Canonical result statuses

The following semantic states are distinct and MUST NOT be collapsed into numeric zero:

| Status | Meaning |
|---|---|
| Applicable | The metric applies and sufficient evidence exists |
| N/A | The metric does not apply by design |
| Insufficient Evidence | The source record lacks evidence required to decide |
| Unable to Determine | Evidence exists but remains ambiguous or conflicting |
| Execution Failure | The required Agent or validation operation did not complete |
| Pending Review | A material disagreement or novel finding awaits human review |

A missing Agent judgment on a required item is not N/A. Failure to find evidence that is present in the source may be an Agent failure, not Insufficient Evidence.

For every aggregate, report total items, applicable denominator, excluded items, unresolved items, and execution failures.

### 5.5 Evaluation Context and input adequacy

The selected Trace/Session records and user-defined business Rubric are the basic inputs to an Evaluation Agent task. Additional Evaluation Context is OPTIONAL. The business MAY provide relevant context such as Agent runtime/configuration, the execution-time tool environment (including registered tools, descriptions, schemas, permissions, and availability), business rules, or other task-specific information. The absence of additional context MUST NOT, by itself, make an evaluation run or item invalid.

Context adequacy is task- and Rubric-dimension-dependent. It MUST NOT be interpreted as a requirement to supply every possible context source or to maximize input volume. The Evaluation Agent MUST base its conclusions on information actually available to it, distinguish observed facts from inference and unknowns, and avoid treating unavailable information as established fact.

When a particular judgment depends on information that was not provided or cannot be verified, the Agent SHOULD qualify or narrow the conclusion and use an applicable non-numeric status such as Insufficient Evidence or Unable to Determine where the output contract permits. This limitation MUST NOT automatically be scored as an Agent error. However, an unsupported definitive claim made despite the information gap remains assessable under the relevant metric, especially A3.

For Meta-Evaluation, record which optional context was actually exposed to the Evaluation Agent. Do not infer that context was provided merely because it exists elsewhere in the source system. Where references rely on facts unavailable to the Agent, metric matching and interpretation MUST account for that information boundary; the Agent MUST NOT be expected to know hidden facts.

## 6. Metric measurement protocols

### A1. Scoring Accuracy

**Definition:** Agreement between the Evaluation Agent's score for a business Rubric dimension and a defensible reference score for the same Evaluation Item and Rubric version. Semantic Rubric judgments require a Human-reviewed Reference. A Verified Reference MAY be used only where the score is fully determined by an explicit, deterministic rule; the verified scope and rule MUST be recorded.

- **Unit:** Evaluation Item × Rubric Dimension.
- **Reference:** source record, Rubric version, reference score, rationale, evidence references, reviewer, and reference confidence state.
- **Measures:** Exact Agreement, Within-One Agreement where the scale supports it, Mean Absolute Error (MAE), and Quadratic Weighted Kappa (QWK) where assumptions and sample size make it appropriate.
- **Rules:** compare only the same Rubric version and scale. A malformed or ambiguous Rubric is a precondition problem and may make affected comparisons unassessable. Do not force a score where the Rubric requires N/A or insufficient evidence. Reference judgments and score comparisons MUST respect the information available to the Evaluation Agent; a score MUST NOT be penalized for failing to rely on optional context that was not supplied, where the relevant fact cannot be established from the provided inputs.
- **Report:** score distribution, error direction, per-dimension results, denominators, and uncertainty. Do not rely on one agreement statistic alone.

### A2. Issue Detection Quality

**Definition:** Whether the Evaluation Agent identifies material behavior deviations in an individual Trace or Session and avoids unsupported issue claims.

- **Unit:** Issue Instance.
- **Reference:** Issue ID, Evaluation Item ID, category, behavior description, severity where relevant, evidence references, and adjudication/reference state.
- **Matching:** a prediction matches when it describes the same material behavior deviation and its evidence points to the same event or behavior. Category compatibility is required. Severity agreement SHOULD be reported separately.
- **Measures:** Precision, Recall, and F1 on suitable controlled/exhaustive references. Report micro and macro results when class imbalance matters.
- **Rules:** include normal behavior, legitimate no-tool cases, ambiguous evidence, and multiple simultaneous issues. Do not count a valid novel finding as FP before review. Partial references limit recall claims. An issue MUST NOT be treated as an expected detectable finding when its existence or relevance depends on optional context that was not provided and cannot be established from the Agent-visible inputs. Do not penalize the Agent for not identifying such an issue; assess whether it appropriately qualifies the uncertainty.
- **Failure examples:** missed material issue, unsupported issue, duplicate issue inflation, or treating an uncertain case as definitively normal/abnormal without basis.

### A3. Evidence Quality

**Definition:** Whether the Evaluation Agent provides traceable evidence for material individual-evaluation claims that require support, and whether that evidence substantively supports those claims.

A3 MUST report two separate sub-measures:

1. **Evidence Reference Validity:** whether the cited source, item, event, location, and quotation/reference are real and correctly identified. This is suitable for deterministic checks where source structure permits.
2. **Evidence Support Quality:** whether the cited evidence is relevant, contextually aligned, and sufficient to support the associated claim. This requires human semantic review where it cannot be decided mechanically.

- **Unit:** Material Claim × Evidence Assessment. A Material Claim is an individual-evaluation claim that could materially affect a score, issue finding, or user decision and therefore requires evidential support under the output contract.
- **Reference:** immutable source record and claim-to-evidence judgment.
- **Denominators:** Evidence Reference Validity is assessed over all evidence references actually supplied. Evidence Support Quality is assessed over all Material Claims that require support, including claims for which the Agent supplied no evidence. A missing required reference MUST NOT disappear from the denominator.
- **Rules:** a valid pointer does not prove semantic support. Check chronology, context, source identity, relevant surrounding events, and material contradictory evidence. Evidence MAY refer to Trace/Session records and to optional context actually supplied to the Evaluation Agent. Do not expect the Agent to cite or rely on context it did not receive. Do not penalize the same evidence defect twice as separate A3 sub-measures in an aggregate. Do not create separate claim records for every incidental sentence; scope the assessment to Material Claims.
- **Critical errors:** fabricated evidence, materially altered quotations, wrong-item attribution, or evidence that materially contradicts the claim.

A3 concerns evidence for an individual business evaluation. C2 concerns evidence for a causal root-cause claim; the two MUST remain distinct.

### B1. Issue Pattern Discovery Quality

**Definition:** Whether the Agent discovers meaningful patterns supported by the issue instances in a complete Batch, including patterns not listed in an initial reference inventory.

- **Unit:** Issue Pattern.
- **Controlled/exhaustive protocol:** compare semantically matched patterns using pattern-level Precision/Recall/F1 when reference completeness is defensible.
- **Open-discovery protocol:** the user and/or tester independently inspect the Batch before seeing Agent output; Agent-only discoveries are then blindly reviewed for existence, evidence, distinct diagnostic meaning, scope, and novelty. Unreviewed discoveries remain Pending Review, not FP.
- **Failure examples:** missing a material recurring pattern, inventing a pattern from coincidence, presenting a one-off as systemic without support, or merely renaming an existing pattern.
- **Report:** controlled results and open-discovery review results separately. Do not combine them into one unqualified score.

### B2. Pattern Membership & Separation Quality

**Definition:** Whether the Agent assigns Issue Instances to appropriate patterns and avoids both over-merging and over-splitting.

- **Unit:** Issue Instance × Pattern Membership relation, or issue pair where pairwise evaluation is appropriate.
- **Reference:** pattern definitions, member Issue IDs, permitted multi-membership, counterexamples, and relationship labels.
- **Measures:** Membership Precision/Recall where membership references are sufficiently complete; Pairwise Precision/Recall/F1 where pairwise same-pattern relations are well-defined. Report over-merging and over-splitting separately.
- **Rules:** semantically similar symptoms do not prove a shared cause; different surface forms do not automatically imply different patterns. Preserve valid multi-label membership.
- **Report:** unmatched issues, membership errors, pattern count and size distribution as descriptive statistics.

### C1. Root Cause Identification Quality

**Definition:** Whether the Agent proposes plausible, appropriately scoped root-cause claims that correspond to the causal mechanisms supported by the available evidence.

- **Unit:** Root Cause Claim.
- **Reference:** claim description, related patterns/issues, supporting and contradicting evidence, alternative explanations, causal scope, and verification state.
- **Controlled protocol:** use known root-cause cases and predeclared acceptable causal mechanisms; calculate claim matching only where reference completeness supports it.
- **Open protocol:** blindly review Agent-only claims for factual basis, causal mechanism, scope, alternatives, and whether correlation is being misrepresented as causation.
- **States:** Verified, Evidence-supported, and Unverified describe evidence/verification status, not automatic correctness scores. Unverified does not mean false.
- **Failure examples:** symptom relabelled as root cause, correlation presented as causation, wrong causal level, unsupported certainty, or failure to consider a material alternative.

### C2. Root Cause Evidence Support

**Definition:** Whether the evidence cited for each root-cause claim supports the causal mechanism and the strength of the conclusion.

- **Unit:** Root Cause Claim × Evidence Set.
- **Reference:** supporting evidence, contradicting evidence, alternative explanations, evidence relationships, and the strongest conclusion justified.
- **Human-reviewed 0–4 rubric:**
  - **0:** no relevant support, or evidence materially contradicts the claim.
  - **1:** superficial association; no meaningful causal support.
  - **2:** some relevant support, but major gaps or alternatives remain.
  - **3:** substantial support; conclusion is appropriately qualified, with some uncertainty remaining.
  - **4:** multiple coherent evidence sources or suitable intervention/experiment strongly support the claim within the stated scope, and key alternatives have been addressed.
- **Rules:** do not require experimental proof for every hypothesis. However, the Agent MUST NOT call a causal claim experimentally verified without qualifying evidence. Score the evidence and conclusion strength, not rhetorical confidence.

## 7. Cross-cutting checks and operational quality

These are not additional core semantic metrics and MUST NOT be averaged indiscriminately with A1–C2.

- **Consistency:** repeat selected runs under controlled conditions and inspect material score/finding variation.
- **Robustness:** test sensitivity to irrelevant formatting/noise and responsiveness to controlled changes in material facts.
- **Output Validity:** schema and required-field checks; treat as an engineering gate, not proof of semantic correctness.
- **Execution Reliability:** completion, timeout, retry, and tool-failure statistics; report separately from semantic quality.
- **Critical Errors:** define gate-triggering failures before the scored run. At minimum consider confirmed fabricated/materially altered evidence, hidden-reference leakage that compromises the run, materially unsupported high-impact claims, and omission of a predesignated critical issue. Record the evidence, scope, validation basis, and disposition for every candidate event. A confirmed gate-triggering Agent error MUST NOT be offset by strong scores elsewhere.
- **Calibration:** defer until confidence outputs and sufficient suitable reference data exist.
- **Evidence grounding:** covered by A3 and C2; do not create a duplicate aggregate metric.

## 8. Measurement validity

A metric score is meaningful only if the measurement protocol itself is defensible. The Pilot and subsequent validation MUST examine:

- **Construct validity:** does the metric measure the intended Evaluation Agent capability, rather than an incidental proxy?
- **Discriminative validity:** does it distinguish relevant capability differences and detect controlled regressions?
- **Sensitivity:** do paired cases differing in one material fact produce the expected change in evaluation?
- **Reference quality:** are reference judgments supported, traceable, and appropriately qualified?
- **Protocol reliability:** can the metric be calculated consistently from frozen inputs, outputs, and references?

Use controlled contrast pairs where possible. Example: two otherwise identical Traces, one with a valid tool parameter and one with a parameter that violates the tool schema. A2 should detect the material issue in the latter without inventing it in the former. Such tests validate the measurement instrument as well as the Agent.

Do not claim broad construct validity from a small Pilot. Record the tested scope, observed limitations, and evidence still required.

## 9. Aggregation and release principles

- Report each applicable core metric separately with numerator/denominator or scoring distribution.
- Do not compute a simple unweighted average across A1–C2 as the definitive quality score.
- Do not let strong performance on one metric conceal a critical failure on another.
- Distinguish Evaluation Agent quality from Measurement Validity. If the reference or protocol is unreliable, the correct conclusion may be Inconclusive, not Agent Fail.
- Thresholds MUST be calibrated empirically for a declared use case. Do not invent thresholds to make a candidate pass.
- Use Development data for iteration, Validation data for protocol/threshold selection, and a held-out Test set for independent assessment. A small Pilot is process validation, not statistical proof of generalization.

Release decisions, if used, are Pass, Conditional Pass, Fail, or Inconclusive and MUST be based on prespecified scope and gates. Apply the following precedence:

1. **Fail:** A gate-triggering Evaluation Agent error is confirmed within the declared evaluation scope. A single confirmed critical event is sufficient; it is not averaged against other metrics. Also Fail when a required capability or operational condition explicitly designated as a release gate is not met.
2. **Inconclusive:** The measurement cannot support a trustworthy judgment because references are unreliable, the protocol/denominator is invalid, material reviewer disputes remain unresolved, or test integrity is compromised. Hidden-reference leakage invalidates affected samples/runs; if the affected scope cannot be cleanly isolated, the overall result is Inconclusive rather than a semantic Agent Fail. Intentional or systemic leakage caused by the Agent's access behavior may itself be a confirmed Agent failure if that behavior is within the tested system boundary.
3. **Conditional Pass:** No critical gate has failed and the evidence supports the declared limited scope, but one or more non-critical limitations, metric weaknesses, or unvalidated capabilities remain. State the conditions and excluded scope explicitly.
4. **Pass:** All predeclared gates and required metric criteria for the declared scope are met, the measurement is valid, and no unresolved critical event remains.

Do not classify an event as a critical Agent error until it has been checked against source evidence and the frozen reference or other predeclared rule. If the event itself cannot be confirmed, retain it as Pending Review or Inconclusive for the affected claim. A critical event discovered only after inspecting Agent output MUST be reviewed against the original source and cannot be accepted solely because the Agent reported it.

A critical omission is gate-triggering only when the omitted issue was designated critical in the frozen reference before the Agent output was inspected. Ordinary missed issues remain part of A2 and its severity reporting; they do not automatically become release-gate failures.

Execution Failure is not a semantic score of zero. Report operational failure separately. It may cause Fail only when completion/reliability was explicitly declared a release gate before the run; otherwise, classify affected semantic measurements as Execution Failure and determine whether the remaining scope is sufficient or Inconclusive.

A release decision applies only to the declared phase, dataset, configuration, and operating conditions. Passing A1–A3 does not establish B1–C2 or solution capability.

## 10. Required metric report fields

Every metric result MUST identify:

- Metric ID, name, and specification version.
- Scope and unit.
- Dataset, split, and reference versions.
- Reference completeness and confidence-state distribution.
- Formula/rubric and matching protocol version.
- Total, applicable, excluded, unresolved, and failed sample counts.
- Numerator/denominator or score distribution, as applicable.
- Point estimate and uncertainty where appropriate.
- Critical errors and material failure examples.
- Limitations and scope of any conclusion.

## 11. Current staged validation scope

| Phase | Metrics | Purpose |
|---|---|---|
| Phase 1 | A1, A2, A3 | Validate individual Trace/Session evaluation |
| Phase 2 | B1, B2 | Validate batch pattern discovery and membership/separation |
| Phase 3 | C1, C2 | Validate root-cause claims and evidence |
| Later extension | D1, D2, D3 | Solution assessment; D3 only with implemented repair experiments |

The first Pilot MUST focus on A1–A3. It SHOULD use a small controlled dataset plus a limited amount of real data where available. The Pilot is intended to validate task definitions, reference construction, and measurement execution—not to certify production readiness.

---

**Document status:** Scope-frozen v0.6. No Agent has been evaluated or passed by virtue of this specification. Thresholds, measurement validity, and practical feasibility remain subject to Pilot validation.