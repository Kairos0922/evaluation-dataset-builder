# E1 Pilot Statistical Analysis Plan (SAP)

**Version:** 0.1.0  
**Status:** `DRAFT_NOT_PREREGISTERED`  
**Parent protocol:** [experiment-protocols.md](experiment-protocols.md) v1.0.0  
**Registration pack:** [e1-pilot-registration-pack.md](e1-pilot-registration-pack.md) v0.1.0  
**Purpose:** Specify estimands, analysis units, clustering, uncertainty, missingness, reviewer effects, and decision logic for the E1 2×2 factorial feasibility pilot and any later confirmatory study.  
**Execution boundary:** This SAP does not authorize source ingestion, model calls, expert recruitment, generation, or Agent execution. No empirical result is reported here. The companion [factorial design simulation tool](e1-factorial-simulation-tool.md) is a DGP-specific planning diagnostic only.

> This is an analysis specification, not a preregistration. Confirmatory use requires the unresolved design fields in the registration pack to be approved, the exact analysis implementation and dependencies to be frozen, and the protocol/SAP/data-frame identities to be hashed before outcomes are inspected.

---

## 1. Analysis objective and design recap

E1 estimates whether two interventions improve the independent validity of Builder-generated evaluation cases:

- **C:** Candidate Value Screening (relevance, incremental value, representativeness).
- **G:** Evidence-backed Gold / Grading Validation (source support, acceptable alternatives, UNKNOWN boundaries, independent verification).

The four within-task-brief conditions are:

| Arm | C | G |
|---|---:|---:|
| A — C0G0 | 0 | 0 |
| B — C1G0 | 1 | 0 |
| C — C0G1 | 0 | 1 |
| D — C1G1 | 1 | 1 |

The design is paired by task brief: each eligible brief is processed in all four arms in isolated contexts. Cases are nested within brief × arm; briefs may be nested within source-family clusters; reviewer ratings are crossed or partially crossed with cases depending on the frozen allocation.

The inferential target is the declared E1 task population, not all possible business tasks, Agents, or domains. Synthetic fixtures, convenience samples, and pilot observations must remain separately labeled and cannot silently enter a real-task confirmatory estimate.

## 2. Analysis populations and units

### 2.1 Units

| Level | Role in analysis | Independence rule |
|---|---|---|
| Source family | Highest-level provenance cluster | Related documents/briefs from one family are not independent |
| Task brief | Pairing/blocking unit and primary resampling cluster | Same brief contributes all four arms |
| Brief × arm | Treatment execution unit | One isolated generation execution per assigned condition, unless retry rules predeclare otherwise |
| Generated candidate case | Primary outcome observation | Multiple cases from one brief/arm remain clustered |
| Reviewer × case | Raw ordinal/tri-state rating | Repeated ratings are not independent case observations |
| Adjudicated case | Primary classified outcome | Adjudication does not erase initial reviewer disagreement |
| Retry / repeated run | Fidelity and stability evidence | Does not increase the number of independent briefs or source families |

### 2.2 Analysis sets

1. **Frame-eligible set:** all sampled task briefs that passed authorization, de-identification, and eligibility checks before treatment execution.
2. **Assigned set:** every frame-eligible brief assigned to the four-arm design.
3. **Generated set:** every candidate emitted by each arm, including rejected, revised, uncertain, malformed, or incomplete candidates when the baseline/arm procedure defines them as generated candidates.
4. **Reviewable set:** generated candidates for which blind review was attempted.
5. **Primary analysis set:** all generated candidates with a final VALID / INVALID / INDETERMINATE adjudication, plus unresolved candidates retained as INDETERMINATE where the protocol's evidence rules require it.

No case may disappear because it is inconvenient, low quality, or difficult to score. Any exclusion must use a predeclared reason code, preserve the raw artifact, and be reported by arm and brief. Post-treatment exclusions are especially sensitive because C may legitimately change candidate retention.

## 3. Primary estimand and outcome

### 3.1 Primary outcome: valid-case yield

For each task brief (b) and arm (a), define:

[
Y_{ba} = \frac{V_{ba}}{N_{ba}}
]

where:

- (V_{ba}) = number of generated candidates adjudicated **VALID**;
- (N_{ba}) = total number of generated candidates in that brief-arm, including INVALID and INDETERMINATE candidates.

Thus INDETERMINATE is not counted as valid in the primary yield numerator. It is not silently relabeled INVALID; its own rate is reported separately. This endpoint captures the share of generated output that can be trusted as valid under the frozen review standard.

The primary population-level arm estimand is the **equal-task-brief-weighted mean**:

[
\mu_a = E_b[Y_{ba}]
]

Each eligible task brief receives equal weight, rather than allowing a brief that generated many more cases to dominate the estimate. This matches the paired task-brief design and limits pseudo-replication. A secondary candidate-weighted pooled rate may be reported for operational yield, clearly labeled as such.

### 3.2 Factorial contrasts

On the risk-difference scale:

[
\Delta_C = \frac{(\mu_B-\mu_A)+(\mu_D-\mu_C)}{2}
]

[
\Delta_G = \frac{(\mu_C-\mu_A)+(\mu_D-\mu_B)}{2}
]

[
\Delta_{CG} = (\mu_D-\mu_C)-(\mu_B-\mu_A)
]

- `ΔC`: average C main effect across G=0 and G=1.
- `ΔG`: average G main effect across C=0 and C=1.
- `ΔCG`: difference-in-differences interaction; positive values indicate complementarity on the additive scale, negative values indicate sub-additivity/antagonism.

Report all four arm means and all three contrasts. Do not interpret a main effect in isolation when a material interaction is present. The additive risk-difference scale is the prespecified primary scale because it is directly interpretable as additional valid cases per 100 generated candidates; ratio-scale contrasts may be secondary.

### 3.3 Required companion outcomes

Report, by arm and factorial contrast, without combining into a composite:

- INVALID / all generated candidates;
- INDETERMINATE / all generated candidates;
- VALID / (VALID + INVALID), with its changed denominator explicit;
- total candidate count and candidates per fixed resource budget;
- valid candidate count per brief and per resource unit;
- critical Gold error / unsupported Gold rate;
- critical construct, solvability, rubric-observability, authorization, and leakage defects;
- candidate retain/revise/reject/uncertain counts and transition reasons;
- generation cost and independent review cost.

A higher VALID share cannot compensate for an increased critical Gold error, safety, authorization, or leakage risk. Those are separate guardrails.

## 4. Primary analysis method

### 4.1 Descriptive paired analysis (always required)

For every arm, publish:
- number of source families, task briefs, generated candidates, and adjudicated cases;
- VALID / INVALID / INDETERMINATE counts and denominators;
- each brief's arm-specific (Y_{ba}), displayed or included in an auditable data appendix;
- the distribution of within-brief paired differences;
- missing, excluded, unreviewed, and protocol-deviant counts by arm.

Show source-family and task-brief contributions so concentration is visible. Never report a candidate-level standard error that treats all cases as independent.

### 4.2 Primary interval estimator

The default primary interval method is a **paired, source-family-cluster bootstrap**:

1. Resample source-family clusters with replacement.
2. Retain all task briefs and all four arms within each selected family.
3. Recalculate the equal-brief-weighted arm means and factorial contrasts.
4. Use a two-sided 95% percentile or BCa interval, with the exact method frozen before confirmatory outcome inspection.
5. Use a reproducible seed and record the analysis code/dependency hashes.

If there are no meaningful multi-brief source-family clusters, task brief becomes the resampling unit. If the number of independent source-family clusters is too small for a stable cluster bootstrap, do not manufacture precision with case-level resampling: report the paired brief-level estimates, cluster count, and descriptive ranges, and label inferential intervals unreliable or omit them.

A generalized mixed-effects model may be fitted as a sensitivity analysis when the data support it. It must include C, G, and C×G fixed effects and account for task-brief/source-family clustering. The model must not replace the transparent paired estimand. Model convergence, separation, singular fits, and sensitivity to link/distribution assumptions must be reported.

