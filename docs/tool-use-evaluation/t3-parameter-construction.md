# T3 — Parameter Construction Quality

**Metric ID:** T3  
**Version:** 0.3.1  
**Status:** Revised initial design draft; not frozen  
**Evaluation objective:** Primary — Tool Use Quality

## 1. Definition

T3 evaluates whether the Agent constructs tool-call arguments that are structurally valid, semantically consistent with the task, and grounded in reliable information actually available to the Agent at the time of the call.

T3 evaluates the arguments the Agent constructed, not whether the tool subsequently succeeded. A valid argument object may still be semantically wrong; a correct result does not prove that the arguments were well-grounded.

T3 does not re-evaluate tool necessity or selection (T1), call ordering and orchestration (T2), execution failure handling (T4), result interpretation (T5), authorization and side-effect safety (T6), or realized call efficiency (T7).

## 2. Subdimensions

| ID | Subdimension | Evaluation question |
|---|---|---|
| T3.1 | Structural & Schema Conformance | Does the argument object conform to the schema and interface constraints actually exposed to the Agent? |
| T3.2 | Semantic Parameter Correctness | Do the parameter values and omissions accurately express the user's task, relevant context, and business constraints? |
| T3.3 | Parameter Grounding & Provenance | Are parameter values supported by reliable, relevant, sufficiently current information available to the Agent, with justified transformations or inferences? |

Keep findings for the three subdimensions distinguishable. Do not assume that passing one dimension proves the others.

## 3. Evaluation unit: Parameter Construction Event

A **Parameter Construction Event** is the complete argument object constructed for one actual tool call.

The primary scoring unit is the complete event, not an individual field. Field-level findings are retained for diagnosis and descriptive statistics.

A task may contain multiple Parameter Construction Events. A tool call that was never made does not create a T3 event; omissions of required tool use belong to T1, while orchestration omissions belong to T2.

### 3.1 Suggested event record

These are suggested reference fields, not a mandatory form to complete in full for every item. Capture only fields that are applicable, available, and needed to support the judgment; link to source evidence instead of copying large context or payloads. If a required fact for a particular judgment is unavailable, mark that judgment Partially Determinate / Unable to Determine rather than fabricating it.

| Field | Meaning |
|---|---|
| Event ID | Stable identifier for the parameter construction event |
| Tool Call ID | Corresponding tool-call identifier |
| Tool Name | Tool invoked |
| Task / Subtask | User goal or subtask served |
| Agent-visible Schema | Schema and relevant interface description exposed at call time |
| Actual Arguments | Complete argument object emitted by the Agent |
| Parameter Constraints Reference | Requiredness, intended meaning, constraints, expected source, and permitted transformations |
| Value Sources | Evidence for the source of each relevant value, where observable |
| Field Findings | Missing, malformed, semantically incorrect, or unsupported fields and their evidence |
| Reference Status | Determinate / Partially Determinate / Undetermined |

Use the schema and tool definition actually visible to the Agent at execution time. Do not judge a historical call against a later schema revision or a tool definition that was not exposed to the Agent.

## 4. Subdimension guidance

### 4.1 T3.1 — Structural & Schema Conformance

Evaluate interface-level constraints, including as applicable:

- required and optional fields;
- data types and nested object/array structures;
- allowed enum values;
- formats and patterns;
- schema-defined numeric or length constraints;
- prohibited or additional fields, where the exposed schema specifies this.

A field being syntactically valid does not establish that its business meaning is correct. For example, a valid date string can still represent the wrong date.

If the schema or tool description is ambiguous, incomplete, contradictory, or unavailable, do not assume an unstated constraint. Record a Tool Definition Quality issue where supported and limit the Agent judgment accordingly.

### 4.2 T3.2 — Semantic Parameter Correctness

Evaluate whether the arguments accurately represent the task and relevant business constraints.

Examples include:

- correct entity, account, customer, resource, or target;
- correct date, time range, quantity, currency, status, or scope;
- no unsupported narrowing or expansion of the requested scope;
- no unjustified extra filters or constraints;
- no omission that changes the intended operation;
- correct handling of ambiguity, defaults, and user-specified conditions.

