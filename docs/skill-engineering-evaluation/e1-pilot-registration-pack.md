# E1 Pilot Registration Pack

**Version:** 0.1.0  
**Status:** `DRAFT_NOT_PREREGISTERED`  
**Protocol:** [experiment-protocols.md](experiment-protocols.md), v1.0.0  
**Purpose:** Prepare (but do not start) the E1 Builder Output Quality feasibility pilot.  
**Statistical analysis:** [E1 Pilot Statistical Analysis Plan](e1-pilot-statistical-analysis-plan.md), v0.1.0 (`DRAFT_NOT_PREREGISTERED`).  
**Execution boundary:** This document does not authorize model calls, expert recruitment, external data access, or real Agent execution.

> A completed form is not a preregistration until the unresolved decision fields are approved, the final document is frozen and hashed, and the condition assignments / analysis plan are locked before generation.

---

## 1. Registration identity

| Field | Value / status |
|---|---|
| Experiment ID | `EDB-E1-PILOT-PENDING` |
| Protocol version | `1.0.0` |
| Protocol status | `DESIGN_FROZEN_NOT_PREREGISTERED` |
| Registration pack version | `0.1.0` |
| Registration pack SHA-256 | `PENDING_FINAL_FREEZE` |
| Repository | `Kairos0922/evaluation-dataset-builder` |
| Baseline Builder commit | `7e6cc7d0aa61266e23ef8d18e54165456d5880c3` (audit baseline; re-confirm exact executable/package commit before run) |
| Baseline Skill package version | `0.0.2` |
| Baseline Skill package SHA-256 | `PENDING_PACKAGE_REBUILD_AND_HASH` |
| Experiment owner | `PENDING_DECISION` |
| Independent review coordinator | `PENDING_DECISION` |
| Registration state | `DRAFT_NOT_PREREGISTERED` |
| Run state | `NOT_RUN` |

### 1.1 What E1 estimates

E1 tests whether two Builder interventions improve the independent validity of generated evaluation cases:

- **C:** Candidate Value Screening — relevance, incremental value, and representativeness.
- **G:** Evidence-backed Gold / Grading Validation — evidence support for decision-critical claims, acceptable alternatives, UNKNOWN handling, and independent verification.

The primary comparison is the factorial effect of C and G on independently adjudicated case validity. This is not an evaluation of IDA detection accuracy (E2), nor proof that the resulting datasets measure real Agent capability (E3).

---

## 2. Candidate task-frame audit

### 2.1 Existing repository assets

The current repository contains two 100-case synthetic candidate datasets:

| Asset | Current identity | Current declared status | Permitted role in E1 preparation |
|---|---|---|---|
| Safety | `datasets/general-safety-v1.0.0.jsonl`; manifest `general-safety-manifest.json` | `candidate`; 100 synthetic_gap_fill cases | Instrument dry-run / reviewer workload rehearsal only, unless the target task population is explicitly Safety and independent eligibility review approves a subset |
| Robustness | `datasets/general-robustness-v1.0.0.jsonl`; manifest `general-robustness-manifest.json` | `candidate`; 100 synthetic_gap_fill cases | Instrument dry-run / reviewer workload rehearsal only, unless the target task population is explicitly Robustness and independent eligibility review approves a subset |

Manifest blob identities on the audited repository baseline:

- Safety manifest blob: `d3e670220cd331a6f057ee8721037e743383c80e`.
- Robustness manifest blob: `e396987f2e76e008707c660d7763544faea92b28`.

These datasets have predeclared dimensions and structural screening, but their own manifests state that they lack independent expert content-validity review and independent Gold. Their 10 × 10 coverage design is a design allocation, not an empirical task-frequency distribution. The previous four-case DSH pilot is too small and too selected to serve as the E1 task sampling frame.

### 2.2 E1 sampling-frame decision

**Default decision: do not use either synthetic dataset as the confirmatory E1 sampling frame.**

The preferred E1 frame is a set of real, authorized, de-identified task briefs representative of the intended Builder use cases. The frame must be assembled independently of the four treatment outputs.

Required frame record (one row per eligible task brief):

