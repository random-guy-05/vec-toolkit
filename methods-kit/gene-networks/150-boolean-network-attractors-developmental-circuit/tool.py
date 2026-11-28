#!/usr/bin/env python3
"""Methods Kit 150: Boolean-network attractors for a toy developmental circuit.

Each gene is ON or OFF and its next value is a logical rule of its regulators. The long-run
behaviours of such a network (its attractors: fixed points and cycles) are read as stable cell
states, and the set of states that flow into an attractor is its basin. For a network of N genes
there are 2^N states, so for small circuits every attractor can be found exactly.

Two update schemes are implemented:
  synchronous   all genes update at once; every state has one successor, so the state graph is a
                functional graph and its cycles are the attractors.
  asynchronous  one gene updates at a time (any of them); the attractors are the terminal strongly
                connected components of the state transition graph.
Fixed points are the same under both schemes; cycles can differ.

The demo circuit is invented: a signal Sig biases a choice between two mutually repressing fate
regulators Fa and Fb, each with a marker (Ma, Mb), and fate B switches on a two-gene negative loop
(Cy, Dy) that oscillates. All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


# --------------------------------------------------------------------------- state encoding
def to_bits(code, n):
    """Integer state -> array of n bits (gene 0 is the least significant bit)."""
    return (np.asarray(code)[..., None] >> np.arange(n)) & 1


def to_code(bits):
    bits = np.asarray(bits, dtype=np.int64)
    return (bits << np.arange(bits.shape[-1])).sum(-1)


class BooleanNetwork:
    """names: list of genes; rule(x) maps a dict of 0/1 values to the dict of next values."""

    def __init__(self, names, rules):
        self.names = list(names)
        self.rules = rules            # dict gene -> function(dict) -> bool
        self.n = len(names)

    def update(self, bits):
        x = dict(zip(self.names, (int(b) for b in bits)))
        return np.array([int(bool(self.rules[g](x))) for g in self.names])

    def successor_table(self):
        """Synchronous successor of every state, as an int array of length 2^n."""
        all_bits = to_bits(np.arange(2 ** self.n), self.n)
        return np.array([to_code(self.update(b)) for b in all_bits])

    def knockout(self, gene, value=0):
        rules = dict(self.rules)
        rules[gene] = lambda x, v=value: v
        return BooleanNetwork(self.names, rules)


# --------------------------------------------------------------------------- synchronous
def synchronous_attractors(succ):
    """Attractors (cycles of the functional graph) and the basin label of every state.

    Walk from each unvisited state until reaching a visited one; if it was visited on this walk,
    the repeated part is a new cycle. Returns (list of cycles as sorted state lists, label array).
    """
    m = len(succ)
    label = np.full(m, -1)
    cycles = []
    for s0 in range(m):
        if label[s0] >= 0:
            continue
        path, on_path = [], {}
        s = s0
        while label[s] < 0 and s not in on_path:
            on_path[s] = len(path)
            path.append(s)
            s = succ[s]
        if label[s] >= 0:
            lab = label[s]
        else:                                   # closed a new cycle at s
            lab = len(cycles)
            cycles.append(sorted(path[on_path[s]:]))
        for v in path:
            label[v] = lab
    return cycles, label


# --------------------------------------------------------------------------- asynchronous
def asynchronous_graph(net):
    """Edges of the asynchronous state graph: state -> states differing in one updated gene."""
    m = 2 ** net.n
    out = [[] for _ in range(m)]
    for s in range(m):
        b = to_bits(s, net.n)
        nb = net.update(b)
        for i in np.nonzero(nb != b)[0]:
            out[s].append(s ^ (1 << int(i)))
    return out


def strongly_connected_components(out):
    """Tarjan's algorithm, iterative. Returns a component id for every node."""
    m = len(out)
    index, low, comp = [-1] * m, [0] * m, [-1] * m
    stack, on_stack, counter, ncomp = [], [False] * m, 0, 0
    for root in range(m):
        if index[root] >= 0:
            continue
        work = [(root, 0)]
        while work:
            v, i = work.pop()
            if i == 0:
                index[v] = low[v] = counter
                counter += 1
                stack.append(v)
                on_stack[v] = True
            recurse = False
            for j in range(i, len(out[v])):
                w = out[v][j]
                if index[w] < 0:
                    work.append((v, j + 1))
                    work.append((w, 0))
                    recurse = True
                    break
                if on_stack[w]:
                    low[v] = min(low[v], index[w])
            if recurse:
                continue
            if low[v] == index[v]:
                while True:
                    w = stack.pop()
                    on_stack[w] = False
                    comp[w] = ncomp
                    if w == v:
                        break
                ncomp += 1
            if work:
                u = work[-1][0]
                low[u] = min(low[u], low[v])
    return np.array(comp)


