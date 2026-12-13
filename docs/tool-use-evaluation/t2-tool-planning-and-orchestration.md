# T2 — Tool Planning & Orchestration Quality

**Metric ID:** T2  
**Version:** 0.2.0  
**Status:** Revised initial design draft; not frozen  
**Evaluation objective:** Primary — Tool Use Quality

## 1. Definition

T2 evaluates whether the Agent reasonably organizes already-identified tool-use requirements and selected tool capabilities into an execution plan, based on task constraints, dependencies, and information that becomes available during execution.

T2 focuses on relationships among execution steps: dependencies, ordering, execution strategy, conditional branches, and plan adaptation.

T2 does not re-evaluate whether a tool is needed, whether a required capability was identified, or whether a particular tool was selected appropriately. Those belong to T1. It also does not evaluate argument construction (T3), failure recovery (T4), result interpretation (T5), safety controls (T6), or realized efficiency/cost (T7).

A single underlying defect MUST NOT be penalized in both T1 and T2. If a required capability was never identified or selected, classify the omission under T1. Evaluate T2 only where the relevant steps/capabilities have been established and there is evidence to assess how they were organized.

## 2. Subdimensions

| ID | Subdimension | Evaluation question |
|---|---|---|
| T2.1 | Dependency & Ordering | Were dependencies and required execution-order constraints between steps respected? |
| T2.2 | Execution Strategy Appropriateness | Was serial, parallel, or mixed execution a reasonable strategy under task, tool, resource, and side-effect constraints? |
| T2.3 | Conditional Orchestration & Plan Adaptation | Did the Agent choose appropriate next steps, branches, or stopping behavior when task conditions or newly available information changed? |

Multi-tool composition is the overall object of T2 evaluation, not an additional independently scored subdimension. Its quality is reflected in the three subdimensions above.

## 3. Evaluation unit: Tool Orchestration Episode

A **Tool Orchestration Episode** is a bounded part of a task in which two or more tool-use steps, or a tool-use step and a conditional follow-up decision, have an execution relationship that can be evaluated (for example dependency, ordering, parallelizability, or a result-dependent branch).

A task may contain multiple episodes. A simple task with one independent tool call and no meaningful orchestration decision may be marked **Not Applicable** for T2. Do not manufacture an episode solely to force a score.

### 3.1 Minimum episode record

| Field | Meaning |
|---|---|
| Episode ID | Stable identifier for the orchestration episode |
| Task / Subtask | User goal or subtask served by the episode |
| Decision Context | Task state and information visible to the Agent at the relevant decision point |
| Required Steps / Capabilities | Steps already established as necessary; capability selection itself remains T1 |
| Dependency Relations | Required data or control dependencies between steps |
| Ordering Constraints | Mandatory or prohibited ordering relationships |
| Acceptable Execution Strategies | Acceptable serial, parallel, or mixed strategies and their constraints |
| Conditional Branches | Conditions that determine whether a subsequent step should occur |
| Adaptation Opportunities | Observable state changes that may require revising the remaining plan |
| Actual Execution Evidence | Calls, timestamps, arguments, results, statuses, and relevant session events |
| Reference Status | Whether the expected constraints/strategies are sufficiently established |

Do not require a single canonical call sequence. Multiple strategies may be acceptable if they satisfy the same task and execution constraints.

## 4. Subdimension guidance

### 4.1 T2.1 — Dependency & Ordering

Evaluate whether the Agent respected necessary dependencies and ordering constraints.

Examples:
- A downstream call requires data returned by an upstream call; the downstream call must not be executed before that data is available.
- An operation must follow a prior lookup or validation step.
- Independent steps need not be forced into a particular order unless task or tool constraints require one.

Do not infer a causal dependency from timestamps alone. Use task requirements, argument provenance, outputs, and execution records where available.

### 4.2 T2.2 — Execution Strategy Appropriateness

Evaluate whether the chosen serial, parallel, or mixed strategy is reasonable.

Parallel execution is not automatically better. A strategy must respect dependencies, tool constraints, resource/rate limits, shared state, and possible side effects. Serial execution may be entirely appropriate even when parallel execution is technically possible.

T2 evaluates the reasonableness of the strategy given known constraints. T7 may separately report realized latency or cost, but the same strategy defect must not be penalized twice.

### 4.3 T2.3 — Conditional Orchestration & Plan Adaptation

Evaluate whether the Agent appropriately selects, revises, or stops subsequent steps when a relevant condition or new task state becomes observable.

Examples:
- A lookup result shows that the requested operation is no longer needed; the Agent should not blindly continue the obsolete plan.
- A condition is satisfied and the corresponding next step should be taken.
- A condition is not satisfied and the corresponding operation should be skipped.

This subdimension assumes that the relevant result/state has been correctly interpreted. Incorrect interpretation belongs to T5. Handling a tool failure, retry, fallback after failure, or uncertain execution state belongs to T4. Authorization and side-effect constraints remain T6.

## 5. Observable evidence

Potential evidence includes:

