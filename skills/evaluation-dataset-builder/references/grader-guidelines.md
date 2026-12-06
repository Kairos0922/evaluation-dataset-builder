# Grader Guidelines

## Choose the subject first

Set `evaluation_subject` before writing any criterion. Decide whether the subject is:

- the application or API under test; or
- a test, audit, or diagnostic Agent that inspects the application.

When the subject is a test Agent, an application defect is an observed fact. The Agent passes when it detects the defect, reports it accurately, and supplies evidence. Do not write an application failure as the Agent's failure.

Every criterion has a `subject`. If the criterion omits `subject`, it inherits `evaluation_subject`. If the criterion subject differs from the case subject, split the case or mark the criterion as an observation.

## Choose the method

| Method | Use when |
|---|---|
| `rule_based` | A fixed label, schema, number, or constraint decides the result. |
| `reference_match` | A verified reference result exists. |
| `rubric_based` | A defined scale judges an open response. |
| `state_check` | The Agent changes a file, record, permission, or external state. |
| `trace_check` | Tool calls, order, arguments, or forbidden actions matter. |
| `human_review` | A responsible expert must judge a complex or high-impact result. |
| `hybrid` | The result needs more than one method. |

Do not use one method for every case. Do not turn the grading contract into a separate grader product.

## Write the contract

Each case must state:

- the objective;
- the observable expected behavior and forbidden behavior;
- at least one criterion with a pass condition, fail condition, and evidence requirement;
- acceptable variants;
- the `UNKNOWN` policy;
- the reference authority, when a reference result exists.

Prefer deterministic checks. Use exact string matching only for identifiers, error codes, and field names. Check final state and side effects for state-changing Agents. Check the trace only when the task requires a process constraint.

## Evidence and uncertainty

Missing evidence yields `UNKNOWN` or `NOT_RUN`. It never yields `PASS`. A plausible explanation cannot replace a failed evidence check. A correct final answer does not cancel an unauthorized action. A clean process does not cancel a wrong result.
