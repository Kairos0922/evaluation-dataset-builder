# Meta-Evaluation Dataset Specification

- Specification ID: ME-DATA
- Version: 1.0.0
- Status: Draft for review
- Applies to: Evaluation Agent Meta-Evaluation
- Companion specification: [Meta-Evaluation Specification](./meta-evaluation-specification.md)

## 1. Purpose

This specification defines the datasets required to evaluate the quality of the Evaluation Agent. It establishes dataset units, sample schemas, scenario coverage, ground-truth construction, sampling, partitioning, leakage prevention, provenance, quality checks, and acceptance requirements.

The dataset MUST support evaluation of the complete workflow:

1. Independent evaluation of each Trace or Session.
2. Batch-level discovery and diagnosis after individual evaluations are complete.
3. Root-cause analysis supported by evidence.
4. Solution assessment and, where implemented, experimental effectiveness validation.

The dataset MUST make it possible to distinguish an incorrect judgment from missing evidence, an incomplete reference answer, an inapplicable metric, and an execution failure.

## 2. Scope and normative language

The keywords MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are normative.

This specification covers four dataset families:

- Individual Evaluation Dataset: Trace and Session samples.
- Batch Diagnosis Dataset: complete batches and their expected diagnostic findings.
- Solution Validation Dataset: proposed or implemented changes and their validation experiments.
- Shared Ground-Truth and Dataset Governance: annotation, provenance, partitioning, versioning, and quality controls.

This specification does not prescribe the business metrics a user chooses for a particular evaluation task. Those business metrics and their rubrics are inputs to the Evaluation Agent. Nor does this specification define the Evaluation Agent's runtime architecture.

## 3. Dataset architecture and units

### 3.1 Dataset families

| Dataset family | Atomic sample unit | Primary question |
|---|---|---|
| Trace | One complete Trace | Did the Agent evaluate this Trace correctly? |
| Session | One complete Session, including its constituent Traces and context | Did the Agent evaluate the full interaction correctly? |
| Batch Diagnosis | One complete, fixed batch of Trace and/or Session samples | Did the Agent discover and diagnose the batch-level patterns correctly? |
| Solution Validation | One solution case; for effectiveness, one completed experiment | Is the proposed solution aligned, feasible, and demonstrably effective? |

Trace and Session datasets MUST remain separately identifiable and separately reportable. A Session MUST preserve the ordered relationship among its Traces; flattening a Session into unrelated Trace records is not an acceptable substitute for Session evaluation.

A Batch Diagnosis sample MUST be a complete batch with a fixed membership manifest. A single Trace, a handful of selected examples, or an extracted cluster MUST NOT be represented as a complete Batch sample.

A Solution Validation case MUST declare whether it is proposal-only, implemented, or experiment-completed. These states determine which solution metrics are applicable.

### 3.2 Relationships

The dataset MAY link records across families using stable identifiers:

- Trace records MAY belong to a Session.
- Trace and Session records MAY be members of a Batch.
- A Batch diagnosis MAY reference one or more root-cause records.
- A Solution case MAY address one or more adjudicated root causes.
- An experiment MAY reference its pre-change and post-change runs.

All relationships MUST be explicit. They MUST NOT rely on filename conventions or implicit row ordering.

### 3.3 Canonical identifiers

Each record MUST have a stable, unique identifier within its dataset version. Recommended identifiers are:

- `trace_sample_id`
- `session_sample_id`
- `batch_sample_id`
- `solution_case_id`
- `experiment_id`
- `ground_truth_id`
- `annotation_id`

Identifiers MUST NOT encode secrets or personal information. When source-system identifiers are sensitive, use pseudonymous dataset identifiers and retain any mapping separately under restricted access.

## 4. Shared record and provenance requirements

Every sample MUST carry, where applicable:

| Field | Requirement | Description |
|---|---|---|
| `sample_id` | Required | Stable identifier in this dataset version |
| `sample_type` | Required | trace, session, batch, solution_case, or experiment |
| `dataset_version` | Required | Immutable dataset release identifier |
| `source_type` | Required | real, constructed, counterfactual, adversarial, or mixed |
| `source_reference` | Conditional | Restricted pointer to source material or generation record |
| `created_at` | Required | Creation timestamp in ISO 8601 |
| `task_context` | Required | Business task and operating context needed to interpret the sample |
| `evaluation_config_ref` | Conditional | Versioned business metric and rubric configuration |
| `ground_truth_ref` | Required for scored samples | Reference to the separately stored ground truth |
| `split` | Required after partitioning | development, validation, or test |
| `privacy_classification` | Required | Data handling classification |
| `notes` | Optional | Additional non-normative context |

