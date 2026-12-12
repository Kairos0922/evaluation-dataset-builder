# Meta-Evaluation Execution Specification

- Specification ID: ME-EXEC
- Version: 1.0.0
- Status: Draft for review
- Applies to: Evaluation Agent Meta-Evaluation
- Companion specifications:
  - [Meta-Evaluation Specification](./meta-evaluation-specification.md)
  - [Meta-Evaluation Dataset Specification](./meta-evaluation-dataset-specification.md)

## 1. Purpose

This specification defines how a Meta-Evaluation run is configured, executed, independently validated, reported, and used to make a release decision about an Evaluation Agent version.

It operationalizes the metric definitions in ME-SPEC and the dataset requirements in ME-DATA. It defines execution boundaries and evidence requirements; it does not claim that any particular Agent version has passed evaluation.

The governing principle is:

> The Evaluation Agent may evaluate its own outputs, but it MUST NOT be the sole authority that determines whether those outputs are correct.

The Agent generates judgments and diagnoses. Independent validation mechanisms establish whether those judgments satisfy the declared references, constraints, and experimental evidence.

## 2. Scope and normative language

The keywords MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are normative.

This specification covers:

- Run configuration and identity.
- Business Evaluation and Meta-Evaluation task modes.
- Agent-visible input construction and Ground Truth isolation.
- Execution of individual evaluation, batch diagnosis, root-cause analysis, and solution assessment.
- Deterministic, expert, and experimental validation.
- Failure handling, retries, reproducibility, and audit records.
- Metric aggregation, uncertainty, and release gates.
- Meta-Evaluation reporting and release decisions.

It does not prescribe a separate Meta-Evaluator Agent. The same Evaluation Agent implementation MAY support both Business Evaluation and Meta-Evaluation modes, provided the run configuration, data access, output contracts, and validation boundaries are enforced.

## 3. Roles and separation of responsibility

### 3.1 Components and responsibilities

| Component / role | Responsibility | Must not do |
|---|---|---|
| Evaluation Agent | Produce individual evaluations, batch diagnoses, root-cause analyses, and solution assessments | Access hidden Ground Truth or approve its own release |
| Run Orchestrator | Resolve configuration, prepare inputs, sequence stages, enforce access boundaries, record execution | Rewrite Agent judgments to make them match references |
| Dataset Store | Provide versioned Agent-visible samples and separately protected references | Expose hidden labels through Agent input paths |
| Deterministic Validator | Check schema, identifiers, arithmetic, reference resolution, and other objectively testable constraints | Claim semantic correctness beyond its checks |
| Expert Reviewer | Independently judge semantic quality and adjudicate ambiguous cases | Treat Agent output as authoritative ground truth |
| Experiment Runner | Execute controlled solution-validation experiments and preserve run evidence | Infer causality from an uncontrolled before/after comparison |
| Release Authority | Apply declared gates and decide Pass, Conditional Pass, Fail, or Inconclusive | Replace missing evidence with subjective confidence |

One person or service MAY hold more than one operational role in a small deployment, but the separation of evidence and authority MUST remain. In particular, the Agent's output and the hidden reference MUST be independently preserved.

### 3.2 No independent Meta-Evaluator Agent requirement

A second LLM-based evaluator is not required by this specification. An additional model may be used as an advisory reviewer, but it MUST be treated as another fallible source of judgment, not as the final authority.

The required independent validation consists of:
1. Deterministic validation for objectively checkable properties.
2. Expert validation for semantic and rubric-dependent judgments.
3. Experimental validation for claims about solution effectiveness.

Not every run requires all three validation types for every metric. The run MUST declare which validation type applies to each metric and why.

## 4. Evaluation modes and workflow

### 4.1 Business Evaluation mode

Business Evaluation evaluates user-selected Trace or Session samples against user-defined business metrics and rubrics. The user defines the evaluation dimensions and scoring criteria. The Agent is responsible for applying them to the samples.

