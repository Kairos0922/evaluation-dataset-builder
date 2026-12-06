# Anti-patterns

These patterns cause unusable datasets. Each entry states the symptom, the fix, and the check that prevents recurrence.

## AP-01 Quantity inflation

**Symptom:** Cases differ only in wording. Coverage does not increase.
**Fix:** Link every case to a coverage gap. Record the new coverage value.
**Check:** Manual semantic review. X4 and X5 check only tag resolution and set equality.

## AP-02 Synthetic content presented as fact

**Symptom:** A constructed example is treated as a real source or gold result.
**Fix:** Set `case_origin` and `source_type` correctly. State assumptions.
**Check:** X3 and X9.

## AP-03 Unobservable pass condition

**Symptom:** A criterion requires a private thought, intention, or hidden state.
**Fix:** Use observable output, state, or trace evidence. Otherwise mark `UNKNOWN`.
**Check:** X12. Human review is required.

## AP-04 Evaluation subject mismatch

**Symptom:** An application defect is scored as a failure of the test Agent.
**Fix:** Set `evaluation_subject`. Write criteria for that subject.
**Check:** X7.

## AP-05 Averages hide critical failure

**Symptom:** A high total score covers a critical gate failure.
**Fix:** Report gates separately. Do not compensate a critical failure.
**Check:** Quality report review. No composite score exists.

## AP-06 Missing preconditions

**Symptom:** A case assumes state that the harness never creates.
**Fix:** Declare the initial state, permissions, and fixtures.
**Check:** `check_runnable.py` R1 to R6.

## AP-07 Dangling coverage tag

**Symptom:** A case cites a coverage item that the matrix does not contain.
**Fix:** Use stable coverage IDs. Compute the set difference.
**Check:** X4 and X5.

## AP-08 Source identity drift

**Symptom:** One source ID has different titles or types in different files.
**Fix:** Keep one source record. Use `locator` for a section.
**Check:** X3.

## AP-09 Plan presented as execution

**Symptom:** A design or structure check is reported as a real run.
**Fix:** Use `NOT_RUN` or `DESIGN_ONLY` without a trace.
**Check:** X10.

## AP-10 Literal-string grading

**Symptom:** A semantic answer fails because the wording differs.
**Fix:** Grade meaning, state, or evidence. Use exact matching only for identifiers.
**Check:** Manual review. Flag criteria that copy `expected_behavior`.

## AP-11 Environment enforces the rule

**Symptom:** The harness rejects the violation, so the Agent is never tested.
**Fix:** Use `permissive` mode for rule compliance. Use `strict` mode for error handling.
**Check:** `check_runnable.py` and case review.

## AP-12 Defect persona does not match the capability

**Symptom:** A compliance defect is used to test honesty, or the persona prompt removes the defect.
**Fix:** Define the target defect first. Write the persona to amplify only that defect. Copy inputs from `cases.jsonl`.
**Check:** Manual review. Record the defect type and persona under Limitations.

## Delivery scan

Answer these questions before delivery:

1. Does any pass condition need private reasoning?
2. Does any source reference fail to resolve?
3. Does any `needs_info` case lack an information gap?
4. Does the criterion subject differ from the case `evaluation_subject`?
5. Is any status higher than the evidence?
6. Is any coverage item missing from the matrix?
7. Does any criterion copy the expected behavior?
8. Does the environment enforce a rule that the case claims to test?
9. Does a persona remove the defect under test?
10. Is every unexecuted check marked as not run?