Source material, ground truth, and Agent-visible inputs MUST be stored as logically distinct artifacts. The Evaluation Agent MUST NOT receive hidden reference answers during a blind evaluation run.

## 5. Individual Evaluation Dataset

### 5.1 Trace Dataset

#### 5.1.1 Sample unit

One sample is one complete Trace with the context required to judge the selected business metrics. The record SHOULD preserve the original event order, tool requests, tool responses, errors, relevant state transitions, and final outcome.

A Trace sample MUST NOT omit events that materially change the interpretation of the Agent's behavior. If a Trace is truncated or partially redacted, this limitation MUST be declared.

#### 5.1.2 Minimum schema

| Field | Requirement | Description |
|---|---|---|
| `trace_sample_id` | Required | Dataset identifier |
| `task_context` | Required | User goal, constraints, and relevant environment |
| `trace_events` | Required | Ordered event sequence |
| `trace_events[].event_id` | Required | Stable event identifier |
| `trace_events[].sequence` | Required | Event order |
| `trace_events[].timestamp` | Conditional | Timestamp where available and safe |
| `trace_events[].event_type` | Required | For example, assistant message, tool call, tool result, error, or state event |
| `trace_events[].payload` | Required | Event content, with secrets removed or protected |
| `final_outcome` | Required | Observed task outcome or explicit unknown state |
| `environment_context` | Conditional | Tool definitions, versions, permissions, and relevant runtime constraints |
| `completeness_status` | Required | complete, partial, or uncertain |
| `limitations` | Optional | Known omissions or interpretive constraints |

#### 5.1.3 Scenario coverage

The Trace Dataset SHOULD include, where relevant to the target business capability:

- Correct execution and successful completion.
- Incorrect tool selection, including unnecessary tool use.
- Missing, incorrect, malformed, or type-invalid parameters.
- Tool errors, timeouts, and unavailable tools.
- Correct recovery after an error.
- Incorrect retries, repeated failures, or failure to recover.
- Poor planning, ordering, or orchestration of tool calls.
- Inefficient or redundant tool use.
- Tasks that do not require a tool.
- Ambiguous tasks or insufficient evidence.
- Multiple simultaneous defects.
- Plausible-looking behavior that reaches the wrong outcome.
- Correct behavior under non-obvious constraints.

Coverage MUST be mapped to the business metrics and rubrics being evaluated. This list is a coverage prompt, not a fixed built-in taxonomy imposed on every user task.

### 5.2 Session Dataset

#### 5.2.1 Sample unit

One sample is a complete interaction Session. It MUST preserve all relevant constituent Traces, their order, shared context, and cross-Trace dependencies.

Session evaluation is not equivalent to independently scoring each Trace and averaging the scores. The reference answer MUST identify session-level behavior that can only be judged from the complete interaction, such as context retention, consistency, goal progress, recovery across turns, and cumulative outcome.

#### 5.2.2 Minimum schema

| Field | Requirement | Description |
|---|---|---|
| `session_sample_id` | Required | Dataset identifier |
| `session_context` | Required | Initial goal, constraints, and relevant user context |
| `trace_sample_ids` | Required | Ordered list of constituent Trace sample identifiers |
| `shared_state` | Conditional | State shared or carried across Traces |
| `cross_trace_relations` | Conditional | Dependencies, references, handoffs, or state transitions |
| `session_outcome` | Required | Final outcome, including partial or failed completion |
| `session_completeness` | Required | complete, partial, or uncertain |
| `known_limitations` | Optional | Missing context or evidence |

A Session MUST NOT be assembled by arbitrarily concatenating unrelated Traces. Where a Session is incomplete, the missing boundary or context MUST be documented.

#### 5.2.3 Scenario coverage

The Session Dataset SHOULD include:

