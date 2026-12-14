"""Tests for the Fold in machine learning.

The arithmetic is exact throughout, so every assertion here is `==` and
none of them is a tolerance.
"""
import unittest
from fractions import Fraction

from ml.fold_ml import (
    FIELD_MAP,
    ZONES,
    Claim,
    Ledger,
    ZoneError,
    accuracy,
    augment,
    build_ledger,
    compose,
    fit_group_invariant,
    fit_linear,
    fixed_set,
    group_average,
    identity,
    is_involution,
    reynolds,
    run_experiment,
    sign,
    solve_exact,
    accuracy_gap_counterexample,
)


class ReynoldsTests(unittest.TestCase):
    def test_average_is_idempotent(self):
        sigma = (1, 0)
        once = reynolds([Fraction(3), Fraction(5)], sigma)
        self.assertEqual(reynolds(once, sigma), once)

    def test_average_lands_on_the_crease(self):
        sigma = (1, 0)
        self.assertEqual(reynolds([Fraction(3), Fraction(5)], sigma), [Fraction(4), Fraction(4)])

    def test_average_is_invariant(self):
        sigma = (2, 1, 0)
        values = [Fraction(1), Fraction(2), Fraction(6)]
        pooled = reynolds(values, sigma)
        self.assertEqual([pooled[sigma[i]] for i in range(3)], pooled)

    def test_crease_is_the_image_of_the_average(self):
        sigma = (0, 1, 2, 3)
        crease = fixed_set(sigma)
        self.assertEqual(crease, (0, 1, 2, 3))
        for value in (Fraction(-1), Fraction(0), Fraction(1, 2)):
            self.assertEqual(reynolds([value] * 4, sigma), [value] * 4)

    def test_non_involution_is_rejected(self):
        with self.assertRaises(ValueError):
            reynolds([Fraction(1), Fraction(2), Fraction(3)], (1, 2, 0))

    def test_involution_check(self):
        self.assertTrue(is_involution((1, 0)))
        self.assertFalse(is_involution((1, 2, 0)))

    def test_composition(self):
        sigma = (1, 0)
        self.assertEqual(compose(sigma, sigma), identity(2))


class GroupAverageTests(unittest.TestCase):
    def test_rotation_average_is_a_projection(self):
        group = ((0, 1, 2), (1, 2, 0), (2, 0, 1))
        values = [Fraction(1), Fraction(2), Fraction(6)]
        once = group_average(values, group)
        self.assertEqual(group_average(once, group), once)

    def test_rotation_average_is_constant_on_the_orbit(self):
        group = ((0, 1, 2), (1, 2, 0), (2, 0, 1))
        values = [Fraction(0), Fraction(3), Fraction(9)]
        pooled = group_average(values, group)
        self.assertEqual(pooled, [Fraction(4)] * 3)

    def test_empty_group_is_rejected(self):
        with self.assertRaises(ValueError):
            group_average([Fraction(1)], ())


class LinearAlgebraTests(unittest.TestCase):
    def test_solves_an_exact_system(self):
        solution = solve_exact(
            [[Fraction(2), Fraction(1)], [Fraction(1), Fraction(3)]],
            [Fraction(5), Fraction(10)],
        )
        self.assertEqual(solution, [Fraction(1), Fraction(3)])

    def test_singular_system_is_rejected(self):
        with self.assertRaises(ValueError):
            solve_exact([[Fraction(1), Fraction(2)], [Fraction(2), Fraction(4)]], [Fraction(1), Fraction(2)])

    def test_fit_recovers_a_separable_rule(self):
        points = [
            (Fraction(1), Fraction(0)),
            (Fraction(0), Fraction(1)),
            (Fraction(-1), Fraction(-1)),
        ]
        weights = fit_linear(points, [Fraction(1), Fraction(1), Fraction(-1)])
        predictions = [
            sign(weights[0] + weights[1] * x + weights[2] * y) for x, y in points
        ]
        self.assertEqual(predictions, [1, 1, -1])

    def test_fit_rejects_a_singular_sample(self):
        with self.assertRaises(ValueError):
            fit_linear(
                [(Fraction(1), Fraction(0)), (Fraction(-1), Fraction(0))],
                [Fraction(1), Fraction(-1)],
            )

    def test_accuracy_is_a_fraction(self):
        self.assertEqual(accuracy([1, -1, 1], [1, -1, -1]), Fraction(2, 3))