def asynchronous_attractors(net):
    """Terminal SCCs (no edge leaves them) as sorted state lists."""
    out = asynchronous_graph(net)
    comp = strongly_connected_components(out)
    terminal = np.ones(comp.max() + 1, bool)
    for s, nbrs in enumerate(out):
        for t in nbrs:
            if comp[t] != comp[s]:
                terminal[comp[s]] = False
    return [sorted(np.nonzero(comp == c)[0].tolist()) for c in np.nonzero(terminal)[0]]


def fixed_points(succ):
    return [int(s) for s in np.nonzero(succ == np.arange(len(succ)))[0]]


# --------------------------------------------------------------------------- demo circuit
def demo_network():
    names = ["Sig", "Fa", "Fb", "Ma", "Mb", "Cy", "Dy"]
    rules = {
        "Sig": lambda x: x["Sig"],                                   # external input, held fixed
        "Fa": lambda x: (x["Sig"] or x["Fa"]) and not x["Fb"],      # induced by signal, self-sustaining
        "Fb": lambda x: (not x["Sig"] or x["Fb"]) and not x["Fa"],  # default fate, self-sustaining
        "Ma": lambda x: x["Fa"],
        "Mb": lambda x: x["Fb"],
        "Cy": lambda x: x["Fb"] and not x["Dy"],                     # negative loop gated by Fb
        "Dy": lambda x: x["Cy"],
    }
    return BooleanNetwork(names, rules)


def toggle_network():
    """Two genes that repress each other, no self-activation."""
    return BooleanNetwork(["A", "B"], {"A": lambda x: not x["B"], "B": lambda x: not x["A"]})


def describe(net, cycle):
    bits = to_bits(np.array(cycle), net.n)
    on_always = [g for g, c in zip(net.names, bits.T) if c.all()]
    varying = [g for g, c in zip(net.names, bits.T) if 0 < c.sum() < len(c)]
    return {"length": len(cycle), "genes_on": on_always, "genes_cycling": varying}


def run(net, steps, start_bits, inputs=None):
    """Synchronous trajectory; inputs is an optional list of {gene: value} overrides per step."""
    b = np.array(start_bits)
    for t in range(steps):
        if inputs is not None and t < len(inputs):
            for g, v in inputs[t].items():
                b[net.names.index(g)] = v
        b = net.update(b)
    return b


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    net = demo_network()
    succ = net.successor_table()
    cycles, label = synchronous_attractors(succ)
    sig = to_bits(np.arange(len(succ)), net.n)[:, 0]
    sync = []
    for k, c in enumerate(cycles):
        d = describe(net, c)
        in_basin = label == k
        d["basin_fraction_of_all_states"] = _r(in_basin.mean())
        d["basin_fraction_given_signal"] = _r(in_basin[sig == 1].mean())
        d["basin_fraction_given_no_signal"] = _r(in_basin[sig == 0].mean())
        sync.append(d)
    asyn = [describe(net, c) for c in asynchronous_attractors(net)]

    ko = net.knockout("Fb")
    ko_cycles, _ = synchronous_attractors(ko.successor_table())

    # commitment: a naive cell (everything off) given a 3-step signal pulse, then signal removed
    naive = np.zeros(net.n, int)
    pulse = [{"Sig": 1}] * 3 + [{"Sig": 0}] * 17
    after_pulse = run(net, 20, naive, pulse)
    no_pulse = run(net, 20, naive, [{"Sig": 0}] * 20)

    # random starting states, as a population of cells with random initial gene states
    starts = rng.integers(0, len(succ), 1000)
    pop = np.bincount(label[starts], minlength=len(cycles)) / len(starts)

    tg = toggle_network()
    tg_sync, _ = synchronous_attractors(tg.successor_table())
    tg_async = asynchronous_attractors(tg)
    return {
        "item": "150-boolean-network-attractors-developmental-circuit", "seed": seed,
        "genes": net.names, "n_states": int(len(succ)),
        "synchronous_attractors": sync,
        "asynchronous_attractors": asyn,
        "fixed_points_same_in_both_schemes": sorted(fixed_points(succ)) ==
        sorted(c[0] for c in asynchronous_attractors(net) if len(c) == 1),
        "fraction_of_1000_random_cells_per_sync_attractor": [_r(v, 3) for v in pop],
        "naive_cell_after_3_step_signal_pulse": {g: int(v) for g, v in zip(net.names, after_pulse)},
        "naive_cell_without_signal": {g: int(v) for g, v in zip(net.names, no_pulse)},
        "fb_knockout_sync_attractors": [describe(ko, c) for c in ko_cycles],
        "toggle_switch": {"sync_attractor_lengths": [len(c) for c in tg_sync],
                          "async_attractor_lengths": [len(c) for c in tg_async]},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
