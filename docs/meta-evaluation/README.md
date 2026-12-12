# Evaluation Agent Meta-Evaluation Specifications

This directory contains the normative specifications for evaluating the quality of the Evaluation Agent itself.

These documents are maintained separately from the dataset-builder Skill implementation. The Skill remains responsible for building and validating evaluation datasets; this specification set defines how the Evaluation Agent's evaluation quality is measured.

## Documents

- `meta-evaluation-specification.md` — quality dimensions, metric definitions, measurement protocols, scoring rubrics, and release gates.
- `meta-evaluation-dataset-specification.md` — dataset composition, sampling, ground-truth annotation, splits, and leakage controls.
- `meta-evaluation-execution-specification.md` — run configuration, evaluation workflow, ground-truth isolation, independent validation, and reporting.

## Scope

The Evaluation Agent is assessed across:

1. Individual Evaluation Quality
2. Batch Diagnosis Quality
3. Root Cause Analysis Quality
4. Solution Quality

The specifications cover both Trace-level and Session-level evaluation, followed by batch-level diagnosis and solution validation.

## Status

This directory is the dedicated home for the specification set. Documents are added and versioned independently; a listed document is not considered approved until its contents are present and reviewed.