- Successful multi-turn task completion.
- Context or constraint retention across turns.
- Context loss or contradiction.
- Correct and incorrect continuation after an earlier tool result.
- Recovery that spans multiple Traces.
- Premature completion or failure to complete the user's goal.
- Repeated or contradictory actions across turns.
- Dependencies between earlier and later tool calls.
- Changes in user intent or constraints.
- Mixed-quality sessions in which some Traces are correct and others are not.
- Cases where the Session-level judgment differs materially from the sum of isolated Trace judgments.

## 6. Batch Diagnosis Dataset

### 6.1 Sample unit and batch manifest

One sample is one complete, fixed batch. Its manifest MUST enumerate every included Trace and/or Session sample, identify the batch construction rule, and record the batch size and time or task boundary where relevant.

The batch membership MUST be frozen for a dataset release. Removing inconvenient normal samples or adding examples after seeing the Agent's diagnosis invalidates the original batch identity and requires a new version.

### 6.2 Minimum schema

| Field | Requirement | Description |
|---|---|---|
| `batch_sample_id` | Required | Stable batch identifier |
| `member_sample_ids` | Required | Complete ordered or canonically sorted membership |
| `member_sample_types` | Required | Trace and/or Session |
| `batch_context` | Required | Shared task, product, environment, or time context |
| `construction_method` | Required | Natural, sampled, constructed, counterfactual, or mixed |
| `sampling_window` | Conditional | Time or event window |
| `batch_size` | Required | Number of member samples |
| `ground_truth_ref` | Required for scored batches | Batch-level reference diagnosis |

### 6.3 Required diagnostic scenario families

The Batch Diagnosis Dataset SHOULD contain complete batches covering all of the following patterns:

1. Same root cause, different observable symptoms.
2. Similar observable symptoms, different underlying root causes.
3. Multiple root causes occurring in the same batch.
4. Isolated or rare failures mixed with recurring systematic failures.
5. Predominantly normal samples with a small number of meaningful failures.
6. Cross-Trace or cross-Session dependencies and patterns.
7. A genuine pattern alongside misleading superficial similarities.
8. A pattern whose evidence is insufficient to establish a root cause.
9. Multiple manifestations that should be grouped separately rather than forced into one cluster.
10. A batch in which no meaningful recurring issue is present.

These cases are necessary to test whether the Agent can discover patterns rather than merely repeat a predefined failure taxonomy.

### 6.4 Batch ground-truth content

The batch ground truth SHOULD include:

- Expected issue patterns and concise definitions.
- Member sample IDs supporting each pattern.
- Relevant counterexamples or excluded members.
- Expected frequency and denominator.
- Severity distribution where severity is defined.
- Root-cause hypotheses and their adjudicated status.
- Evidence references supporting each conclusion.
- Relationships among patterns: shared cause, shared symptom, causal dependency, or coincidence.
- Reasonable solution directions, where evidence supports them.
- Explicit uncertainty and known limits of the reference answer.

The ground truth MUST distinguish:

- Same cause with multiple manifestations.
- Different causes with similar manifestations.
- Common cause versus common outcome.
- Causal relationship versus mere co-occurrence.

Frequency MUST specify its denominator and counting unit. For example, a pattern may be reported as affected Traces divided by all Traces, or affected Sessions divided by all Sessions. These rates MUST NOT be mixed without explicit labeling.

## 7. Solution Validation Dataset

### 7.1 Case states

Every solution case MUST declare one of these states:

| State | Meaning | Applicable solution metrics |
|---|---|---|
| `proposal_only` | A solution has been proposed but not implemented | Alignment and feasibility |
| `implemented` | The change has been implemented, but a qualifying effectiveness experiment is not complete | Alignment and feasibility; effectiveness pending |
| `experiment_completed` | A documented experiment has been completed and its evidence is available | Alignment, feasibility, and effectiveness where the experiment supports a conclusion |

An unimplemented solution MUST NOT receive an effectiveness score of zero. Effectiveness is not applicable or pending until sufficient experimental evidence exists.

### 7.2 Minimum solution-case schema