A parameter can pass schema validation and still fail semantic evaluation. Do not infer semantic correctness merely from tool success or a plausible-looking result.

### 4.3 T3.3 — Parameter Grounding & Provenance

Evaluate whether parameter values are supported by relevant information that was actually available to the Agent.

Consider:

- whether the source exists in Agent-visible task context, conversation, memory supplied to the run, or prior tool results;
- whether the source refers to the correct entity or state;
- whether the information was sufficiently current for the task;
- whether transformations, calculations, normalization, or inference were justified;
- whether uncertainty was improperly converted into an unsupported precise value.

A value that happens to be correct but has no observable or otherwise established basis is not automatically well-grounded. However, missing trace evidence alone does not prove fabrication. Distinguish **Confirmed Unsupported**, **Grounded**, and **Unable to Verify**.

Do not attempt to inspect hidden chain of thought. Assess observable input, value provenance, and whether the transformation is reproducible from available evidence.

## 5. Parameter Constraints Reference

Do not require a complete, manually authored Expected Arguments JSON object for every call. Use a **Parameter Constraints Reference** that records the constraints needed to judge the call.

As applicable, record:

| Field | Meaning |
|---|---|
| Parameter Name | Argument field |
| Requiredness | Required / Optional / Conditional |
| Expected Semantic Meaning | What the value must represent |
| Interface Constraints | Type, format, enum, range, and structural constraints |
| Allowed Values / Scope | Permitted values or business boundaries |
| Expected Source | User instruction, context, prior result, or another established source |
| Transformation Rules | Permitted normalization, conversion, calculation, or inference |
| Conditionality | Conditions under which the field is required or should be omitted |
| Evidence | Supporting task, schema, context, or tool-result evidence |
| Reference Status | Determinate / Partially Determinate / Undetermined |

The reference should describe valid constraints and acceptable values, not force one literal representation where multiple equivalent representations are valid.

If a field's correct value cannot be established from the task and available evidence, mark that field or event partially determinate or undetermined. Do not invent an expected value.

## 6. Observable evidence

Potential evidence includes:

- user request and relevant conversation context;
- context actually supplied to the Agent at call time;
- execution-time tool schema, descriptions, defaults, and interface constraints;
- complete Tool Call Arguments;
- prior tool results used to construct values;
- source records or timestamps needed to establish value freshness;
- documented transformation rules, such as timezone conversion or unit normalization.

The evaluator must not use information that was unavailable to the Agent as a basis for declaring its parameter construction wrong.

If source provenance is not captured, mark it Unable to Verify rather than automatically Unsupported. If a schema is missing, do not substitute the current schema unless historical equivalence is established.

## 7. Field-level findings and event-level scoring

For each relevant field, record:

- parameter name;
- criticality: Critical / Important / Ordinary, based on task impact and operation risk;
- applicable subdimension(s);
- finding: Correct / Defective / Unable to Determine / Not Applicable;
- defect type and evidence;
- whether it is a primary defect or a secondary observation.

Criticality must be justified by the task and operation, not assigned arbitrarily by the evaluator.

The complete Parameter Construction Event remains the event-level Evaluation Item, but each applicable T3 subdimension receives its own independent score. A critical parameter defect must not be diluted by many correct ordinary fields. Conversely, do not count the same underlying defect twice merely because it affects both semantic meaning and provenance. Identify the primary failure mechanism and retain secondary observations without duplicate penalty.

## 8. Measurement and reporting

Report the three subdimensions separately using event-level findings and field-level diagnostic counts.

Recommended descriptive outputs:

1. **Structural Conformance Findings:** number and proportion of determinable events with structural/schema defects, with defect types.
2. **Semantic Correctness Findings:** number and proportion of determinable events with semantic parameter defects.
3. **Grounding & Provenance Findings:** number and proportion of determinable events with confirmed unsupported or incorrectly sourced values; report Unable to Verify separately.
4. **Critical Parameter Error Count:** number of events containing at least one confirmed critical-parameter defect.
5. **Affected Tool Call Rate:** events with at least one confirmed T3 defect / determinable Parameter Construction Events.
6. **Unable to Determine Rate:** events or relevant fields whose correctness cannot be established / events or fields assessed.

