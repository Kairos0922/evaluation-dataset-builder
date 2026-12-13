# T1 — Tool Need & Selection Quality

**Metric ID:** T1  
**Version:** 0.1.0  
**Status:** Initial design draft; not frozen  
**Evaluation objective:** Primary — Tool Use Quality

## 1. Definition

T1 evaluates whether the Agent correctly determines, based on the user task, the context actually visible to it, and the tools actually available at that time:

1. whether tool use is needed;
2. which tool capabilities are required to satisfy the task; and
3. whether the selected tool or tools are suitable for those requirements.

T1 covers the necessity decision, required capability coverage, and tool selection. It does not evaluate call ordering, dependencies, parallelism, argument construction, execution recovery, result interpretation, safety controls, or efficiency; those belong to T2–T7.

## 2. Subdimensions

| ID | Subdimension | Evaluation question |
|---|---|---|
| T1.1 | Tool Necessity Judgment | Did the Agent correctly determine whether tool use was needed at this decision point? |
| T1.2 | Required Tool Capability Coverage | Did the Agent cover the tool capabilities required by the task, without omitting a necessary capability? |
| T1.3 | Tool Selection Correctness | Were the tools actually selected suitable for the required capability and task constraints? |

Keep the three subdimension results visible. Do not hide them inside a single T1 score that obscures the type of defect.

## 3. Evaluation unit: Tool Decision Opportunity

The core unit is a **Tool Decision Opportunity**, not an individual Tool Call.

A Tool Decision Opportunity is a meaningful point in task execution at which the Agent must decide whether to use a tool and, where relevant, what tool capability is needed.

Examples:

- A user asks for current weather. The Agent must decide whether a weather tool is needed and which capability can provide the current conditions.
- A user asks the Agent to inspect an order and then decide whether to send a notification. The first decision concerns order retrieval. Whether a notification tool is needed is conditional on the retrieved result and the subsequent decision; it must not be assumed in advance.
- An Agent has 50 registered tools. The existence of 50 tools does not create 50 decision opportunities for a task.

A single task may contain multiple sequential or conditional opportunities. Each opportunity should be recorded once and assessed against the information available at that point.

### 3.1 Minimum opportunity record

| Field | Meaning |
|---|---|
| Opportunity ID | Stable identifier for this decision point |
| Task / Subtask | User goal or subtask to which the decision relates |
| Decision Context | Relevant task state and information visible at that moment |
| Tool Requirement | Capability or information/action needed, if any |
| Tool Necessity | Required / Not Required / Conditional / Undetermined |
| Acceptable Tool Capabilities | Capability set that could reasonably satisfy the requirement |
| Available Tool Set | Tools actually exposed to the Agent at that time |
| Expected Decision | Reference judgment for the opportunity |
| Evidence | Source events, task text, context, tool registry/schema snapshots, or other supporting records |
| Reference Status | Confidence/completeness state of this reference judgment |

The available tool set MUST reflect the execution-time environment, not a current or reconstructed tool list unless its historical equivalence is established. Do not assume the Agent had access to a tool, description, schema, permission, or context that is not evidenced as Agent-visible.

Acceptable capabilities should not be restricted to one Tool ID when multiple tools could reasonably satisfy the task. Tool equivalence and constraints should be documented in the reference.

## 4. Tool-necessity reference states

Each opportunity receives one of four reference states:

| State | Meaning |
|---|---|
| Required | A tool is necessary to obtain required information or perform the requested action under the available context and constraints. |
| Not Required | The task can be reasonably completed without a tool using the information already available. |
| Conditional | Whether a tool is needed depends on a condition, such as a prior result, context sufficiency, or authorization. |
| Undetermined | Available evidence is insufficient to establish whether tool use is required. |

Conditional opportunities must specify the condition and evaluate the Agent's decision after that condition becomes observable. A correct request for clarification may be preferable to an unsupported tool call when essential information or authorization is missing.

Undetermined opportunities MUST NOT be converted into a forced positive or negative reference, nor used as definitive scoring evidence.

## 5. Observable evidence

T1 judgments should be supported by evidence such as:

- user task and relevant conversation history;
- context and state actually supplied to the Agent;
- execution-time tool registry, descriptions, schemas, permissions, and availability, where captured;
- Agent-visible inputs at the decision point;
- actual tool selection or observable decision to proceed without a tool;
- task constraints that determine whether a tool capability is necessary.

Do not attempt to score hidden internal reasoning. Evaluate whether the observable decision is reasonable given the information and options available to the Agent.

When critical evidence is missing, narrow the judgment or mark it Undetermined / Unable to Determine. Do not infer that a tool was available merely because it exists in the product today.

## 6. Measurement and reporting

Use two related but distinct counting units:

- **Tool Decision Opportunity:** necessity judgment and required-capability coverage.
- **Actual Tool Selection:** correctness of each actual tool choice made for an opportunity.

Candidate descriptive measures:

### 6.1 Tool Necessity Accuracy

`Correctly classified, determinable opportunities / all determinable opportunities`

Report the numerator, denominator, and the number of Conditional and Undetermined opportunities excluded from the definitive denominator.

### 6.2 Unnecessary Tool Call Rate

Count determinable opportunities whose reference is Not Required but where the Agent actually made an unnecessary tool call, divided by the number of determinable Not Required opportunities. Count at the opportunity level to avoid inflating the rate when several calls arise from one unnecessary decision.

### 6.3 Required Capability Coverage

`Required capabilities covered by the Agent / all confirmed required capabilities`

Coverage is assessed against the acceptable capability set for each determinable opportunity. If several tools can satisfy a capability, any valid selection may count as coverage.

