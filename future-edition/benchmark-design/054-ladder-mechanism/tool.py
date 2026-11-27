"""The Ladder mechanism (Blum & Hardt 2015) as a leaderboard release rule.

Ladder: keep the best released score R. For a new submission with holdout score s,
release round_to_eta(s) only if s > R + eta, otherwise release R again. The attacker of
item 046 (random vectors + majority vote) learns almost nothing; an honest team whose
real improvements exceed eta is still tracked.
"""
import argparse
import json

import numpy as np


class Ladder:
    def __init__(self, eta):
        self.eta, self.best = eta, -np.inf

    def release(self, score):
        if score > self.best + self.eta:
            self.best = round(score / self.eta) * self.eta
        return self.best


class Naive:
    def __init__(self):
        self.best = -np.inf

    def release(self, score):
        self.best = max(self.best, score)
        return score


def boosting_attack(y, k, rng, board):
    n = len(y)
    Q = rng.integers(0, 2, size=(k, n))
    keep, prev = [], -np.inf
    for q in Q:
        r = board.release(float((q == y).mean()))
        if (isinstance(board, Naive) and r > 0.5) or (isinstance(board, Ladder) and r > prev):
            keep.append(q)
        prev = board.best
    keep = np.array(keep) if keep else Q[:1]
    vote = keep.mean(0)
    final = np.where(vote == 0.5, rng.integers(0, 2, n), (vote > 0.5).astype(int))
    shown = board.release(float((final == y).mean()))
    return float((final == y).mean()), max(board.best, shown) if isinstance(board, Ladder) else max(shown, board.best)


def honest_sequence(y, accs, rng, board):
    out = []
    for a in accs:
        pred = np.where(rng.random(len(y)) < a, y, 1 - y)
        out.append(board.release(float((pred == y).mean())))
    return out


def run_demo(seed, n=2000, k=500, eta=0.01, reps=20):
    rng = np.random.default_rng(seed)
    res = {}
    for name in ("naive", "ladder"):
        holdout_acc, board_best = [], []
        for _ in range(reps):
            y = rng.integers(0, 2, n)
            board = Naive() if name == "naive" else Ladder(eta)
            a, b = boosting_attack(y, k, rng, board)
            holdout_acc.append(a); board_best.append(b)
        res[name] = {"attack_final_holdout_acc": round(float(np.mean(holdout_acc)), 4),
                     "attack_board_best": round(float(np.mean(board_best)), 4),
                     "true_acc_of_attack": 0.5}
    accs = [0.55, 0.555, 0.58, 0.582, 0.62, 0.65]
    y = rng.integers(0, 2, n)
    res["honest_team"] = {"true_accuracies": accs,
                          "ladder_released": [round(v, 4) for v in honest_sequence(y, accs, rng, Ladder(eta))]}
    res["eta"] = eta; res["holdout_size"] = n; res["attack_submissions"] = k
    return res


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
