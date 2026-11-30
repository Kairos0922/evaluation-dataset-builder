#!/usr/bin/env python3
"""E1 paired 2x2 factorial design simulator (SIMULATION_ONLY).

This tool explores precision and operating characteristics under an explicit,
bounded additive-probability data-generating process. It is not an analysis of
observed E1 data and does not select product thresholds or authorize a pilot.
Only the Python standard library is required.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

ARMS = ("A_C0G0", "B_C1G0", "C_C0G1", "D_C1G1")
CONTRASTS = ("delta_C", "delta_G", "delta_CG")


def _quantile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower, upper = math.floor(position), math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def _mean_contrasts(arm_means: dict[str, float]) -> dict[str, float]:
    a, b, c, d = (arm_means[key] for key in ARMS)
    return {
        "delta_C": ((b - a) + (d - c)) / 2.0,
        "delta_G": ((c - a) + (d - b)) / 2.0,
        "delta_CG": (d - c) - (b - a),
    }


def _brief_arm_yields(
    rng: random.Random,
    *,
    clusters: int,
    briefs_per_cluster: int,
    candidates_per_arm: int,
    baseline: float,
    source_sd: float,
    brief_sd: float,
    delta_c: float,
    delta_g: float,
    delta_cg: float,
) -> list[dict]:
    rows = []
    for cluster_index in range(clusters):
        source_effect = rng.uniform(-source_sd, source_sd)
        for brief_index in range(briefs_per_cluster):
            brief_effect = rng.uniform(-brief_sd, brief_sd)
            brief_id = f"F{cluster_index:04d}-B{brief_index:04d}"
            cluster_id = f"F{cluster_index:04d}"
            probabilities = {
                ARMS[0]: baseline + source_effect + brief_effect,
                ARMS[1]: baseline + source_effect + brief_effect + delta_c,
                ARMS[2]: baseline + source_effect + brief_effect + delta_g,
                ARMS[3]: baseline + source_effect + brief_effect + delta_c + delta_g + delta_cg,
            }
            for arm, probability in probabilities.items():
                successes = sum(rng.random() < probability for _ in range(candidates_per_arm))
                rows.append({
                    "source_family_id": cluster_id,
                    "task_brief_id": brief_id,
                    "arm": arm,
                    "valid": successes,
                    "total": candidates_per_arm,
                    "yield": successes / candidates_per_arm,
                })
    return rows


def _estimate(rows: list[dict]) -> tuple[dict[str, float], dict[str, float]]:
    by_arm: dict[str, list[float]] = {arm: [] for arm in ARMS}
    by_brief: dict[str, dict[str, float]] = {}
    for row in rows:
        by_brief.setdefault(row["task_brief_id"], {})[row["arm"]] = row["yield"]
    complete = [values for values in by_brief.values() if all(arm in values for arm in ARMS)]
    if not complete:
        raise ValueError("no complete four-arm task briefs")
    for values in complete:
        for arm in ARMS:
            by_arm[arm].append(values[arm])
    arm_means = {arm: statistics.mean(values) for arm, values in by_arm.items()}
    return arm_means, _mean_contrasts(arm_means)


def _cluster_bootstrap(
    rows: list[dict], *, replicates: int, rng: random.Random
) -> dict[str, list[float]]:
    clusters: dict[str, list[dict]] = {}
    for row in rows:
        clusters.setdefault(row["source_family_id"], []).append(row)
    cluster_ids = sorted(clusters)
    if len(cluster_ids) < 2:
        raise ValueError("cluster bootstrap requires at least two source-family clusters")
    values = {name: [] for name in CONTRASTS}
    for _ in range(replicates):
        sampled = [rng.choice(cluster_ids) for _ in cluster_ids]
        sample_rows = []
        for draw_index, cluster_id in enumerate(sampled):
            # Relabel duplicated draws so their briefs remain distinct resampling units.
            for row in clusters[cluster_id]:
                copied = dict(row)
                copied["task_brief_id"] = f"draw{draw_index}:{row['task_brief_id']}"
                copied["source_family_id"] = f"draw{draw_index}:{cluster_id}"
                sample_rows.append(copied)
        _, contrasts = _estimate(sample_rows)
        for name in CONTRASTS:
            values[name].append(contrasts[name])
    return values


def _validate_design(args: argparse.Namespace) -> None:
    if args.replications < 2 or args.bootstrap_replicates < 100:
        raise ValueError("replications must be >=2 and bootstrap-replicates >=100")
    if args.clusters < 2 or args.briefs_per_cluster < 1 or args.candidates_per_arm < 1:
        raise ValueError("require clusters>=2, briefs-per-cluster>=1, candidates-per-arm>=1")
    if not 0.0 < args.baseline < 1.0:
        raise ValueError("baseline must be between 0 and 1")
    if args.source_sd < 0 or args.brief_sd < 0:
        raise ValueError("source-sd and brief-sd must be non-negative")
    # Bounded effects make the additive-probability DGP exact (no clipping).
    max_shift = args.source_sd + args.brief_sd
    treatment_shifts = (0.0, args.delta_c, args.delta_g, args.delta_c + args.delta_g + args.delta_cg)
    if min(args.baseline + min(treatment_shifts) - max_shift,
           args.baseline + max(treatment_shifts) + max_shift) < 0.0:
        raise ValueError("DGP can produce probability below zero; reduce effects/SDs or change baseline")
    if max(args.baseline + min(treatment_shifts) - max_shift,
           args.baseline + max(treatment_shifts) + max_shift) > 1.0:
        raise ValueError("DGP can produce probability above one; reduce effects/SDs or change baseline")


def run_simulation(args: argparse.Namespace) -> dict:
    _validate_design(args)
    rng = random.Random(args.seed)
    target = {"delta_C": args.delta_c, "delta_G": args.delta_g, "delta_CG": args.delta_cg}
    estimates = {name: [] for name in CONTRASTS}
    widths = {name: [] for name in CONTRASTS}
    coverages = {name: [] for name in CONTRASTS}
    rejects_zero = {name: 0 for name in CONTRASTS}
    bootstrap_failures = 0

    for replication in range(args.replications):
        rows = _brief_arm_yields(
            rng, clusters=args.clusters, briefs_per_cluster=args.briefs_per_cluster,
            candidates_per_arm=args.candidates_per_arm, baseline=args.baseline,
            source_sd=args.source_sd, brief_sd=args.brief_sd,
            delta_c=args.delta_c, delta_g=args.delta_g, delta_cg=args.delta_cg,
        )
        _, point = _estimate(rows)
        boot = _cluster_bootstrap(
            rows, replicates=args.bootstrap_replicates,
            rng=random.Random(args.seed + 1_000_003 + replication),
        )
        for name in CONTRASTS:
            lower, upper = _quantile(boot[name], 0.025), _quantile(boot[name], 0.975)
            estimates[name].append(point[name])
            widths[name].append(upper - lower)
            covered = lower <= target[name] <= upper
            coverages[name].append(covered)
            if lower > 0.0 or upper < 0.0:
                rejects_zero[name] += 1

    summaries = {}
    for name in CONTRASTS:
        summaries[name] = {
            "true_effect": target[name],
            "mean_estimated_effect": statistics.mean(estimates[name]),
            "bias": statistics.mean(estimates[name]) - target[name],
            "mean_95pct_interval_width": statistics.mean(widths[name]),
            "empirical_coverage_of_true_effect": statistics.mean(coverages[name]),
            "probability_interval_excludes_zero": rejects_zero[name] / args.replications,
            "interpretation_note": "Operating characteristics under this specified simulation DGP only; not observed E1 evidence.",
        }

    design = {
        "clusters": args.clusters,
        "briefs_per_cluster": args.briefs_per_cluster,
        "independent_task_briefs": args.clusters * args.briefs_per_cluster,
        "candidates_per_arm_per_brief": args.candidates_per_arm,
        "total_candidate_outcomes_per_replication": args.clusters * args.briefs_per_cluster * args.candidates_per_arm * 4,
        "baseline_probability": args.baseline,
        "source_family_uniform_effect_half_width": args.source_sd,
        "task_brief_uniform_effect_half_width": args.brief_sd,
        "true_factorial_effects": target,
        "response_model": "Bernoulli(p); p=baseline+shared_source_effect+shared_brief_effect+C*delta_C+G*delta_G+C*G*delta_CG",
        "clipping": "none; design rejected if any possible probability falls outside [0,1]",
    }
    identity = {"design": design, "replications": args.replications,
                "bootstrap_replicates": args.bootstrap_replicates, "seed": args.seed}
    digest = hashlib.sha256(json.dumps(identity, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return {
        "report_schema_version": "0.1.0",
        "report_id": "e1-sap-simulation-" + digest[:16],
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "evidence_level": "SIMULATION_ONLY",
        "status": "SIMULATION_COMPLETE_NOT_EMPIRICAL",
        "seed": args.seed,
        "replications": args.replications,
        "bootstrap_replicates_per_replication": args.bootstrap_replicates,
        "design": design,
        "operating_characteristics": summaries,
        "limitations": [
            "The DGP assumes a bounded additive probability model with common source-family and task-brief effects shared across all four arms.",
            "It does not model treatment-dependent candidate counts, reviewer disagreement, adjudication error, informative missingness, treatment failures, or cost.",
            "The cluster bootstrap is evaluated only under this DGP and these design settings; empirical coverage is not guaranteed for real data.",
            "Probability of excluding zero is not a decision threshold and is not a recommendation to select a sample size.",
            "No Delta_min, risk tolerance, budget threshold, or target population is inferred or selected.",
            "Simulation does not authorize or substitute for an E1 pilot, independent review, or preregistration."
        ],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clusters", type=int, default=20, help="independent source-family clusters for a single design point")
    parser.add_argument("--cluster-grid", help="comma-separated source-family cluster counts; emits a precision/power curve")
    parser.add_argument("--briefs-per-cluster", type=int, default=2)
    parser.add_argument("--candidates-per-arm", type=int, default=10)
    parser.add_argument("--replications", type=int, default=200)
    parser.add_argument("--bootstrap-replicates", type=int, default=300)
    parser.add_argument("--baseline", type=float, default=0.65)
    parser.add_argument("--source-sd", type=float, default=0.04)
    parser.add_argument("--brief-sd", type=float, default=0.03)
    parser.add_argument("--delta-c", type=float, default=0.05)
    parser.add_argument("--delta-g", type=float, default=0.05)
    parser.add_argument("--delta-cg", type=float, default=0.0)
    parser.add_argument("--seed", type=int, default=20261130)
    parser.add_argument("--output", type=Path)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.cluster_grid:
        cluster_counts = [int(value.strip()) for value in args.cluster_grid.split(",") if value.strip()]
        if not cluster_counts or any(value < 2 for value in cluster_counts):
            raise SystemExit("--cluster-grid must contain comma-separated integers >=2")
        cluster_counts = sorted(set(cluster_counts))
        points = []
        for cluster_count in cluster_counts:
            point_args = argparse.Namespace(**vars(args))
            point_args.clusters = cluster_count
            point_args.cluster_grid = None
            points.append(run_simulation(point_args))
        report = {
            "report_schema_version": "0.1.0",
            "report_id": "e1-sap-design-grid-" + hashlib.sha256(
                json.dumps([point["report_id"] for point in points]).encode()
            ).hexdigest()[:16],
            "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "evidence_level": "SIMULATION_ONLY",
            "status": "SIMULATION_GRID_COMPLETE_NOT_EMPIRICAL",
            "cluster_counts": cluster_counts,
            "design_points": points,
            "interpretation": "Compare interval width and interval-excludes-zero frequency across cluster counts. This is a DGP-specific operating-characteristic curve, not a recommended sample size or empirical E1 result."
        }
    else:
        report = run_simulation(args)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
