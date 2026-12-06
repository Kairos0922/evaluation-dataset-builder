# Benchmark Test Facility

## Layout

```text
tests/benchmark/
  fixtures/refund-valid.json
  schemas/
  tasks/l3-synthetic-service-desk/
  validate_benchmark.py
  validate_l3_output.py
```

## Checks

`validate_benchmark.py` checks a benchmark run against its task, fixtures, Gold, and coverage. `validate_l3_output.py` checks a service-desk dataset output against the core case and manifest schemas.

The service-desk sample provides policy, capability, tool contract, observations, and a task brief. It is a fixture, not a real business case.

## Run

```bash
python tests/benchmark/validate_benchmark.py tests/benchmark/fixtures/refund-valid.json --strict
python -m unittest discover -s tests/benchmark -p "test_*.py" -v
```

## Limits

The fixture proves the validation path works. It does not prove a real benchmark run or measurement validity.