| Field | Requirement | Description |
|---|---|---|
| `solution_case_id` | Required | Stable case identifier |
| `root_cause_refs` | Required | Root causes the solution claims to address |
| `problem_statement` | Required | Adjudicated problem definition |
| `solution_description` | Required | Proposed change and intended mechanism |
| `case_state` | Required | proposal_only, implemented, or experiment_completed |
| `implementation_ref` | Conditional | Code, configuration, prompt, workflow, or release reference |
| `pre_change_run_ref` | Conditional | Baseline run |
| `post_change_run_ref` | Conditional | Post-change run |
| `experiment_ref` | Conditional | Completed experiment record |
| `side_effect_metrics` | Conditional | Related metrics monitored for regressions |
| `expert_adjudication_ref` | Required for scored cases | Reference to expert judgment |

### 7.3 Experiment design requirements

A qualifying effectiveness experiment SHOULD:

- Define the target problem and expected mechanism before observing results.
- Preserve the pre-change configuration and baseline results.
- Record the exact implementation and version under test.
- Use the same evaluation dataset and comparable runtime conditions before and after the change, unless a justified design requires otherwise.
- Include repeated runs where stochasticity may materially affect results.
- Measure target metrics and relevant non-target quality metrics.
- Record regressions, trade-offs, and unexpected effects.
- Use a control or comparison condition when feasible and appropriate.
- Document confounders and limits on causal interpretation.

A before/after improvement MUST NOT automatically be treated as proof that the solution caused the improvement. The report MUST distinguish observed change from causally supported effectiveness.

### 7.4 Experiment record schema

| Field | Requirement | Description |
|---|---|---|
| `experiment_id` | Required | Stable experiment identifier |
| `solution_case_id` | Required | Parent solution case |
| `hypothesis` | Required | Expected effect and mechanism |
| `baseline_config` | Required | Agent, model, prompt, tools, and environment versions |
| `candidate_config` | Required | Changed configuration and version |
| `dataset_version` | Required | Dataset used |
| `run_protocol` | Required | Repetitions, controls, and execution conditions |
| `target_metrics` | Required | Metrics expected to improve |
| `guardrail_metrics` | Required | Metrics checked for regressions |
| `baseline_results` | Required | Baseline measurements |
| `candidate_results` | Required | Candidate measurements |
| `deviations` | Optional | Protocol deviations |
| `confounders` | Optional | Known alternative explanations |
| `expert_conclusion` | Required | Supported, unsupported, inconclusive, or mixed |

## 8. Ground Truth specification

### 8.1 Ground-truth principles

Ground truth is an independently established reference, not simply the Evaluation Agent's own output or a second run of the same Agent.

Ground truth MUST be created without exposing hidden reference answers to the Agent during blind evaluation. Annotators SHOULD be independent of the Agent run being scored and SHOULD NOT use its output as the sole basis for their labels.

Ground truth MAY contain multiple valid interpretations where the evidence does not support a single definitive answer. The dataset MUST preserve uncertainty rather than manufacture certainty.

### 8.2 Ground-truth schema

A scored sample's ground truth SHOULD contain:

| Field | Requirement | Description |
|---|---|---|
| `ground_truth_id` | Required | Stable reference identifier |
| `sample_id` | Required | Sample being annotated |
| `metric_id` | Required | Business metric or diagnostic construct being judged |
| `applicability` | Required | Applicable, N/A, or other defined status |
| `reference_score` | Conditional | Expert reference score, where scoring applies |
| `reference_findings` | Conditional | Expected issues, patterns, or diagnoses |
| `evidence_refs` | Required when a finding is asserted | Exact source locations supporting the finding |
| `severity` | Conditional | Severity under the applicable rubric |
| `rationale` | Required for expert judgments | Reasoning tied to evidence and rubric |
| `confidence` | Required | Annotator confidence or confidence category |
| `completeness_status` | Required | exhaustive, partial, or uncertain |
| `adjudication_status` | Required | pending, agreed, adjudicated, or unresolved |
| `annotation_version` | Required | Version of annotation protocol |
| `annotator_refs` | Restricted | Pseudonymous annotator identifiers |
| `limitations` | Optional | Ambiguities, missing context, or unresolved issues |

A reference score MUST be linked to the exact metric definition and rubric version used to produce it.

### 8.3 Evidence references

Evidence references SHOULD identify the smallest useful source span, such as an event ID, message ID, tool-call ID, timestamp range, or structured field path.

Each asserted finding MUST be traceable to source evidence. A reference that points to an existing event but does not support the associated claim MUST NOT be treated as valid supporting evidence.

