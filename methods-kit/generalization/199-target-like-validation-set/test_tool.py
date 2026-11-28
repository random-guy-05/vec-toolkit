import unittest

import numpy as np

from tool import make_domains, mmd2, select_model, split_adversarial, split_group_mmd, split_random


class TestTargetLikeValidation(unittest.TestCase):
    def test_mmd_agrees_with_closed_form_for_constant_groups(self):
        x = np.zeros((4, 1))
        y = np.ones((7, 1))
        np.testing.assert_allclose(mmd2(x, y, 1.), 2 - 2 * np.exp(-0.5))
        np.testing.assert_allclose(mmd2(x, x, 1.), 0.)

    def test_target_matching_holds_out_whole_groups(self):
        for seed in (2, 7, 13):
            rng = np.random.default_rng(seed)
            x, _, groups, target, _ = make_domains(rng, n_per=40)
            held = split_group_mmd(x, groups, target, 0.2, rng)
            np.testing.assert_array_equal(np.sort(held), np.flatnonzero(np.isin(groups, groups[held])))
            random = split_random(x, groups, target, 0.2, rng)
            classifier = split_adversarial(x, groups, target, 0.2, rng)
            self.assertGreater(x[held, 0].mean(), x[random, 0].mean() + 1.0)
            self.assertGreater(x[classifier, 0].mean(), x[random, 0].mean() + 1.0)

    def test_validation_outcome_does_not_affect_split(self):
        rng = np.random.default_rng(7)
        x, y, group, target, _ = make_domains(rng, n_per=20)
        errs, held = select_model(x, y, group, target, "group_mmd", 0.2,
                                  np.random.default_rng(1), degrees=(1, 2, 3))
        y[held] += 100.
        new_errors, new_held = select_model(x, y, group, target, "group_mmd", 0.2,
                                            np.random.default_rng(1), degrees=(1, 2, 3))
        np.testing.assert_array_equal(held, new_held)
        self.assertTrue(np.all(new_errors > errs + 9000))