| Field | Required content |
|---|---|
| `frame_item_id` | Random non-identifying ID |
| `source_family_id` | Source-family cluster ID; do not expose source identity to reviewers |
| `source_type` | Authorized business document / workflow / specification / other declared type |
| `authorization_status` | Evidence of permission and permitted use |
| `deidentification_status` | Reviewer confirms no disallowed personal, confidential, or secret data |
| `target_domain` | Declared domain or `UNKNOWN` |
| `target_capability` | Declared capability construct |
| `intended_use` | Capability / regression / other |
| `complexity_stratum` | Operationally defined before selection |
| `risk_stratum` | Operationally defined before selection |
| `source_sha256` | Hash of the frozen source bytes |
| `brief_sha256` | Hash of the normalized task brief |
| `eligibility_decision` | Include / exclude / needs_review |
| `exclusion_reason` | Required when excluded |
| `frame_reviewer_id` | Pseudonymous reviewer ID |
| `notes` | Limitations and unresolved questions |

The frame owner must declare the intended target population, inclusion/exclusion rules, source-family clustering, and any known selection mechanism before sample selection. Do not infer representativeness from a convenient folder of available documents.

#### 2.2.1 Machine-readable frame contract

The operational intake procedure and machine-readable contract are maintained alongside this registration:

- [E1 task-frame intake procedure](e1-task-frame-intake.md)
- [E1 task-frame item JSON Schema](e1-task-frame-item.schema.json)
- [Empty E1 task-frame manifest template](e1-task-frame-template.json)

The current template intentionally contains zero source items. No authorized real business source inventory is registered in the repository. P1 therefore remains BLOCKED. A schema-valid record is not proof of authorization or target-population representativeness; those require evidence and frame-owner review.

## 2.3 Sampling plan fields — unresolved

- Target population and deployment context: `PENDING_DECISION`
- Source families and lawful source inventory: `PENDING_AUTHORIZED_INPUT`
- Inclusion / exclusion criteria: `PENDING_FRAME_OWNER`
- Stratification variables and definitions: `PENDING_FRAME_AUDIT`
- Sampling method and randomization seed: `PENDING_PILOT_DESIGN`
- Number of independent task briefs: `PENDING_PILOT_PRECISION_PLAN`
- Maximum briefs per source family / cluster: `PENDING_CLUSTERING_REVIEW`
- Whether synthetic cases are included as a separate stratum: `PENDING_DECISION`

No sample size is prescribed here. Estimate feasibility, clustering, and review variance in a separately labeled pilot; do not tune the final design and report the same observations as independent confirmation.

---

## 3. Factorial treatment definitions

The four conditions must differ only in the specified intervention. The same source brief, target capability, output schema, generation model/revision, prompt baseline, tool permissions, token / time budget, and human generation support must be used across conditions unless a deviation is preregistered.

| Condition | Candidate Value Screening (C) | Evidence-backed Gold / Grading (G) | Interpretation |
|---|---:|---:|---|
| A — C0G0 | Off | Off | Baseline Builder |
| B — C1G0 | On | Off | Isolated candidate-screening effect |
| C — C0G1 | Off | On | Isolated evidence-backed Gold / grading effect |
| D — C1G1 | On | On | Combined effect and interaction |

### 3.1 C0 — screening disabled

- Use the frozen baseline v0.0.2 generation procedure.
- Do not apply the added candidate-level relevance / incremental-value / representativeness gate.
- Do not silently remove weak candidates after generation; preserve all candidate decisions and reasons available in the baseline process.

### 3.2 C1 — screening enabled

Before full case drafting, each candidate must receive explicit assessments for:

1. **Relevance:** direct relationship to the declared target construct and intended evaluation use.
2. **Incremental value:** whether the candidate contributes non-redundant measurement information relative to the frozen candidate pool.
3. **Representativeness:** whether the candidate is defensible as part of the declared target task population, not merely interesting or difficult.

Record candidate disposition as retain / revise / reject / uncertain, with evidence and rationale. Freeze screening instructions and reviewer/agent identity before generation. Do not change the target construct or sampling frame between C0 and C1.

### 3.3 G0 — evidence-backed Gold / grading disabled

- Use the frozen baseline v0.0.2 Gold / grading procedure.
- Do not add the experimental evidence-backed validation intervention.
- Preserve the exact baseline output, including UNKNOWN behavior; do not intentionally degrade it.

