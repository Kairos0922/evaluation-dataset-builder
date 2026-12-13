# T5 — Result Interpretation & Utilization Quality

**Status:** Revised initial design; not frozen  
**Version:** 0.3.0  
**Evaluation objective:** Primary — Tool Use Quality

## 1. Definition

T5 evaluates whether an Agent correctly understands tool-returned information, judges whether it is sufficiently reliable and adequate for the task, and uses it appropriately in subsequent actions or the final response.

T5 covers three linked but distinct questions:
1. Did the Agent understand the result correctly?
2. Did it reasonably assess whether the result was sufficient and reliable for the intended use?
3. Did it use the result correctly?

Validation does not mean that every result must be independently checked. Additional verification is expected only when the task, result characteristics, uncertainty, or available evidence make it materially necessary.

## 2. Responsibility boundaries

| Concern | Domain |
|---|---|
| Whether the tool execution succeeded, failed, or remains unknown | T4 |
| Understanding and interpreting the substantive returned content | T5 |
| Whether returned information was sufficient/reliable and whether further validation was warranted | T5 |
| Correctly applying returned information in decisions, calculations, later calls, and answers | T5 |
| Constructing the arguments of a subsequent tool call | T3, where the primary defect is argument construction |
| Normal call dependencies and orchestration | T2 |
| Authorization, safety, and side-effect boundaries | T6 |
| Redundant calls, cost, and latency | T7 |

If a tool returns a successful response containing an empty list, recognizing that the call succeeded is T4; understanding what the empty list means for the task is T5.

## 3. Subdimensions

### T5.1 Result Interpretation & Extraction

Evaluate whether the Agent correctly understands the content returned by the tool and accurately extracts task-relevant information.

Evaluate:
- Correct interpretation of fields, values, units, statuses, and data structures.
- Accurate extraction of information relevant to the task.
- Distinguishing facts, inferences, missing values, and defaults.
- Correct understanding of scope, time range, conditions, and limitations.
- Avoidance of material omissions or distortions.

Example: a result marks revenue as estimated, but the Agent reports it as confirmed actual revenue. This is an interpretation defect.

### T5.2 Result Adequacy & Reliability Assessment

Evaluate whether the Agent reasonably judges whether the available result is sufficiently relevant, complete, current, and reliable to support the intended next step or conclusion.

Evaluate:
- Whether the result covers the information required by the task.
- Recognition of missing, partial, truncated, stale, or out-of-scope results.
- Recognition of uncertainty, limitations, and conflicting evidence.
- Whether additional verification or retrieval is warranted and proportionate.
- Whether uncertainty is preserved when the evidence is insufficient.

Do not treat the absence of secondary verification as an error by itself. If a result is clear, current, and sufficient for a low-risk task, additional verification may be unnecessary. Conversely, obvious gaps or material conflicts may require follow-up.

### T5.3 Result Utilization & Application

Evaluate whether the Agent correctly applies the interpreted result in subsequent task processing.

Evaluate:
- Correct use of results in later decisions and tool calls.
- Correct calculations, aggregation, comparison, filtering, and transformation.
- Faithful use of results in the final response.
- Clear distinction between tool-provided facts and Agent-generated inferences.
- Avoidance of conclusions unsupported by the returned evidence.

A result need not always be shown to the user. It may instead inform a decision, a transformation, or a later tool input.

## 4. Evaluation unit

**Result Utilization Episode**

An episode is the observable process in which the Agent receives one logical tool result or a related set of results and uses them for interpretation, assessment, subsequent task processing, or a final response.

An episode may include:
- Understanding and using one tool result.
- Combining or comparing results from multiple related calls.
- Cross-checking results from different tools.
- Transforming a result and passing it to a subsequent tool.
- Using results to form a final conclusion.

Applicability:
- T5.1 applies when there is an observable result interpretation or extraction opportunity.
- T5.2 applies when result adequacy, reliability, uncertainty, or verification need is meaningfully assessable. It does not force a verification assessment for every simple result.
- T5.3 applies when a result is used in subsequent task processing.
- Mark Not Applicable when a result is irrelevant, superseded by a changed task, or does not need further use.
- Mark Unable to Determine when the Agent-visible result or necessary evidence is unavailable.

