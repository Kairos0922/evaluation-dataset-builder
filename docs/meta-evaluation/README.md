# Evaluation Agent Meta-Evaluation Specifications

This directory defines how to evaluate the quality of the **Evaluation Agent itself**. It is separate from the Evaluation Dataset Builder Skill implementation.

The Evaluation Agent evaluates business Agents using user-provided business dimensions and Rubrics. Meta-Evaluation tests whether those evaluations and subsequent diagnoses are accurate, evidence-grounded, and useful.

## Normative documents

- \`meta-evaluation-specification.md\` — quality model, core metrics, measurement rules, validity checks, and release principles.
- \`meta-evaluation-dataset-specification.md\` — test data, reference-answer construction, annotation, confidence states, splits, and leakage controls.
- \`meta-evaluation-execution-specification.md\` — run workflow, role boundaries, hidden-reference isolation, independent validation, and reporting.

The three documents are complementary: **what and how well to measure; what evidence to measure against; how to run and verify the measurement.** No fourth normative specification is required at this stage.

## Scope and evaluation sequence

The long-term quality model covers:

1. Individual Trace / Session evaluation.
2. Batch issue-pattern discovery and membership/separation.
3. Root-cause identification and evidence support.
4. Solution assessment, which is deferred until suitable implementation experiments exist.

The required workflow is individual-first: evaluate each selected Trace or complete Session independently, then analyze the resulting batch, then assess root causes. Batch impressions must not replace item-level evaluation. The user supplies business evaluation dimensions and Rubrics; the Evaluation Agent discovers issue patterns and candidate root causes rather than requiring the user to predefine them.

## Core metrics and staged validation

The current proposed core model contains seven metrics:

- A1 Scoring Accuracy
- A2 Issue Detection Quality
- A3 Evidence Quality
- B1 Issue Pattern Discovery Quality
- B2 Pattern Membership & Separation Quality
- C1 Root Cause Identification Quality
- C2 Root Cause Evidence Support

The first executable Pilot is limited to A1–A3. B1–B2 and C1–C2 follow in later phases. Solution metrics D1–D3 are deferred; D3 requires an actual repair experiment.

## Current operating constraints

The current team consists of the user, a tester, and an existing Code Agent. The Code Agent may assist with evidence extraction, candidate discovery, and consistency checks, but is not an independent expert and cannot approve its own suggestions as reference truth. Human-reviewed references must disclose who reviewed them and what evidence supports them. Unresolved cases remain uncertain rather than being forced into definitive labels.

## Status

These documents are **Draft for review** (ME-SPEC v0.4, ME-DATA v0.5, ME-EXEC v0.3), reflecting the current design decisions and available resources. The latest revisions clarify A3 Material Claim denominators, apply risk-based reference review, reduce metadata requirements for unscored Draft candidates, and preserve Provisional References as exploratory only. No Pilot execution, empirical metric validation, or Evaluation Agent quality-gate result is claimed.