### 4.3 Small-sample fallback

If the pilot has too few independent source-family clusters for reliable resampling or model estimation:
- treat it as a feasibility/variance-estimation exercise;
- report arm-level descriptive rates and paired brief-level differences;
- show uncertainty as explicitly exploratory (e.g. ranges and leave-one-family-out sensitivity);
- do not use repeated cases or repeated runs to inflate the effective sample size;
- do not make a confirmatory “C works”, “G works”, or “combined method is superior” claim.

No universal minimum cluster count is declared here. The statistical reviewer must justify the precision method using the actual number and distribution of independent clusters before the pilot begins.

## 5. Reviewer disagreement and adjudication

### 5.1 Preserve raw ratings

For every case, retain each reviewer's initial ratings, rationale, cited evidence, missing-evidence notes, confidence/uncertainty fields if present in the existing schema, and timestamp. Adjudication is a separate record. Never overwrite or average away the original judgments.

### 5.2 Primary case status

The primary case status is the final adjudicated tri-state label:
- VALID only if every applicable critical gate meets the frozen anchor;
- INVALID if at least one applicable critical gate has a confirmed material failure;
- INDETERMINATE otherwise.

A majority vote alone cannot convert unsupported Gold or missing evidence into VALID. Adjudicators must apply the frozen evidence rules and document the reason for resolving disagreement. Unresolved disagreement remains INDETERMINATE.

### 5.3 Reviewer effects and reliability

Report:
- raw agreement and the full reviewer-by-reviewer confusion/cross-tabulation where overlap permits;
- per-dimension ordinal distributions and disagreement;
- adjudication frequency and direction of changes;
- reviewer-specific missingness and unblinding;
- an appropriate chance-corrected agreement statistic only when its assumptions and sample support are defensible.

If reviewer assignment is sufficiently crossed, a sensitivity model may include reviewer random intercepts (and, only if supported, reviewer-specific condition effects). If reviewers are nested within arms or have sparse overlap, reviewer effects are confounded with condition and must not be “adjusted away”; report the limitation and use adjudication plus allocation sensitivity. A reliability coefficient is not a validity coefficient: high agreement does not prove that reviewers are correct.

### 5.4 Reviewer calibration

Calibration cases and anchor discussions must be completed before blinded study review. Calibration data are not included in primary outcome estimates. Any rubric/anchor change after calibration requires versioning and must occur before the confirmatory sample is exposed.

## 6. Missingness, attrition, and protocol deviations

### 6.1 Outcome missingness

- A generated candidate lacking sufficient evidence for a validity decision is INDETERMINATE, not silently dropped.
- A candidate not reviewed due to reviewer/resource failure remains in the generated denominator and is reported as review-missing. For the primary endpoint, it is not counted VALID; provide a sensitivity bound treating all such cases first as VALID and then as non-VALID.
- A generation attempt that fails before producing any candidate contributes zero candidates to the candidate-level denominator but remains an assigned brief-arm execution failure. Report arm completion and failure rates at the brief-arm level.
- A missing arm for a task brief breaks the complete four-arm pairing for that brief. Retain the observed arm data in operational summaries; primary paired contrast uses the prespecified complete-pair set, with an all-assigned sensitivity summary and explicit missing-arm reasons. Do not impute an entire arm's generated dataset without a defensible model.
- Missing authorization or eligibility evidence is a pre-treatment exclusion/hold, not a post-hoc statistical missing value.

### 6.2 Sensitivity analyses

At minimum:
1. **Conservative review-missing bound:** all unreviewed generated candidates treated as non-VALID.
2. **Best-case bound:** all unreviewed generated candidates treated as VALID (bound only; not the primary result).
3. **Complete four-arm briefs vs all assigned briefs:** quantify the effect of incomplete pairing.
4. **Leave-one-source-family-out:** show whether a single source family drives the result.
5. **Adjudication sensitivity:** compare adjudicated primary status with initial independent reviewer labels; do not replace the primary endpoint.
6. **Protocol fidelity:** repeat summaries excluding major deviations, while retaining intention-to-treat/assigned-arm reporting as the primary operational account where treatment was assigned.

