import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def random_network(n, k, rng):
    """Kauffman-style random network: each gene reads k random genes through a random truth table."""
    names = ["g%d" % i for i in range(n)]
    rules = {}
    for g in names:
        inputs = [names[j] for j in rng.choice(n, k, replace=False)]
        table = rng.integers(0, 2, 2 ** k)
        rules[g] = (lambda x, inp=inputs, tab=table: tab[sum(x[v] << i for i, v in enumerate(inp))])
    return tool.BooleanNetwork(names, rules)


def brute_sync_attractors(succ):
    """Iterate every state 2^n times (surely inside its cycle), then collect the cycle."""
    m = len(succ)
    cycles = set()
    for s in range(m):
        for _ in range(m):
            s = succ[s]
        cyc, t = [s], succ[s]
        while t != s:
            cyc.append(t)
            t = succ[t]
        cycles.add(tuple(sorted(cyc)))
    return cycles


def brute_async_attractors(net):
    """A state is in an attractor iff every state it can reach can reach it back."""
    out = tool.asynchronous_graph(net)
    m = len(out)
    reach = np.zeros((m, m), bool)
    for s in range(m):
        seen, todo = {s}, [s]
        while todo:
            v = todo.pop()
            for w in out[v]:
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
        reach[s, list(seen)] = True
    in_attr = [s for s in range(m) if all(reach[t, s] for t in np.nonzero(reach[s])[0])]
    groups = set()
    for s in in_attr:
        groups.add(tuple(sorted(np.nonzero(reach[s])[0].tolist())))
    return groups


class TestBooleanAttractors(unittest.TestCase):
    def test_sync_attractors_match_brute_force(self):
        for seed in range(6):
            net = random_network(7, 2, np.random.default_rng(seed))
            succ = net.successor_table()
            cycles, label = tool.synchronous_attractors(succ)
            self.assertEqual({tuple(c) for c in cycles}, brute_sync_attractors(succ))
            # basins partition the states and are closed under the update
            self.assertTrue(np.all(label >= 0))
            self.assertTrue(np.all(label[succ] == label))
            for k, c in enumerate(cycles):
                self.assertTrue(np.all(label[c] == k))

    def test_async_attractors_match_brute_force(self):
        for seed in range(6):
            net = random_network(6, 2, np.random.default_rng(100 + seed))
            got = {tuple(c) for c in tool.asynchronous_attractors(net)}
            self.assertEqual(got, brute_async_attractors(net))

    def test_fixed_points_agree_between_schemes(self):
        for seed in range(6):
            net = random_network(6, 3, np.random.default_rng(200 + seed))
            fp = tool.fixed_points(net.successor_table())
            singletons = sorted(c[0] for c in tool.asynchronous_attractors(net) if len(c) == 1)
            self.assertEqual(sorted(fp), singletons)

    def test_toggle_switch_sync_cycle_is_an_artefact(self):
        net = tool.toggle_network()
        cycles, _ = tool.synchronous_attractors(net.successor_table())
        # states coded A + 2B: 1 = A on, 2 = B on, 0 = both off, 3 = both on
        self.assertEqual(sorted(map(tuple, cycles)), [(0, 3), (1,), (2,)])
        self.assertEqual(sorted(map(tuple, tool.asynchronous_attractors(net))), [(1,), (2,)])

    def test_demo_circuit_memory_and_knockout(self):
        net = tool.demo_network()
        names = net.names
        after = tool.run(net, 20, np.zeros(net.n, int), [{"Sig": 1}] * 3 + [{"Sig": 0}] * 17)
        self.assertEqual(after[names.index("Fa")], 1)       # committed to fate A after signal removal
        self.assertEqual(after[names.index("Fb")], 0)
        cycles, _ = tool.synchronous_attractors(net.successor_table())
        self.assertEqual(sorted(len(c) for c in cycles), [1, 1, 4, 4])
        ko_cycles, _ = tool.synchronous_attractors(net.knockout("Fb").successor_table())
        self.assertTrue(all(len(c) == 1 for c in ko_cycles))  # no oscillating fate without Fb

    def test_bit_encoding_round_trip(self):
        codes = np.arange(64)
        self.assertTrue(np.array_equal(tool.to_code(tool.to_bits(codes, 6)), codes))


if __name__ == "__main__":
    unittest.main()
