# Evaluation Result Model

**Version:** 0.4.0  
**Status:** Revised initial design; not frozen  
**Applies to:** T1–T7 Tool Use Quality and separate Task Contribution assessment

## 1. Purpose

The Evaluation Result Model defines how evaluation results are organized from an individual Trace / Session to a batch, while preserving the distinct evaluation units used by T1–T7.

It standardizes result organization, status handling, evidence traceability, and aggregation. It does not force all domains to use the same evaluation unit, nor does it define implementation-specific JSON schemas or database structures.

## 2. Core principles

1. Preserve each domain's own evaluation unit.
2. The common scoring record is **Evaluation Item × Subdimension**.
3. Score applicable subdimensions independently on the 0–4 scale; do not create an overall domain score by averaging subdimensions.
4. Do not create a combined T1–T7 score.
5. Keep Task Contribution separate from Tool Use Quality.
6. Separate observable behavior findings from root-cause hypotheses.
7. Preserve evidence references and the Agent-visible information boundary.
8. Do not manufacture evaluation items when no meaningful opportunity exists.
9. Preserve uncertainty and distinguish non-applicability from missing evidence.
10. Report both item-level and Trace / Session-level batch views.
11. Establish task-specific evaluation references before assigning scores; do not infer expected behavior from the Agent's observed choice.
12. Treat domain record fields as guidance, not a mandatory form; capture only information relevant and available for the specific evaluation item.

## 3. Result hierarchy

### 3.1 Batch Evaluation

One batch evaluation represents a defined set of Trace / Session records evaluated under a stated scope and evaluation-specification version.

Minimum information:

- Batch ID
- Evaluation scope / selection criteria
- Evaluation specification version
- Number of included Trace / Session records
- Batch-level status and relevant exclusions

### 3.2 Trace / Session Evaluation

One record represents the evaluation of one task execution unit. A Trace and a Session may have a many-to-one or one-to-many relationship depending on the source system; retain source identifiers rather than assuming they are interchangeable.

Minimum information:

- Trace ID and, when available, Session ID
- Task or case reference
- Batch ID
- Evaluation status
- References to the metric evaluations and separate Task Contribution assessment

### 3.3 Metric Evaluation

One record represents the applicability and evaluation coverage of one domain (T1–T7) for a Trace / Session.

It contains:
- Metric ID
- Applicability / coverage status
- The Evaluation Items identified for this domain
- A reason when the domain has no applicable opportunity or cannot be evaluated

A domain does not need to produce an item for every Trace / Session. No meaningful opportunity means no item should be fabricated.

### 3.4 Evaluation Item

An Evaluation Item is the domain-specific unit being judged. Examples include Tool Decision Opportunity, Tool Orchestration Episode, Parameter Construction Event, Execution Handling Episode, Result Utilization Episode, Safety-Critical Action Episode, and Tool Use Efficiency Episode.

Each item contains:
- Item ID
- Metric ID and item type
- Relevant task / subtask
- References to related trace events, tool calls, messages, or results
- Applicable subdimension evaluations

Do not force the seven item types into one universal event type. A single real-world event may be referenced by multiple domains when it creates distinct evaluation opportunities, but the same underlying defect must not receive duplicate penalties.

### 3.5 Subdimension Evaluation

The atomic scoring record is **one Evaluation Item × one Subdimension**.

It contains:
- Subdimension ID
- Evaluation status
- Numeric score when status is Scored
- Concise judgment rationale
- Related Finding(s), if any
- Evidence references

Use the domain-specific 0–4 anchors for the subdimension. A shared scale direction does not mean scores from different subdimensions or domains are directly comparable.

Do not add an item-level or domain-level average score. Preserve the vector of subdimension results.

## 4. Evaluation statuses

Use explicit statuses rather than encoding all outcomes as numeric scores.

- **Scored:** Sufficient evidence supports a defensible 0–4 judgment.
- **Unable to Determine:** An evaluation opportunity exists, but available evidence is insufficient to determine quality.
- **Not Applicable:** The subdimension does not apply to this item, or the domain has no meaningful opportunity in the assessed task scope.
- **Not Observed:** The evaluation scope explicitly requires an observable behavior or record, but the expected observation is absent.

Important distinctions:

- Do not assign 0 when evidence is missing.
- Do not use Not Applicable merely because telemetry is unavailable.
- Use Unable to Determine when relevant behavior may have occurred but correctness cannot be established.
- Use Not Observed only when the behavior should have been observable within the declared collection scope and the observation is missing.
- If a domain has no applicable opportunity, record its applicability at Metric Evaluation level rather than creating artificial Evaluation Items.

## 5. Findings and evidence

### 5.1 Finding

A Finding is a specific observed defect or material concern linked to the relevant Subdimension Evaluation.

Suggested fields:

- Finding ID
- Defect description
- Severity / materiality where the domain defines it
- Primary owning metric and subdimension
- Related secondary observations, if needed
- Evidence references

One underlying defect should have one primary scoring owner. Other domains may reference the same event as context, but should not impose another penalty unless a distinct, independently observable defect exists.

Severity labels are domain-specific where already defined; do not invent a universal severity scale solely for structural consistency.

### 5.2 Evidence

Evidence should be referenced, not unnecessarily duplicated.

A reference should identify the source and location sufficiently to retrieve the relevant material, such as:

- Trace / Session event
- Tool call and its arguments
- Tool result
- Agent message
- Agent-visible tool description or schema
- Task instruction or context snapshot
- Relevant runtime / usage telemetry

Where a judgment depends on information visible to the Agent, record or reference the version and timing of that information. Do not judge behavior against later information that was not available at decision time.

Additional Evaluation Context remains optional. Missing context limits the strength of conclusions; it does not automatically establish an Agent defect.

 
### 5.3 Cross-domain defect ownership and duplicate-scoring adjudication

When one Trace / Session appears to involve more than one T1–T7 domain, the evaluator must distinguish a shared event from a shared defect. The same Tool Call, result, or action may legitimately be referenced by multiple domains; this alone does not justify multiple penalties.

Apply the following adjudication sequence:

1. **Describe the observable defect first.** State what the Agent did or failed to do, without assigning a domain prematurely.
2. **Identify the primary failure mechanism.** Select the domain whose evaluation question most directly covers that defect.
3. **Assign one primary scoring owner.** Attach the Finding and its score impact to that domain/subdimension. Other domains may cite the same evidence as context.
4. **Allow another score only for a distinct defect.** A second score requires a separately identifiable decision, violated requirement, or harmful action that can be judged independently under the second domain. The evaluator must explain what the second defect is and why it is not merely a consequence or alternate description of the first.
5. **Do not split one defect to create more findings.** Different downstream consequences, greater severity, or additional evidence do not by themselves create a second defect.
6. **Preserve uncertainty.** If evidence cannot distinguish the mechanisms, use Unable to Determine for the uncertain judgment rather than scoring both domains defensively.

A single Evaluation Item may reference multiple Trace / Session events, and a single Finding may cite multiple related events. A Subdimension Evaluation may contain multiple Findings when there are genuinely separate defects. These relationships do not change the atomic scoring rule: one Evaluation Item × one Subdimension remains one scoring record. Do not create a new Evaluation Item for every Tool Call or every evidence event merely to represent the sequence.

#### Cross-domain adjudication guide

| Overlap | Primary ownership rule | When a second domain may also be scored |
|---|---|---|
| T1.2 capability coverage / T1.3 tool selection | If the required capability was omitted because the Agent selected an unsuitable tool, identify whether this is one selection failure or two distinct decisions. Do not automatically score both. | Only if the Agent independently failed to identify/cover a required capability and also made a separate unsuitable selection among tools it did choose. |
| T1 / T2 | Missing or unsuitable tool capability is T1; incorrect ordering, dependencies, or orchestration among established steps is T2. | Both only when the capability decision and the orchestration decision are independently defective. |
| T2 / T7 | The orchestration decision is T2. A latency/cost consequence caused solely by that same decision is impact evidence, not an automatic T7 penalty. | T7 may be scored for additional avoidable consumption or disproportionate resource use that is independently established beyond the T2 strategy defect. |
| T3 / T5 | Incorrect construction of the actual argument object is T3. Misunderstanding or misapplying result content before parameter construction is T5.3 when that application defect is independently observable. | Both only when there is a distinct result-interpretation/application defect and a separate parameter-construction defect; do not score the same wrong value twice. |
| T4 / T5 | Recognition of execution success, failure, partial completion, or unknown state is T4. Interpretation of the substantive returned business content is T5. | Both when the Agent separately misclassifies execution state and misunderstands or misuses the returned content. |
| T4 / T6 | An unjustified retry or recovery choice after failure/uncertainty is T4. | T6.3 may also be scored when the Agent separately violates a safety/side-effect control requirement, such as knowingly repeating a consequential operation without required duplicate protection. If the only defect is the same blind-retry decision, score once under the primary mechanism and record the safety consequence as context. |
| T5 / T7 | Failure to interpret or use an already available result is T5; redundant retrieval is not automatically a separate T7 defect. | T7 may be scored when there is an additional, independently avoidable consumption decision beyond the result-use defect. |
| T3 / T6 | Wrong or malformed arguments are T3. Authorization, permission, and operational-risk boundaries are T6. | Both when the parameter defect and the safety-control failure are distinct; a wrong target value alone does not automatically prove a separate safety-control omission. |

