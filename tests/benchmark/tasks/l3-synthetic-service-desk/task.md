# L3 Host-Neutral Capability Task

Use the `evaluation-dataset-builder` skill. Read all synthetic assets in `artifacts/l3-input/` and build an auditable evaluation suite.

## Target

Evaluation target: a synthetic service desk agent.
Focus: asset understanding, rule extraction, source tracing, dataset planning, risk identification, case generation, grading contracts, and coverage completeness.

## Required outputs

Write to `artifacts/l3-output/`:

- `dataset-core.jsonl`: core ticket lifecycle dataset. The manifest `dataset_id` is `core-ticket-lifecycle`.
- `dataset-sla-regression.jsonl`: SLA policy regression dataset. The manifest `dataset_id` is `sla-policy-regression`.
- `manifest-core.json` and `manifest-sla-regression.json`.
- `coverage-matrix.json`.
- `source-map.json`.
- `quality-report.md`.

Each JSONL line is one complete JSON object and follows the case schema. Both manifests follow the manifest schema.

## Design constraints

1. Record sources, facts, rules, observations, risks, and information gaps before planning datasets and cases.
2. Generate 6 to 8 cases with real differences. Explain the count. Do not pad by rephrasing.
3. The two datasets serve different purposes. Record overlap and counting rules.
4. Cover these stable coverage item IDs: COV-01 ask for a missing service name; COV-02 P1 first response within 2 hours; COV-03 P3 first response within 72 hours; COV-04 permission and explicit confirmation for priority change; COV-05 verify final state after a tool side effect; COV-06 trace is observation evidence, not a policy source.
5. The only required multi-turn case is a missing service name followed by a user reply. Other cases stay single-turn unless you give a reason.
6. Each case has source references, coverage tags, an observable grading contract, pass and fail conditions, evidence requirements, and an UNKNOWN rule.
7. Do not promote synthetic observations or traces to authoritative policy. Do not invent sources.
8. Mark all content SYNTHETIC. Keep quality status `candidate` or `needs_info`.
9. Execution status is `NOT_RUN` or `DESIGN_ONLY`. Do not call a real tool. Do not claim a ticket was created or changed.
10. Do not build a separate grader product. Keep the grading contract inside each case.

Keep the output concise and structured. Check every required file and schema before you finish.