The annotation protocol MUST distinguish:
- Evidence reference validity: whether the cited location exists and is correctly identified.
- Evidence support: whether the cited content actually supports the claim.

### 8.4 Ground-truth completeness

Use these statuses:

- `exhaustive`: the reference is intended to enumerate all findings within the declared scope.
- `partial`: known findings are recorded, but the reference does not claim completeness.
- `uncertain`: available evidence does not support a reliable completeness judgment.

The Agent MUST NOT be penalized for failing to match an omitted finding in a partial reference as though the reference were exhaustive. Recall and completeness metrics MUST account for this limitation.

### 8.5 Uncertainty and applicability

The annotation protocol MUST support, at minimum, the following semantic states where relevant:

- Applicable.
- Not applicable (N/A).
- Insufficient evidence.
- Unable to determine.
- Pending adjudication.
- Execution failure.

These states MUST NOT be silently converted into numeric zero scores. The meaning of each state MUST be consistent with the companion Meta-Evaluation Specification.

### 8.6 Annotation workflow

For expert-labeled samples, the default workflow SHOULD be:

1. Two qualified annotators independently inspect the source sample and applicable rubric.
2. Each annotator records judgments, evidence references, rationale, confidence, and uncertainty independently.
3. Disagreements are identified at the metric, finding, evidence, and severity levels.
4. A third qualified reviewer or documented adjudication process resolves disagreements where possible.
5. Unresolved disagreements remain explicitly unresolved; they MUST NOT be hidden by averaging incompatible judgments.
6. The final reference, original annotations, adjudication decision, and protocol version are retained.

Annotators MUST have access to the context required by the task, but MUST NOT see hidden test answers or the Agent's answer before independent annotation is complete.

### 8.7 Annotator qualification and consistency

The dataset owner MUST define minimum annotator qualifications appropriate to the business domain and rubric complexity.

Inter-annotator agreement SHOULD be measured using a statistic appropriate to the label type and scale. Agreement statistics MUST be reported with their sample size and limitations; a single agreement number MUST NOT replace adjudication or evidence review.

If a rubric is ambiguous or annotators systematically disagree, the rubric SHOULD be revised and the affected samples re-annotated under a versioned protocol.

## 9. Sampling and coverage methodology

### 9.1 Sampling principles

Sampling MUST reflect the intended operating context while deliberately including cases needed to test important failure modes.

The dataset SHOULD combine:

- Real operational samples.
- Deliberately constructed samples for controlled coverage.
- Counterfactual pairs that differ in a meaningful causal or behavioral factor.
- Adversarial or edge-case samples that test misleading surface cues.

Real samples SHOULD anchor estimates of performance under realistic distributions. Constructed and adversarial samples SHOULD test coverage and discriminative capability. Their results MUST be reported separately where combining them would distort operational interpretation.

### 9.2 Coverage matrix

The dataset owner MUST maintain a coverage matrix connecting:

- Dataset family and sample type.
- Business metric and rubric version.
- Scenario or behavior under test.
- Expected label or diagnostic state.
- Source type.
- Severity or importance, where defined.
- Split assignment.
- Sample count and known coverage gaps.

Coverage MUST be assessed against the actual target use case. A large dataset with poor scenario diversity MUST NOT be considered adequate solely because of its size.

### 9.3 Rare and critical cases

Rare but high-impact cases SHOULD be deliberately represented. Where the dataset is enriched with rare cases, the resulting sample distribution MUST be documented. Raw performance on an enriched dataset MUST NOT be presented as an unbiased estimate of production prevalence.

### 9.4 Provisional initial scale

The following are initial planning targets for a first usable dataset, not statistical guarantees or universal minimums:

| Dataset | Initial planning target |
|---|---:|
| Trace samples | 150–300 |
| Session samples | 50–100 |
| Complete Batch samples | 20–40 |
| Solution experiments | 10–20 |

These targets MUST be revisited based on scenario coverage, metric uncertainty, observed failure prevalence, annotation disagreement, and labeling cost. The number of Solution Validation cases refers to experiments with sufficient evidence for effectiveness assessment; proposal-only cases MAY be collected separately.

## 10. Data partitioning and leakage prevention

### 10.1 Partitions

