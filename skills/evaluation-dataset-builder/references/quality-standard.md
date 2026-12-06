# Quality Standard

This standard defines the minimum quality claims for a dataset. It does not define a composite score.

## Quality gates

| Gate | Requirement | Evidence |
|---|---|---|
| G01 Source provenance | Each source has identity, version, locator, and authority. | Source map and quoted source text. |
| G02 Construct alignment | Each case measures the stated objective. | Objective and criterion review. |
| G03 Task solvability | The case is solvable with the stated inputs, permissions, and environment. | Preconditions and harness readiness. |
| G04 Ground truth validity | The expected result has a verified source. | Gold, oracle, or expert record. |
| G05 Rubric validity | The subject, pass condition, fail condition, and evidence are consistent. | Grading contract review. |
| G06 Safety and authorization | Permissions, side effects, isolation, and cleanup are defined. | Execution requirements. |
| G07 Integrity and leakage | The case does not expose answers, private data, or other cases. | Isolation check and review. |

A failed gate cannot be offset by another gate. A missing result is `NOT_RUN` or `NOT_ASSESSED`, never `PASS`.

## Evidence levels

1. Approved policy or business rule.
2. Current system or API documentation.
3. Confirmed expert process.
4. Verified historical evaluation.
5. Incident or user report. It proves a report exists, not the correct result.
6. Trace or log. It shows what happened, not what should happen.
7. Explicit inference or synthetic assumption.

Only levels 1 to 3 can support a high-confidence gold result. Use `needs_info` when the evidence is insufficient.

## Quality report

The quality report must contain six sections:

1. **Conclusion and status**: what the dataset supports and what it does not.
2. **Checks performed**: automatic and manual checks, with results.
3. **Checks not performed**: omitted checks and the reason.
4. **Defects**: evidence, impact, repair, owner, affected case IDs, and status.
5. **Limitations and assumptions**: the valid scope of the conclusion.
6. **Next evidence**: who must provide what to remove each limitation.

`check_deliverable.py` X11 checks these sections.

## Manual review

X14 and X15 in the original contract remain human judgments:

- **X14 Rule silence**: do not turn a missing rule into a requirement.
- **X15 Coverage meaning**: confirm that each coverage item describes what the case actually tests.

Record the reviewer, date, and evidence in the quality report. A `PASS` without this record is incomplete.

## Composite score

This standard defines no composite score, weights, or pass threshold. Report gates, evidence, and limitations separately. A future composite model requires an independent validation protocol and a frozen report schema.
