# Quality Model

## Scope

The quality model defines the minimum claims a dataset may make. It separates structural checks, evidence checks, and human judgment. It does not define a composite score.

## Gates

| Gate | Question | Evidence | Check |
|---|---|---|---|
| G01 Source provenance | Does every source have identity, version, scope, and locator? | Source map and quoted text | X2, X3 |
| G02 Construct alignment | Does each case measure the stated objective? | Objective and criterion review | X7, manual |
| G03 Task solvability | Can the case run with the stated inputs and permissions? | Preconditions and harness readiness | R1 to R6 |
| G04 Ground truth validity | Is the expected result backed by a verified source? | Gold, oracle, or expert record | X9, manual |
| G05 Rubric validity | Are subject, pass, fail, and evidence consistent? | Grading contract review | X7, X13 |
| G06 Safety and authorization | Are isolation, side effects, and cleanup defined? | Execution requirements | Manual |
| G07 Integrity and leakage | Does the case avoid answer and cross-case leakage? | Isolation check | I1 to I5 |

A failed gate cannot be offset by another gate. A gate that was not assessed is `NOT_ASSESSED`, not `PASS`.

## Evidence levels

1. Approved policy or business rule.
2. Current product, system, or API documentation.
3. Confirmed expert process.
4. Verified historical evaluation.
5. Incident or user report. It proves a report exists, not the correct result.
6. Trace or log. It shows what happened, not what should happen.
7. Inference or synthetic assumption.

Only levels 1 to 3 can support a high-confidence gold result. A trace or incident can identify a risk, but it cannot define the correct rule alone.

## Status model

Quality status:

- `candidate`: generated, checks incomplete.
- `validated`: applicable checks passed, with a review record.
- `approved`: all gates passed, with a formal approval.
- `needs_info`: evidence missing or sources conflict.
- `rejected`: invalid, unsafe, untestable, or not repairable.

Execution status:

- `DESIGN_ONLY`: design only.
- `READY_TO_RUN`: harness and environment passed readiness checks.
- `EXECUTION_VERIFIED`: a real run produced a trace and result.
- `NOT_RUN`: no real run.

`approved` does not imply `EXECUTION_VERIFIED`. A schema pass does not imply semantic validity.

## Checks

`check_deliverable.py` checks X0 to X13:

- schema validity;
- stable case IDs;
- source resolution and identity;
- coverage tag resolution;
- coverage set equality;
- `needs_info` and information gaps;
- criterion subject;
- manifest count;
- status not above evidence;
- execution status not above evidence;
- quality report sections;
- trace evidence for reasoning claims;
- acceptable variants against fixed quantities.

`check_runnable.py` checks R0 to R6:

- JSON parse;
- fixture coverage;
- case environment coverage;
- tool stub dry run;
- reset reproducibility;
- run plan presence.

`check_execution_isolation.py` checks I1 to I5:

- resource ownership;
- case ID and file agreement;
- unknown case IDs;
- trace presence;
- cross-case resource access.

## Manual review

Two checks need human review:

- **X14 Rule silence**: do not convert a missing rule into a requirement.
- **X15 Coverage meaning**: confirm that a coverage item describes what the case tests.

The quality report must record the reviewer, date, evidence, and conclusion for both checks. A report without this record is incomplete.

## Quality report

The report has six sections:

1. Conclusion and status.
2. Checks performed.
3. Checks not performed.
4. Defects.
5. Limitations and assumptions.
6. Next evidence.

Each defect record states evidence, impact, repair, owner, affected case IDs, and status.

## Composite score

The project defines no composite score. Weights and thresholds are null. A future model requires:

- a defined construct;
- independent content validity;
- inter-rater reliability;
- controlled defect injection;
- an external criterion;
- a frozen validation set;
- sensitivity analysis;
- a report schema.

Without those, report gates and evidence separately.

## Limits

The model checks structure and evidence status. It cannot prove source truth, construct validity, task solvability, or agent performance. Those claims need independent evidence.