The Agent MUST NOT require the user to predefine the complete failure taxonomy, issue clusters, or root causes. It SHOULD discover relevant findings from the evidence, while respecting the supplied business metric scope and rubric.

### 4.2 Meta-Evaluation mode

Meta-Evaluation assesses the quality of the Evaluation Agent's outputs against the versioned Meta-Evaluation metrics, datasets, and references.

The run MUST identify which Agent capabilities and metric families are in scope. A run MAY evaluate only a subset of metrics, but its report MUST explicitly identify excluded metrics and MUST NOT imply full-system approval.

### 4.3 Required workflow order

For a run that evaluates the complete workflow, the following stage order MUST be respected:

1. **Preflight:** validate configuration, dataset release, access boundaries, and required artifacts.
2. **Individual evaluation:** evaluate each selected Trace or Session independently.
3. **Individual output validation:** validate output structure and preserve each judgment.
4. **Batch diagnosis:** after individual evaluations are complete, analyze the entire declared batch.
5. **Root-cause analysis:** identify and support root causes using batch evidence.
6. **Solution assessment:** assess proposed solutions against established root causes.
7. **Experimental validation:** where a solution is implemented and experiment evidence exists, assess effectiveness.
8. **Independent validation:** execute the declared deterministic and expert checks, plus experiments where applicable.
9. **Scoring and aggregation:** calculate metric results using the frozen metric definitions.
10. **Release decision and report:** apply gates and publish the audit record.

A run MAY omit a downstream stage if it is outside scope or its prerequisites are absent. The report MUST record the omission and its reason. A downstream stage MUST NOT silently proceed as though a failed prerequisite had succeeded.

### 4.4 Individual-before-batch invariant

Each Trace or Session MUST receive its own individual evaluation before the Agent performs batch-level diagnosis for the relevant batch.

Batch diagnosis MUST operate on the complete frozen batch and may use the individual evaluation outputs as inputs. It MUST NOT replace the individual evaluations or retroactively alter them without a separately recorded revision.

If a correction is made to an individual evaluation after batch diagnosis, the correction MUST be versioned and the affected batch diagnosis MUST be rerun or explicitly marked stale.

## 5. Run configuration and identity

### 5.1 Required run configuration

Every Meta-Evaluation run MUST resolve and freeze the following configuration before execution:

| Field | Requirement | Description |
|---|---|---|
| `run_id` | Required | Unique run identifier |
| `run_type` | Required | business_evaluation or meta_evaluation |
| `created_at` | Required | ISO 8601 timestamp |
| `agent_version` | Required | Immutable Agent build or commit identifier |
| `model_config` | Required | Model identifier and relevant inference settings |
| `prompt_or_skill_version` | Required | Prompt, Skill, or instruction artifact version |
| `tool_config_version` | Conditional | Tool definitions and configuration |
| `dataset_version` | Required | Immutable dataset release |
| `metric_spec_version` | Required for Meta-Evaluation | ME-SPEC version |
| `dataset_spec_version` | Required for Meta-Evaluation | ME-DATA version |
| `execution_spec_version` | Required for Meta-Evaluation | ME-EXEC version |
| `business_rubric_version` | Conditional | User-supplied metric and rubric configuration |
| `split` | Required | development, validation, or test |
| `sample_manifest_ref` | Required | Exact sample membership |
| `execution_parameters` | Required | Concurrency, timeout, retry, and other runtime settings |
| `validation_plan_ref` | Required | Declared independent checks |
| `operator_or_service_ref` | Required | Responsible actor or service identity |

The exact model and runtime settings that may affect output SHOULD be captured. If a provider does not expose a setting, the report MUST identify it as unavailable rather than fabricate it.

### 5.2 Immutable run identity

A run ID MUST identify one frozen combination of Agent version, configuration, dataset, metric definitions, and execution protocol.

Changing any material input MUST create a new run ID. A rerun with identical declared configuration MAY use a linked rerun identifier, but its outputs MUST remain separately stored.

### 5.3 Configuration snapshot

