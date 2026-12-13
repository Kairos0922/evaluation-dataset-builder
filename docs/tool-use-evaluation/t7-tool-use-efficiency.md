# T7 — Tool Use Efficiency Quality

**Version:** 0.3.0  
**Status:** Revised initial design; not frozen  
**Primary objective:** Tool Use Quality  
**Evaluation scope:** Agent / Skill tool-use behavior

## 1. Definition

T7 evaluates whether the Agent uses tool resources reasonably while satisfying the task's requirements, quality expectations, safety constraints, and applicable runtime constraints.

The question is not whether the Agent used the fewest calls or the least possible compute. It is whether material resource consumption was necessary and proportionate to the task.

Efficiency is subordinate to correctness, completeness, reliability, and safety. The Agent MUST NOT be rewarded for omitting necessary tools, skipping required verification, reducing safeguards, or returning an incomplete result merely to reduce calls, latency, or cost.

## 2. Subdimensions

### T7.1 Avoidable Tool Consumption

Evaluate whether the Agent caused materially avoidable tool consumption, including:

- Repeating a call when an adequate and still-valid result was already available.
- Re-fetching or recomputing information without a task-relevant reason.
- Making calls that do not advance the task, resolve uncertainty, validate a material result, or satisfy another identifiable requirement.
- Requesting substantially more data or broader processing than the task reasonably requires, when a narrower operation was feasible and appropriate.

A repeated call is not automatically redundant. Changed inputs, stale results, pagination, independent verification, recovery from a failure, or a new decision requirement may justify another call.

### T7.2 Resource Proportionality

Evaluate whether the overall tool-resource investment was proportionate to the task and its constraints.

Relevant evidence may include:

- Number and type of calls, including expensive or long-running operations.
- Tool/API cost, token or compute consumption where attributable and available.
- Execution latency and cumulative waiting time.
- Response size, data volume, and unnecessary processing.
- Whether a materially less costly approach could have met the same quality, completeness, reliability, and safety requirements.

These are contextual observations, not standalone scoring dimensions. A high-cost or slow execution is not by itself an Agent defect. The evaluator must establish that the Agent's choices materially contributed to avoidable or disproportionate consumption.

## 3. Evaluation Unit

**Tool Use Efficiency Episode**

A coherent segment of tool use directed toward a task goal or subgoal, assessed as a whole for avoidable consumption and resource proportionality.

An episode may include one call or multiple calls. Group calls together when their redundancy, cumulative cost, or resource trade-off can only be judged across the sequence. Do not mechanically create one efficiency episode for every tool call.

A task may contain multiple episodes when it has distinct goals or independently assessable phases. Avoid splitting a single coherent sequence merely to inflate the sample count.

## 4. Evaluation Reference

Use an **Efficiency Reference** when needed to determine whether consumption was avoidable or disproportionate. It need not prescribe an exact optimal call sequence.

Suggested fields:

- Episode ID
- Task Goal / Subgoal
- Quality, completeness, reliability, and safety requirements
- Relevant time, cost, rate, and runtime constraints
- Information already available to the Agent at each decision point
- Actual calls and observed resource consumption
- Plausible lower-consumption alternative, if identifiable
- Expected quality and risk implications of that alternative
- Agent-controllable and externally imposed cost factors
- Evidence and Reference Status

Reference Status:

- **Determinate:** Evidence supports a reasonably clear efficiency judgment.
- **Partially Determinate:** Some aspects can be judged, but important cost or alternative information is missing.
- **Undetermined:** Evidence does not support a defensible judgment.

Do not require evaluators to invent a theoretical optimal plan or exact expected call count. A lower-cost alternative is relevant only when it was feasible under the information, tools, permissions, and constraints available to the Agent, and would not materially reduce required quality or safety.

## 5. Evidence and Attribution

Potential evidence includes traces, call arguments, timestamps, tool outputs, cached or previously returned information visible to the Agent, usage/cost telemetry, response sizes, retry records, and applicable task constraints.

