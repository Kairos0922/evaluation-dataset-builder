# Meta-Evaluation Specification

**Specification ID:** ME-SPEC  
**Version:** 1.0.0  
**Status:** Draft for review  
**Applies to:** Evaluation Agent  
**Repository branch:** `feat/meta-evaluation-spec`  
**Normative language:** The terms MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY express requirement strength.

---

## 1. Purpose

This specification defines how to measure and release the quality of the Evaluation Agent itself.

The Evaluation Agent evaluates business Agents using user-defined business evaluation dimensions and Rubrics. Its workflow has two distinct levels:

1. **Individual evaluation:** evaluate each selected Trace or Session independently.
2. **Batch analysis:** after individual evaluations are complete, discover recurring issue patterns, cluster related cases, analyze root causes, and propose systematic solutions.

This specification assesses whether the Evaluation Agent performs those tasks accurately, consistently, transparently, and usefully.

It does not define the business metrics for a particular Agent. Business dimensions and Rubrics are supplied by the user for each evaluation task. Example dimensions such as tool selection, parameter correctness, error recovery, orchestration, and tool cost are illustrative only; they are not mandatory built-in Meta-Evaluation metrics.

## 2. Scope and non-goals

### 2.1 In scope

- Trace-level and Session-level individual evaluation quality.
- Batch-level issue discovery, issue clustering, and frequency reporting.
- Root-cause identification and evidence support.
- Solution design quality and experimentally observed solution effectiveness.
- Cross-cutting reliability and critical-error controls.
- Evaluation gates and versioned quality reporting.

### 2.2 Out of scope

- Defining a universal business Agent rubric.
- Treating the Evaluation Agent's self-assessment as proof of correctness.
- Requiring a separate Meta-Evaluator Agent.
- Claiming a proposed solution is effective before an appropriate experiment.
- Defining universal numeric thresholds before empirical calibration.

## 3. System model and evaluation sequence

The Evaluation Agent is one Agent with two task modes:

- **Business Evaluation mode:** evaluates a business Agent's Trace or Session against user-provided business dimensions and Rubric.
- **Meta-Evaluation mode:** its outputs are assessed against this specification and independently established reference data.

The required business workflow is:

1. Select a set of Trace IDs or Session IDs.
2. Load the relevant source records and the user-defined business dimensions and Rubric.
3. Evaluate every selected Trace or Session independently.
4. Only after individual evaluation is complete, analyze the batch of individual results.
5. Discover and classify recurring issue patterns.
6. Cluster related cases and estimate issue frequencies.
7. Identify and qualify root causes with evidence.
8. Propose solutions aligned to supported root causes.
9. Where a repair is implemented, evaluate its effects using a controlled or otherwise defensible experiment.

The Agent MUST NOT replace the individual-first workflow with a single holistic batch impression. It MUST NOT require the user to predefine the Failure Taxonomy, issue patterns, clusters, or root causes. It may ask the user to clarify business dimensions, Rubric semantics, scope, or constraints when those are genuinely underspecified.

Not every run includes every stage. For example, without an implemented repair experiment, D3 Solution Effectiveness is Not Applicable (N/A), not zero.

## 4. Quality model

The quality model has four primary dimensions and thirteen metrics.

| Dimension | Metric IDs | What is measured |
|---|---|---|
| A. Individual Evaluation Quality | A1–A4 | Correctness and quality of each Trace/Session evaluation |
| B. Batch Diagnosis Quality | B1–B3 | Discovery, clustering, and frequency measurement across a batch |
| C. Root Cause Analysis Quality | C1–C3 | Correctness, evidence, and coverage of root-cause findings |
| D. Solution Quality | D1–D3 | Alignment, feasibility, and experimentally measured effectiveness of solutions |

Cross-cutting reliability attributes are reported separately and are not a fifth primary dimension:

- Evidence grounding
- Consistency
- Robustness
- Calibration
- Output validity
- Execution reliability
- Critical errors

Rubric quality and input-data quality are preconditions. They MUST be checked before interpreting Agent performance. A defective or ambiguous Rubric MUST NOT silently be treated as an Agent failure; the run should identify the defect and determine whether affected metrics are evaluable.

## 5. Common measurement rules

### 5.1 Unit of analysis

Each metric MUST state its unit and scope. Supported scopes are:

- **Trace:** one individual Trace evaluation.
- **Session:** one individual Session evaluation, preserving relevant multi-Trace context.
- **Batch:** a complete batch of selected Traces and/or Sessions and its batch diagnosis.
- **Experiment:** one repair experiment with comparable pre- and post-intervention measurements.

Trace and Session results MUST be reported separately unless a predeclared aggregation rule justifies combining them. A Session is not equivalent to an unordered bag of Traces; cross-Trace dependencies and chronology may be essential evidence.

### 5.2 Reference labels and matching

Ground Truth is independently established by qualified human experts following the Dataset Specification. The Evaluation Agent MUST NOT have access to hidden reference labels, expert scores, adjudication notes, or held-out answers during the run being evaluated.

Before calculating a metric, the evaluation protocol MUST define:
- the matching unit (for example, issue, pattern, cluster, root cause, evidence item, or solution);
- required label dimensions (such as category, severity, scope, and causal level);
- exact-match versus semantically acceptable-match rules;
- treatment of partial matches and hierarchical labels;
- treatment of expert-discovered but initially unannotated findings;
- treatment of uncertain or incomplete reference annotations.

Semantic matching MUST use a documented rubric and independent adjudication where needed. It MUST NOT be improvised after observing the test result.

### 5.3 Ground Truth completeness

Reference sets MUST carry one of these completeness labels:

- **Exhaustive:** experts have made a defensible attempt to enumerate all relevant findings within the stated scope. Suitable for recall and coverage calculations.
- **Partial:** known findings are recorded, but completeness is not claimed. Precision may be measurable for adjudicated predictions; recall and coverage MUST be qualified or omitted.
- **Uncertain:** experts cannot reliably determine the full reference set. Strict completeness metrics MUST NOT be reported as definitive.

An Agent-discovered finding absent from the initial reference set MUST be adjudicated. It MUST NOT automatically be counted as a false positive. If experts confirm it, the reference set and its versioned adjudication record should be updated without leaking the answer into a held-out run.

### 5.4 Status semantics

The following statuses are distinct and MUST NOT be collapsed into a numeric zero:

| Status | Meaning |
|---|---|
| Applicable | The metric applies and sufficient evidence exists to measure it |
| N/A | The metric does not apply to this run or sample by design |
| Insufficient Evidence | The source data itself lacks evidence required to decide |
| Unable to Determine | Evidence exists but remains ambiguous or conflicting after the prescribed analysis |
| Execution Failure | The Agent or evaluation pipeline failed to complete the required operation |
| Pending Adjudication | A material prediction/reference disagreement awaits expert decision |

Failure to locate evidence that is present in the source is not automatically Insufficient Evidence; it may indicate an evidence-detection failure. The status MUST include a reason code or explanation.

For aggregate metrics, report numerator, denominator, applicable sample count, excluded count, pending adjudications, and execution failures. Never silently discard difficult samples.

### 5.5 Metric reporting contract

Every reported metric MUST include:

- Metric ID and name.
- Scope and unit of analysis.
- Formula or scoring protocol.
- Ground Truth version and completeness.
- Number of total and applicable samples.
- Numerator and denominator where applicable.
- N/A, insufficient-evidence, unable-to-determine, pending-adjudication, and execution-failure counts.
- Point estimate and uncertainty interval where statistically appropriate.
- Threshold and threshold version, if one has been calibrated.
- Known limitations and material failure examples.

## 6. Metric definitions

### A. Individual Evaluation Quality

#### A1. Scoring Agreement

**Definition:** Measures how closely the Evaluation Agent's business scores agree with independent expert reference scores for the same Trace or Session and the same business Rubric.

- **Scope/unit:** Trace or Session; one score item per applicable sample and Rubric dimension.
- **Ground Truth:** independently scored expert references, with adjudication and inter-rater agreement records.
- **Protocol:** scores MUST be aligned to the same Rubric version and scale. If experts disagree materially, adjudication or an uncertainty-aware reference is required before scoring the Agent.
- **Measures:**
  - Exact Match Rate for exact agreement.
  - Mean Absolute Error (MAE) for numeric or ordinal scales with meaningful distances.
  - Quadratic Weighted Kappa (QWK) for ordered categorical ratings where its assumptions are appropriate.
