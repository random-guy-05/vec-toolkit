import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestVolumeNormalisation(unittest.TestCase):
    def test_closed_form_bias_of_raw_and_total_counts(self):
        for seed in range(5):
            sim = tool.simulate(seed)
            pred = tool.predicted_bias(sim)
            got = {k: tool.evaluate(f, sim["s_true"], sim["labels"])["type_range_log"]
                   for k, f in (("none", np.ones(len(sim["X"]))), ("total_counts", tool.library_size_factors(sim["X"])))}
            self.assertAlmostEqual(got["none"], pred["none"], delta=0.02)
            self.assertAlmostEqual(got["total_counts"], pred["total_counts"], delta=0.05)
            self.assertGreater(got["none"], 0.6)

    def test_volume_is_unbiased_and_its_noise_adds_in_quadrature(self):
        for seed in range(4):
            for err in (0.0, 0.2, 0.4):
                sim = tool.simulate(seed, vol_error_sd=err)
                ev = tool.evaluate(tool.volume_factors(sim["volume"]), sim["s_true"], sim["labels"])
                self.assertLess(ev["type_range_log"], 0.06)
                self.assertAlmostEqual(ev["within_type_log_sd"], np.sqrt(0.15 ** 2 + err ** 2), delta=0.025)

    def test_fitted_exponent_recovers_planted_power_and_shows_dilution(self):
        for seed in range(3):
            for b in (0.7, 1.0, 1.3):
                sim = tool.simulate(seed, b=b)
                self.assertAlmostEqual(tool.fit_volume_exponent(sim["X"], sim["volume"], sim["labels"]), b, delta=0.06)
            for err in (0.2, 0.35):
                sim = tool.simulate(seed, vol_error_sd=err)
                b_hat = tool.fit_volume_exponent(sim["X"], sim["volume"], sim["labels"])
                self.assertAlmostEqual(b_hat, 0.35 ** 2 / (0.35 ** 2 + err ** 2), delta=0.06)

    def test_hybrid_keeps_total_count_precision_and_volume_scale(self):
        for seed in range(4):
            sim = tool.simulate(seed, vol_error_sd=0.3)
            lab, s = sim["labels"], sim["s_true"]
            hyb = tool.evaluate(tool.hybrid_factors(sim["X"], sim["volume"], lab), s, lab)
            tot = tool.evaluate(tool.library_size_factors(sim["X"]), s, lab)
            self.assertAlmostEqual(hyb["within_type_log_sd"], tot["within_type_log_sd"], places=10)
            self.assertLess(hyb["type_range_log"], 0.06)
            self.assertLess(hyb["type_range_log"], 0.2 * tot["type_range_log"])

    def test_exact_recovery_and_unit_invariance(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            s = np.exp(rng.normal(0, 0.5, 300))
            conc = np.exp(rng.normal(0, 1, 40))
            X = np.outer(s, conc)                          # noiseless, one type, counts proportional to volume
            lab = np.zeros(300, int)
            for f in (tool.library_size_factors(X), tool.volume_factors(s), tool.volume_factors(1000.0 * s),
                      tool.hybrid_factors(X, 3.7 * s, lab)):
                self.assertTrue(np.allclose(f, s / np.exp(np.log(s).mean())))
            self.assertAlmostEqual(tool.fit_volume_exponent(X, 2.5 * s, lab), 1.0, places=10)

    def test_demo_reports_both_scenarios(self):
        out = tool.run_demo(3)
        self.assertLess(out["noisy_segmentation"]["fitted_exponent"], out["exact_volume"]["fitted_exponent"])


if __name__ == "__main__":
    unittest.main()
