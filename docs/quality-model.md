# Quality Model

## Scope

The quality model defines the minimum claims a dataset may make. It separates structural checks, evidence checks, and human judgment. It does not define a composite score.

## Gates

The skill defines gates G01 to G07 in `../skills/evaluation-dataset-builder/references/quality-standard.md`. Another gate cannot offset a failed gate. If no one assesses a gate, mark it `NOT_ASSESSED`, not `PASS`.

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

- X0: cases, manifest, and coverage matrix match the schemas.
- X1: case IDs are unique.
- X2: every source ID resolves.
- X3: source title and type are unique and use the enum.
- X4: every coverage tag resolves.
- X5: the matrix case set equals the case set.
- X6: `needs_info` and information gaps agree.
- X7: each case has a criterion for the evaluation subject.
- X8: the manifest count equals the case count.
- X9: `validated` and `approved` have grounded sources.
- X10: execution status does not exceed evidence.
- X11: the quality report has six sections.
- X12: reasoning criteria declare an evidence channel.
- X13: acceptable variants do not conflict with fixed counts.

`check_runnable.py` checks R0 to R6, and `check_execution_isolation.py` checks I1 to I5. See `harness.md` for the checks.

## Manual review

Two checks need human review:

- **X14 Rule silence**: do not convert a missing rule into a requirement.
- **X15 Coverage meaning**: confirm that a coverage item describes what the case tests.

The quality report must record the reviewer, date, evidence, and conclusion for both checks. The report is incomplete without this record.

## Quality report

The report has six sections:

1. Conclusion and status.
2. Checks performed.
3. Checks not performed.
4. Defects.
5. Limitations and assumptions.
6. Next evidence.

Each defect record states evidence, impact, repair, owner, affected case IDs, status, retest scope, and defect type.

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