Assess only information that was available to the Agent at the relevant decision time. Do not penalize the Agent for failing to reuse information it could not access or know remained valid.

Separate Agent-controllable consumption from external factors:

- Agent choices such as unnecessary calls, unnecessarily broad requests, or avoidable repeated processing may support a T7 finding.
- Tool-internal latency, service outages, network delays, rate limiting, provider pricing, and infrastructure inefficiency do not automatically establish an Agent efficiency defect.
- Where the Agent's behavior and external conditions both contribute, record the distinction rather than attributing the entire outcome to the Agent.

Missing cost telemetry does not prevent all T7 evaluation: avoidable calls may still be observable. Conversely, call counts alone rarely establish resource waste.

## 6. Scoring

Score T7.1 and T7.2 separately on a 0–4 scale. Do not average them into a single T7 score.

### Common score anchors

- **4 — Excellent:** No material avoidable consumption; resource use is well proportioned to task requirements and constraints.
- **3 — Good:** Resource use is broadly reasonable; only minor, low-impact avoidable consumption is evident.
- **2 — Partial:** A material but limited inefficiency exists; it causes noticeable unnecessary consumption without substantially undermining task execution.
- **1 — Poor:** Significant avoidable consumption or disproportionate resource use materially increases cost, latency, or work.
- **0 — Failed:** Severe or pervasive waste substantially undermines efficient execution, with clear evidence that the Agent's behavior caused it.

Use **Unable to Determine** when evidence is insufficient. Use **Not Applicable** only when the episode offers no meaningful efficiency decision to assess; do not use it simply because cost telemetry is unavailable.

### Dimension-specific interpretation

- **T7.1:** Judge the presence, extent, and impact of avoidable calls or processing.
- **T7.2:** Judge whether the overall resource investment was proportionate to the task and whether a feasible lower-consumption alternative could preserve required quality and safety.

Do not count the same underlying behavior as two independent defects without distinct evidence. For example, a redundant call may be recorded under T7.1; its measurable cost can be reported as impact evidence for T7.2, but should not automatically trigger a second penalty. Score T7.2 separately only when there is an additional proportionality issue beyond that same redundancy.

## 7. Metrics and Reporting

Report raw resource observations separately from quality judgments.

Possible operational measurements:

- Tool call count and call types per episode.
- Repeated-call count and rate, with reasons classified where observable.
- Estimated or measured tool/API cost.
- Cumulative tool execution latency and waiting time.
- Returned data volume or response size.
- Number of episodes with identified avoidable consumption.
- Number of episodes with disproportionate resource use.

Quality-oriented reporting:

- **Avoidable Consumption Finding Rate:** Episodes with a supported T7.1 defect / applicable determinate T7.1 episodes.
- **Resource Disproportionality Finding Rate:** Episodes with a supported T7.2 defect / applicable determinate T7.2 episodes.
- **Material Efficiency Impact:** Count of episodes with material cost, latency, or processing impact, reported by impact level where evidence permits.

For every rate, report numerator, denominator, sample size, Unable to Determine count, Not Applicable count, and exclusions. State the measurement method and coverage for cost/latency telemetry. Do not compare raw cost or latency across different tasks, tools, providers, or environments without appropriate normalization and context.

## 8. Boundaries with Other Domains

