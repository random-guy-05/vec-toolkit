import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

SEEDS = (1, 2, 7)
_CACHE = {}


def run(s):
    if s not in _CACHE:
        _CACHE[s] = tool.run(s)
    return _CACHE[s]


class TestHarness(unittest.TestCase):
    def test_copy_last_skill_is_exactly_zero(self):
        for s in SEEDS:
            for sc, res in run(s)["table"].items():
                for m in tool.METRICS:
                    self.assertEqual(res["copy_last"][m]["skill"], 0.0)

    def test_oracle_is_best_on_energy_when_the_stage_changes(self):
        for s in SEEDS:
            for sc, res in run(s)["table"].items():
                if sc in ("static_h3", "linear_h1"):  # both near the sampling floor
                    continue
                best = max(res[b]["energy"]["skill"] for b in res if b != "oracle_resample")
                self.assertGreaterEqual(res["oracle_resample"]["energy"]["skill"], best - 0.02, (s, sc))

    def test_trend_wins_linear_long_horizon_and_loses_ground_with_curvature(self):
        for s in SEEDS:
            t = run(s)["table"]
            self.assertEqual(run(s)["best_non_oracle_baseline"]["linear_h3"]["type_mean_rmse"], "linear_trend")
            lin = t["linear_h3"]["linear_trend"]["type_mean_rmse"]["skill"]
            cur = t["curved_h3"]["linear_trend"]["type_mean_rmse"]["skill"]
            self.assertGreater(lin, 0.7)
            self.assertLess(cur, lin - 0.2)

    def test_shrunk_trend_sits_between_copy_and_trend_on_linear_drift(self):
        for s in SEEDS:
            r = run(s)["table"]["linear_h3"]
            sh = r["shrunk_trend_0.5"]["type_mean_rmse"]["skill"]
            self.assertTrue(0.0 < sh < r["linear_trend"]["type_mean_rmse"]["skill"])

    def test_trend_loses_when_nothing_changes(self):
        for s in SEEDS:
            r = run(s)["table"]["static_h3"]
            self.assertLess(r["linear_trend"]["type_mean_rmse"]["skill"], 0.0)
            self.assertEqual(run(s)["best_non_oracle_baseline"]["static_h3"]["type_mean_rmse"], "train_mean")

    def test_registered_baseline_is_scored(self):
        def my_copy(train, t, rng, K):
            return train[max(train)]
        bl = {"copy_last": tool.copy_last, "my_copy": my_copy}
        sc = {"linear_h1": tool.SCENARIOS["linear_h1"]}
        r = tool.run(3, baselines=bl, scenarios=sc, replicates=2)
        for m in tool.METRICS:
            self.assertEqual(r["table"]["linear_h1"]["my_copy"][m]["skill"], 0.0)

    def test_summary_matches_table(self):
        r = run(7)
        sm = tool.summary(r)
        self.assertEqual(sm["skill"]["linear_h3"]["linear_trend"]["energy"],
                         r["table"]["linear_h3"]["linear_trend"]["energy"]["skill"])

    def test_deterministic(self):
        sc = {"linear_h1": tool.SCENARIOS["linear_h1"]}
        self.assertEqual(tool.run(4, scenarios=sc), tool.run(4, scenarios=sc))


if __name__ == "__main__":
    unittest.main()