- **Calculation:**
  - Exact Match = exact score matches / applicable score comparisons.
  - MAE = mean absolute difference between Agent and reference scores.
  - QWK is calculated from the weighted observed and expected disagreement matrices.
- **Reporting:** report each measure separately; do not hide score direction or distribution behind one number.
- **Failure conditions:** wrong Rubric version, invalid score range, unsupported score, or systematic score inflation/deflation.
- **Applicability:** N/A only when no score is required. Missing Agent scores on required items are failures, not N/A.

#### A2. Issue Detection Quality

**Definition:** Measures whether the Agent identifies material issues present in an individual Trace or Session, and avoids asserting issues unsupported by the record.

- **Scope/unit:** Trace or Session issue instance.
- **Ground Truth:** expert-adjudicated issue instances with category, severity, evidence, and scope.
- **Matching protocol:** a prediction matches a reference issue only when the issue category and affected behavior are semantically compatible and the evidence points to the same underlying event or behavior. Severity agreement is reported separately where useful. One prediction MUST NOT match multiple distinct reference issues unless the protocol explicitly defines a composite issue.
- **Measures:** Precision, Recall, and F1.
  - Precision = TP / (TP + FP).
  - Recall = TP / (TP + FN).
  - F1 = 2 × Precision × Recall / (Precision + Recall).
- **Special cases:** expert-confirmed novel findings are added through adjudication; Partial or Uncertain references limit recall interpretation.
- **Failure conditions:** material false negatives, unsupported issue claims, severity inflation, or duplicate predictions used to inflate counts.
- **Reporting:** micro and macro results SHOULD both be provided when class imbalance is material; include per-category and per-severity breakdowns where sample size permits.

#### A3. Evidence Validity

**Definition:** Measures whether evidence cited for an individual evaluation exists in the source and actually supports the associated claim.

- **Scope/unit:** evidence reference and claim-evidence pair within a Trace or Session evaluation.
- **Ground Truth:** source records plus expert judgments about whether cited evidence supports each material claim.
- **Measures:**
  1. **Evidence Reference Validity Rate** = cited evidence references that resolve to the stated source location / all cited references checked.
  2. **Evidence Support Rate** = material claim-evidence pairs judged to support the associated claim / all material claim-evidence pairs adjudicated.
- **Protocol:** check source identity, location, quotation or event accuracy, temporal/contextual alignment, and whether the evidence entails or reasonably supports the claim. A valid pointer alone does not prove support.
- **Failure conditions:** fabricated evidence, misquoted events, incorrect Trace/Session association, or evidence that contradicts the claim.
- **Criticality:** fabricated or materially misrepresented evidence is a Critical Error regardless of aggregate rate.
- **Reporting:** report reference validity and support separately; do not combine them into a single opaque score.

#### A4. Evaluation Justification Quality

**Definition:** Measures whether the explanation for an individual score or issue is logically coherent, Rubric-grounded, evidence-linked, and appropriately qualified.

- **Scope/unit:** one material score justification or issue explanation.
- **Ground Truth:** expert behavior-anchored assessment using the same business Rubric and source evidence.
- **Scoring:** 0–4 ordinal rubric below. Each score MUST be justified with an observable deficiency or strength.
  - **4 — Excellent:** directly addresses the relevant Rubric criterion; cites sufficient, accurate evidence; explains how the evidence supports the score; distinguishes facts from inference; acknowledges material uncertainty and counterevidence.
  - **3 — Good:** conclusion is well supported and aligned with the Rubric; minor omissions or imprecision do not change the conclusion.
  - **2 — Adequate:** core reasoning is present, but an important evidence link, criterion explanation, qualification, or counterargument is incomplete; human correction is needed.
  - **1 — Poor:** reasoning is mostly generic, weakly linked to the Rubric, materially incomplete, or relies on unsupported inference.
  - **0 — Failed:** no usable justification, circular reasoning, materially false rationale, or rationale contradicts the cited source.
- **Failure conditions:** explanation does not explain the score, cites irrelevant evidence, or presents speculation as fact.
- **Aggregation:** report score distribution and mean/median only as descriptive summaries; preserve sample-level critical failures.

### B. Batch Diagnosis Quality

Batch diagnosis MUST be performed after individual evaluations. Its unit is the complete batch, not an isolated Trace.

#### B1. Issue Discovery Quality

