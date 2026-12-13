# Evaluation Agent Meta-Evaluation

This directory defines how to evaluate the quality of the **Evaluation Agent itself**. It does not evaluate the business Agent directly and is separate from the Evaluation Dataset Builder Skill implementation.

## The question this work answers

Can the Evaluation Agent reliably:
1. Evaluate an individual Trace or complete Session.
2. Diagnose recurring issue patterns across a batch.
3. Identify root causes with evidence appropriate to the strength of its claims?

The required workflow is individual-first: complete item-level evaluations before batch diagnosis, then investigate root causes. Users provide business dimensions and Rubrics; the Evaluation Agent discovers issue patterns and candidate causes.

## Scope and current phase

The long-term capability model has seven metrics:

| Capability | Metrics |
|---|---|
| Individual evaluation | A1 Scoring Accuracy; A2 Issue Detection Quality; A3 Evidence Quality |
| Batch diagnosis | B1 Issue Pattern Discovery Quality; B2 Pattern Membership & Separation Quality |
| Root-cause analysis | C1 Root Cause Identification Quality; C2 Root Cause Evidence Support |

**The current phase is limited to A1–A3.** B1–B2 and C1–C2 are later phases, not current acceptance requirements. Solution assessment (D1–D3) is deferred; D3 requires an implemented repair and a defensible experiment.

## The three specifications

- `meta-evaluation-specification.md`: defines the capabilities and metrics to assess, and how results are interpreted.
- `meta-evaluation-dataset-specification.md`: defines the source data and independent reference judgments used in assessment.
- `meta-evaluation-execution-specification.md`: defines how to run and validate an assessment.

These documents are complementary. No separate Meta-Evaluator Agent or fourth normative specification is required.

## Operating constraints

The process must be executable by the user, one tester, and the existing Code Agent. The Code Agent may assist with extraction and mechanical checks, but is not an independent expert and cannot approve its own suggestions as reference truth. Human judgments must be traceable to source evidence; unresolved cases remain uncertain.

## Scope-frozen decisions

- Evaluate the Evaluation Agent, not the business Agent.
- Keep the seven-metric model as the long-term capability map; execute Phase 1 (A1–A3) first.
- Use independent references, deterministic checks, and risk-based human review.
- Treat Trace/Session and the business Rubric as the basic inputs; additional Evaluation Context is optional and must be recorded only when actually supplied.
- Judge conclusions against the information available to the Evaluation Agent; missing optional context alone does not invalidate a run.
- Keep Agent quality separate from measurement validity and execution reliability.
- Keep Critical Error Gates separate from metric averages.
- Do not add metrics, agents, infrastructure, or process layers unless a demonstrated Pilot gap requires them.

**Status:** Scope-frozen for Phase 1 Pilot design (ME-SPEC v0.7, ME-DATA v0.8, ME-EXEC v0.6). This is a design freeze, not an empirical validation result. No Pilot execution, threshold calibration, or Evaluation Agent pass/fail result is claimed.