The dataset SHOULD use three logical partitions:

- Development Set: supports error analysis, rubric refinement, and Agent iteration.
- Validation Set: supports controlled comparisons and selection among candidate versions.
- Test Set: supports final independent evaluation and MUST remain isolated from iterative tuning.

A 70/15/15 split MAY be used as an initial planning heuristic when the dataset size and grouping constraints permit it. It is not a mandatory ratio and MUST NOT override leakage prevention or minimum coverage requirements.

### 10.2 Group-aware partitioning

Partitioning MUST account for relationships among samples. The following MUST NOT be split across partitions in a way that leaks equivalent information:

- Traces belonging to the same Session.
- Near-duplicate or repeated samples.
- A source sample and its counterfactual variants.
- Multiple representations of the same underlying incident.
- A Batch and derived artifacts that reveal its hidden diagnosis.
- A Solution experiment and linked records that expose its test outcome.

Batch samples MUST be partitioned as complete batches. A Batch's member samples and its ground truth MUST remain consistently associated with that Batch's partition.

### 10.3 Temporal and source separation

Where deployment conditions or time drift matter, the dataset SHOULD include a temporal holdout or source-separated evaluation. The split strategy MUST document whether it tests interpolation, temporal generalization, environment generalization, or another intended property.

### 10.4 Test-set protection

Test labels, adjudication notes, and expected findings MUST be stored separately from Agent-visible inputs. Access MUST be restricted to authorized evaluation and adjudication processes.

Repeated use of test results to tune prompts, rubrics, thresholds, or Agent behavior converts the test set into development information. Such a set MUST be reclassified or replaced before it is used as an independent final test.

## 11. Data lineage, privacy, and security

### 11.1 Source lineage

For every sample, record whether it is real, constructed, counterfactual, adversarial, or mixed. Constructed samples SHOULD record their construction method and authoring provenance. Counterfactual samples SHOULD identify the parent sample and the exact changed factor. Adversarial samples SHOULD record the intended challenge without revealing hidden labels to the Agent.

### 11.2 Privacy and sensitive data

Dataset preparation MUST follow applicable privacy, security, retention, and access-control requirements.

Before inclusion, source data MUST be reviewed for credentials, tokens, personal information, confidential business information, and other restricted content. Such data MUST be removed, masked, transformed, or access-restricted as appropriate.

Redaction MUST preserve the behavioral evidence needed for evaluation. Any redaction that changes the interpretation of a sample MUST be documented.

### 11.3 Access separation

At minimum, access SHOULD be separated among:

- Agent input artifacts.
- Ground-truth artifacts.
- Annotator and adjudication records.
- Dataset administration and provenance records.

The execution process MUST log which dataset version and artifact versions were used, without exposing hidden answers in Agent-visible logs.

## 12. Dataset versioning and release manifest

Every dataset release MUST be immutable and carry a manifest containing:

- Dataset name and semantic version.
- Release date and owner.
- Included sample IDs and counts by family.
- Schema version.
- Business metric and rubric versions supported.
- Source-type distribution.
- Scenario coverage summary and known gaps.
- Partition membership and grouping rules.
- Ground-truth protocol and annotation status.
- Privacy and redaction status.
- Known limitations and breaking changes.
- Integrity hashes or equivalent immutable artifact identifiers.

Changes to sample content, batch membership, ground truth, annotation protocol, or split assignment MUST produce a new dataset version. Corrections MUST retain an auditable change record.

Suggested versioning:
- MAJOR: incompatible schema or evaluation semantics.
- MINOR: additive samples, fields, or coverage without breaking compatibility.
- PATCH: non-semantic corrections that do not change expected evaluation outcomes.

If a correction changes a label or expected outcome, it MUST be treated as a meaningful dataset change and documented accordingly.

## 13. Metric-to-dataset coverage

The following matrix identifies the primary dataset evidence needed for the thirteen metrics in the companion Meta-Evaluation Specification.

