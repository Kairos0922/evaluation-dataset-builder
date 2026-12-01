"""Offline contract tests for the E1 factorial design simulator."""
import unittest

from scripts.simulate_e1_factorial_design import (
    ARMS,
    _mean_contrasts,
    build_parser,
    run_simulation,
)


class E1FactorialSimulationTests(unittest.TestCase):
    def test_factorial_contrasts_recover_known_arm_means(self):
        # A=.60, B=.70, C=.65, D=.80 => C=.125, G=.075, interaction=.05
        means = dict(zip(ARMS, (0.60, 0.70, 0.65, 0.80)))
        contrasts = _mean_contrasts(means)
        self.assertAlmostEqual(contrasts["delta_C"], 0.125)
        self.assertAlmostEqual(contrasts["delta_G"], 0.075)
        self.assertAlmostEqual(contrasts["delta_CG"], 0.05)

    def test_simulation_is_reproducible_for_fixed_seed(self):
        args = build_parser().parse_args([
            "--clusters", "4",
            "--briefs-per-cluster", "2",
            "--candidates-per-arm", "8",
            "--replications", "3",
            "--bootstrap-replicates", "100",
            "--seed", "77",
        ])
        first = run_simulation(args)
        second = run_simulation(args)
        self.assertEqual(first["report_id"], second["report_id"])
        self.assertEqual(first["operating_characteristics"], second["operating_characteristics"])
        self.assertEqual(first["evidence_level"], "SIMULATION_ONLY")
        self.assertEqual(first["status"], "SIMULATION_COMPLETE_NOT_EMPIRICAL")

    def test_report_exposes_cluster_and_candidate_units(self):
        args = build_parser().parse_args([
            "--clusters", "3",
            "--briefs-per-cluster", "2",
            "--candidates-per-arm", "5",
            "--replications", "2",
            "--bootstrap-replicates", "100",
        ])
        report = run_simulation(args)
        self.assertEqual(report["design"]["independent_task_briefs"], 6)
        self.assertEqual(report["design"]["total_candidate_outcomes_per_replication"], 120)
        self.assertEqual(set(report["operating_characteristics"]), {
            "delta_C", "delta_G", "delta_CG"
        })

    def test_rejects_design_that_would_require_probability_clipping(self):
        args = build_parser().parse_args([
            "--baseline", "0.95",
            "--delta-c", "0.10",
            "--replications", "2",
            "--bootstrap-replicates", "100",
        ])
        with self.assertRaisesRegex(ValueError, "probability above one"):
            run_simulation(args)

    def test_requires_at_least_two_independent_clusters(self):
        args = build_parser().parse_args([
            "--clusters", "1",
            "--replications", "2",
            "--bootstrap-replicates", "100",
        ])
        with self.assertRaisesRegex(ValueError, "clusters>=2"):
            run_simulation(args)


if __name__ == "__main__":
    unittest.main()