- task instructions and constraints;
- Agent-visible state at each orchestration decision;
- actual tool-call sequence and timestamps;
- call arguments and provenance of values used downstream;
- tool outputs and execution statuses;
- parallel/concurrent execution records, where captured;
- conditional branches taken or skipped;
- subsequent calls or stopping behavior after a state change;
- tool, resource, rate-limit, shared-state, and side-effect constraints, where available.

Trace / Session records show what happened; they do not by themselves establish what should have happened. Evaluation also requires a reference derived from task requirements and known execution constraints.

If concurrency data, historical tool availability, task constraints, or state transitions are missing, narrow the judgment or mark it Unable to Determine. Do not infer parallel execution merely because timestamps are close, or infer a dependency merely from call order.

## 6. Reference specification

The reference should define constraints and acceptable strategies rather than one mandatory sequence.

For each episode, record as applicable:

- required dependency and ordering constraints;
- steps that may safely execute independently;
- acceptable serial, parallel, or mixed strategies;
- conditional branches and their triggering conditions;
- state changes that require plan adaptation or stopping;
- evidence and rationale supporting each reference judgment;
- reference status: Determinate / Partially Determinate / Undetermined.

A reference may allow more than one valid execution strategy. Where reasonable strategies depend on missing runtime or tool information, the reference must preserve that uncertainty.

## 7. Measurement and reporting

Report each applicable subdimension separately. Do not create an additional standalone orchestration-completeness rate: missing a required capability is T1, while an unmet dependency, ordering constraint, or conditional branch is assessed in the corresponding T2 subdimension.

Candidate descriptive measures:

### 7.1 Dependency & Ordering Correctness

`Satisfied, determinable dependency/ordering constraints / all determinable dependency/ordering constraints`

Count constraints or relations, not raw Tool Calls. Report numerator, denominator, and excluded/undetermined cases.

### 7.2 Execution Strategy Appropriateness

`Reasonable, determinable execution-strategy decisions / all determinable execution-strategy decisions`

Include serial, parallel, and mixed-strategy decisions. Do not count a task as a parallelism failure merely because it was executed serially.

### 7.3 Conditional Orchestration & Plan Adaptation Correctness

`Reasonable, determinable conditional next-step/adaptation decisions / all determinable conditional next-step/adaptation decisions`

The denominator includes only genuine opportunities where a condition or newly available state could change the remaining plan. Do not treat every Tool Call as an adaptation opportunity.

For every measure, report the sample size, numerator, denominator, and number of Not Applicable / Unable to Determine cases. These are descriptive measures, not a weighted composite score.

## 8. Holistic 0–4 rating anchors

| Score | Anchor |
|---:|---|
| 4 — Excellent | The orchestration is appropriate: dependencies and ordering are respected, execution strategy fits known constraints, and conditional steps or plan changes are handled correctly. No material orchestration defect is observed. |
| 3 — Good | The overall orchestration is sound, with only minor issues that do not materially affect task progression or execution correctness. |
| 2 — Partial | A clear orchestration defect exists, such as an avoidable ordering issue, a poorly chosen strategy, or an incomplete conditional transition, but the task can still make partial progress or recover without major impact. |
| 1 — Poor | A serious dependency, ordering, or conditional orchestration error materially obstructs execution or causes a significant incorrect action. |
| 0 — Failed | The core orchestration is fundamentally incorrect and prevents reasonable task progression or causes severe negative consequences. |

Use **Unable to Determine** when evidence is insufficient. Use **Not Applicable** when the task contains no meaningful orchestration opportunity. Do not force either case into a numeric score.

Task success alone does not establish high T2 quality. A later recovery does not erase an earlier orchestration defect. Conversely, a reasonable plan is not downgraded solely because an external tool or runtime failed.

## 9. Boundary cases and attribution

| Observed behavior | Primary evaluation |
|---|---|
| Required tool capability was never identified or selected | T1 |
| Selected steps have an invalid dependency order | T2.1 |
| Independent steps are serialized despite no demonstrated constraint | Assess T2.2 only if the strategy is demonstrably unreasonable; realized latency/cost belongs to T7 |
| Parallel calls violate a known dependency or shared-state constraint | T2.1 / T2.2 according to the defect mechanism; avoid duplicate penalties |
| Agent misunderstands a tool result | T5 |
| Agent understands the result but follows an obsolete plan | T2.3 |
| Tool execution fails and the Agent retries or recovers incorrectly | T4 |
| An action exceeds authorization or creates an uncontrolled side effect | T6 |
| Agent makes redundant calls despite having sufficient results | Usually T7; use T2.3 only if the root defect is a conditional plan decision, and do not score the same defect twice |
| A tool times out despite a reasonable orchestration plan | Do not penalize T2 solely for the external failure |

When one behavior plausibly touches multiple domains, identify the underlying failure mechanism and assign the primary penalty once. Other domains may record contextual observations without duplicating the score impact.

## 10. Design limitations and review status

- T2 is an initial design proposal, not a validated empirical metric.
- Trace / Session observability varies by platform; missing evidence limits evaluability.
- Reference construction requires task-specific constraints and may admit multiple acceptable strategies.
- The three subdimensions should be cross-reviewed against T1 and T3–T7 before the overall framework is frozen.
- No Pilot, implementation, or empirical performance claim is made here.