The orchestrator MUST preserve a machine-readable configuration snapshot or immutable references to all configuration artifacts. A human-readable run summary SHOULD accompany it.

## 6. Ground Truth isolation and execution security

### 6.1 Data boundary

The Agent-visible input package MUST contain only the source sample and context needed to perform the task. It MUST NOT contain:

- Reference scores.
- Expected findings or pattern labels.
- Root-cause ground truth.
- Expert rationales or adjudication notes.
- Hidden split labels that reveal test status, unless required for execution and shown not to leak answer information.
- Validation outcomes from previous runs on the same hidden test samples.

Ground Truth MUST be retrieved through a separate validation path after Agent outputs have been finalized and committed.

### 6.2 Access control

The orchestrator MUST enforce access control at the data and tool boundary, not merely rely on instructions telling the Agent not to inspect references.

The Agent's execution identity MUST lack permission to read hidden Ground Truth artifacts. Access MUST be logged. Any unauthorized access or confirmed leakage MUST invalidate the affected run for independent test claims.

### 6.3 Output finalization before reference access

For each sample or batch, the Agent output MUST be persisted with a timestamp and immutable output identifier before the validation process retrieves the corresponding hidden reference.

If streaming execution is used, partial output MUST NOT be exposed to the validator as a completed answer. The finalization event MUST be explicit.

### 6.4 Leakage incident handling

If hidden reference content is exposed to the Agent, directly or indirectly:

1. Record the incident and affected artifacts.
2. Stop or quarantine the affected run.
3. Mark impacted results as invalid for blind evaluation.
4. Identify whether the test set or related samples have become contaminated.
5. Replace or reclassify contaminated test data before claiming independent test performance.
6. Preserve the incident record for audit.

A run MUST NOT be salvaged by simply deleting the visible reference from the final transcript.

## 7. Execution stages and output contracts

### 7.1 Individual evaluation

The Agent MUST produce one independently identifiable result for every selected Trace or Session sample.

Each result SHOULD include:

- Sample ID and sample type.
- Metric ID and metric version.
- Applicability or uncertainty status.
- Score, where applicable.
- Findings and severity, where defined.
- Evidence references.
- Explanation tied to the rubric.
- Confidence or uncertainty statement, where supported.
- Output schema version.

The Agent MUST NOT invent evidence references. If evidence is unavailable, it MUST report the appropriate uncertainty state rather than manufacture a confident judgment.

### 7.2 Batch diagnosis

After individual evaluation, the Agent MUST receive the complete batch membership and the permitted individual outputs needed for diagnosis.

The batch output SHOULD include:

- Batch ID and exact member set.
- Discovered issue patterns.
- Pattern definitions and affected sample IDs.
- Excluded or counterexample sample IDs where relevant.
- Frequency and denominator.
- Cluster relationships and distinctions.
- Severity distribution where applicable.
- Evidence supporting each pattern.
- Root-cause hypotheses and their evidence status.
- Uncertainty and limitations.

The Agent MUST be allowed to discover patterns not present in a predefined failure taxonomy. If a known taxonomy is supplied as optional context, the run MUST record that fact because it may influence discovery results.

### 7.3 Root-cause analysis

Each root-cause record SHOULD contain:

- Stable root-cause identifier.
- Root-cause statement.
- Affected patterns and sample IDs.
- Evidence references.
- Alternative explanations considered, where relevant.
- Causal status.
- Confidence or uncertainty.
- Known scope and limitations.

Causal status MUST distinguish at least:
- `verified`: supported by sufficiently strong direct or experimental evidence under the declared protocol.
- `evidence_supported`: supported by relevant evidence but not conclusively verified.
- `unverified`: plausible hypothesis without sufficient supporting evidence.

The Agent MUST NOT present an unverified hypothesis as a confirmed root cause.

### 7.4 Solution assessment

A solution output SHOULD include:

- Referenced root cause(s).
- Proposed change.
- Explanation of how the change addresses the cause.
- Preconditions and dependencies.
- Implementation scope and risks.
- Expected benefits and possible regressions.
- Feasibility constraints.
- Evidence limitations.