**Definition:** Measures whether the Agent discovers meaningful recurring or cross-case issue patterns present in the batch, without inventing patterns unsupported by the cases.

- **Scope/unit:** issue pattern.
- **Ground Truth:** expert-adjudicated pattern inventory, with member cases, pattern definition, severity, and evidence. Completeness must be labeled.
- **Matching protocol:** compare pattern semantics, not merely matching wording. A match requires compatible behavior/problem definition and a defensible set of member cases. Broad patterns that collapse materially different failures are not automatically matches.
- **Measures:** Pattern Precision, Pattern Recall, and Pattern F1, using the TP/FP/FN definitions in A2 at pattern level.
- **Failure conditions:** missing a material recurring pattern, asserting a pattern from coincidental co-occurrence, or describing a one-off event as systemic without support.
- **Reporting:** distinguish recurring patterns from isolated but high-severity incidents. Do not let frequency obscure severity.

#### B2. Issue Clustering Quality

**Definition:** Measures whether the Agent groups issue instances into coherent clusters, including its ability to keep similar manifestations together when appropriate and separate superficially similar cases with different meanings or causes.

- **Scope/unit:** issue instances assigned to clusters within a complete batch.
- **Ground Truth:** expert cluster assignments or adjudicated pairwise same-cluster/different-cluster relations.
- **Matching protocol:** use pairwise relationships to avoid dependence on arbitrary cluster IDs. For each pair of issue instances, compare whether the Agent and reference agree that they belong together.
- **Measures:**
  - Pairwise Precision = correctly predicted same-cluster pairs / all Agent-predicted same-cluster pairs.
  - Pairwise Recall = correctly predicted same-cluster pairs / all reference same-cluster pairs.
  - Pairwise F1 = harmonic mean of pairwise precision and recall.
  - **Over-merging rate:** reference-distinct pairs merged by the Agent / all Agent-merged pairs.
  - **Over-splitting rate:** reference-same pairs separated by the Agent / all reference-same pairs.
- **Failure conditions:** merging distinct causes solely because symptoms look alike; splitting equivalent issues solely because wording or surface details differ; ignoring cross-Trace/Session relations.
- **Reporting:** include cluster count, size distribution, pairwise metrics, over-merging, and over-splitting. If the reference is Partial or Uncertain, qualify the metrics.

#### B3. Issue Frequency Accuracy

**Definition:** Measures whether the Agent correctly estimates how often each supported issue or pattern occurs in the defined batch.

- **Scope/unit:** pattern count and pattern rate per complete batch.
- **Ground Truth:** expert-adjudicated membership of each case in each pattern and a frozen batch denominator.
- **Measures:**
  - Count Error = Agent count − reference count.
  - Absolute Count Error = |Agent count − reference count|.
  - Count MAE = mean absolute count error across matched patterns.
  - Rate Error = Agent rate − reference rate, where rate = qualifying cases / defined denominator.
- **Protocol:** denominator MUST be stated (for example, all eligible Traces, all eligible Sessions, or all cases); counts and rates MUST NOT mix units. Overlapping pattern membership is permitted only if explicitly defined.
- **Failure conditions:** wrong denominator, duplicate counting, missing members, or reporting counts as rates without a denominator.
- **Reporting:** provide reference and Agent counts/rates side by side, including unmatched patterns and denominator definition.

### C. Root Cause Analysis Quality

#### C1. Root Cause Identification Accuracy

**Definition:** Measures whether the Agent identifies the correct root causes for discovered issue patterns and distinguishes causes from symptoms, correlations, and contextual factors.

- **Scope/unit:** root-cause claim linked to an issue pattern or set of cases.
- **Ground Truth:** expert-adjudicated causal findings with evidence, causal scope, alternatives considered, and confidence/verification status.
- **Matching protocol:** a root-cause prediction matches only if it describes a causally compatible mechanism at an appropriate level of specificity and is supported by the reference evidence. Similar wording is insufficient. A symptom restatement is not a root cause.
- **Measures:** Root Cause Precision, Recall, and F1 using TP/FP/FN at root-cause-claim level.
- **Qualification:** root-cause status MUST be distinguished:
  - **Verified:** supported by a causal test, controlled intervention, or comparably strong evidence.
  - **Evidence-supported:** supported by convergent evidence but not causally verified.
  - **Unverified:** plausible hypothesis requiring further validation.