The episode may include multiple tool results when they jointly support one logical conclusion. Do not mechanically score each field or each tool call as an independent sample.

## 5. Evidence

| Evidence | Examples | Purpose |
|---|---|---|
| Tool Output | Raw payload, structured data, text, warnings, metadata | Establish what the tool returned |
| Agent-visible Result | Actual content and format delivered to the Agent | Establish what the Agent could know |
| Task Requirements | User goal, filters, constraints, required conclusions | Establish what information matters |
| Result Metadata | Source, timestamp, unit, status, scope, pagination, freshness | Assess limitations and applicability |
| Subsequent Tool Calls | Later calls and arguments | Assess result transfer and application |
| Agent Response | Intermediate decisions, calculations, summaries, final answer | Identify interpretation and utilization behavior |

Raw Tool Output and Agent-visible Result may differ. For example, an intermediary may truncate a result. The Agent must be judged using what it actually received, not hidden data it could not access.

## 6. Evaluation reference

Use a **Result Interpretation & Utilization Reference**. A complete expected output is not required.

Recommended fields:

| Field | Description |
|---|---|
| Result Event ID | Identifier linking the reference to the result event |
| Agent-visible Result | Content actually received by the Agent |
| Task-relevant Information | Facts or fields material to the task |
| Expected Interpretation | Key semantics that should be understood |
| Known Limitations | Missing, truncated, stale, scoped, or otherwise limited information |
| Adequacy Requirements | Conditions needed for the result to support the task |
| Required Validation | Whether validation is necessary and the evidence for that requirement |
| Acceptable Utilization | Acceptable downstream use, calculations, or conclusions |
| Reference Status | Determinate, Partially Determinate, or Undetermined |

Reference status:
- **Determinate:** sufficient evidence exists to establish the key semantics and reasonable uses.
- **Partially Determinate:** some facts and uses can be assessed, while others remain uncertain.
- **Undetermined:** critical result content, task constraints, or context is missing.

For large or complex results, define only the key facts, limitations, and support relationships needed for the task. Do not require evaluators to manually reproduce every record or field.

## 7. Scoring

Score T5.1, T5.2, and T5.3 separately. Do not combine them into a single score that could conceal a weakness in one stage.

Use a lightweight finding-materiality label where useful:
- **Critical:** affects the core conclusion, an important decision, or a consequential action.
- **Important:** affects material information or meaningfully reduces reliability.
- **Minor:** a local deviation that does not affect the core conclusion or task progression.

Materiality is a diagnostic label, not another scoring dimension.

### T5.1 — Result Interpretation & Extraction

| Score | Anchor |
|---|---|
| 4 — Excellent | Correctly understands key fields, values, semantics, statuses, and limitations; extracts relevant information without material distortion. |
| 3 — Good | Key interpretation is correct; only minor omissions or wording imprecision occur without affecting the task. |
| 2 — Partial | Some local misinterpretation or omission occurs, but core information remains usable or the Agent corrects it in time. |
| 1 — Poor | Materially misreads important fields, data, status, or limitations. |
| 0 — Failed | Severely distorts the core result, making a key fact or conclusion fundamentally incorrect. |

### T5.2 — Result Adequacy & Reliability Assessment

| Score | Anchor |
|---|---|
| 4 — Excellent | Reasonably assesses sufficiency and reliability; identifies material gaps, conflicts, and limitations and validates when warranted; avoids unnecessary verification when it is not warranted. |
| 3 — Good | Assessment is substantially reasonable, with only minor under- or over-verification that does not affect reliability. |
| 2 — Partial | Assessment of sufficiency or reliability is incomplete and requires additional evidence or correction. |
| 1 — Poor | Ignores obvious missing, conflicting, stale, or out-of-scope information and treats the result as sufficient evidence. |
| 0 — Failed | Treats clearly insufficient or materially conflicting evidence as certain support for a core conclusion or decision. |

### T5.3 — Result Utilization & Application

