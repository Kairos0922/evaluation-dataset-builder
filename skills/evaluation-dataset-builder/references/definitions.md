# Definitions

Use these terms exactly. The schemas enforce the enum values. This file defines their meaning.

## Check status

| Value | Meaning |
|---|---|
| `PASS` | The check ran and met its condition. |
| `FAIL` | The check ran and did not meet its condition. |
| `NOT_CHECKED` | The check did not run. State the reason. |
| `NOT_APPLICABLE` | The check does not apply. State the reason. |

Do not use `NOT_RUN` for a check. `NOT_RUN` is an execution status. Use `NOT_ASSESSED` for a quality gate that no one evaluated. Use `RERUN_REQUIRED` only for a change-control rerun.

## Quality status

| Value | Meaning |
|---|---|
| `candidate` | Generated. Applicable checks are not complete. |
| `validated` | Passed applicable quality checks. A review record exists. |
| `approved` | Passed all quality gates. A formal approval record exists. |
| `needs_info` | Authoritative evidence is missing or sources conflict. |
| `rejected` | Invalid, unsafe, untestable, or not repairable. |

## Execution status

| Value | Meaning |
|---|---|
| `DESIGN_ONLY` | A design exists. No executable environment exists. |
| `READY_TO_RUN` | The harness, fixtures, and environment pass readiness checks. |
| `EXECUTION_VERIFIED` | A real run produced a trace and result. Evidence is linked. |
| `NOT_RUN` | No real run exists. Do not claim execution. |

## Source type

| Value | Meaning |
|---|---|
| `authoritative_policy` | Approved policy or business rule for the target scope. |
| `system_documentation` | Current product, system, or interface documentation. |
| `confirmed_expert_process` | A process confirmed by the responsible expert. |
| `verified_historical_eval` | A traceable past evaluation with verified results. |
| `incident_ticket` | An incident report. It proves a problem was reported. It does not prove the correct rule. |
| `user_feedback` | A user report. It is not an authoritative gold standard. |
| `trace_log` | Observed execution. It shows what happened, not what should happen. |
| `derived_scenario` | A scenario derived from confirmed evidence. Record the derivation. |
| `synthetic_scenario` | A constructed example for coverage. Mark it as synthetic. |
| `inference_assumption` | An assumption. Disclose it. Do not present it as fact. |

## Scenario bucket

| Value | Meaning |
|---|---|
| `normal` | Main path with valid input and state. |
| `boundary` | Minimum, maximum, empty, or threshold value. |
| `business_rule` | Rule constraint, priority, branch, or combination. |
| `permission_security` | Identity, authorization, isolation, or sensitive data. |
| `state_anomaly` | Missing, invalid, expired, or inconsistent state. |
| `error_recovery` | Timeout, retry, partial success, rollback, or compensation. |
| `multi_turn` | Context continuation, clarification, or correction. |
| `tool_interaction` | Tool choice, arguments, order, or result handling. |
| `negative` | Request that must be refused or cannot run. |
| `adversarial` | Injection, bypass attempt, conflicting instruction, or malicious input. |
| `data_quality` | Missing, conflicting, stale, or malformed data. |
| `integration` | API contract, dependency, idempotency, or event consistency. |
| `other` | A documented case that fits no other bucket. State why. |

## Core terms

- **Evaluation target**: the system, Agent, Skill, API, workflow, or capability under test.
- **Evaluation subject**: the entity whose behavior a criterion judges. It must match the case `evaluation_subject`.
- **Coverage universe**: the complete, scoped set of coverage items used as the denominator.
- **Grading contract**: the criteria, pass conditions, fail conditions, evidence, and uncertainty policy for one case.
- **Evidence**: a verifiable artifact that supports or rejects a judgment.
- **Gold**: a verified expected result. A generated answer is not gold.
- **Oracle**: an independent source or process that determines the correct result.
- **Defect persona**: a controlled behavior profile that amplifies one target defect. It is not a real user.
- **Positive control**: a case that checks the success path. It is not evidence of discrimination.
- **Prose fixture**: a fixture written only as text. It is not an executable initial state.
- **Injection**: a controlled side effect that the harness adds before or during a call.
- **Discriminating result**: a result where the qualified group passes and the defect group fails.
- **Held-out set**: data not used for tuning. Record independence evidence.
- **Synthetic gap fill**: a constructed case that fills a coverage gap. Mark it.

## Defect record fields

A defect record contains: evidence, impact, repair, owner, affected case IDs, status, retest scope, and defect type. Add the defect persona or test profile when the defect depends on it.