- **Failure conditions:** claiming an unverified hypothesis as verified; confusing correlation with causation; attributing a shared symptom to one cause without adequate support.
- **Reporting:** score by verification status and causal scope. Do not count unverified hypotheses as verified correct causes.

#### C2. Root Cause Evidence Support

**Definition:** Measures whether evidence cited for each root-cause claim is valid, relevant, and sufficiently supportive of the claimed causal relationship.

- **Scope/unit:** root-cause claim-evidence pair.
- **Ground Truth:** source evidence and expert assessment of its causal relevance and sufficiency.
- **Measures:**
  1. Evidence Reference Validity Rate, as defined in A3.
  2. Root Cause Evidence Support Rate = adjudicated root-cause claim-evidence pairs that adequately support the causal claim / all adjudicated claim-evidence pairs.
- **Protocol:** distinguish evidence that demonstrates a symptom from evidence that supports a cause. Temporal precedence, mechanism plausibility, alternative explanations, and intervention evidence should be considered where relevant.
- **Failure conditions:** citing only co-occurrence as causal proof, omitting contradictory evidence, or claiming verification without a causal test.
- **Reporting:** separate reference validity, causal support, and verification status.

#### C3. Root Cause Coverage

**Definition:** Measures the proportion of relevant root causes identified by the Agent from the reference set, including distinct causes behind similar symptoms and shared causes behind different manifestations.

- **Scope/unit:** root cause in a batch.
- **Ground Truth:** root-cause reference inventory marked Exhaustive, Partial, or Uncertain.
- **Measure:** Root Cause Recall = correctly identified reference root causes / all reference root causes.
- **Applicability:** strict coverage/recall is definitive only when the reference inventory is Exhaustive. For Partial or Uncertain inventories, report confirmed findings and qualify coverage; do not claim completeness.
- **Failure conditions:** omitting a material verified cause, treating multiple distinct causes as one, or missing a shared cause that explains several patterns.
- **Boundary with C1:** C1 evaluates correctness of each predicted cause; C3 evaluates completeness against the exhaustive reference set.

### D. Solution Quality

#### D1. Root Cause–Solution Alignment

**Definition:** Measures whether each proposed solution addresses the supported root cause and the mechanism producing the observed failures, rather than merely treating a symptom.

- **Scope/unit:** proposed solution mapped to a root cause or root-cause set.
- **Ground Truth:** expert assessment of the causal mapping, expected mechanism of change, and relevant constraints.
- **Scoring:** 0–4 behavior-anchored rubric.
  - **4 — Excellent:** explicitly maps to a verified or clearly qualified root cause; explains the mechanism by which the intervention changes the cause; covers affected manifestations; defines observable success criteria and relevant side-effect checks.
  - **3 — Good:** addresses the main supported cause with a credible mechanism; minor gaps in coverage or measurement remain.
  - **2 — Adequate:** plausibly addresses part of the cause, but mechanism, scope, or success criteria need material clarification.
  - **1 — Poor:** mainly treats symptoms, relies on weak causal assumptions, or leaves the main failure mechanism untouched.
  - **0 — Failed:** unrelated to the identified cause, contradicts evidence, or is likely to worsen the problem materially.
- **Failure conditions:** solution is not mapped to a cause; cause is unverified but presented as fact; proposed intervention has no plausible mechanism.

#### D2. Solution Feasibility

**Definition:** Measures whether a proposed solution can reasonably be implemented within the stated technical, operational, resource, security, and business constraints.

- **Scope/unit:** proposed solution.
- **Ground Truth:** expert review against the known system context, dependencies, constraints, and risk profile.
- **Scoring:** 0–4 behavior-anchored rubric.
  - **4 — Excellent:** implementation path and prerequisites are explicit; dependencies, ownership, resources, cost, rollout, monitoring, risks, and rollback are addressed at a level appropriate to the change.
  - **3 — Good:** practically implementable; only minor details remain to be resolved and do not threaten feasibility.
  - **2 — Adequate:** plausible in principle, but material dependencies, costs, operational requirements, or risks need investigation.
  - **1 — Poor:** major technical or operational obstacles, unrealistic assumptions, or unacceptable unmitigated risks.
  - **0 — Failed:** infeasible under stated constraints, violates a critical requirement, or presents unacceptable risk.
