# E1 Factorial Design Simulation Tool

**Implementation:** `scripts/simulate_e1_factorial_design.py`  
**Evidence label:** `SIMULATION_ONLY`  
**Status:** Offline executable instrument; not a preregistration, not an empirical result, and not authorization to run E1.

## Purpose

Explore how the E1 paired 2×2 factorial design's interval width and interval-excludes-zero frequency change as the number of independent source-family clusters changes. The simulator uses the same estimands as the SAP: equal-task-brief-weighted arm means and the additive risk-difference contrasts `delta_C`, `delta_G`, and `delta_CG`.

It uses only the Python standard library. No model endpoint, external service, real task data, expert reviewer, or Agent runtime is called.

## Example: cluster-count curve

Run from the repository root:

```bash
python scripts/simulate_e1_factorial_design.py \
  --cluster-grid 8,12,20,30,40 \
  --briefs-per-cluster 2 \
  --candidates-per-arm 10 \
  --replications 200 \
  --bootstrap-replicates 300 \
  --baseline 0.65 \
  --source-sd 0.04 \
  --brief-sd 0.03 \
  --delta-c 0.05 \
  --delta-g 0.05 \
  --delta-cg 0.00 \
  --seed 20261130 \
  --output artifacts/e1-design-curve.json
```

The output contains one result per cluster-count point. For each contrast it reports:
- mean estimated effect and bias against the DGP's known effect;
- mean width of the cluster-bootstrap 95% percentile interval;
- empirical coverage of the known DGP effect across simulation replications;
- frequency with which the interval excludes zero.

A single design point can be run with `--clusters N` instead of `--cluster-grid`.

## Data-generating process

For each source family, draw one shared source effect; for each task brief nested within it, draw one shared brief effect. Both are shared across all four arms for that brief, preserving the paired design. Candidate outcomes are Bernoulli:

```text
p = baseline
  + source_family_effect
  + task_brief_effect
  + C * delta_C
  + G * delta_G
  + C * G * delta_CG
```

Source and brief effects are independent bounded Uniform(-sd, +sd) draws. The implementation rejects settings for which any possible probability falls outside [0,1]; it does not clip probabilities, because clipping would change the nominal factorial estimands.

For each simulated dataset, it computes the four arm means with equal weight per complete task brief. It resamples source-family clusters with replacement, keeping every brief and all four arms together, then forms percentile intervals for the three factorial contrasts.

## Important limitations

This is intentionally a first-order design diagnostic, not a complete power engine.

- It assumes the same candidate count in every brief-arm. It does not yet model treatment-dependent candidate yield or variable case counts.
- It assumes common source and brief effects across conditions and no treatment-by-source heterogeneity.
- It does not model reviewer disagreement, adjudication error, informative review missingness, generation failure, or cost.
- The interval-excludes-zero frequency is a DGP-specific operating characteristic, not a universal power guarantee or a product decision rule.
- Empirical interval coverage under this DGP does not establish coverage for real E1 data.
- It does not estimate `Delta_min`, risk guardrails, acceptable cost, target population, or sample size on the user's behalf.
- Simulation replications and candidate outcomes do not create additional real independent source families.

Before confirmatory use, the statistical reviewer must decide whether this DGP is sufficiently representative, add sensitivity scenarios for plausible nuisance structures, and freeze code/dependency hashes. The real task-frame sampling plan, reviewer allocation, missingness policy, multiplicity choice, `Delta_min`, risk limits, and precision target still require approval in the registration pack and SAP.

## Verification

Offline contract tests live in `tests/test_e1_factorial_simulation.py`. They cover factorial contrast arithmetic, deterministic seeding, output evidence labels, independent-unit accounting, and invalid probability settings. Passing those tests verifies code contracts only; it does not validate the simulator against real E1 data.