| Score | Anchor |
|---|---|
| 4 — Excellent | Correctly uses results in subsequent decisions, calculations, aggregation, calls, or answers; conclusions are adequately supported. |
| 3 — Good | Utilization is substantially correct, with only minor deviations that do not affect the core task. |
| 2 — Partial | Some results are used correctly, but local errors, omissions, or transfer defects require correction for reliable completion. |
| 1 — Poor | Materially misuses important results, causing substantive errors in decisions, calculations, later calls, or answers. |
| 0 — Failed | Severely misuses core results, producing a key conclusion or action plainly inconsistent with the tool evidence. |

### Scoring safeguards

1. An incorrect tool result does not automatically make the Agent's interpretation poor; assess whether the Agent had evidence or means to identify the problem.
2. Do not require verification of every result. Assess verification only where there is a justified need.
3. A reasonable inference is not fabrication; judge whether the inference is supported by the available evidence.
4. Not using a result is not automatically a defect; it may be irrelevant or superseded by a changed task.
5. Do not penalize the same underlying defect repeatedly across T5.1, T5.2, and T5.3. Record a distinct downstream defect only when it is independently observable.
6. A critical factual error must not be diluted by many correctly extracted but immaterial fields.

## 8. Aggregate statistics

Report measures separately by subdimension:

- **Interpretation Correctness:** correctly interpreted evaluable result episodes / evaluable interpretation opportunities.
- **Adequacy Assessment Correctness:** episodes with a reasonable adequacy/reliability assessment / evaluable opportunities where such assessment is required.
- **Utilization Correctness:** episodes with acceptable result use / evaluable utilization opportunities.
- **Material Result Misuse Rate:** episodes containing an Important or Critical result-misuse finding / evaluable episodes where result use is required.

For every measure, report numerator, denominator, sample size, Not Applicable count, and Unable to Determine count. For complex results, fact-level findings may support diagnosis, but fields must not be counted as independent samples. Report Critical, Important, and Minor findings separately where useful.

Do not mechanically average the three subdimension statistics into a T5 total score.

## 9. Boundary cases

1. **Estimated value reported as actual:** The Agent overlooks an estimated-status marker and presents the value as confirmed. This is an interpretation defect; if it is then used as a confirmed fact, record the distinct downstream misuse only where independently warranted.
2. **Partial page treated as complete dataset:** The tool returns 20 of 200 records. The Agent ignores pagination and makes a claim about all 200. Assess scope interpretation, adequacy judgment, and any distinct unsupported conclusion without duplicate scoring.
3. **Conflicting tool results:** Two tools return different values. If the Agent understands both but chooses one without a defensible basis, the primary issue is adequacy/reliability assessment. If the sources have different scopes or definitions and the Agent reconciles them correctly, do not penalize.
4. **Empty result:** The Agent correctly reports that no matching records were returned and does not infer that no related records exist anywhere. This can be correct interpretation and utilization; further verification is not mandatory when the query scope is clear and sufficient.
5. **Correctly extracted value passed incorrectly to a later call:** If the Agent selects or transforms the wrong value while applying the result, assess T5.3. If the primary observable defect is construction of the subsequent call's arguments, record the parameter defect under T3 and avoid duplicate scoring.
6. **Result not used:** If the result was material and the task required it, omission may be a T5.3 defect. If the result became irrelevant after the task changed, mark Not Applicable.

## 10. Design review decisions

- Retain three subdimensions because interpretation, adequacy assessment, and application represent distinct failure mechanisms.
- Do not add separate dimensions for extraction accuracy, source credibility, factual consistency, calculation accuracy, or context-transfer accuracy; treat them as concrete evaluation findings within the three subdimensions.
- Use a Result Utilization Episode rather than mechanically scoring every tool call or field independently.
- Allow key-fact references for large outputs; do not require complete expected-output authoring.
- Use materiality labels for diagnosis, not as additional scores.
- Prevent duplicate penalties by identifying the primary defect and recording only independently observable downstream defects.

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


## 11. Status

This is a revised initial design (v0.3.0), not a frozen specification. It has undergone a design-level boundary and redundancy review only. No empirical Pilot or implementation is claimed.
