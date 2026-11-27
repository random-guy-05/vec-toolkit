import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_090_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 12)


class TestState(unittest.TestCase):
    def test_all_states_both_dtypes(self):
        for s in SEEDS:
            r = T.run(s)
            self.assertTrue(r["all_correct"], [x for x in r["results"] if x["true"] != x["detected"]])

    def test_target_recovered(self):
        for s in SEEDS:
            for target in (1e4, 1e6):
                st = T.make_states(np.random.default_rng(s), target=target)
                for key in ("normalised_total", "log1p_normalised", "log2p_normalised"):
                    for dt in (np.float64, np.float32):
                        r = T.detect_state(st[key].astype(dt))
                        self.assertLess(abs(r["target_sum"] / target - 1), 1e-3, (s, key, dt))

    def test_perturbations_break_signatures(self):
        st = T.make_states(np.random.default_rng(3))
        noisy = st["raw_counts"] + 0.3
        self.assertNotEqual(T.detect_state(noisy)["state"], "raw_counts")
        cut = st["log1p_normalised"][:, :150]  # dropping genes breaks constant row sums
        self.assertNotEqual(T.detect_state(cut)["state"], "log1p_normalised")
        bad = st["raw_counts"].copy(); bad[0, 0] = np.nan
        self.assertEqual(T.detect_state(bad)["state"], "non_finite")


if __name__ == "__main__":
    unittest.main()
