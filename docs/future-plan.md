# Future Plan

## Status

Deferred. This plan is not scheduled.

## Open item: Valid text ablation

**Goal:** Decide which Skill text earns its context. Remove text only when a valid experiment shows no benefit.

**Why this is deferred:** The current environment has one model route. It has no independent judge model. It also has no independent human reviewer.

**Current evidence:** The 18-run pilot reached a ceiling. All A/B/C conditions passed every trap and every repair check. The task brief listed the coverage IDs and rules, so the no-Skill condition could solve the task without the Skill. Do not reuse that pilot as evidence.

## Required setup

1. Provide an independent judge model, or two independent human reviewers.
2. Write a task brief that does not list coverage IDs, rules, or judgment hints.
3. Build three conditions:
   - A: full candidate Skill.
   - B: core Skill, with optional references removed.
   - C: no Skill.
4. Run 18 runs: 2 tasks x 3 replicates x 3 conditions.
5. Use a fresh isolated workspace for each run.
6. Remove every installed copy of the Skill from the runner. Put the condition Skill only in the workspace.
7. Record file opens, context bytes, and token cost for each run.
8. Freeze the rubric, the task brief, and the analysis plan before the first run.
9. Place probes, expected answers, and judge prompts outside the agent workspace.

## Decision rule

Use trap and defect pass counts, not a weighted total score.

- A replaces B and C only if A passes at least 2 more traps than the best smaller condition.
- A must not lose more than 1 trap on either task.
- No judge dimension may fall by more than 1 anchor.
- A content failure blocks adoption.
- Token cost must not exceed twice the smaller condition unless A gains at least 4 traps.
- If no condition wins, keep the smaller text.

Record the manual review for X14 and X15.

## Acceptance

- The no-Skill condition cannot solve the task from the brief alone.
- The judge cannot infer the condition from the artifacts.
- The transcripts show which files each run opened.
- The result supports one clear decision: keep A, keep B, or keep C.
- Artifacts stay outside the repository.

## Non-goals

- No new schemas.
- No process logs in the repository.
- No host-specific adapters.
- No composite score, weights, or threshold.
- No claim of measurement validity.

## Optional work

- A Chinese localization package, separate from the canonical English Skill.
- English translation of public dataset payloads, if the dataset becomes English-only.
- A history rewrite, only if a secret or personal data is found.