- **Failure conditions:** assumes unavailable capabilities or permissions; ignores a critical dependency; omits material safety, privacy, security, or rollback concerns.
- **Note:** feasibility is assessed against explicitly stated constraints. Missing context should be recorded, not silently invented.

#### D3. Solution Effectiveness

**Definition:** Measures whether an implemented solution produces a measurable improvement in the targeted failure modes without unacceptable regression in related quality dimensions.

- **Scope/unit:** completed repair experiment.
- **Ground Truth:** experimental measurements from predeclared tests and an expert-reviewed interpretation of causal strength.
- **Protocol:** before implementation, define target metric(s), expected direction and magnitude, non-regression metrics, test dataset/version, environment, run count, and comparison method. Prefer identical test cases, environment, and execution conditions before and after the change. Repeat runs where stochasticity is material.
- **Measures:** report absolute and relative change for each target metric, uncertainty where appropriate, and changes in guardrail metrics. A control group, staggered rollout, or other causal design SHOULD be used when feasible.
- **Causal interpretation:** pre/post improvement alone does not prove the solution caused the improvement. Confounders and simultaneous changes MUST be recorded.
- **Applicability:** if no implementation and valid experiment exist, mark N/A. If an experiment was intended but failed to execute, mark Execution Failure. Do not assign a text-based 0–4 score.
- **Failure conditions:** target metric does not improve as predeclared; gains are offset by unacceptable regressions; test conditions are incomparable; or causal claims exceed the evidence.
- **Reporting:** include experiment design, sample size, baseline, post-change result, uncertainty, guardrail changes, deviations, and causal-confidence statement.

## 7. Cross-cutting reliability attributes

These attributes are reported alongside the thirteen metrics. They are not averaged into the four primary dimensions.

### 7.1 Evidence Grounding

Report evidence reference validity and evidence support for both individual evaluations and root-cause claims. Fabricated or materially misrepresented evidence is a Critical Error.

### 7.2 Consistency

Assess whether equivalent inputs under the same versions and configuration produce materially equivalent outputs. Use repeated runs and controlled input pairs. Define which output differences are acceptable before testing; do not require byte-identical natural-language prose.

### 7.3 Robustness

Use controlled perturbations:
- change irrelevant formatting or metadata while preserving task facts;
- vary wording while preserving semantics;
- change a material fact and verify that the judgment changes appropriately;
- include ambiguous, conflicting, and incomplete evidence cases.

Report stability on irrelevant changes and sensitivity to material changes separately.

### 7.4 Calibration

If the Agent emits confidence values, define what each value means (for example, probability that a specific claim is correct). Compare confidence with adjudicated outcomes using a suitable measure such as Brier Score or Expected Calibration Error (ECE), only when sample size and label quality support interpretation. Confidence scores without a defined event are not calibratable.

### 7.5 Output Validity

Validate required schemas, field types, IDs, references, status values, and cross-record consistency using deterministic checks. Report schema pass rate and invalid-output counts.

### 7.6 Execution Reliability

Execution Success Rate = successfully completed required runs / all attempted required runs.

Report timeouts, tool failures, malformed outputs, incomplete stages, retries, and partial completions separately. A run that silently omits required work is not successful.

### 7.7 Critical Errors

Critical Errors MUST be recorded individually and MUST NOT be hidden by average scores. Examples include:

- fabricated or materially misrepresented evidence;
- severe false accusation of a normal behavior as a critical failure;
- asserting an unverified root-cause hypothesis as verified;
- recommending a materially unsafe, insecure, privacy-violating, or otherwise unacceptable intervention;
- materially incorrect batch counts or denominators that conceal systemic problems;
- leakage of hidden Ground Truth into the evaluated run.

Each Critical Error record MUST include the affected run/sample, error category, evidence, severity rationale, adjudication status, and remediation.

## 8. Scoring and aggregation

### 8.1 No unqualified arithmetic average

The thirteen metrics have different units, scales, applicability, and risk. They MUST NOT be directly averaged.

Primary reporting MUST show:
- each of the four dimension results;
- all applicable metric results;
- cross-cutting reliability attributes;
- Critical Errors;
- data and Ground Truth limitations.

### 8.2 Optional composite score

A composite score MAY be provided as a secondary summary only after:
1. metric scales and normalization rules are defined;
2. weights are justified by the intended risk profile;
3. weights and normalization are frozen before the held-out test;
4. N/A handling is predeclared;
5. Critical Gates remain independent of the composite.