class ExperimentTests(unittest.TestCase):
    def test_experiment_is_invariant(self):
        result = run_experiment()
        self.assertTrue(result["invariant"])

    def test_accuracies_are_exact_fractions(self):
        result = run_experiment()
        self.assertIsInstance(result["accuracy_plain"], Fraction)
        self.assertIsInstance(result["accuracy_pooled"], Fraction)
        self.assertGreaterEqual(result["accuracy_plain"], Fraction(0))
        self.assertLessEqual(result["accuracy_plain"], Fraction(1))

    def test_gap_counterexample_is_real(self):
        gap = accuracy_gap_counterexample()
        self.assertEqual(gap["mean_of_accuracies"], Fraction(1, 2))
        self.assertEqual(gap["accuracy_of_mean"], Fraction(1))

    def test_pooled_scores_are_zero_on_the_counterexample(self):
        gap = accuracy_gap_counterexample()
        self.assertEqual(gap["pooled_scores"], [Fraction(0), Fraction(0)])

    def test_augmented_fit_weights_are_fixed_by_the_swap(self):
        result = run_experiment()
        weights = result["weights_augmented"]
        self.assertEqual(weights[1], weights[2])
        self.assertTrue(result["augmented_invariant"])

    def test_augmented_accuracy_is_an_exact_fraction(self):
        result = run_experiment()
        self.assertIsInstance(result["accuracy_augmented"], Fraction)


class AugmentationTests(unittest.TestCase):
    def test_orbit_expansion_doubles_the_sample(self):
        points, labels = augment(
            [(Fraction(1), Fraction(2))], [Fraction(1)], ((0, 1), (1, 0))
        )
        self.assertEqual(points, [(Fraction(1), Fraction(2)), (Fraction(2), Fraction(1))])
        self.assertEqual(labels, [Fraction(1), Fraction(1)])

    def test_orbit_expansion_rejects_a_wrong_width(self):
        with self.assertRaises(ValueError):
            augment([(Fraction(1), Fraction(2))], [Fraction(1)], ((0, 1, 2),))

    def test_group_fit_on_a_symmetric_rule_is_symmetric(self):
        weights = fit_group_invariant(
            [(Fraction(5), Fraction(1)), (Fraction(1), Fraction(5)), (Fraction(1), Fraction(1))],
            [Fraction(1), Fraction(1), Fraction(-1)],
            ((0, 1), (1, 0)),
        )
        self.assertEqual(weights[1], weights[2])
        self.assertGreater(weights[1], 0)
        for (x, y), expected in (((5, 1), 1), ((1, 1), -1)):
            score = weights[0] + weights[1] * x + weights[2] * y
            self.assertEqual(sign(score), expected)


class LedgerTests(unittest.TestCase):
    def test_exact_claim_without_check_is_rejected(self):
        with self.assertRaises(ZoneError):
            Claim("bad", "exact", "something true", "no check")

    def test_failing_check_is_rejected(self):
        with self.assertRaises(ZoneError):
            Claim("bad", "exact", "false", "a check", check=lambda: False)

    def test_rhyme_may_not_claim_a_proof(self):
        with self.assertRaises(ZoneError):
            Claim("bad", "rhyme", "this is proved", "resemblance only")

    def test_unknown_zone_is_rejected(self):
        with self.assertRaises(ZoneError):
            Claim("bad", "likely", "x", "y")

    def test_every_date_ledger_claim_passes(self):
        ledger: Ledger = build_ledger(run_experiment())
        self.assertEqual(len(ledger.claims), 7)
        counts = ledger.by_zone()
        self.assertEqual(counts["exact"], 5)
        self.assertEqual(counts["reformulation"], 1)
        self.assertEqual(counts["false friend"], 1)
        self.assertEqual(counts["rhyme"], 0)

    def test_field_map_rows_name_a_zone(self):
        for row in FIELD_MAP:
            self.assertEqual(len(row), 5)
            self.assertTrue(any(zone in row[4] for zone in ZONES), row)


if __name__ == "__main__":
    unittest.main()