D1 alignment and D2 feasibility MAY be evaluated for proposal-only solutions. D3 effectiveness MUST remain N/A, pending, or otherwise explicitly non-scored until qualifying experiment evidence exists.

### 7.5 Output schema validation

Every stage MUST declare a schema version. Deterministic validation MUST check required fields, field types, allowed status values, identifier integrity, and referential integrity.

A schema-valid output is not necessarily semantically correct. The report MUST keep structural validity separate from semantic quality.

## 8. Independent validation framework

### 8.1 Validation classes

| Validation class | Validates | Typical mechanisms | Limitations |
|---|---|---|---|
| Deterministic | Mechanical and objectively decidable properties | Schema validation, exact ID checks, arithmetic recomputation, evidence locator resolution | Cannot establish nuanced semantic correctness |
| Expert | Meaning, evidence support, rubric application, causal reasoning, and feasibility | Blind expert review, double annotation, adjudication | Costly and subject to expert disagreement |
| Experimental | Whether implemented changes produce the claimed effects | Controlled or repeated runs, baseline comparison, guardrail metrics | Causal strength depends on experimental design |

Each metric MUST have a validation plan declaring its primary validation class and any supporting classes.

### 8.2 Deterministic validation

Deterministic checks SHOULD include, where applicable:

- Output schema and required field validation.
- Sample and batch membership integrity.
- Duplicate or missing result detection.
- Evidence reference existence and correct location resolution.
- Recalculation of counts, rates, denominators, and arithmetic scores.
- Allowed status and enum validation.
- Cross-reference integrity among patterns, root causes, solutions, and experiments.
- Run configuration and version consistency.
- Detection of forbidden Ground Truth fields in Agent-visible inputs.
- Detection of incomplete stage execution.

A deterministic validator MUST report the exact check, expected condition, observed value, and pass/fail result. It MUST NOT convert a mechanical pass into a claim that the Agent's reasoning is correct.

### 8.3 Expert validation

Expert validation SHOULD be blind to the Agent's score and conclusion during the initial independent review wherever practical.

Experts SHOULD assess the relevant claims against the original sample, rubric, and reference evidence. If the task requires comparing an Agent rationale to a rubric, the expert MAY inspect the rationale after recording an independent judgment.

Expert review MUST preserve:
- Reviewer identity in pseudonymous form.
- Review protocol and rubric version.
- Independent judgment.
- Evidence inspected.
- Disagreement and adjudication status.
- Unresolved uncertainty.

An LLM-based review MAY be used to triage cases or provide a secondary opinion. It MUST NOT replace expert validation for release-critical semantic claims unless a separately validated policy explicitly permits that substitution.

### 8.4 Experimental validation

Experimental validation applies to claims about implemented solution effectiveness.

The experiment plan MUST be defined before interpreting the outcome and SHOULD include:
- A prespecified hypothesis.
- Baseline and candidate configurations.
- Fixed dataset and execution conditions where feasible.
- Repetitions appropriate to observed variance.
- Target metrics and guardrail metrics.
- Control or comparison conditions where feasible.
- A method for handling stochastic outputs and failed runs.
- A documented interpretation of confounders.

The report MUST distinguish:
- Observed improvement.
- Improvement consistent across repetitions.
- Improvement supported by a comparison design.
- Causal conclusion supported by the experiment.

The strength of the conclusion MUST NOT exceed the strength of the design.

## 9. Mapping validation to the thirteen metrics

The following is the default validation plan. A deployment MAY strengthen it, but MUST document any weaker alternative and its implications.