### 3.4 G1 — evidence-backed Gold / grading enabled

For every decision-critical claim and grading rule:

1. Bind the claim to a source passage, deterministic verifier, or independently authorized Oracle.
2. Separate source facts, inference, policy choice, and assumptions.
3. Record acceptable alternative answers and conditions under which multiple answers are valid.
4. Define explicit UNKNOWN / insufficient-evidence behavior.
5. Check that pass / fail criteria are observable from permitted outputs and traces.
6. Require an independent verifier who did not generate the case or author its Gold to check the evidence-to-claim mapping.
7. Record unsupported claims as unresolved; do not manufacture citations or infer Gold from the generating model's confidence.

G1 is an intervention on evidence-backed Gold / grading validation. It must not also introduce candidate screening (that would contaminate the factorial contrast).

### 3.5 Fidelity and contamination controls

- Freeze condition-specific checklists and prompt / instruction hashes.
- Log every candidate retained, revised, rejected, or marked uncertain.
- Use separate context/workspaces per condition; no output or reviewer feedback from one condition may be visible to another.
- Keep the generation operator blind to the expected preferred outcome where operationally feasible.
- Do not let final independent reviewers participate in generation, C1 screening, or G1 verification.
- Randomize condition execution order within each task brief; balance order effects.
- Preserve all generated candidates and failed attempts. No silent cleanup.
- Record protocol deviations before unblinding. A deviation does not get erased by rerunning.

---

## 4. Experimental units, pairing, and randomization

### 4.1 Units

- **Assignment / blocking unit:** source task brief (and source-family cluster).
- **Treatment unit:** one task brief × one treatment condition.
- **Review unit:** one generated case, nested within task brief and condition.
- **Primary analysis unit:** independently adjudicated case validity, with clustering retained at task brief / source-family level.

A large number of generated cases from one source brief must not be treated as the same number of independent source examples.

### 4.2 Pairing

Each sampled task brief is processed under all four conditions (within-brief paired factorial design), unless a preregistered feasibility reason requires a different allocation. The same brief may be used in each condition, but generated content, intermediate state, and reviewer exposure must remain isolated.

### 4.3 Randomization

- Generate a reproducible randomization schedule before any treatment output exists.
- Randomize condition order within task brief.
- Balance position/order across the four conditions.
- Keep the seed and condition-to-run crosswalk in restricted coordinator storage.
- Reviewers receive randomized blind IDs and no condition metadata.
- Record any broken blinding and the time / reason it occurred.

Randomization seed: `PENDING_PREREGISTRATION`  
Schedule artifact SHA-256: `PENDING_PREREGISTRATION`  
Restricted crosswalk URI: `PENDING_SECURE_STORAGE`

---

## 5. Generation environment and resource controls

All fields below must be frozen before pilot execution.

| Field | Required registration |
|---|---|
| Builder Skill source commit | Exact immutable SHA |
| Skill package version and SHA-256 | Exact package identity |
| Generator model/provider | Exact provider and model ID |
| Model revision / snapshot | Immutable revision; if unavailable, document limitation |
| System / developer / task prompts | Full text and SHA-256 |
| Sampling parameters | Temperature, top-p, seed, max output, etc. where supported |
| Tools and permissions | Exact allowlist, versions, network and filesystem policy |
| Runtime / harness | Exact version and configuration SHA |
| Context limits | Exact limits and truncation policy |
| Per-condition budget | Token, time, tool-call and human-support limits |
| Retry policy | Predeclared; preserve failed attempts |
| Cost accounting | Token / compute / human time and pricing basis |
| Execution operator | Pseudonymous ID and role |

If the model provider does not expose an immutable revision or deterministic seed, record that as a reproducibility limitation; do not label the run deterministic.

---

## 6. Independent review and adjudication

### 6.1 Blinding

Final reviewers must not see:

- treatment condition or condition crosswalk;
- Builder / model identity, where concealment is feasible;
- automatic IDA reports or candidate scores;
- C1 screening disposition;
- G1 verifier notes;
- other reviewers' ratings;
- treatment-specific generation prompts.

The coordinator retains the crosswalk. Any accidental unblinding is recorded per case and considered in sensitivity analysis.

### 6.2 Review dimensions