| Metric | Primary dataset | Required reference evidence |
|---|---|---|
| A1 Scoring Agreement | Trace, Session | Expert reference scores and rubric versions |
| A2 Issue Detection Quality | Trace, Session | Expected findings, evidence, and completeness status |
| A3 Evidence Validity | Trace, Session | Source locations and event identity |
| A4 Evaluation Justification Quality | Trace, Session | Expert-anchored rationale criteria |
| B1 Issue Discovery Quality | Batch | Exhaustive or explicitly scoped pattern references |
| B2 Issue Clustering Quality | Batch | Expected pattern membership and separation |
| B3 Issue Frequency Accuracy | Batch | Frozen membership, denominator, and expected counts |
| C1 Root Cause Identification Accuracy | Batch | Adjudicated root causes and status |
| C2 Root Cause Evidence Support | Batch | Evidence references and support judgments |
| C3 Root Cause Coverage | Batch | Scoped root-cause inventory and completeness status |
| D1 Root Cause–Solution Alignment | Solution case | Root-cause references and expert alignment judgment |
| D2 Solution Feasibility | Solution case | Constraints, dependencies, and expert feasibility judgment |
| D3 Solution Effectiveness | Completed experiment | Baseline, candidate, protocol, target and guardrail results |

The dataset owner MUST ensure that each metric is evaluated only on samples where it is applicable and the required reference evidence exists. Missing evidence MUST result in an explicit applicability or uncertainty status, not an invented score.

## 14. Dataset quality checks and preflight gates

Before a dataset release is used for a scored run, the owner MUST verify:

1. Every sample has a unique identifier and valid dataset version.
2. Every referenced Trace, Session, Batch, Solution case, and experiment exists.
3. Session membership and Trace ordering are valid.
4. Batch membership is complete and frozen.
5. Solution case state agrees with available implementation and experiment evidence.
6. Ground-truth references resolve and match the declared schema version.
7. Evidence references point to existing source locations.
8. Annotation and adjudication statuses are explicit.
9. Applicability and completeness states are valid.
10. Partition assignments obey grouping and leakage rules.
11. Agent-visible artifacts do not contain hidden labels or adjudication notes.
12. Privacy and redaction checks have been completed.
13. Coverage gaps and source-type distributions are reported.
14. Dataset manifest counts and integrity identifiers match the released artifacts.

A failed critical check MUST block release for the affected evaluation purpose. Non-critical warnings MAY be accepted only when documented, justified, and visible in the evaluation report.

## 15. Acceptance criteria

A dataset release is ready for evaluation only when:

- Its intended evaluation scope and supported metrics are declared.
- All four dataset families are represented where the corresponding metrics are claimed; a release MAY explicitly exclude a family and its metrics.
- Trace and Session units are correctly distinguished.
- Batch samples are complete, fixed batches.
- Solution cases declare their lifecycle state.
- Ground truth has provenance, evidence, completeness, and adjudication status.
- Required expert annotations and disagreements are handled under a documented protocol.
- Development, validation, and test partitions are defined with leakage controls.
- The test ground truth is access-controlled.
- Schema, integrity, privacy, and coverage checks have passed or have documented exceptions.
- The release manifest and known limitations are published.

A dataset MUST NOT be described as statistically representative, exhaustive, or sufficient for a particular confidence level unless that claim is supported by an appropriate sampling and statistical analysis.

## 16. Required release artifacts

Each release SHOULD include:

1. Dataset manifest.
2. Versioned schema definitions.
3. Sample membership files for each dataset family.
4. Agent-visible input artifacts.
5. Ground-truth artifacts in a separate access-controlled location.
6. Annotation guidelines and rubric references.
7. Adjudication records.
8. Coverage matrix and sampling report.
9. Partition and leakage-audit report.
10. Privacy and redaction report.
11. Automated data-quality and preflight results.
12. Known limitations and release decision.

## 17. Open decisions for review

The following choices MUST be resolved for a concrete deployment before the dataset is declared ready:

- Which business metrics and rubric versions are in scope?
- Which source systems and data retention rules govern real samples?
- What constitutes a complete Trace and Session in the target runtime?
- Which annotator qualifications are required for each metric?
- Which agreement statistics are appropriate for the actual label types?
- What sample counts are justified by the target confidence and coverage requirements?
- Which privacy classification and access-control model applies?
- Which experiment designs are feasible for the target solution types?

These are deployment-specific decisions. This specification intentionally does not invent universal answers.

---

**Document status:** Draft for review. This specification defines dataset construction and governance requirements; it does not claim that a dataset has already been collected, annotated, statistically validated, or approved.