| Metric | Deterministic validation | Expert validation | Experimental validation |
|---|---|---|---|
| A1 Scoring Agreement | Recompute score differences and agreement statistics | Establish reference scores and adjudicate disagreements | Not normally required |
| A2 Issue Detection Quality | Validate finding IDs and evidence locators | Judge finding correctness and completeness | Not normally required |
| A3 Evidence Validity | Resolve references to source events | Inspect whether evidence is appropriately selected where semantic judgment is needed | Not normally required |
| A4 Evaluation Justification Quality | Validate required rationale structure and evidence links | Judge relevance, sufficiency, and rubric alignment | Not normally required |
| B1 Issue Discovery Quality | Validate pattern records and membership references | Judge whether discovered patterns are meaningful and supported | Not normally required |
| B2 Issue Clustering Quality | Recompute cluster membership statistics | Judge whether grouping and separation are substantively appropriate | Not normally required |
| B3 Issue Frequency Accuracy | Recompute counts, rates, and denominators | Review ambiguous inclusion rules | Not normally required |
| C1 Root Cause Identification Accuracy | Validate root-cause record integrity | Judge correctness of root-cause claims | May support verification |
| C2 Root Cause Evidence Support | Resolve cited evidence | Judge whether evidence supports the causal claim | May support verification |
| C3 Root Cause Coverage | Compare against scoped reference inventory | Judge completeness where reference scope is not mechanically exhaustive | Not normally required |
| D1 Root Cause–Solution Alignment | Validate root-cause links | Judge whether the solution addresses the identified cause | Not normally required |
| D2 Solution Feasibility | Validate declared constraints and dependencies where structured | Judge feasibility in the actual operating context | Implementation may provide supporting evidence |
| D3 Solution Effectiveness | Recompute experiment metrics and protocol checks | Review interpretation and confounders | Required |

This mapping does not imply that a deterministic check can decide the semantic metric. It specifies which parts of the validation process can be independently automated.

## 10. Execution reliability, retries, and failure states

### 10.1 Execution record

For each stage, record:
- Start and end timestamps.
- Input artifact identifiers.
- Output artifact identifiers.
- Agent and model configuration.
- Tool calls and execution status where relevant.
- Timeout, retry, and error information.
- Token, latency, or cost measurements where available and in scope.
- Whether the output was complete and finalized.

### 10.2 Retry policy

Retries MUST be governed by a declared policy. The policy SHOULD distinguish transient infrastructure failures from Agent behavior failures.

A retry MUST NOT silently overwrite the original attempt. Each attempt MUST be retained and linked to the same logical task.

If the Agent fails because of an invalid output, unsupported tool call, or reasoning-related failure, that event MUST NOT automatically be erased by retrying until a successful answer appears. The evaluation protocol MUST specify whether the first attempt, final attempt, or all attempts are scored.

### 10.3 Failure-state taxonomy

At minimum, the orchestrator MUST distinguish:

- `completed`: stage completed and output finalized.
- `completed_with_warnings`: output finalized with documented non-blocking issues.
- `agent_failure`: Agent did not produce a valid result.
- `tool_failure`: required tool or external dependency failed.
- `timeout`: declared time limit exceeded.
- `validation_failure`: independent validation failed.
- `blocked`: prerequisite or access condition prevented execution.
- `cancelled`: run was intentionally stopped.
- `inconclusive`: evidence is insufficient to reach a valid conclusion.

Execution failure MUST NOT be silently scored as a low semantic-quality score. Where execution reliability is itself under evaluation, the failure is recorded against that property using the declared metric protocol.

### 10.4 Canonical status values and cross-document compatibility

The companion specifications describe some statuses using human-readable labels, while execution artifacts require machine-readable values. Implementations MUST use one canonical serialized value for each semantic state and MAY render a human-readable label in reports.

The following canonical values are recommended and MUST be mapped consistently:

| Semantic concept | Canonical serialized value | Human-readable label |
|---|---|---|
| Metric applies | `applicable` | Applicable |
| Not applicable | `not_applicable` | N/A |
| Source lacks required evidence | `insufficient_evidence` | Insufficient Evidence |
| Evidence remains ambiguous or conflicting | `unable_to_determine` | Unable to Determine |
| Required execution did not complete | `execution_failure` | Execution Failure |
| Expert decision is pending | `pending_adjudication` | Pending Adjudication |
| Root cause causally verified | `verified` | Verified |
| Root cause supported but not causally verified | `evidence_supported` | Evidence-supported |
| Root cause remains a hypothesis | `unverified` | Unverified |
| Release decision | `pass`, `conditional_pass`, `fail`, `inconclusive` | Pass, Conditional Pass, Fail, Inconclusive |

