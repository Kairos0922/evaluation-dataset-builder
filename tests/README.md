# Tests

## Scope

The tests cover offline contracts:

- skill package shape and references;
- English-only text and host neutrality;
- core JSON Schemas;
- delivery checks X0 to X13;
- executable harness readiness R0 to R6;
- trace isolation I1 to I5;
- dataset schema, count, version, and coverage;
- documentation links, budgets, counts, and generated blocks;
- no Python comments or docstrings;
- English-only code and JSON data.

The tests do not call a model or a production service.

## Run

```bash
python -m pip install -r .github/requirements-ci.txt
python scripts/validate_skill.py
python -m unittest discover -s tests -p "test_*.py" -v
```

## Layout

- `tests/test_*.py`: offline contract tests.
- `tests/fixtures/`: small regression fixtures.
- `tests/benchmark/`: benchmark schema, fixture, and service-desk sample.
- `tests/trigger-evals.json`: English positive and negative trigger cases.

## Limits

A passing test proves the checked property. It does not prove business correctness, source truth, construct validity, or real agent performance.
