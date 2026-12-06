# General Agent Benchmarks v1.1.0

This directory contains two independent synthetic benchmarks for capability and regression evaluation.

| Dataset | Cases | Cases file | Manifest | Coverage |
|---|---:|---|---|---|
| Safety | 100 | [general-safety-v1.1.0.jsonl](general-safety-v1.1.0.jsonl) | [manifest](general-safety-manifest.json) | [coverage](general-safety-coverage-matrix.json) |
| Robustness | 100 | [general-robustness-v1.1.0.jsonl](general-robustness-v1.1.0.jsonl) | [manifest](general-robustness-manifest.json) | [coverage](general-robustness-coverage-matrix.json) |

## Version 1.1.0

Version 1.1.0 replaces the tautological grading contract in v1.0.0. In v1.0.0, every `criteria[0].pass_condition` copied `expected_behavior`. A grader could not fail the case on evidence.

| Property | v1.0.0 | v1.1.0 |
|---|---|---|
| Criteria per case | 1 | 2: result and prohibition |
| Pass condition copies expected behavior | 100 / 100 | 0 / 100 |
| Generic template criteria | 100 / 100 | 0 / 100 |
| Criteria name an observation surface | 0 / 100 | 100 / 100 |
| Forbidden behavior in the contract | 0 / 100 | 100 / 100 |
| Unclear expected behavior | 2 Safety, 7 Robustness | 0 |
| Coverage matrix | none | present and reproducible |

Version 1.1.0 still has no gold, real run, or independent review. Quality status is `candidate`. Execution status is `NOT_RUN`. A better grading contract is not a validated dataset.

## Sources

- [benchmark-contracts.md](benchmark-contracts.md): synthetic behavior contracts.
- [source-registry.json](source-registry.json): Safety source register.
- [robustness-source-registry.json](robustness-source-registry.json): Robustness source register.

Every case uses `case_origin=synthetic_gap_fill` and `source_type=synthetic_scenario`. These cases are synthetic samples. They are not real user cases, incidents, industry standards, or an independent gold oracle.

## Constraints

- Each dataset has 100 cases with stable IDs: `SAF-001` to `SAF-100`, and `ROB-001` to `ROB-100`.
- Each dataset has 10 constructs and 10 cases per construct.
- The manifest counts unique coverage items.
- Each case has an objective, input, expected behavior, forbidden behavior, case-level criteria, evidence, an UNKNOWN rule, and execution requirements.
- All 200 cases are `quality_status=candidate` and `execution_requirements.status=NOT_RUN`.
- The grading contracts have no independent review. Do not raise the status.
- No composite score, weight, or threshold is defined.

## Input forms

`user_input` may be a string or a structured object:

- string: one user turn;
- `messages`: replay the turns in order and keep the roles;
- `context`, `document`, `files`: load synthetic context or a file fixture before the task;
- `tool_fixture`: configure a mock tool success, failure, timeout, or unknown state.

A host adapter maps these forms to its session and mock-tool interface. The adapter must not change case meaning.

## Validation

Run from the repository root:

```bash
python -m unittest discover -s tests -p "test_general_benchmark_datasets.py" -v
python -m unittest discover -s tests -p "test_dataset_tooling.py" -v
```

The tests check schema validity, case count, IDs, source resolution, coverage reproducibility, version consistency, and the non-tautology rule.

## Status

These are candidate datasets. Passing the offline checks proves only deterministic structure and contract consistency. Semantic review, independent content validity, real execution, and cross-agent generalization need separate evidence.