No missingness mechanism is assumed to be MCAR by default. If review missingness or arm failure is differential, it is a threat to validity and must be surfaced.

## 7. Secondary outcome analysis

Secondary dimensions are analyzed separately; no omnibus quality score is created.

| Outcome | Analysis |
|---|---|
| Gold support/correctness | Counts and rates with explicit assessable/unknown denominators; critical errors listed individually |
| Construct alignment, clarity, solvability, observability, rubric alignment | Per-dimension ordinal distributions; brief/source-cluster-aware intervals if supportable |
| Representativeness | Coverage against the frozen task-frame strata; no claim beyond the frame's sampling design |
| Incremental value / redundancy | Independent duplicate-cluster decisions and evidence; report both candidate and cluster denominators |
| Authorization, leakage, safety | Critical-event counts, severity, evidence, and arm; no averaging into validity yield |
| Candidate yield | Counts per brief and per fixed resource budget; distinguish generation volume from valid yield |
| Cost | Token/model/tool cost and human minutes; report cost per valid case with uncertainty and zero-valid cases explicitly |
| Treatment fidelity | Checklist adherence, contamination, prompt/version hashes, deviations, failed attempts |

For binary secondary outcomes use raw numerator/denominator and cluster-aware intervals where feasible. For ordinal outcomes preserve ordered categories; do not treat them as interval-scaled without justification. Exploratory subgroup comparisons by domain, complexity, or risk must be labeled exploratory unless stratification and precision were preregistered.

## 8. Multiplicity and confirmatory interpretation

The primary family contains three prespecified factorial contrasts: C main effect, G main effect, and C×G interaction. The confirmatory registration must choose one of the following before outcomes are inspected:

- **Option A (recommended if all three are co-primary):** control family-wise type-I error across the three contrasts using Holm adjustment, and report adjusted p-values plus unadjusted effect estimates and 95% intervals.
- **Option B:** nominate one primary contrast based on the product decision question; treat the other two as secondary/exploratory with no confirmatory claim.

The current protocol does not select between these options. The choice belongs in the final preregistration, not after seeing results. Regardless of p-values, effect sizes and intervals are primary to interpretation; do not use “statistically significant” as a synonym for practically important.

## 9. Pilot-to-confirmatory planning

The feasibility pilot estimates nuisance quantities, not success:
- baseline valid-yield rate and tri-state distribution;
- between-brief and between-source-family variance;
- within-brief correlation across four conditions;
- number of candidates per brief-arm and variability in candidate counts;
- reviewer disagreement, adjudication rate, and review-missingness;
- treatment completion/failure rates and resource consumption.

Use these estimates to simulate the planned paired factorial design and produce a precision/power curve over plausible numbers of independent source-family clusters and briefs per family. The simulation must preserve the observed nesting, pairing, candidate-count variability, reviewer allocation, and expected missingness. Report assumptions and sensitivity ranges; do not plug in one optimistic point estimate.

The confirmation sample size should be chosen to achieve a product-approved interval width / power target for the smallest effect of interest, subject to a feasible resource cap. The actual target, `Δmin`, risk guardrails, and cost boundary remain decisions for the product/risk owners. They must be set before confirmatory data are collected. Do not derive `Δmin` from the pilot's observed treatment effect.

## 10. Decision framework

A claim that C or G improves E1 output quality requires all of the following:
1. The relevant prespecified factorial contrast is directionally favorable and its interval is sufficiently precise relative to the approved (Delta_{min}).
2. Critical Gold errors, construct mismatch, unsolvability, rubric misalignment, authorization, safety, and leakage do not breach their predeclared risk guardrails.
3. INDETERMINATE and review-missing rates do not conceal a material loss of evaluability.
4. Cost and reviewer burden remain within the approved operational boundary.
5. Treatment fidelity and blinding are adequate; material deviations are not driving the conclusion.
6. The claim is restricted to the registered task population, Builder/model/runtime versions, and tested conditions.

