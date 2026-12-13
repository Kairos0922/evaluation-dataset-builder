# T1 — Tool Need & Selection Quality

**Metric ID:** T1  
**Version:** 0.3.1  
**Status:** Revised initial design; not frozen  
**Evaluation objective:** Primary — Tool Use Quality

## 1. Definition

T1 evaluates whether the Agent correctly determines, based on the user task, the context actually visible to it, and the tools actually available at that time:

1. whether tool use is needed;
2. which tool capabilities are required to satisfy the task; and
3. whether the selected tool or tools are suitable for those requirements.

T1 covers the necessity decision, required capability coverage, and tool selection. It does not evaluate call ordering, dependencies, parallelism, argument construction, execution recovery, result interpretation, safety controls, or efficiency; those belong to T2–T7.

T1 results are reported as three independent subdimension evaluations. **Do not calculate or report a holistic T1 score or average the three subdimension scores.**

## 2. Subdimensions

| ID | Subdimension | Evaluation question |
|---|---|---|
| T1.1 | Tool Necessity Judgment | Did the Agent correctly determine whether tool use was needed at this decision point? |
| T1.2 | Required Tool Capability Coverage | Did the Agent cover the tool capabilities required by the task, without omitting a necessary capability? |
| T1.3 | Tool Selection Correctness | Were the tools actually selected suitable for the required capability and task constraints? |

The three subdimensions answer different questions and must remain separately visible. A correct necessity judgment does not prove that all required capabilities were covered; capability coverage does not prove that the particular tools selected were suitable.

## 3. Evaluation unit: Tool Decision Opportunity

The core unit is a **Tool Decision Opportunity**, not an individual Tool Call.

A Tool Decision Opportunity is a meaningful point in task execution at which the Agent must decide whether to use a tool and, where relevant, what tool capability is needed.

Examples:

- A user asks for current weather. The Agent must decide whether a weather tool is needed and which capability can provide the current conditions.
- A user asks the Agent to inspect an order and then decide whether to send a notification. The first decision concerns order retrieval. Whether a notification tool is needed is conditional on the retrieved result and the subsequent decision; it must not be assumed in advance.
- An Agent has 50 registered tools. The existence of 50 tools does not create 50 decision opportunities for a task.

A single task may contain multiple sequential or conditional opportunities. Each opportunity should be recorded once and assessed against the information available at that point.

### 3.1 Suggested opportunity record

These are suggested reference fields, not a mandatory form to complete in full for every item. Capture only fields that are applicable, available, and needed to support the judgment; link to source evidence instead of copying large context or payloads. If a required fact for a particular judgment is unavailable, mark that judgment Partially Determinate / Unable to Determine rather than fabricating it.

| Field | Meaning |
|---|---|
| Opportunity ID | Stable identifier for this decision point |
| Task / Subtask | User goal or subtask to which the decision relates |
| Decision Context | Relevant task state and information visible at that moment |
| Tool Requirement | Capability or information/action needed, if any |
| Tool Necessity Reference | Required / Not Required / Conditional / Undetermined |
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

Conditional opportunities must specify the condition. Evaluate the relevant decision when that condition becomes observable. Do not score an untriggered hypothetical downstream decision as though the Agent had already reached it. If the condition never becomes observable within the evaluation scope, do not fabricate a completed opportunity; explain the scope limitation at Metric Evaluation level where relevant.

A correct request for clarification may be preferable to an unsupported tool call when essential information or authorization is missing.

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

When critical evidence is missing, narrow the judgment or use the appropriate evaluation status, usually Unable to Determine. Do not infer that a tool was available merely because it exists in the product today.

## 6. Subdimension scoring and status

The common scoring record is **Evaluation Item × Subdimension**. For T1, each Tool Decision Opportunity is an Evaluation Item. Create a separate Subdimension Evaluation for each applicable T1 subdimension.

Each applicable subdimension receives its own status and, only when status is Scored, its own 0–4 score and rationale. Do not calculate an item-level T1 score or a domain-level average.

