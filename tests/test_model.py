"""Check structural behavior, local integration accuracy, and interpretation boundaries."""

import os
from pathlib import Path
import tempfile
import unittest

os.environ["MPLBACKEND"] = "Agg"

import numpy as np

import grace_state_vs_parametric as model
from run import reserve_output


class FixedNormal:
    """Condition on a finite normal-increment value; this is not a sampled frequency."""
    def __init__(self, value):
        self.value = value

    def standard_normal(self, size):
        return np.full(size, self.value)


class ModelTests(unittest.TestCase):
    def test_origin_is_fixed_without_basal_production(self):
        for k in (0.2, 0.5, 2.0):
            with self.subTest(k=k):
                np.testing.assert_array_equal(model.field(np.zeros(2), k, alpha=0.0), np.zeros(2))

    def test_basal_production_moves_the_origin(self):
        for k in (0.2, 0.5, 2.0):
            with self.subTest(k=k):
                np.testing.assert_array_equal(model.field(np.zeros(2), k), [0.01, 0.01])

    def test_rk4_refinement_agrees_for_short_trajectories(self):
        for k in (0.2, 0.5, 2.0):
            with self.subTest(k=k):
                _, medium = model.integrate(np.array([0.2, 0.1]), k, 2.0, dt=0.02)
                _, fine = model.integrate(np.array([0.2, 0.1]), k, 2.0, dt=0.01)
                np.testing.assert_allclose(medium[-1], fine[-1], rtol=0.0, atol=1e-5)

    def test_open_threshold_can_be_visited_in_closed_candidate(self):
        # A neighborhood around (+4,+4) has positive probability under ideal
        # Gaussian noise. Noise=2 is outside the supplied default test levels.
        self.assertTrue(model.simulate_noisy(
            [0.05, 0.05], model.K_CLOSED, t_end=0.01, noise=2.0,
            rng=FixedNormal(4.0), target="open",
        ))

    def test_closed_threshold_can_be_visited_in_open_candidate(self):
        # This checks the transition operator, not the frequency or persistence
        # of visits and not the existence of a deterministic closed attractor.
        self.assertTrue(model.simulate_noisy(
            [0.98, 0.98], model.K_OPEN, t_end=0.01, noise=2.0,
            rng=FixedNormal(-4.0), target="closed",
        ))

    def test_existing_results_are_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            sentinel = Path(directory) / "keep.txt"
            sentinel.write_text("existing results", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                reserve_output(Path(directory), "quick")
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "existing results")


if __name__ == "__main__":
    unittest.main()