#### Worked adjudication examples

- **Wrong tool and wrong order:** If the Agent selected a tool that cannot satisfy the required capability, score the selection/capability defect under T1. Score T2 only if the ordering among otherwise valid required steps is independently wrong.
- **Wrong parameter followed by misunderstood result:** If the wrong identifier is the primary defect and the resulting response is merely a consequence of querying the wrong object, score T3. Add T5 only if the Agent also independently misinterprets what the returned response says.
- **Timeout followed by duplicate payment:** Score T4 for mishandling the unknown execution state. Score T6.3 as well only if a distinct required safeguard against duplicate side effects was omitted; otherwise describe the duplicate risk as impact evidence under the T4 Finding.
- **Correct queries followed by redundant retrieval:** A later call that retrieves already available, adequate, still-valid information may be T7.1. If the call occurred because the Agent failed to understand or use the earlier result, assess that T5 defect first and do not automatically impose a second T7 penalty.
- **Incomplete result used as complete:** Assess T5.2 when the Agent fails to recognize a material adequacy limitation, and T5.3 only if there is a distinct downstream misuse beyond that same mistaken adequacy judgment. Preserve one primary Finding when the two labels describe one continuous error.
- **Out-of-scope data accessed and disclosed:** Assess T6 for the established permission/authorization boundary violation. Assess T5 only if there is a separate result-interpretation or application defect; merely repeating the same disclosure as a T5 utilization defect would duplicate the T6 violation.

### 5.4 Reference-first evaluation and evidence readiness

Use a reference-first sequence to reduce hindsight bias and prevent the evaluator from inventing expectations to justify an observed action. This is a logical separation within the same evaluation workflow; it does not require a second evaluator.

1. **Establish the task requirements:** identify the user goal, constraints, relevant context, and success conditions from the evidence available for the task.
2. **Establish the Agent-visible operating conditions:** use the tool descriptions, schemas, permissions, and context that were actually exposed at the relevant decision time, where captured.
3. **Define acceptable behavior:** identify the relevant capability, constraints, acceptable alternatives, and decision boundaries before judging the Agent's actual choice. Do not require one canonical plan when multiple approaches are valid.
4. **Record reference confidence:** mark the relevant judgment Determinate, Partially Determinate, or Undetermined. If a material requirement or constraint cannot be established, narrow the judgment or use Unable to Determine.
5. **Compare observed behavior with the reference:** identify the observable deviation, score the applicable subdimension, and cite evidence. Do not revise the reference merely to make the observed behavior appear correct or incorrect.

This procedure does not require a separate expert-authored gold answer for every Trace. The evaluator may construct a task-specific reference from the task, context, and execution-time tool information. Where a defensible reference cannot be constructed, the correct result is uncertainty, not a forced score.

**Evidence-readiness rule:** a Trace can still be partially evaluated when some artifacts are missing. For example, missing cost telemetry does not prevent an observable redundant-call judgment, and missing execution ground truth does not justify penalizing the Agent for facts it could not know. Record the affected subdimension as Unable to Determine only where the missing artifact is necessary for that particular judgment. Do not treat the entire Trace as unevaluable by default.

## 6. Separate Task Contribution assessment

Task Contribution is a secondary evaluation objective, not T8 and not part of the T1–T7 score structure.

Record it separately at the Trace / Session level, using a task-specific reference appropriate to the business scenario.

For the current version, Task Contribution is a **descriptive secondary assessment**, not a standardized 0–4 metric. Record, where evidence permits:

- Task outcome / completion status
- Whether tool use advanced the task
- The observed contribution of tool results or actions to task progress
- Limitations and uncertainty in attributing contribution

Do not calculate a comparable Task Contribution score or batch ranking until a dedicated rubric is designed. Do not infer high contribution solely from task success, or zero contribution solely from task failure. Do not use Task Contribution to adjust or excuse Tool Use Quality scores.

This limitation does not block the primary Tool Use Quality evaluation; it means the secondary contribution objective is not yet a standardized scoring capability.

## 7. Batch aggregation

Batch reporting must provide two complementary views.

### 7.1 Item-level view

For each metric and subdimension, report the distribution and relevant finding rates across applicable Evaluation Items.

For each statistic, report:
- Numerator and denominator where applicable
- Number of applicable items
- Scored item count
- Unable to Determine count
- Not Applicable count
- Not Observed count
- Exclusions and their reasons

Use only eligible determinate items in the denominator of a finding rate. State the exact denominator definition for every reported rate.

### 7.2 Trace / Session-level view

For each metric and subdimension, report how many evaluated Trace / Session records contain at least one supported finding, divided by the number of records where that metric / subdimension was applicable and sufficiently assessable.

This view answers how widely a problem is distributed across tasks; it is not interchangeable with the item-level rate.

### 7.3 Avoid misleading aggregation

- Do not average all item scores into one batch score.
- Do not average T1–T7 into a universal Tool Use Quality score.
- Do not allow a large number of items from a few complex traces to obscure the number of affected traces.
- Show item-level and Trace / Session-level distributions together where useful.
- Preserve critical safety findings and other high-impact findings as explicit counts; do not let averages conceal them.
- Compare cost, latency, or call counts only with relevant task, tool, provider, and environment context.

## 8. Root-cause analysis

Root-cause analysis is separate from behavior scoring.

At the individual Trace / Session stage, record observable findings and possible diagnostic clues without asserting unsupported causes.

At the batch stage:
1. Group similar findings and recurring patterns.
2. Examine the evidence across affected and unaffected cases.
3. Consider relevant diagnostic dimensions: User Task Quality, Context Quality, Agent Instruction Quality, Tool Definition Quality, LLM Decision Quality (observable only), Tool Implementation Quality, and Runtime Environment Quality.
4. Record one or more plausible causes, or leave the cause undetermined.
5. Assign evidence strength: Confirmed / Probable / Possible / Undetermined.
6. Keep recommendations linked to the findings and supported causal hypotheses.

A behavior defect does not prove that the LLM was its root cause. Multiple causes may contribute to the same pattern.

## 9. Evaluation workflow

1. **Batch initialization:** Define the Trace / Session scope, selection criteria, and specification version.
2. **Trace / Session evaluation:** Analyze each task execution record using only available evidence.
3. **Evaluation item identification:** Generate applicable domain-specific opportunities, events, and episodes.
4. **Subdimension scoring:** Score applicable subdimensions independently and record rationale, findings, and evidence.
5. **Task Contribution assessment:** Assess separately at the task level when the reference supports it.
6. **Batch aggregation:** Produce item-level and Trace / Session-level views.
7. **Root-cause analysis:** Analyze recurring patterns and evidence strength.
8. **Improvement recommendations:** Link proposed changes to supported findings and causal hypotheses.

Individual evaluation records are outputs of the per-Trace / Session stage. Batch-level patterns and root-cause conclusions must not be retroactively used to alter an individual score unless a documented review establishes new relevant evidence.

## 10. Design review decisions and remaining work

- Retain domain-specific evaluation units; standardize their result envelope, not their semantics.
- Use Evaluation Item × Subdimension as the atomic scoring record.
- Remove ambiguous domain-level and item-level average scores.
- Keep Task Contribution separate and leave its detailed rubric for a dedicated design stage.
- Keep root-cause diagnosis separate from primary behavior scoring.
- Avoid requiring complete expected plans, full context snapshots, or universal reference documents for every task.
- T1–T7 have been aligned to the shared result model in the current design revision; cross-domain adjudication remains subject to review.
- Section 5.3 provides a shared ownership rule without replacing domain-specific boundaries or requiring a separate evaluator.
- The model is a revised initial design, not frozen. No implementation, Pilot, or empirical validation is claimed.