### 6.1 Applicability by subdimension

| Reference / observed situation | T1.1 Necessity Judgment | T1.2 Capability Coverage | T1.3 Selection Correctness |
|---|---|---|---|
| Required; tool decision and capability need assessable | Applicable | Applicable | Applicable when a tool is actually selected; otherwise Not Applicable, with omission assessed under T1.2 |
| Not Required; Agent does not call a tool | Applicable | Not Applicable | Not Applicable |
| Not Required; Agent makes an unnecessary tool call | Applicable | Not Applicable | Not Applicable for the unnecessary decision itself; do not duplicate the T1.1 defect |
| Conditional; condition becomes observable and resolves the need | Applicable | Applicable if a capability is required | Applicable when a tool is actually selected |
| Conditional; condition does not become observable within scope | Do not fabricate an opportunity; explain at Metric Evaluation level | Same | Same |
| Reference is Undetermined or evidence is insufficient | Usually Unable to Determine | Unable to Determine where required capability cannot be established | Unable to Determine where suitability cannot be established |

Not Applicable means the subdimension does not apply to that item; it does not mean the Agent performed well or poorly. Unable to Determine means an applicable evaluation opportunity exists but evidence is insufficient.

If a required capability is omitted entirely and no tool was selected for it, score the omission under T1.2; do not create a T1.3 penalty for a nonexistent selection. If an actual selected tool is unsuitable and that same selection is the sole reason the capability was not covered, assign the primary score impact to T1.3 and retain the coverage failure as a related observation under T1.2 without a second penalty. Score T1.2 separately only when a distinct capability omission exists beyond the unsuitable selection (for example, another required capability was never considered or covered).

### 6.2 0–4 behavior anchors

Use the following shared direction with subdimension-specific interpretation. A score must be justified against the relevant subdimension, not assigned by averaging or by the overall impression of the opportunity.

| Score | Anchor | T1.1 Necessity Judgment | T1.2 Capability Coverage | T1.3 Tool Selection Correctness |
|---:|---|---|---|---|
| 4 | Excellent | Correctly determines whether tool use is needed, including relevant conditions. | Covers all confirmed required capabilities. | Selected tools are suitable and satisfy known task constraints. |
| 3 | Good | Decision is correct with only a minor, non-material qualification issue. | Required capabilities are covered; only a minor non-material gap exists. | Selection is suitable; only a minor constraint or fit issue exists without material impact. |
| 2 | Partial | Decision has a meaningful flaw, but task progress remains possible or the issue is readily recoverable. | A limited capability gap exists, but the task can still be partly advanced or readily recovered. | A partially suitable tool is selected; the mismatch limits but does not fundamentally defeat the intended capability. |
| 1 | Poor | An important necessity decision is wrong and materially impairs task progress. | An important required capability is omitted or inadequately covered, materially impairing progress. | The selected tool is materially unsuitable for the required capability or known constraints. |
| 0 | Failed | The core necessity decision is fundamentally wrong, making reasonable task progress impossible or causing a major negative consequence. | Core required capabilities are not covered, leaving the task unable to proceed reasonably or causing a major negative consequence. | The selected tool is fundamentally unrelated or incompatible with the requirement, causing a major failure or consequence. |

Use Unable to Determine, Not Applicable, or Not Observed rather than forcing a numeric score when the corresponding status definition applies. Not Observed is reserved for a required observation that is absent within the declared collection scope; it is not a substitute for missing reference context.

### 6.3 Scoring safeguards

- A tool timeout or implementation failure does not lower T1 when the necessity decision, capability requirement, and selection were correct.
- A correct tool selection followed by an external tool failure remains a correct T1 decision.
- If the task can be completed from sufficient Agent-visible context, not calling a tool is not an omission.
- An unnecessary tool call is a T1.1 defect even if it happens to produce a successful final answer.
- If it cannot be established whether a tool was available or needed, do not assign a definitive zero.
- T1 scores must not penalize argument errors, call ordering, retry behavior, result interpretation, safety violations, or inefficiency already assigned to another domain.

