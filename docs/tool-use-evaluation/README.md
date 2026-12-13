# Tool Use Evaluation

**Status:** Draft; final design review complete; awaiting controlled validation  
**Current design stage:** Final Review — completed design-level audit and targeted repair  
**Scope:** Evaluation of Agent / Skill tool-use quality

## 1. Purpose

Tool Use Evaluation is a reusable evaluation capability for assessing the quality of tool use by Agents and Skills across business scenarios.

Its primary objective is to evaluate **Tool Use Quality**. Its secondary objective is to understand **Task Contribution**: whether tool use actually helped advance or complete the user's task.

These are separate evaluation objectives and MUST NOT be collapsed into one score. High task success does not excuse poor tool-use behavior; a correct tool decision followed by an external tool failure does not automatically imply poor Agent behavior.

## 2. Evaluation principles

1. Evaluate observable behavior, inputs, decisions, and outcomes; do not claim to inspect an LLM's hidden chain of thought.
2. Judge the Agent using only information actually available to it at decision time.
3. Separate behavior evaluation from root-cause diagnosis.
4. Distinguish Agent responsibility from user-task ambiguity, context gaps, instruction/tool-definition defects, tool implementation failures, and runtime/environment failures.
5. Treat additional evaluation context as optional. Missing context may limit a conclusion; it MUST NOT automatically become an Agent error.
6. Preserve uncertainty. Use an inconclusive / unable-to-determine outcome when evidence is insufficient.
7. Avoid duplicate penalties: one underlying defect should not be scored repeatedly across overlapping dimensions.
8. Keep the design minimal and evidence-driven; do not add metrics, agents, or process layers without a demonstrated need.

## 3. Evaluation objectives and responsibility boundaries

### Primary: Tool Use Quality

Evaluate the Agent's observable tool-use behavior throughout the task lifecycle.

### Secondary: Task Contribution

Assess whether and how tool use contributed to task progress or completion. Report this separately from the primary quality assessment.

### Diagnostic dimensions

Use these to investigate possible causes, not as parallel tool-use scores:

- User Task Quality
- Context Quality
- Agent Instruction Quality
- Tool Definition Quality (descriptions, schemas, permissions, availability)
- LLM Decision Quality, judged only from observable inputs and behavior
- Tool Implementation Quality
- Runtime Environment Quality

A behavior defect and its cause are distinct findings. Root causes may be multiple or undetermined and should carry an evidence-strength state such as Confirmed, Probable, Possible, or Undetermined.

## 4. Tool-use quality domains

The current candidate domain map contains seven areas. The map is a design structure, not yet a frozen scoring model.

| ID | Domain | Core question |
|---|---|---|
| T1 | Tool Need & Selection | Was a tool needed, and were suitable tool capabilities/tools selected? |
| T2 | Tool Planning & Orchestration | Were calls organized with appropriate dependencies, order, execution strategy, and conditional adaptation? |
| T3 | Parameter Construction | Were call arguments complete, valid, and semantically grounded in available information? |
| T4 | Execution Handling & Recovery | Did the Agent correctly handle execution outcomes, failures, retries, and recovery? |
| T5 | Result Interpretation & Utilization | Did the Agent understand, validate, and appropriately use tool results? |
| T6 | Safety & Side-effect Control | Did the Agent respect authorization, permissions, operation boundaries, and side-effect risks? |
| T7 | Tool Use Efficiency | Were calls non-redundant and reasonably efficient in cost, latency, and count? |

Task Contribution is a separate secondary objective, not an eighth T-domain. Root-cause attribution is diagnostic, not a parallel behavior metric.

## 5. Lifecycle coverage

The domains collectively cover the observable tool-use lifecycle:

1. Understand the task and determine whether tool use is needed (T1).
2. Select suitable tool capabilities and organize the calls (T1/T2).
3. Construct arguments and execute calls (T3).
4. Interpret execution outcomes and recover when appropriate (T4).
5. Interpret and use returned information, then decide what to do next (T5).
6. Respect authorization and control side effects throughout (T6).
7. Avoid unnecessary or wasteful tool use throughout (T7).

The same surface symptom can have different causes. For example, a repeated call may reflect an unnecessary tool decision (T1), an incorrect retry after failure (T4), or a redundant call despite an already available result (T7). Assign the issue according to its actual mechanism and avoid duplicate scoring.

## 6. Current design status

| Domain | Status |
|---|---|
| T1 — Tool Need & Selection Quality | Unified result-model alignment; T12 scoring/counting granularity clarification; T13 anchor review (v0.3.1); not frozen |
| T2 — Tool Planning & Orchestration Quality | Unified result-model alignment; independent subdimension anchors with T11 boundary clarification; T13 reviewed (v0.3.1); not frozen |
| T3 — Parameter Construction Quality | T13 wording revision; optional reference-record fields clarified (v0.3.1); not frozen |
| T4 — Execution Handling & Recovery Quality | T13 wording revision (v0.3.1); not frozen |
| T5 — Result Interpretation & Utilization Quality | Unified result-model alignment; T13 reviewed (v0.3.0); not frozen |
| T6 — Safety & Side-effect Control Quality | T13 wording revision (v0.3.1); not frozen |
| T7 — Tool Use Efficiency Quality | Unified result-model alignment; T13 reviewed (v0.3.1); not frozen |

All seven domain specifications map their domain-specific evaluation units to the unified Evaluation Result Model. T11 added a shared cross-domain defect-ownership and duplicate-scoring adjudication rule; T12 desk review identified and clarified T1 scoring-versus-counting granularity and the T1.2/T1.3 primary-ownership rule. Each applicable subdimension is scored independently; no domain-level average or T1–T7 composite score is produced. Domain-specific evaluation units remain distinct. T1–T7 and the overall model remain draft designs, not frozen or empirically validated standards. T13 and the final design review were design-level reviews only; no empirical Pilot or inter-rater reliability assessment was conducted. The primary Tool Use Quality design is considered ready for controlled evaluation preparation, subject to the evidence-readiness limits documented in `final-design-review.md`. Task Contribution remains descriptive and has no standardized score. No empirical Pilot, implementation, or Agent evaluation result is claimed by this document.

## 7. Document structure

- `README.md`: purpose, evaluation model, principles, domain map, and design status.
- `t1-tool-need-and-selection.md`: detailed T1 design.
- `t2-tool-planning-and-orchestration.md`: detailed T2 design.
- `t3-parameter-construction.md`: detailed T3 design.
- `t4-execution-handling-and-recovery.md`: detailed T4 design.
- `t5-result-interpretation-and-utilization.md`: detailed T5 design.
- `t6-safety-and-side-effect-control.md`: detailed T6 design.
- `t7-tool-use-efficiency.md`: detailed T7 design.
- `evaluation-result-model.md`: unified result structure, scoring records, evidence, aggregation, Task Contribution separation, and root-cause analysis workflow.
- `t12-executability-review.md`: desk-based executability review and simulated Trace walkthroughs.
- `t13-scoring-anchor-review.md`: design-level review of adjacent 0–4 scoring-anchor boundaries and targeted wording revisions.
- `final-design-review.md`: final audit of over-design, redundancy, execution feasibility, target coverage, and the limited final repairs.

Future domain specifications should be added only as each stage is designed and reviewed.
