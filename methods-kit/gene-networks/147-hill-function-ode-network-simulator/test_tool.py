import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _one_gene(a=2.0, gamma=0.5, K=1.0, n=2.0, activated=True, leak=0.0):
    """Gene 0 constitutive input at fixed level via a=gamma*level; gene 1 regulated by it."""
    A = np.zeros((2, 2), bool)
    R = np.zeros((2, 2), bool)
    (A if activated else R)[1, 0] = True
    return tool.HillNetwork(["in", "g"], A, R, a=[gamma * 1.5, a], gamma=[gamma, gamma], K=np.full((2, 2), K), n=n, leak=leak)


class TestHillOde(unittest.TestCase):
    def test_hill_limits(self):
        self.assertAlmostEqual(float(tool.hill_act(1.0, 1.0, 3)), 0.5)
        self.assertAlmostEqual(float(tool.hill_act(0.0, 1.0, 3)), 0.0)
        self.assertGreater(float(tool.hill_act(100.0, 1.0, 3)), 0.999999)
        x = np.linspace(0, 5, 50)
        self.assertTrue(np.allclose(tool.hill_act(x, 1.3, 2) + tool.hill_rep(x, 1.3, 2), 1.0))

    def test_constitutive_gene_closed_form(self):
        for a, g in ((2.0, 0.5), (1.0, 1.3), (5.0, 0.2)):
            net = tool.HillNetwork(["g"], np.zeros((1, 1), bool), np.zeros((1, 1), bool), a=[a], gamma=[g])
            t, x = tool.rk4(net, [0.0], 6.0, dt=0.05)
            self.assertLess(np.abs(x[:, 0] - a / g * (1 - np.exp(-g * t))).max(), 1e-7)

    def test_rk4_is_fourth_order(self):
        net = tool.demo_network()
        x0 = np.zeros(5)
        ref = tool.rk4(net, x0, 3.0, dt=0.0025)[1][-1]
        errs = [np.abs(tool.rk4(net, x0, 3.0, dt=dt)[1][-1] - ref).max() for dt in (0.2, 0.1)]
        ratio = errs[0] / errs[1]
        self.assertTrue(10 < ratio < 24, ratio)

    def test_activation_steady_state_matches_root(self):
        for K, n in ((1.0, 2.0), (0.5, 3.0), (2.0, 1.0)):
            net = _one_gene(K=K, n=n)
            x, _ = tool.steady_state(net)
            level = x[0]
            self.assertAlmostEqual(level, 1.5, places=6)               # input a/gamma
            expect = 2.0 / 0.5 * level ** n / (K ** n + level ** n)
            self.assertAlmostEqual(x[1], expect, places=6)

    def test_repression_and_or_logic(self):
        x, _ = tool.steady_state(_one_gene(activated=False, K=1.0, n=2.0))
        self.assertAlmostEqual(x[1], 4.0 * 1.0 / (1.0 + 1.5 ** 2), places=6)
        A = np.zeros((3, 3), bool)
        A[2, 0] = A[2, 1] = True
        for logic, expect in (("and", 0.5 * 0.5), ("or", 1 - 0.5 * 0.5)):
            net = tool.HillNetwork(list("abc"), A, np.zeros((3, 3), bool), K=np.ones((3, 3)), n=1.0, logic=logic)
            self.assertAlmostEqual(float(net.regulation(np.array([1.0, 1.0, 0.0]))[2]), expect)

    def test_knockouts_move_targets_the_right_way(self):
        net = tool.demo_network()
        wt, _ = tool.steady_state(net)
        i = {g: k for k, g in enumerate(net.names)}
        ko_tb, _ = tool.steady_state(net.knockout("Tb"))
        ko_tc, _ = tool.steady_state(net.knockout("Tc"))
        ko_ta, _ = tool.steady_state(net.knockout("Ta"))
        self.assertLess(ko_tb[i["Out"]], 0.1 * wt[i["Out"]])      # activator lost
        self.assertGreater(ko_tc[i["Out"]], wt[i["Out"]])         # repressor lost
        self.assertAlmostEqual(ko_ta[i["Tb"]], 0.02 * 2.0 / 0.5, places=3)   # only leak production is left
        self.assertEqual(ko_ta[i["Ta"]], 0.0)

    def test_nonnegative_bounded_and_unique_attractor(self):
        net = tool.demo_network()
        ends = []
        for seed in range(5):
            x0 = np.random.default_rng(seed).uniform(0, 5, 5)
            _, xs = tool.rk4(net, x0, 80.0, dt=0.05)
            self.assertGreaterEqual(xs.min(), -1e-9)
            ends.append(xs[-1])
        self.assertLess(np.ptp(np.array(ends), axis=0).max(), 1e-5)
        self.assertTrue(np.all(ends[0] <= net.a / net.gamma + 1e-9))


if __name__ == "__main__":
    unittest.main()