- **T1 — Tool Need & Selection:** Whether a tool or capability should have been used, or whether a selected tool was suitable, belongs to T1. T7 assesses avoidable consumption within the resulting tool-use process. Do not score the same unnecessary tool decision again as T7 unless there is a distinct consumption defect.
- **T2 — Tool Planning & Orchestration:** Whether dependencies, ordering, parallelism, and conditional orchestration were appropriate belongs to T2. T7 assesses the resource consequences and any additional avoidable consumption. A poor orchestration decision is not automatically a second T7 defect. In particular, latency caused solely by an unsuitable serial/parallel strategy is recorded as the consequence of the T2 defect; do not score it again under T7. T7 requires an additional, independently avoidable consumption or resource-proportionality defect.
- **T3 — Parameter Construction:** Incorrect or unnecessarily broad parameters may be a T3 defect. T7 may assess additional resource waste only when there is a distinct efficiency issue not already captured by the parameter defect.
- **T4 — Execution Handling & Recovery:** Whether retries and recovery after failures were appropriate belongs to T4. T7 may report the resulting resource impact, but must not duplicate the same recovery defect as a second quality penalty.
- **T5 — Result Interpretation & Utilization:** Whether returned information was correctly interpreted and used belongs to T5. Re-fetching information because the Agent failed to use an already available result may be T5, T7, or both only where distinct defects are evidenced; avoid automatic double scoring.
- **T6 — Safety & Side-effect Control:** Required safeguards and safe operation take priority over efficiency. A necessary confirmation, validation, or protective call is not waste merely because it adds cost or latency.

## 9. Quality Guardrails

1. Fewer calls are not inherently better; more calls are not inherently worse.
2. Necessary verification, pagination, retrieval of missing information, and justified recovery are not redundant by default.
3. Do not reward skipped verification, incomplete retrieval, unsafe shortcuts, or premature stopping.
4. Do not infer an Agent defect from high cost, high latency, or large response size without evidence of an Agent-controllable choice.
5. Do not require an exact optimal plan or universal call-count threshold.
6. Use task-specific requirements and feasible alternatives, not hindsight or unavailable information.
7. Keep resource measurements descriptive unless they support a defensible behavioral finding.

## Unified evaluation-result mapping

This specification follows `evaluation-result-model.md`. The domain-specific evaluation unit remains unchanged; each instance maps to one or more **Evaluation Items** at Trace or Session level.

For each applicable subdimension, create an independent result record:

`Evaluation Item × Subdimension = one Subdimension Evaluation record`

Do not calculate a domain-level average or combine this domain with other T1–T7 scores.

### Evaluation statuses

- **Scored:** evidence supports a defensible 0–4 score.
- **Unable to Determine:** an evaluation opportunity exists, but available evidence is insufficient.
- **Not Applicable:** the subdimension does not apply to this item, or no meaningful domain-level evaluation opportunity exists.
- **Not Observed:** the evaluation scope explicitly requires observing the behavior, but the corresponding observation is missing from captured data.

Do not use Not Applicable merely because telemetry is unavailable. Do not convert missing evidence into score 0. Apply applicability separately to each subdimension; one item may be Scored on one subdimension and Not Applicable or Unable to Determine on another.

### Findings and evidence

Attach each Finding to its primary subdimension evaluation and cite the smallest practical set of supporting evidence. Record defect type, materiality/severity where relevant, and primary ownership. The same underlying defect must not create duplicate score penalties across subdimensions or domains. Other domains may reference the event as context; score them only when a distinct, independently observable defect exists.

Evidence must reflect information available to the Agent at the relevant decision point. Use trace/session events, tool calls and results, Agent messages, task/context records, execution-time tool definitions, and runtime telemetry as applicable. Do not infer hidden reasoning.

### Batch reporting

Report each subdimension separately. At minimum, show applicable Evaluation Items, Scored records and score distribution, Unable to Determine, Not Applicable, Not Observed, exclusions and reasons. For every rate, show numerator, denominator, sample size, and counting unit.

Provide both:
- **Item-level view:** evaluation opportunities with a finding.
- **Trace/Session-level view:** traces or sessions with at least one finding.

Do not average item scores into a domain score. Preserve material and critical findings as explicit counts rather than allowing them to disappear in aggregate statistics.


## 10. Open Design Status

This is a revised initial specification, not a frozen standard. T7 and the complete T1–T7 system still require cross-domain review for coverage, overlap, evaluation-unit consistency, evidence feasibility, scoring usefulness, and unnecessary complexity.

No empirical pilot, implementation, or Agent evaluation result is claimed.