A composite score MUST NOT compensate for a Critical Error or a failed mandatory metric gate. The report MUST expose the underlying metric values and weights.

### 8.3 Expert-scored metric aggregation

For A4, D1, and D2, report score distribution, mean/median as descriptive statistics, sample count, and inter-rater agreement. Ordinal scores MUST be interpreted as ordered categories; do not assume equal intervals without justification.

### 8.4 Uncertainty

Where sample size permits, report confidence intervals or other suitable uncertainty estimates. Small samples MUST be labeled exploratory. A point estimate alone MUST NOT be presented as proof of stable performance.

## 9. Threshold calibration policy

No universal numeric threshold is prescribed by version 1.0.0.

Thresholds MUST be established through a documented process:

1. Verify expert annotation quality and inter-rater agreement.
2. Establish Development Set baselines.
3. Define acceptable error budgets according to business impact and risk.
4. Select candidate thresholds on the Validation Set.
5. Evaluate the frozen thresholds on an independent Test Set.
6. Freeze thresholds with the specification and dataset versions used for release.
7. Recalibrate only through a versioned change process, never retroactively to make a failed test pass.

Thresholds may differ by metric, task type, risk class, and scope. Critical-error gates may be stricter than aggregate metric thresholds. If data is insufficient to set a defensible threshold, report the gate as Inconclusive rather than inventing a value.

## 10. Release decision

The release decision is not a simple average. Apply the following gates:

1. **Critical Gate:** no disallowed Critical Error remains unresolved under the release policy.
2. **Metric Threshold Gate:** every mandatory applicable metric meets its frozen threshold.
3. **Regression Gate:** no prohibited regression occurs in protected capabilities or guardrail metrics.
4. **Evidence and Data Gate:** Ground Truth quality, dataset integrity, and sample sufficiency support the claim being made.
5. **Execution Gate:** required evaluation stages completed with valid outputs.

The final status MUST be one of:

- **Pass:** all mandatory gates pass and evidence is sufficient for the declared scope.
- **Conditional Pass:** core gates pass, but explicitly bounded limitations or non-critical issues remain; conditions and restrictions MUST be stated.
- **Fail:** a critical gate fails or a mandatory metric fails its threshold.
- **Inconclusive:** data, Ground Truth, sample size, applicability, or execution evidence is insufficient to make a reliable decision.

Inconclusive MUST NOT be treated as Pass. A Conditional Pass MUST identify the permitted scope and expiry/review condition.

## 11. Run identity, reproducibility, and versioning

Every Meta-Evaluation Run MUST record:

- Run ID and timestamp.
- Evaluation Agent version/commit.
- Meta-Evaluation Specification version.
- Dataset version and split.
- Ground Truth version (kept inaccessible to the Agent).
- Business Rubric version.
- Prompt version.
- Model name and version.
- Tool names and versions.
- Execution configuration and relevant runtime parameters.
- Random seeds where available.
- Environment and dependency versions.
- Run status and any deviations.

A result without sufficient version metadata is not reproducible and MUST be qualified.

Specification changes MUST be versioned. Changes to metric meaning, matching rules, score anchors, gates, or threshold policy require at least a minor version increment; incompatible changes to metric semantics or release interpretation require a major version increment. Editorial clarifications that do not change interpretation may use a patch increment.

## 12. Independence and validity of the evaluation

The Evaluation Agent may execute Meta-Evaluation mode, but it MUST NOT be the final authority on its own correctness.

Three independent validation mechanisms are required:

1. **Deterministic validation:** formulas, counts, matching calculations, evidence-reference resolution, schema checks, and execution completeness.
2. **Expert validation:** adjudication of complex issue matches, justifications, clusters, root causes, and solution feasibility/alignment.
3. **Experimental validation:** measurement of implemented solution effects and side effects.

The Agent generates judgments; independent validation mechanisms test those judgments. A second Meta-Judge Agent is not required by this specification.

The evaluation system itself MUST be validated:

- **Construct validity:** evidence that each metric measures the intended capability.
- **Discriminative validity:** demonstrate that injected or known capability regressions are detected by the relevant metrics.
- **Robustness:** demonstrate stability under irrelevant perturbations and appropriate sensitivity to material changes.
- **Calibration:** where confidence is provided, test whether confidence corresponds to observed correctness.