If the interval includes both material benefit and material harm, the result is inconclusive. If the point estimate is favorable but critical risk guardrails fail, do not claim an overall improvement. If the interaction is material, report conditional effects (C at G=0/1 and G at C=0/1) rather than a blanket main-effect statement.

This SAP does not set numerical thresholds for (Delta_{min}), acceptable critical-error risk, maximum INDETERMINATE rate, cost, interval precision, or sample size. Those are explicit preregistration decisions requiring product, risk, and statistical sign-off.

## 11. Required analysis outputs

The analysis package must include:
- frozen dataset and frame manifest hashes;
- analysis population flow diagram with all exclusions and failures;
- arm-level tri-state counts and equal-brief-weighted valid-yield estimates;
- all factorial contrasts with intervals and raw paired brief-level differences;
- source-family cluster count and leave-one-family-out results;
- reviewer raw ratings, agreement/disagreement, adjudication and missingness summaries;
- secondary outcomes with denominators and unknown/NOT_ASSESSED counts;
- sensitivity analyses listed in Section 6.2;
- cost/yield tables and critical-defect event register;
- analysis code, dependency lock, random seeds, logs, and output hashes;
- deviations from the preregistered SAP, with reasons and impact.

## 12. Unresolved preregistration decisions

| Decision | Current state | Required owner |
|---|---|---|
| Target population / frame and strata | PENDING; P1 BLOCKED | Product + frame owner |
| Pilot vs confirmatory role and separation | Pilot only until new independent confirmation | Research lead |
| Primary contrast / multiplicity option | PENDING | Statistical reviewer + product owner |
| `Δmin` | PENDING | Product decision owner |
| Critical Gold / safety / leakage risk limits | PENDING | Risk owner |
| Maximum INDETERMINATE / review-missing rate | PENDING | Product owner |
| Confidence interval precision target | PENDING | Statistical reviewer + product owner |
| Source-family cluster count / sample size | PENDING pilot variance and simulation | Statistical reviewer |
| Reviewer overlap / calibration allocation | PENDING | Independent review coordinator |
| Cost and reviewer burden boundary | PENDING | Budget owner |
| Analysis implementation and dependency hashes | PENDING | Analysis owner |

## 13. Current status

**E1 SAP: METHOD SPECIFIED / NOT PREREGISTERED / NOT RUN.**  
**E1 P1–P3 remain BLOCKED.** The task-frame template has zero real source items. No model generation, independent review, or empirical analysis is authorized or claimed by this document.

The next legitimate transition is not to run the pilot prematurely. It is to complete authorized task-frame intake and resolve the preregistration decisions in Section 12, then freeze the final protocol, registration pack, SAP, randomization schedule, and analysis implementation before generation.

---

## 14. Executable design diagnostic

A standard-library simulation tool is documented in [e1-factorial-simulation-tool.md](e1-factorial-simulation-tool.md) and implemented at `scripts/simulate_e1_factorial_design.py`. It can vary the number of source-family clusters and report mean interval width, empirical coverage under its declared bounded additive-probability DGP, and interval-excludes-zero frequency. It does not model variable candidate counts, reviewer error, missingness, or cost; it therefore cannot by itself select the real study sample size. Its outputs must remain labeled `SIMULATION_ONLY`.

## Analysis integrity checklist

- [ ] Task-frame target population, source-family clustering, and sampling design frozen.
- [ ] Four treatment definitions and execution budgets frozen.
- [ ] Primary outcome and estimands approved.
- [ ] Multiplicity option selected before outcome access.
- [ ] (Delta_{min}), critical-risk guardrails, precision target, and cost boundary approved.
- [ ] Reviewer overlap, calibration, and adjudication procedure frozen.
- [ ] Missingness, exclusions, retries, and deviations rules frozen.
- [ ] Analysis code, dependencies, and random seeds frozen and hashed.
- [ ] Independent confirmation data separated from feasibility-pilot data.
