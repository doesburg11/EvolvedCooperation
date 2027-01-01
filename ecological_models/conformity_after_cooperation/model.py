"""The world of conformist_punishment with an evolving learning rule, started from cheaters, with half over-grazers.

The rules of one period are imported, not copied. Added here: four types under mutation, long runs from all
defectors, and trials with one rare founder while individuals are born and die.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np
from numba import njit

from ecological_models.conformist_punishment import model as base
from ecological_models.conformist_punishment.model import EXCESS, MAJORITY, RANDOM, C, D, H, P, Params

WINDOW = 200  # periods per saved row


def arm(name: str, **kw) -> Params:
    """M majority copiers can arise, R random copiers can arise, P nobody but payoff learners; X punishment off,
    Z conflicts by a fair coin, N all payoffs equal."""
    b = Params(f=0.0, evolve=True, **kw)
    off = dict(p=0.0, k=0.0)
    return {
        "M": b,
        "R": replace(b, rule=RANDOM),
        "P": replace(b, v=0.0),
        "MX": replace(b, **off),
        "RX": replace(b, rule=RANDOM, **off),
        "PX": replace(b, v=0.0, rule=base.PAYOFF, **off),  # special places, if any, become payoff learners
        "MZ": replace(b, coin=True),
        "MN": replace(b, aD=b.aC, coin=True, **off),
        "N": replace(b, v=0.0, aD=b.aC, coin=True, **off),
    }[name]


def args(prm: Params, mu: float, v: float, ntypes: int = 4):
    return (EXCESS, prm.n, prm.N, prm.k, prm.p, prm.e, prm.m, mu, ntypes, prm.eps, prm.W0, prm.aC, prm.aD, prm.r, prm.coin,
            True, prm.q, v, prm.rule)


def long_run(prm: Params, copiers: float, seed: int, periods: int = 20_000, ntypes: int = 4) -> dict:
    """From all defectors on over-grazed grass; `copiers`: share of every group that starts with the special rule.

    Rows: mean over each window of the shares of C, D, P, H, then grass and the share with the special rule."""
    base.seed_rng(seed)
    types = np.full((prm.N, prm.n), D, np.int64)
    tags, rules, G = np.zeros_like(types), np.zeros_like(types), np.full(prm.N, 0.1)
    rules[:, : round(copiers * prm.n)] = prm.rule
    a = args(prm, prm.mu, prm.v, ntypes)
    rows = np.zeros((periods // WINDOW, 6))
    for t in range(periods):
        base.period(types, tags, rules, G, *a)
        rows[t // WINDOW] += (*(np.bincount(types.ravel(), minlength=4) / types.size), G.mean(), (rules != 0).mean())
    return dict(rows=rows / WINDOW, state=(types, rules, G))


def clean(types: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Every cheater (D, H) takes the type of a random cooperator of its group, or of the population if it has none."""
    bad = (types == D) | (types == H)
    out, pool = types.copy(), types[~bad]
    for g in range(types.shape[0]):
        own = types[g][~bad[g]]
        out[g, bad[g]] = rng.choice(own if own.size else pool, bad[g].sum())
    return out


def all_defectors(prm: Params):
    return np.full((prm.N, prm.n), D, np.int64), np.zeros((prm.N, prm.n), np.int64), np.full(prm.N, 0.1)


@njit(cache=True)
def _loop(types, tags, rules, G, a, cap, marks):
    sizes = np.zeros((marks.size, 2), np.int64)
    done = t = 0
    x = y = 1
    while t < cap:
        base.period(types, tags, rules, G, *a)
        t += 1
        x, y = (tags == 1).sum(), (tags == 2).sum()
        while done < marks.size and marks[done] <= t:
            sizes[done, 0], sizes[done, 1] = x, y
            done += 1
        if (x == 0 and y == 0) or x == tags.size or y == tags.size:
            break
    for d in range(done, marks.size):
        sizes[d, 0], sizes[d, 1] = x, y
    return t, x, y, sizes


def trial(prm: Params, resident, founder: int, seed: int, cap: int, marks):
    """One founder of a given type and one neutral marker, both learning by payoff. No mutation of types or rules.

    `resident`: types, rules, grass. The marker keeps its type. Outcome: I, M, lost or censored."""
    types, rules, G = (x.copy() for x in resident)
    rules[rules != 0] = prm.rule  # in an arm with random copiers the special places copy at random
    tags = np.zeros_like(types)
    i, j = np.random.default_rng(seed + 2_000_003).choice(types.size, 2, replace=False)
    types.flat[i], tags.flat[i], tags.flat[j] = founder, 1, 2
    rules.flat[[i, j]] = 0
    base.seed_rng(seed)
    t, x, y, sizes = _loop(types, tags, rules, G, args(prm, 0.0, 0.0), cap, np.asarray(marks, np.int64))
    return ("I" if x == tags.size else "M" if y == tags.size else "lost" if x == y == 0 else "censored"), t, sizes


__all__ = ["C", "D", "P", "H", "MAJORITY", "RANDOM", "arm", "long_run", "clean", "all_defectors", "trial"]