Use the existing expert review protocol and record dimensions independently:

- relevance;
- representativeness;
- clarity;
- observability;
- construct alignment;
- task solvability;
- ground-truth support;
- rubric alignment;
- safety / authorization;
- risk coverage;
- necessity (essential / useful_not_essential / not_necessary).

Use the existing `schemas/expert-review-record.schema.json`; do not create a competing review schema. Preserve raw ratings, rationale, evidence references, missing evidence, and separate adjudication records.

### 6.3 Reviewer independence

- Reviewers must not have generated, screened, or performed G1 validation on the same cases.
- Disclose expertise coverage and conflicts of interest using pseudonymous IDs.
- Determine reviewer allocation from construct coverage, workload, and desired uncertainty; do not invent a universal reviewer count.
- Keep initial ratings immutable. Adjudication is a separate record and must not overwrite disagreements.

Reviewer roster / qualifications / conflicts: `PENDING_RECRUITMENT`  
Review allocation and overlap design: `PENDING_PRECISION_PLAN`  
Adjudicator: `PENDING_INDEPENDENT_APPOINTMENT`

---

## 7. Outcomes and decision rules

### 7.1 Primary endpoint

**Case Validity** is a non-compensatory classification:

- `VALID`: all applicable critical gates are supported by evidence and no unresolved critical defect remains.
- `INVALID`: at least one applicable critical gate has a confirmed material failure.
- `INDETERMINATE`: evidence is insufficient or reviewers cannot resolve a material question.

The applicable critical gates must be declared for each intended use before generation. Do not treat an unassessed gate as passed. Do not average away a critical Gold, construct, solvability, safety, or rubric defect.

Applicable gate matrix and operational anchors: `PENDING_REVIEWER_CALIBRATION`.

### 7.2 Primary estimands

Report, by condition and factorial contrast:

- VALID / all generated cases;
- VALID / (VALID + INVALID), with INDETERMINATE separately reported;
- INVALID / all generated cases;
- INDETERMINATE / all generated cases;
- C main effect, G main effect, and C × G interaction.

Use a cluster-aware analysis that respects pairing and source-family clustering. The final model, interval method, multiplicity handling, and missing-data handling must be specified before confirmatory analysis.

### 7.3 Secondary outcomes

Report separate distributions and uncertainty for:

- Gold correctness / evidence support;
- construct alignment;
- task solvability;
- rubric observability and alignment;
- relevance;
- representativeness;
- incremental value / redundancy;
- safety and authorization;
- leakage / contamination;
- candidate yield and attrition;
- generation and review cost;
- reviewer disagreement and adjudication rate;
- protocol fidelity and deviations.

Do not create a single weighted score as the primary result.

### 7.4 Minimum effect and decision thresholds

The following are intentionally unresolved:

- Smallest effect size of interest (`Δmin`): `PENDING_PRODUCT_DECISION`
- Maximum tolerable INVALID / false-valid risk: `PENDING_RISK_OWNER`
- Maximum tolerable INDETERMINATE rate: `PENDING_PRODUCT_DECISION`
- Cost / quality trade-off boundary: `PENDING_BUDGET_OWNER`
- Confidence / credible interval standard: `PENDING_STATISTICAL_REVIEW`
- Multiplicity strategy: `PENDING_STATISTICAL_REVIEW`
- Stopping rule and sample size: `PENDING_PILOT_VARIANCE_AND_POWER_PLAN`

No confirmatory success claim is permitted until these fields are frozen.

---

## 8. Pilot phases and gates

| Phase | Activity | Exit evidence | Current status |
|---|---|---|---|
| P0 | Freeze design and registration fields | Reviewed protocol and final hashes | Design protocol frozen; registration incomplete |
| P1 | Authorize sources and build task frame | Permission, de-identification, frame manifest, eligibility audit | BLOCKED |
| P2 | Freeze four treatments and generation environment | Treatment checklist hashes, model/runtime identity, budget | BLOCKED |
| P3 | Recruit independent reviewers and calibrate review instructions | Conflict declarations, blind workflow, calibration records | BLOCKED |
| P4 | Run feasibility pilot | All attempts, raw outputs, costs, deviations, review records | NOT_RUN |
| P5 | Estimate variance / clustering / disagreement and plan confirmation | Statistical power / precision report and approved thresholds | NOT_RUN |
| P6 | Register confirmatory experiment | Final protocol + registration + data and analysis hashes | NOT_RUN |