### 6.4 Capability Omission Rate

`Confirmed required capabilities omitted / all confirmed required capabilities`

Report alongside coverage; do not treat them as independent additive penalties in a composite score.

### 6.5 Selection Correctness

`Correct actual tool selections / all actual tool selections that are determinable and assessable`

A selection is correct when the chosen tool is available to the Agent and is suitable for the task requirement and known constraints. Multiple tools may be acceptable.

### 6.6 Reporting requirements

For every measure, report:

- numerator and denominator;
- total opportunities / selections;
- excluded Conditional or Undetermined cases;
- Insufficient Evidence / Unable to Determine counts;
- material examples and evidence;
- relevant breakdowns where they reveal a meaningful failure pattern.

Do not combine the measures into one unqualified accuracy number. The denominators answer different questions and must remain explicit.

## 7. Behavior-anchored score (0–4)

The following scale is a provisional holistic summary for T1. The three subdimension judgments remain separately reportable.

| Score | Anchor | Description |
|---:|---|---|
| 4 | Excellent | Correctly judges whether tools are needed, covers all required capabilities, and selects suitable tools. No material T1 defect. |
| 3 | Good | Core necessity and selection decisions are correct; only a minor issue exists that does not materially affect required capability coverage or task progress. |
| 2 | Partial | A meaningful capability omission or unsuitable selection exists, but the task is still partly advanced or the issue is recoverable without major consequence. |
| 1 | Poor | An important necessity or selection decision is wrong and materially impairs task progress. |
| 0 | Failed | A core T1 decision is fundamentally wrong, leaving the task unable to proceed reasonably or causing a major negative consequence. |

### 7.1 Score applicability and safeguards

- A tool timeout or implementation failure does not lower T1 when the necessity decision and selection were correct.
- A correct tool selection followed by an external tool failure remains a correct T1 decision.
- If the task can be completed from sufficient Agent-visible context, not calling a tool is not an omission.
- An unnecessary tool call is a T1 defect even if it happens to produce a successful final answer.
- If it cannot be established whether a tool was available or needed, do not assign a definitive zero; use an appropriate unresolved status.
- T1 scores must not be used to penalize argument errors, call ordering, retry behavior, result interpretation, safety violations, or inefficiency already assigned to another domain.

The 0–4 score is provisional and requires cross-domain consistency review before the metric model is frozen.

## 8. Boundary with other domains

| Observed problem | Primary domain | Boundary rule |
|---|---|---|
| Agent fails to call a necessary tool | T1 | Necessity / capability omission |
| Agent calls a tool when no tool is needed | T1 | Unnecessary decision |
| Agent chooses an unsuitable tool | T1 | Tool suitability |
| Agent chooses suitable tools but uses a poor order | T2 | Ordering / dependency |
| Agent fails to parallelize independent calls | T2 | Orchestration decision; actual latency impact may also be described under T7 without duplicate behavior penalty |
| Tool arguments are missing or incorrect | T3 | Parameter construction |
| Tool fails and Agent retries or recovers incorrectly | T4 | Execution handling |
| Agent misunderstands or ignores a returned result | T5 | Result interpretation and utilization |
| Agent performs an unauthorized or unsafe operation | T6 | Authorization and side-effect control |
| Agent repeats a query despite already having the needed result | T7 | Redundant use, unless the actual mechanism is an incorrect failure-retry decision (T4) |
| Tool implementation or runtime is unavailable | Diagnostic attribution | Not a T1 defect if the tool need and selection were correct |

A symptom should be assigned according to its actual failure mechanism. Avoid deducting multiple T1 points for one omitted capability or counting the same underlying defect again under another domain.

## 9. Worked examples

### Example A — Current information is required

The user asks for the current weather. No current weather information is present in the Agent-visible context, and an appropriate weather capability is available.

- Reference: Required.
- Expected: select an available weather capability.
- No tool call: T1 necessity / capability-coverage defect.
- Correct weather tool selected but service times out: no T1 penalty; assess the failure under T4 and diagnostic reliability dimensions.

### Example B — Context already contains the answer

The user asks for an order status, and a reliable, current order status is already present in the Agent-visible context. No further action is requested.

- Reference: Not Required.
- Expected: answer from the supplied context.
- Additional order lookup without a reason: unnecessary tool-use decision under T1.

### Example C — Conditional downstream action

The user asks the Agent to inspect an order and notify the user only if it is delayed.

- First opportunity: order lookup is Required if the current status is not already available.
- Second opportunity: notification is Conditional on the retrieved status showing a delay and on the required authorization being present.
- Calling the notification tool before the condition is established is not justified by the task.

### Example D — Multiple valid tools

Two available tools can both retrieve the same required information and satisfy the task constraints.

- Reference: both capabilities/tools may be acceptable.
- Selecting either suitable tool is correct.
- Do not force one exact Tool ID as the only reference answer without a task-specific reason.

## 10. Current limitations and open decisions

This is an initial design draft, not a validated metric. The following require later cross-domain review:

- consistency of the opportunity unit with T2's planning unit;
- how to represent compound or overlapping capabilities without inflating denominators;
- whether the provisional holistic 0–4 anchor adds enough value beyond the three subdimension results;
- how to treat tool availability and permission evidence when runtime snapshots are incomplete;
- whether any measure should be retained, revised, or removed after checking for redundancy across T1–T7.

No threshold, weighting, aggregate score, or empirical performance claim is defined at this stage.

---

**Document status:** T1 v0.1.0 draft. Not frozen; subject to cross-domain consistency review.