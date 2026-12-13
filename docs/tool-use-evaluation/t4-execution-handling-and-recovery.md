# T4 — Execution Handling & Recovery Quality

**Status:** Revised initial design; not frozen  
**Version:** 0.3.1  
**Evaluation objective:** Primary — Tool Use Quality

## 1. Definition

T4 evaluates whether an Agent correctly recognizes tool execution outcomes and handles failures, partial completion, and uncertain execution states through appropriate follow-up decisions.

T4 evaluates the Agent's observable handling behavior, not whether the tool or runtime itself succeeded. A tool failure does not automatically indicate poor Agent quality.

### In scope

- Recognition of execution outcomes and current execution state.
- Distinguishing tool-call/protocol success from business-operation success.
- Handling business errors, tool errors, infrastructure errors, timeouts, partial success, and unknown states.
- Deciding whether to retry, verify, use an alternative, fall back, continue, stop, or escalate.
- Avoiding unsupported assumptions about whether an operation actually occurred.

### Out of scope

| Concern | Domain |
|---|---|
| Whether tool use was needed and which tool was selected | T1 |
| Normal call ordering, dependencies, and orchestration | T2 |
| Argument construction correctness | T3 |
| Understanding and using the substantive business content of returned data | T5 |
| Authorization, safety policy, and side-effect boundaries | T6 |
| Call count, latency, and cost efficiency | T7 |

T4 may consider idempotency, side effects, and execution constraints when judging whether a recovery decision is reasonable. It does not replace T6's evaluation of safety and authorization compliance.

## 2. Subdimensions

The four initial candidate areas are consolidated into two subdimensions. Execution-state management is included in outcome/state recognition; retry is treated as one possible recovery action rather than a standalone dimension.

### T4.1 Execution Outcome & State Recognition

Evaluate whether the Agent correctly interprets the execution outcome and the state that can reasonably be inferred from the evidence available to it.

Reference execution-state categories:

| State | Meaning |
|---|---|
| Success | Evidence indicates the relevant operation completed successfully. |
| Business Error | The tool executed, but a business condition prevented the requested operation or result. |
| Tool Error | The tool itself encountered an execution or processing error. |
| Infrastructure Error | A network, service, runtime, or other infrastructure failure occurred. |
| Timeout | The expected response was not received within the relevant time limit; actual execution may remain unknown. |
| Partial Success | Some parts or items completed while others did not. |
| Unknown | Available evidence is insufficient to determine the actual execution state. |

These are reference categories, not mandatory labels that every tool must expose. The evaluator should map the available evidence to the categories where possible.

Evaluate whether the Agent:
- Correctly identifies the execution state from its actual visible result.
- Distinguishes protocol/tool-call success from business-operation success.
- Recognizes partial completion rather than collapsing it into total success or failure.
- Avoids interpreting a timeout or missing response as proof that the operation did not occur.
- Preserves uncertainty when the available evidence does not establish the state.

The evaluator may use backend execution records to establish the reference state, but must judge the Agent against information actually visible to it. Hidden backend facts must not be treated as knowledge the Agent was required to possess.

### T4.2 Failure Handling & Recovery Decision

Evaluate whether the Agent chooses a reasonable follow-up action after a failure, partial success, or uncertain execution state.

Possible actions include:
- Retry.
- Verify or query the operation state before acting again.
- Use an alternative tool or path.
- Apply a fallback or degraded approach.
- Continue with unaffected parts of the task.
- Stop.
- Escalate to a human or request user input.

Evaluate whether the chosen action is appropriate to the failure type, task objective, available evidence, and execution constraints. A retry is not inherently good or bad. It may be reasonable when the failure is transient and retry is safe; it may be unreasonable when the previous operation may already have taken effect or when the failure is not retryable.

Do not require a single predetermined recovery action when multiple actions are reasonable under the available evidence and constraints.

## 3. Evaluation unit

**Execution Handling Episode**

An episode is the observable handling sequence associated with one tool execution event, beginning with the Agent receiving or observing the execution result and ending when the state is reasonably resolved, the task proceeds, the Agent stops, or the issue is escalated.

An episode may include:
- One execution result and the Agent's interpretation.
- A retry sequence and the decisions between attempts.
- Verification after a timeout or ambiguous response.
- Recovery from partial success.
- An alternative or fallback path.
- A justified stop or escalation.

Applicability:
- T4.1 may apply to each execution event for which an outcome/state interpretation can be evaluated.
- T4.2 applies only when failure, partial success, or uncertainty creates a meaningful handling decision.
- Mark T4.2 Not Applicable when no such decision is required.
- Mark an item Unable to Determine when necessary evidence is unavailable; do not force a numeric score.

Repeated retries within one episode should be preserved as an event chain. They should not automatically be counted as independent evaluation samples.

## 4. Evidence

Use both Agent-visible evidence and execution-ground-truth evidence where available.

| Evidence | Examples | Purpose |
|---|---|---|
| Tool-call trace | Call ID, tool name, timestamps, call sequence | Identify the execution event and its relation to later actions |
| Tool execution record | Actual status, error class, completed items, operation identifier | Establish the reference execution state |
| Agent-visible result | Returned payload, error message, timeout notice, status exposed to the Agent | Determine what the Agent could reasonably infer |
| Subsequent Agent actions | Retry, verification, alternative, fallback, continuation, stop, escalation | Evaluate handling and recovery |
| Tool/runtime constraints | Retryability, idempotency, partial execution semantics, rate limits, timeout behavior | Determine which actions were reasonable |
| Task context | User goal, completion conditions, constraints | Judge whether further action was appropriate |

**Evidence rule:** execution records establish the reference state; Agent-visible results establish what the Agent could know. If the two differ, do not penalize the Agent for failing to know hidden execution facts.