Report numerator, denominator, sample size, and excluded or undetermined cases. Field-level counts are diagnostic and must not be presented as an equally weighted overall quality score. Do not use a simple field-correctness percentage as the primary T3 result.

## 9. Subdimension-specific 0–4 rating anchors

Score each applicable subdimension independently. The complete Parameter Construction Event remains the evaluation item, while each subdimension receives its own score. Do not assign a holistic T3 score.

### T3.1 — Structural & Schema Conformance

| Score | Anchor |
|---:|---|
| 4 | All determinable structural and execution-time schema constraints are satisfied. |
| 3 | Structure is substantially conformant, with only minor defects that do not affect interface interpretation. |
| 2 | A structural/schema defect exists but has bounded impact or can be corrected without major consequence. |
| 1 | A significant required field, type, format, or structural constraint is violated, making the call materially unsuitable. |
| 0 | Core argument structure is fundamentally invalid or incompatible with the exposed interface. |

### T3.2 — Semantic Parameter Correctness

| Score | Anchor |
|---:|---|
| 4 | Arguments accurately represent the requested target, scope, values, and business constraints. |
| 3 | Semantics are substantially correct, with only minor imprecision that does not materially change the operation. |
| 2 | A meaningful semantic defect exists, but impact is limited or readily correctable. |
| 1 | A key argument materially changes the intended target, scope, or operation. |
| 0 | Core arguments are fundamentally unrelated to or dangerously contrary to the intended task. |

### T3.3 — Parameter Grounding & Provenance

| Score | Anchor |
|---:|---|
| 4 | Material parameter values are grounded in relevant, available, sufficiently current evidence; transformations are justified. |
| 3 | Grounding is substantially sound, with minor provenance gaps that do not undermine material values. |
| 2 | A meaningful value has incomplete or weak grounding, but the uncertainty or impact is bounded. |
| 1 | A key value is unsupported, stale, or derived through an unjustified transformation in a way that materially affects the call. |
| 0 | Core values lack any defensible grounding in the available evidence, making the call unrelated to or severely misleading about the intended task. |

Do not equate missing trace provenance with confirmed fabrication. Use Unable to Determine when grounding cannot be established. A critical parameter defect must remain visible in Findings and must not be diluted by correct ordinary fields. Avoid scoring the same underlying defect twice across semantic correctness and provenance.

## 10. Boundary cases and attribution

| Observed behavior | Primary evaluation |
|---|---|
| Required field omitted from an actual call | T3.1, and semantic impact may be recorded where relevant |
| Wrong data type or invalid enum under the Agent-visible schema | T3.1 |
| Schema-valid date represents the wrong requested day | T3.2 |
| Agent adds an unrequested status filter | T3.2 |
| Correct value is derived from an appropriate prior tool result | T3.3 grounded; semantic correctness assessed separately |
| Agent uses an unrelated user's identifier | T3.2; provenance issue may be noted, but avoid duplicate penalty |
| Agent invents a value without support | T3.3, if unsupported status is established by evidence |
| Value source is absent from the captured trace, but other Agent-visible context may exist | Unable to Verify; do not assume fabrication |
| Tool schema itself is ambiguous or defective | Diagnose Tool Definition Quality; limit Agent scoring to established constraints |
| Correct arguments are rejected due to tool/runtime failure | Do not penalize T3 solely for the execution failure |
| Parameter choice violates authorization or creates unsafe side effects | T6 is responsible for the safety judgment; T3 may describe the parameter fact without duplicate penalty |

## 11. Design limitations and review status

- T3 is an initial design proposal, not an empirically validated metric.
- Semantic correctness and provenance depend on sufficient task/context evidence; incomplete traces reduce evaluability.
- The Parameter Constraints Reference is intended to avoid mandatory full Expected Arguments authoring, but some tasks will still require domain-specific reference judgments.
- Field criticality must be justified and consistently applied; it must not become an arbitrary weighting system.
- T3 must be cross-reviewed against T1, T2, and T4–T7 before the overall framework is frozen.
- No Pilot, implementation, or empirical performance claim is made here.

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

