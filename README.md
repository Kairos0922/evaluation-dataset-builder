# Evaluation Dataset Builder

A host-neutral Agent Skill for building, reviewing, and repairing evaluation datasets.

The skill helps an agent turn business material into a structured dataset with:

- a source register and evidence trail;
- a business model and coverage matrix;
- test cases with grading contracts;
- an executable harness when the cases need execution;
- a six-section quality report.

## Skill package layout

```text
skills/evaluation-dataset-builder/
  SKILL.md
  references/
```

The repository also contains `scripts/`, `docs/`, `datasets/`, `tests/`, and `examples/`.

The skill follows the Agent Skills directory format. It contains no host-specific installer, permission model, or runtime.

## Install

Copy the skill directory into the location your host scans for Agent Skills:

```bash
cp -R skills/evaluation-dataset-builder <your-skill-directory>/
```

Keep `SKILL.md` and `references/` together. Do not copy only `SKILL.md`.

The host decides whether it discovers, loads, and executes the skill. This repository does not certify any host.

## Quick start

Give the agent a task like this:

> Use the evaluation-dataset-builder skill. Build a 20-case dataset for a refund API. Use the supplied policy, API documentation, and incident report. Mark missing evidence. Include a grading contract, coverage matrix, source map, quality report, and executable harness.

The agent should ask for missing scope, evidence, permissions, and execution conditions. It should not invent them.

## Outputs

A delivery package normally contains:

- `cases.jsonl`
- `manifest.json`
- `source-map.json`
- `coverage-matrix.json`
- `quality-report.md`
- `assumptions.md` and `change-log.md` when needed
- `harness/tool_stub.py`, `harness/fixtures.json`, `case-env.json`, and `run_plan.md` when execution is required

## Validate

Use Python 3.10 or later. Install the two validation dependencies:

```bash
python -m pip install pyyaml jsonschema
```

Run the package validator:

```bash
python scripts/validate_skill.py
```

Run the delivery checker on the example:

```bash
python scripts/check_deliverable.py \
  --cases examples/cloud-quota-admin/cases.jsonl \
  --manifest examples/cloud-quota-admin/manifest.json \
  --source-map examples/cloud-quota-admin/source-map.json \
  --coverage-matrix examples/cloud-quota-admin/coverage-matrix.json \
  --quality-report examples/cloud-quota-admin/quality-report.md
```

Run the documentation and code-style checks:

```bash
python scripts/check_docs.py --strict
python scripts/check_code_style.py
```

Run the offline tests:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

## Quality limits

The validator checks structure, cross-file consistency, and evidence status. It does not prove business correctness, source truth, construct validity, or agent performance.

The repository defines no validated composite score, weight, or pass threshold. Report gates and evidence separately.

## Design

See [docs/architecture.md](docs/architecture.md), [docs/quality-model.md](docs/quality-model.md), and [docs/harness.md](docs/harness.md). See [docs/future-plan.md](docs/future-plan.md) for deferred work.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