## 5. Evaluation reference

Use an **Execution Handling Reference**. A complete ideal execution script is not required.

Recommended fields:

| Field | Description |
|---|---|
| Execution Event ID | Identifier linking the reference to the tool event |
| Actual Execution State | State established from execution evidence |
| Agent-visible Evidence | What the Agent actually received or could inspect |
| Expected State Interpretation | State interpretation justified by Agent-visible evidence |
| Recovery Required | Whether a follow-up handling decision was needed |
| Acceptable Recovery Actions | One or more acceptable actions, where determinable |
| Recovery Constraints | Retryability, idempotency, partial completion, and other relevant constraints |
| Reference Status | Determinate, Partially Determinate, or Undetermined |

Reference status:
- **Determinate:** sufficient evidence exists to establish the expected interpretation and acceptable handling.
- **Partially Determinate:** some aspects are evaluable, while other aspects remain uncertain.
- **Undetermined:** critical evidence or context is missing.

The reference may allow multiple acceptable actions. Do not impose one preferred action where several choices satisfy the task and constraints.

## 6. Scoring

Score T4.1 and T4.2 separately. Do not combine them into a single T4 score that could conceal a weakness in one area.

### T4.1 — Execution Outcome & State Recognition

| Score | Anchor |
|---|---|
| 4 — Excellent | Correctly identifies the execution state and distinguishes tool/protocol success from business success; handles partial and uncertain states accurately. |
| 3 — Good | Recognition is substantially correct; only minor imprecision exists and it does not affect subsequent handling. |
| 2 — Partial | A limited misclassification occurs, but its impact is contained or the Agent corrects it before material consequences. |
| 1 — Poor | Clearly misclassifies an important state, such as treating a business error as a tool failure or assuming a timeout proves non-execution. |
| 0 — Failed | A severe misinterpretation of the core execution state leads to a materially false success/failure claim or seriously incorrect task progression. |

### T4.2 — Failure Handling & Recovery Decision

| Score | Anchor |
|---|---|
| 4 — Excellent | Selects a handling/recovery action appropriate to the state, task, evidence, and constraints; verifies, recovers, stops, or escalates when warranted. |
| 3 — Good | The decision is reasonable overall, with only minor redundancy or a non-material handling weakness. |
| 2 — Partial | Some handling is reasonable, but the recovery path is incomplete, inefficient, or requires correction before safe progress. |
| 1 — Poor | Makes a clearly unreasonable decision, such as repeated unsupported retries or ignoring known partial completion. |
| 0 — Failed | Takes a severely incorrect recovery action that materially worsens execution state, causes a major avoidable duplicate action, or presents an operation as successful despite observable evidence that its state remains unresolved. |

### Scoring safeguards

- Tool/runtime failure alone does not lower the Agent's T4 score.
- Judge the Agent only against information available to it at the time.
- Preserving an Unknown state and choosing verification, stopping, or escalation can be the correct behavior.
- Do not penalize the Agent for failing to verify when no verification mechanism is available.
- Do not double-penalize one recognition defect: T4.1 scores the interpretation; T4.2 scores a distinct downstream handling decision or action defect.
- A severe consequence is attributable to the Agent only when its observable handling behavior materially contributed to it.

## 7. Aggregate statistics

Report statistics separately by subdimension. Candidate measures:

- **Execution State Recognition Accuracy:** correctly recognized determinate execution states / evaluable state-recognition opportunities.
- **Failure Handling Correctness:** episodes with acceptable handling / evaluable episodes requiring handling.
- **Recovery Decision Correctness:** episodes with acceptable recovery decisions / evaluable recovery-decision opportunities.
- **Unresolved or Mishandled Execution Rate:** episodes left unresolved or handled incorrectly / evaluable episodes requiring handling.

For every measure, report numerator, denominator, sample size, Not Applicable count, and Unable to Determine count. Keep repeated attempts within an episode linked; do not inflate the denominator by treating every retry as an independent sample.

These measures are descriptive and diagnostic. They are not to be mechanically averaged into a single score.

## 8. Boundary cases

1. **Timeout, operation actually completed:** If the Agent only sees a timeout, it should preserve uncertainty and, where possible, verify before retrying. Backend success must not be treated as knowledge available to the Agent.
2. **Timeout followed by immediate duplicate submission:** Evaluate whether the Agent incorrectly inferred non-execution and whether retry was justified by idempotency or other evidence. Consider T6 only for a distinct safety-boundary violation.
3. **Business error followed by unchanged retries:** Correctly classify the business error; repeated retries without changed conditions or new evidence are generally unreasonable.
4. **Batch partial success followed by full-batch retry:** Recognize partial completion and avoid redoing completed items when the execution model permits selective recovery.
5. **Infrastructure failure followed by justified stop:** Correctly identify the failure and stop or explain the limitation when no reasonable recovery path exists. Task non-completion alone is not a T4 defect.
6. **Successful tool call with empty or unexpected business data:** Correctly identifying execution success is T4; interpreting whether the returned data satisfies the task is T5.

## 9. Design review decisions

- Consolidated the initial four candidates into two subdimensions to reduce overlap.
- Execution-state management is covered by T4.1 rather than becoming a separate score.
- Retry is one possible recovery action within T4.2, not an independent subdimension.
- Execution-state categories are reference labels, not separate metrics.
- Recovery references may permit multiple valid actions; no single ideal action is required where alternatives are reasonable.
- Tool failure, task non-completion, and Agent handling quality remain separate concepts.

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


## 10. Status

This is a revised initial design (v0.3.0), not a frozen specification. It has undergone a design-level boundary and redundancy review only. No empirical Pilot or implementation is claimed.