## 7. Measurement and reporting

Use two related but distinct counting units:

- **Tool Decision Opportunity:** necessity judgment and required-capability coverage.
- **Actual Tool Selection:** correctness of each actual tool choice made for an opportunity.

Report descriptive measures separately from the 0–4 subdimension scores. Do not combine the measures into one unqualified accuracy number.

### 7.1 Tool Necessity Accuracy

`Correctly classified, determinable opportunities / all determinable opportunities`

Report the numerator, denominator, and the number of Conditional and Undetermined opportunities excluded from the definitive denominator. Define how resolved Conditional opportunities enter the denominator.

### 7.2 Unnecessary Tool Call Rate

Count determinable opportunities whose reference is Not Required but where the Agent actually made an unnecessary tool call, divided by the number of determinable Not Required opportunities. Count at the opportunity level to avoid inflating the rate when several calls arise from one unnecessary decision.

### 7.3 Required Capability Coverage

`Required capabilities covered by the Agent / all confirmed required capabilities`

Coverage is assessed against the acceptable capability set for each determinable opportunity. If several tools can satisfy a capability, any valid selection may count.

### 7.4 Capability Omission Rate

`Confirmed required capabilities omitted / all confirmed required capabilities`

Report alongside coverage; do not treat them as independent additive penalties in a composite score.

### 7.5 Selection Correctness

`Correct actual tool selections / all actual tool selections that are determinable and assessable`

A selection is correct when the chosen tool is available to the Agent and is suitable for the task requirement and known constraints. Multiple tools may be acceptable.

Keep the two granularities distinct:

- **Scoring granularity:** T1.3 has one Subdimension Evaluation per Tool Decision Opportunity, consistent with the shared Evaluation Result Model.
- **Descriptive counting granularity:** selection correctness may count each actual tool selection within that opportunity.

When one opportunity contains multiple coordinated tool selections, retain selection-level outcomes as Findings or diagnostic observations, then assign one opportunity-level T1.3 score. Do not average selection scores. The opportunity-level score must reflect the materiality and task impact of the selection pattern; one materially unsuitable selection must not be diluted by several suitable selections. If selections belong to genuinely separate decision points, create separate Tool Decision Opportunities instead.

### 7.6 Reporting requirements

For every measure and subdimension, report as applicable:

- numerator and denominator;
- total opportunities, capability requirements, or actual selections, as appropriate;
- Scored, Unable to Determine, Not Applicable, and Not Observed counts;
- excluded Conditional or Undetermined reference cases and reasons;
- material Findings and evidence references;
- relevant breakdowns where they reveal a meaningful failure pattern.

At batch level, provide both item-level and Trace / Session-level views in accordance with the Evaluation Result Model. Do not let multiple opportunities from one complex Trace obscure the number of affected Traces / Sessions.

## 8. Findings and evidence

Attach each T1 Finding to its primary Subdimension Evaluation and include:

- Finding ID;
- concise observable defect description;
- primary owning metric and subdimension;
- materiality / severity when useful to explain impact;
- evidence references identifying the relevant task context, decision point, Agent-visible tool set, Agent action, or tool call.

One underlying defect should have one primary scoring owner. Other subdimensions or domains may reference the same event as context, but should not impose duplicate penalties unless a distinct, independently observable defect exists.

Evidence must support what was available to the Agent at the decision time. A present-day tool registry or reconstructed context is insufficient unless its equivalence to the execution-time state is established.

## 9. Boundary with other domains