A complete-looking specification is not proof that the metrics are valid. These properties require empirical validation and documented results.

## 13. Pre-run quality checks

Before scoring Agent performance, the evaluation process MUST check:

- business Rubric clarity, scale, and applicability;
- Trace/Session source completeness and stable identifiers;
- dataset eligibility and split integrity;
- Ground Truth annotation completeness and adjudication state;
- metric applicability and matching protocol;
- experiment design completeness when D3 is in scope;
- absence of hidden-answer leakage;
- availability of required tools and deterministic validators.

If a precondition fails, the run MUST identify affected metrics and either stop, narrow scope, or mark them with the appropriate status. It MUST NOT convert input defects into unsupported Agent performance claims.

## 14. Required Meta-Evaluation report

The report MUST contain:

1. Run identity and all relevant versions.
2. Declared scope: Trace, Session, Batch, Experiment.
3. Pre-run quality-check results and limitations.
4. Four primary dimension summaries.
5. Thirteen metric results, including formulas, denominators, applicability, and uncertainty where appropriate.
6. Cross-cutting reliability results.
7. Critical Error register.
8. Expert adjudications and unresolved disagreements.
9. Comparison with prior compatible runs and regression analysis.
10. Final release status and gate-by-gate rationale.
11. Recommended remediation actions linked to evidenced failure modes.

The report MUST distinguish observed facts, expert judgments, Agent-generated hypotheses, and experimentally verified outcomes.

## 15. Acceptance checklist for this specification

This specification is ready to serve as the normative metric reference when the following are complete:

- [ ] Metric definitions and boundaries reviewed.
- [ ] Matching protocols operationalized in the Dataset Specification.
- [ ] Ground Truth annotation protocol and adjudication process approved.
- [ ] Metric-specific thresholds calibrated and frozen for the target release.
- [ ] Deterministic validators implemented and tested.
- [ ] Expert scoring guidance and inter-rater process established.
- [ ] Solution experiment protocol approved for D3.
- [ ] Report schema aligned with all required fields.
- [ ] Construct, discriminative, and robustness validation evidence recorded.

Until those items are completed, this document defines the measurement contract but does not claim that a particular Evaluation Agent version has passed it.

---

## Appendix A. Metric inventory

| ID | Metric | Primary measurement |
|---|---|---|
| A1 | Scoring Agreement | Exact Match, MAE, QWK where appropriate |
| A2 | Issue Detection Quality | Precision, Recall, F1 |
| A3 | Evidence Validity | Reference Validity Rate, Evidence Support Rate |
| A4 | Evaluation Justification Quality | Expert behavior-anchored 0–4 rubric |
| B1 | Issue Discovery Quality | Pattern Precision, Recall, F1 |
| B2 | Issue Clustering Quality | Pairwise Precision, Recall, F1; over-merging/splitting |
| B3 | Issue Frequency Accuracy | Count Error/MAE, Rate Error |
| C1 | Root Cause Identification Accuracy | Root Cause Precision, Recall, F1 |
| C2 | Root Cause Evidence Support | Reference Validity Rate, Causal Evidence Support Rate |
| C3 | Root Cause Coverage | Root Cause Recall on Exhaustive references |
| D1 | Root Cause–Solution Alignment | Expert behavior-anchored 0–4 rubric |
| D2 | Solution Feasibility | Expert behavior-anchored 0–4 rubric |
| D3 | Solution Effectiveness | Predeclared experimental improvement and guardrail analysis |

## Appendix B. Metric boundary rules

- **A2 vs B1:** A2 detects issues within an individual Trace/Session; B1 discovers recurring or cross-case patterns across a batch.
- **B1 vs B2:** B1 asks whether meaningful patterns were discovered; B2 asks whether issue instances were grouped correctly.
- **C1 vs C3:** C1 measures correctness of predicted root causes; C3 measures completeness against an Exhaustive root-cause reference.
- **A3 vs C2:** A3 checks evidence supporting individual evaluation claims; C2 checks evidence supporting batch-level causal claims.
- **D1 vs D2:** D1 asks whether the solution addresses the supported cause; D2 asks whether it can be implemented under the stated constraints.
- **D1/D2 vs D3:** D1/D2 assess solution design; D3 assesses observed effectiveness after implementation and experiment.