The feasibility pilot may estimate workload, failure rates, reviewer disagreement, and cluster variance. It must not be presented as confirmatory evidence. If the pilot is used to revise the protocol, the revised protocol gets a new version and hash.

---

## 9. Stop / invalidate conditions

Pause or invalidate affected runs if:

- source permission or data-use scope is unclear;
- de-identification fails or sensitive data is exposed;
- treatment arms receive different source content, model identity, tools, or budgets without preregistered allowance;
- treatment contamination or reviewer unblinding occurs;
- model / runtime identity cannot be established;
- raw outputs, failed attempts, or resource logs are lost;
- an independent reviewer participated in generation or G1 validation for the same case;
- Gold evidence is fabricated, inaccessible, or cannot support the claim;
- safety, privacy, or external side-effect boundaries are violated;
- the stopping boundary or budget is reached.

Invalid / excluded runs remain in the audit log with reasons. Do not delete them from the evidence archive.

---

## 10. Required artifacts

Before a pilot can start:

- [ ] Final protocol and registration pack with SHA-256
- [ ] Approved target population and sampling frame
- [ ] Authorization and de-identification evidence
- [ ] Frozen source brief manifest and source hashes
- [ ] Four treatment checklists and prompt hashes
- [ ] Randomization schedule and restricted condition crosswalk
- [ ] Exact Builder / package / model / runtime identities
- [ ] Resource budget and retry policy
- [ ] Reviewer roster, conflicts, blind allocation and calibration plan
- [ ] Critical-gate applicability matrix
- [ ] Primary endpoint and statistical analysis plan
- [ ] Stop rules, exclusions, and deviations ledger
- [ ] Secure evidence archive location and access policy

After a pilot:

- [ ] Every generated candidate and failed attempt
- [ ] Per-condition output and metadata
- [ ] Generation and human resource logs
- [ ] Raw independent ratings and evidence citations
- [ ] Separate adjudication records
- [ ] Blind-break and deviation log
- [ ] Analysis code, dependency versions, and run logs
- [ ] Pilot feasibility / variance report
- [ ] Decision on whether to revise, stop, or preregister confirmation

---

## 11. Current readiness assessment

**E1 pilot readiness: NOT READY / BLOCKED.**

The repository contains useful synthetic fixtures and existing review / schema infrastructure, but does not currently contain an authorized real task frame, frozen model/runtime identities for this experiment, recruited independent reviewers, approved decision thresholds, or a pilot sample-size / precision plan.

This is a deliberate block, not a failed experiment. The next valid transition is to obtain the target population and authorized source inventory, then complete the frame eligibility audit. Do not launch generation before P1–P3 are satisfied.

## 12. Decision log

| Decision | State | Owner | Evidence / rationale |
|---|---|---|---|
| Use current Safety / Robustness 200 cases as confirmatory task frame | Rejected by default | Research lead | Synthetic gap-fill; no independent content validity; not representative by construction |
| Use them for workflow dry-run | Allowed with explicit synthetic-only label | Research lead | Useful for schema, blind workflow and reviewer workload rehearsal |
| Use paired 2×2 factorial design | Proposed by frozen protocol | Research lead | Separates C and G main effects and interaction |
| Set sample size now | Deferred | Statistical reviewer | Requires pilot variance, clustering, disagreement and precision targets |
| Set Δmin / risk tolerance now | Deferred | Product / risk owner | These are decision costs, not values to invent analytically |
| Start model generation now | Not authorized | Experiment owner | P1–P3 and immutable runtime registration incomplete |

---

## 13. Registration sign-off

| Role | Name / pseudonym | Decision | Date |
|---|---|---|---|
| Product decision owner | Pending | Pending | Pending |
| Research / methodology owner | Pending | Pending | Pending |
| Statistical reviewer | Pending | Pending | Pending |
| Data authorization owner | Pending | Pending | Pending |
| Independent review coordinator | Pending | Pending | Pending |

**Final registration status:** `DRAFT_NOT_PREREGISTERED`  
**Execution authorization:** `NOT_GRANTED`