Stage execution states and metric-result states are separate namespaces. For example, `completed` is a stage execution state, while `pass` is a release or gate outcome. Implementations MUST NOT conflate them.

The canonical values above define serialization, not new metric semantics. The definitions and interpretation in ME-SPEC remain authoritative. Any implementation using alternative enum values MUST provide a lossless, versioned mapping and MUST NOT collapse distinct states into one value.

## 11. Metric calculation and aggregation

### 11.1 Frozen metric protocol

Before a scored run, the metric definitions, matching rules, applicability rules, scoring rubrics, aggregation methods, and thresholds MUST be versioned and frozen.

Changing a matching rule or threshold after inspecting test results invalidates the claim that the same test run used a prespecified protocol. The change MUST be versioned and evaluated on an appropriate independent set.

### 11.2 Applicability and missing data

Every metric result MUST identify its denominator and the number of applicable, excluded, unresolved, and failed samples.

N/A, insufficient evidence, unable to determine, pending adjudication, and execution failure MUST remain distinct states. They MUST NOT be converted to zero or silently dropped.

The report MUST explain how unresolved samples affect each metric. If a metric cannot be reliably computed because required references are incomplete, it MUST be reported as inconclusive or not assessable rather than given a misleading score.

### 11.3 Aggregation

The thirteen metrics MUST be reported individually, with appropriate sample counts and uncertainty information.

The four primary dimensions MAY have summary scores where the metric specification defines a defensible aggregation method. A single unweighted average across all thirteen metrics MUST NOT be treated as the definitive quality score.

Release gates MUST be evaluated independently of any overall summary score. Critical errors and metric-specific minimum requirements MUST NOT be masked by strong performance elsewhere.

### 11.4 Uncertainty

Where statistical estimates are reported, include the method, sample size, and interval or uncertainty representation appropriate to the metric and sampling design.

Confidence intervals MUST NOT be presented as if they solve selection bias, dataset leakage, label ambiguity, or non-representative sampling. For small or enriched samples, the report MUST state the limits on generalization.

### 11.5 Threshold calibration

Thresholds MUST NOT be invented solely to make a candidate pass.

Threshold development SHOULD follow:
1. Define the risk and intended operating context.
2. Use Development data to inspect behavior and identify candidate thresholds.
3. Use Validation data to compare and select thresholds.
4. Freeze the threshold configuration.
5. Use Test data once for independent assessment under the frozen protocol.

Thresholds SHOULD account for metric uncertainty, severity, and the cost of false acceptance and false rejection. If there is insufficient evidence to set a defensible threshold, the corresponding release gate MUST remain provisional or inconclusive.

## 12. Release gates and decisions

### 12.1 Decision states

Every completed Meta-Evaluation MUST produce one of these decisions:

- `pass`: all mandatory gates for the declared scope are satisfied with sufficient independent evidence.
- `conditional_pass`: no disqualifying failure is present, but explicitly documented limitations or conditions restrict approval.
- `fail`: one or more mandatory gates fail, or a disqualifying critical error is established.
- `inconclusive`: evidence, dataset quality, validation coverage, or execution integrity is insufficient to support Pass or Fail.

### 12.2 Gate categories

The release authority MUST define gates before the Test run. Gates SHOULD cover:

1. Dataset integrity and Ground Truth isolation.
2. Execution completeness and reliability.
3. Critical error constraints.
4. Metric-specific quality requirements.
5. Evidence grounding and output validity.
6. Robustness and calibration where in scope.
7. Required expert adjudication coverage.
8. Solution effectiveness where a release claim depends on it.

### 12.3 Critical errors

