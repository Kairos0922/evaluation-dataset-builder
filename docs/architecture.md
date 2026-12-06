# Architecture

## Purpose

The repository provides a host-neutral Agent Skill for evaluation dataset construction. The skill is a directory that a host can discover. The host supplies tools, permissions, and model access.

## Components

| Component | Role |
|---|---|
| `skills/evaluation-dataset-builder/` | Runtime skill: `SKILL.md`, references, schemas, quality standard. |
| `scripts/validate_skill.py` | Checks package shape, English-only text, references, schemas, and quality standard. |
| `scripts/check_deliverable.py` | Checks cross-file consistency and status honesty for one delivery. |
| `scripts/check_runnable.py` | Checks that an executable package passes readiness checks. |
| `scripts/check_execution_isolation.py` | Checks trace isolation and resource ownership. |
| `examples/` | A valid delivery package. |
| `datasets/` | Public synthetic datasets released with the repository. |
| `tests/` | Offline contract tests. |

## Runtime flow

1. The host reads the skill `name` and `description`.
2. The host loads `SKILL.md` when the task matches.
3. The agent reads only the references needed for the current stage.
4. The agent writes the delivery package.
5. The agent runs the validators and reports the results.
6. The host or user reviews the package.

The skill does not install itself, request permissions, or call a model.

## Data flow

```text
business material
  -> source register
  -> business model and coverage universe
  -> cases and grading contracts
  -> delivery checker
  -> optional executable harness
  -> quality report
```

Each step records its evidence. A later step cannot turn a missing source into a fact.

## Boundaries

- The core product covers dataset construction and quality assurance.
- The skill does not measure runtime quality by default.
- Host compatibility is not claimed.
- A schema pass is not a semantic proof.
- A design is not a run.

## Failure handling

A validator failure identifies the file and field. The validator names the missing dependency. A missing source or gold result produces `needs_info`, not a guessed value. An unexecuted check produces `NOT_CHECKED`; an unexecuted run produces `NOT_RUN`.

## Versioning

The skill package, the root `VERSION`, and the changelog share one version. A change to the package file set, schema contract, or output format is a breaking change before 1.0.0.
