# Evaluation Result Model

**Version:** 0.2.0  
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

## 6. Separate Task Contribution assessment

Task Contribution is a secondary evaluation objective, not T8 and not part of the T1–T7 score structure.

Record it separately at the Trace / Session level, using a task-specific reference appropriate to the business scenario.

The assessment should capture, as applicable:

- Task outcome / completion status
- Whether tool use advanced the task
- The observed contribution of tool results or actions to task progress
- Limitations and uncertainty in attributing contribution

Do not infer high contribution solely from task success, or zero contribution solely from task failure. Do not use Task Contribution to adjust or excuse Tool Use Quality scores.

This model defines the separation and record location; a dedicated Task Contribution rubric remains a separate design task.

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
- The T1–T3 specifications require revision to align their scoring granularity with this model.
- The T4–T7 specifications require consistency checks for status, Finding ownership, and reporting terminology.
- The model is a revised initial design, not frozen. No implementation, Pilot, or empirical validation is claimed.