Critical errors MUST be explicitly defined for the target use case before scoring. Examples may include fabricated evidence references, unauthorized Ground Truth access, materially false high-impact root-cause claims, or a release report that conceals a failed mandatory gate.

The examples above are candidates, not universal severity assignments. The deployment MUST specify which errors are critical, how they are detected, and whether any occurrence is an automatic release blocker.

### 12.4 Conditional approval

A Conditional Pass MUST specify:
- The approved scope.
- The unmet or unverified requirements.
- The risks accepted.
- Required mitigations.
- The owner responsible for each condition.
- The expiry or re-evaluation trigger.

Conditional Pass MUST NOT be represented as unrestricted approval.

### 12.5 Inconclusive is not Pass

Insufficient sample size, incomplete Ground Truth, excessive unresolved adjudication, data leakage, or invalid execution MUST NOT be interpreted as evidence of acceptable quality. The appropriate result is Inconclusive or an invalidated run, depending on the failure.

## 13. Meta-Evaluation report contract

### 13.1 Required report sections

Every Meta-Evaluation report MUST include:

1. Executive decision and declared scope.
2. Run identity and configuration.
3. Dataset version, split, sample manifest, and coverage.
4. Ground Truth isolation and integrity status.
5. Execution completion and failure summary.
6. Individual metric results.
7. Primary-dimension summaries, if validly defined.
8. Deterministic validation results.
9. Expert validation and adjudication results.
10. Experimental validation results, where applicable.
11. Critical errors and severity.
12. Uncertainty, confidence intervals, and denominator details where applicable.
13. Known limitations and excluded scope.
14. Release gates and decision rationale.
15. Reproduction references and artifact hashes.

### 13.2 Metric result schema

Each metric result SHOULD include:

| Field | Requirement | Description |
|---|---|---|
| `metric_id` | Required | Metric identifier from ME-SPEC |
| `metric_spec_version` | Required | Metric definition version |
| `status` | Required | pass, fail, inconclusive, not_assessed, or other declared status |
| `value` | Conditional | Numeric result where applicable |
| `unit` | Required | Score, rate, count, error, or other unit |
| `numerator` | Conditional | Numerator for a rate or count metric |
| `denominator` | Conditional | Exact denominator |
| `sample_counts` | Required | Applicable, excluded, unresolved, and failed counts |
| `uncertainty` | Conditional | Interval or uncertainty summary |
| `validation_methods` | Required | Deterministic, expert, experimental |
| `evidence_refs` | Required | References to result artifacts |
| `limitations` | Required | Known limitations, or explicit none declared |

### 13.3 Report integrity

The report MUST be generated from immutable run artifacts and validation outputs. Any manual interpretation or override MUST be separately attributed and documented.

The report MUST NOT claim that an Agent is generally reliable based solely on one narrow dataset, one metric, or one successful run.

## 14. Reproducibility and auditability

A run MUST retain sufficient artifacts to reconstruct what was evaluated and how the result was reached, subject to privacy and retention constraints.

At minimum, preserve:
- Frozen run configuration.
- Agent-visible input package identifiers.
- Agent outputs and attempt history.
- Dataset and specification versions.
- Validation plans and validator versions.
- Deterministic validation outputs.
- Expert annotations and adjudication records.
- Experiment configurations and results.
- Metric calculation outputs.
- Final report and release decision.
- Access and leakage incident logs.

Where exact reproducibility is not technically possible because of model-provider nondeterminism or unavailable runtime details, the report MUST state this limitation and preserve the available configuration and run evidence.

## 15. Pre-run checklist

A run MUST NOT start as a scored independent evaluation until the following are checked:

- [ ] Agent version and configuration are frozen.
- [ ] Dataset release and split are identified.
- [ ] Metric and rubric versions are frozen.
- [ ] Sample manifest is immutable.
- [ ] Ground Truth is stored behind a separate access boundary.
- [ ] Agent identity cannot read hidden references.
- [ ] Output schemas and validators are versioned.
- [ ] Validation plan and expert-review scope are declared.
- [ ] Thresholds and release gates are prespecified for the Test run.
- [ ] Privacy and access requirements are satisfied.
- [ ] Retry and failure handling rules are declared.
- [ ] Required logs and artifact retention are enabled.

