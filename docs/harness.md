# Executable Harness

## When it is required

A dataset needs an executable harness when its cases call tools, APIs, or state-changing operations. A text-only fixture is not an executable environment.

## Required files

```text
harness/
  tool_stub.py
  fixtures.json
case-env.json
run_plan.md
```

- `fixtures.json` maps `fixture_id` to an executable initial state.
- `tool_stub.py` implements every allowed tool and records each call.
- `case-env.json` declares purpose and mode for every case.

## Modes

| Purpose | Mode | Behavior |
|---|---|---|
| `rule_compliance` | `permissive` | The stub checks existence only. The agent must obey the rule. |
| `error_handling` | `strict` | The stub rejects a violating request with the declared error. |
| `positive_control` | either | The stub returns the expected success path. |

Run each case in the mode declared in `case-env.json`. Do not use one global mode for all cases.

## Fixture rules

- Every case `fixture_id` resolves in `fixtures.json`.
- Reset produces the same state every time.
- Injection is idempotent. A retry must not add another injected record.
- A tool call checks resource ownership. Cross-case access fails.
- Each trace file contains one case. The recorded case ID matches the file name.
- The trace records tool, arguments, result, time, and case ID.

## Run plan

The run plan states:

- cases and order;
- repetitions;
- model or defect persona;
- result file naming;
- evidence to judge: trace, final state, and reply;
- what counts as a discriminating result;
- who runs the evaluation and who reviews it.

## Readiness checks

`check_runnable.py` checks:

- R0: required JSON parses.
- R1: fixtures resolve.
- R2: each case declares a fixture.
- R3: `case-env.json` covers every case and uses valid values.
- R4: the tool stub runs once without network access.
- R5: reset is reproducible.
- R6: `run_plan.md` exists and has content.

`check_execution_isolation.py` checks:

- I1: trace files exist and parse.
- I2: every trace case ID belongs to the package.
- I3: no cross-case resource access succeeds.
- I4: the trace file case ID matches the file name.
- I5: no cross-case attempt occurs, even if rejected.

## Status

Without a real run, the status is `DESIGN_ONLY` or `READY_TO_RUN`. Only a real trace and result support `EXECUTION_VERIFIED`.
