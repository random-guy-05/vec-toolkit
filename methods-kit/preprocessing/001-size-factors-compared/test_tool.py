import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestSizeFactors(unittest.TestCase):
    def test_exact_recovery_without_noise_or_composition_change(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            sf = np.exp(rng.normal(0, 0.5, 120))
            sf /= sf.mean()
            mu = np.exp(rng.normal(np.log(20), 1, 80))
            X = np.outer(sf, mu)
            for f in (tool.library_size_factors, tool.median_of_ratios_factors, lambda Z: tool.deconvolution_factors(Z, sizes=(11, 21, 31))):
                self.assertTrue(np.allclose(f(X), sf, rtol=1e-6))

    def test_library_size_bias_matches_closed_form(self):
        for seed in range(1, 6):
            X, sf, typ, mu, mu_b = tool.simulate(seed, regime="dense")
            pred = np.log(mu_b.sum() / mu.sum())
            got = tool.evaluate(tool.library_size_factors(X), sf, typ)["type_bias_log"]
            self.assertAlmostEqual(got, pred, delta=0.06)
            self.assertGreater(got, 0.4)

    def test_deconvolution_removes_composition_bias(self):
        for seed in range(1, 6):
            for regime in ("dense", "sparse"):
                X, sf, typ, mu, mu_b = tool.simulate(seed, regime=regime)
                lib = tool.evaluate(tool.library_size_factors(X), sf, typ)
                dec = tool.evaluate(tool.deconvolution_factors(X), sf, typ)
                self.assertLess(abs(dec["type_bias_log"]), 0.15 * abs(lib["type_bias_log"]) + 0.02)
                self.assertLess(dec["within_type_log_sd"], 0.2)

    def test_median_of_ratios_helps_in_dense_data_and_fails_when_sparse(self):
        for seed in range(1, 5):
            X, sf, typ, *_ = tool.simulate(seed, regime="dense")
            m = tool.evaluate(tool.median_of_ratios_factors(X), sf, typ)["type_bias_log"]
            l = tool.evaluate(tool.library_size_factors(X), sf, typ)["type_bias_log"]
            self.assertLess(abs(m), 0.5 * abs(l))
        X[0, :] = 0
        with self.assertRaises(ValueError):
            tool.median_of_ratios_factors(X)

    def test_factors_have_mean_one(self):
        X, *_ = tool.simulate(3, regime="sparse")
        for f in (tool.library_size_factors, tool.deconvolution_factors):
            self.assertAlmostEqual(float(f(X).mean()), 1.0, places=9)

    def test_demo_runs(self):
        out = tool.run_demo(2)
        self.assertIn("deconvolution", out["sparse"])


if __name__ == "__main__":
    unittest.main()