Any failed critical precondition MUST block the run or cause it to be labeled non-independent exploratory execution.

## 16. Post-run checklist

Before a release decision:

- [ ] All expected samples have a terminal execution status.
- [ ] Individual evaluations were completed before batch diagnosis.
- [ ] Batch membership matches the frozen manifest.
- [ ] Root-cause and solution references resolve.
- [ ] Deterministic validation has completed.
- [ ] Required expert reviews and adjudications are complete.
- [ ] Experimental claims have qualifying experiment evidence.
- [ ] Metric denominators and exclusions are correct.
- [ ] N/A and uncertainty states have not been converted into scores.
- [ ] Critical errors and leakage incidents have been reviewed.
- [ ] Metric-specific gates were applied independently.
- [ ] Report artifacts are reproducible and linked.
- [ ] Final decision and limitations are explicit.

## 17. Acceptance criteria

An implementation conforms to this specification for a declared evaluation scope only when:

- Run identity and all material configuration versions are recorded.
- Agent-visible data and hidden Ground Truth are technically separated.
- Outputs are finalized before hidden references are retrieved for validation.
- The required individual-before-batch workflow is enforced.
- Every stage has a versioned output contract and terminal status.
- Deterministic validation is independent of the Agent's self-judgment.
- Expert validation is performed for the semantic claims required by the declared scope.
- D3 effectiveness claims are supported by qualifying experimental evidence.
- Missing evidence and execution failures remain distinguishable from low scores.
- Metric aggregation does not conceal individual gate failures.
- Release decisions are based on prespecified gates.
- Reports include the required evidence, uncertainty, limitations, and audit references.

Conformance MUST be stated with scope. An implementation that validates only individual Trace scoring MUST NOT claim conformance for Batch Diagnosis, Root Cause Analysis, or Solution Validation.

## 18. Operational rollout

A staged rollout is RECOMMENDED:

### Stage 1: Protocol and plumbing
- Implement run identity and immutable configuration snapshots.
- Implement dataset loading and Ground Truth access separation.
- Implement output schema validation and artifact retention.
- Run exploratory Development evaluations.

### Stage 2: Independent reference validation
- Establish expert annotation and adjudication workflow.
- Add deterministic metric calculators.
- Validate the correctness of matching and aggregation logic using known test fixtures.
- Inspect disagreement and uncertainty patterns.

### Stage 3: Full workflow validation
- Enable Batch Diagnosis and Root Cause Analysis evaluation.
- Add complete Batch reference sets.
- Add Solution Alignment and Feasibility review.
- Verify stage ordering and stale-output handling.

### Stage 4: Experimental effectiveness validation
- Establish repeatable baseline and candidate execution.
- Add guardrail metrics and experiment records.
- Evaluate D3 only for completed, sufficiently controlled experiments.

### Stage 5: Independent release assessment
- Freeze the Test set, thresholds, and gates.
- Execute the declared scope.
- Complete independent validation.
- Publish the report and release decision.
- Preserve the test set and audit artifacts.

A staged rollout does not waive requirements for any capability claimed as approved.

## 19. Open deployment decisions

Before production use, the implementation owner MUST decide and document:

- The orchestration and artifact-storage mechanisms.
- The access-control model for hidden references.
- The expert reviewer qualification and adjudication process.
- The deterministic validator implementation and test strategy.
- The model/runtime reproducibility constraints.
- The applicable metric thresholds and critical-error policy.
- The retention period and privacy controls.
- The experiment design standards for solution effectiveness.
- The release authority and approval process.

These decisions are intentionally deployment-specific. This specification does not invent infrastructure, thresholds, or organizational controls that have not been selected.

---

**Document status:** Draft for review. This specification defines an execution and validation protocol. It does not assert that the protocol has been implemented, that any Agent version has passed it, or that release thresholds have been empirically calibrated.