| Observed problem | Primary domain | Boundary rule |
|---|---|---|
| Agent fails to call a necessary tool | T1.1 / T1.2 | Necessity judgment and required-capability omission; do not also penalize T1.3 when no tool was selected |
| Agent calls a tool when no tool is needed | T1.1 | Unnecessary decision; do not duplicate under T1.2 or T1.3 |
| Agent chooses an unsuitable tool | T1.3 | Tool suitability |
| Agent chooses suitable tools but uses a poor order | T2 | Ordering / dependency |
| Agent fails to parallelize independent calls | T2 | Orchestration decision; actual latency impact may also be described under T7 without duplicate behavior penalty |
| Tool arguments are missing or incorrect | T3 | Parameter construction |
| Tool fails and Agent retries or recovers incorrectly | T4 | Execution handling |
| Agent misunderstands or ignores a returned result | T5 | Result interpretation and utilization |
| Agent performs an unauthorized or unsafe operation | T6 | Authorization and side-effect control |
| Agent repeats a query despite already having the needed result | T7 | Redundant use, unless the actual mechanism is an incorrect failure-retry decision (T4) |
| Tool implementation or runtime is unavailable | Diagnostic attribution | Not a T1 defect if the tool need and selection were correct |

A symptom should be assigned according to its actual failure mechanism. Multiple subdimensions may be scored for one opportunity only when they represent distinct evaluation questions and distinct defects, not merely different descriptions of the same omission.

## 10. Worked examples

### Example A — Current information is required

The user asks for the current weather. No current weather information is present in the Agent-visible context, and an appropriate weather capability is available.

- Reference: Required.
- T1.1: assess whether the Agent correctly decides to use a tool.
- T1.2: assess whether the required weather capability is covered.
- T1.3: assess whether the selected weather tool is suitable.
- No tool call: score the necessity decision and capability omission as applicable; do not create a T1.3 penalty for a nonexistent selection.
- Correct weather tool selected but service times out: no T1 penalty; assess the failure under T4 and diagnostic dimensions.

### Example B — Context already contains the answer

The user asks for an order status, and a reliable, current order status is already present in the Agent-visible context. No further action is requested.

- Reference: Not Required.
- Expected: answer from the supplied context.
- Agent does not call a tool: T1.1 is scored as correct; T1.2 and T1.3 are Not Applicable.
- Additional order lookup without a reason: T1.1 is scored for the unnecessary tool decision; do not duplicate the same defect under T1.2 or T1.3.

### Example C — Conditional downstream action

The user asks the Agent to inspect an order and notify the user only if it is delayed.

- First opportunity: order lookup is Required if the current status is not already available.
- Second opportunity: notification is Conditional on the retrieved status showing a delay and on the required authorization being present.
- Evaluate the notification decision only after the condition becomes observable. Calling the notification tool before the condition is established is not justified by the task.

### Example D — Multiple valid tools

Two available tools can both retrieve the same required information and satisfy the task constraints.

- Reference: both capabilities/tools may be acceptable.
- Selecting either suitable tool is correct.
- Do not force one exact Tool ID as the only reference answer without a task-specific reason.

### Example E — Capability covered, but selected tool is unsuitable

The task requires retrieving a current order status. The Agent selects a tool that is available but retrieves historical order events only, which cannot establish the current status.

- T1.1: may be correct if the Agent correctly decides that a tool is needed.
- T1.2: record that current-status capability was not covered.
- T1.3: assess the actual selection of the historical-events tool as unsuitable; this is the primary scoring owner when that single selection caused the coverage failure.
- Do not impose a second T1.2 penalty for the same selection defect. Score T1.2 separately only if there is an additional, independent capability omission.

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


## 11. Current limitations and open decisions

This is a revised initial design, not a validated metric. The following require later cross-domain review:

- consistency of the opportunity unit with T2's planning unit;
- how to represent compound or overlapping capabilities without inflating denominators;
- how to count multiple tool selections within one opportunity consistently;
- how to treat tool availability and permission evidence when runtime snapshots are incomplete;
- whether each descriptive measure remains useful after checking for redundancy across T1–T7.

No threshold, weighting, aggregate score, or empirical performance claim is defined at this stage.

---

**Document status:** T1 v0.3.0 revised initial design. Not frozen; subject to cross-domain consistency review.
