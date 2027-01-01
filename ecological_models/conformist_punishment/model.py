"""Grass commons with punishment (altruistic_punishment, step 2) plus places that copy the majority.

One period: grazing with errors, punishment, payoffs, grass, learning, (births and migration), group conflict,
mutation. See PREREG.md. Every individual carries a type and a lineage tag; the tag is copied with the type and
has no effect on anything.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from numba import njit

C, D, P, H = 0, 1, 2, 3  # contributor, defector, punisher, half over-grazer
PAYOFF, MAJORITY, RANDOM, MAJORITY3 = 0, 1, 2, 3  # learning rules
EXCESS = np.array([0.0, 1.0, 0.0, 0.5])  # over-grazing by type (1 = a defector's)


@dataclass(frozen=True)
class Params:
    n: int = 32  # group size
    N: int = 128  # number of groups
    f: float = 0.3  # share of places with the special learning rule, the same in every group
    rule: int = MAJORITY  # what the special rule is
    k: float = 0.2  # cost to a punisher per punished defector (times 1/n)
    p: float = 0.8  # cost to a defector per punisher (times 1/n)
    e: float = 0.02  # error rate of C and P
    m: float = 0.01  # chance that a payoff learner looks at another group (evolve: chance to meet a migrant)
    mu: float = 0.01  # mutation of the type, per individual and period
    eps: float = 0.015  # conflict chance per pair of groups and period
    W0: float = 1.0
    aC: float = 0.25
    aD: float = 0.45
    r: float = 0.5  # grass regrowth
    coin: bool = False  # conflicts decided by a fair coin
    evolve: bool = False  # learning rule inherited at birth instead of tied to the place
    q: float = 0.1  # evolve: deaths per period
    v: float = 0.001  # evolve: chance that a newborn gets a random rule


@njit(cache=True)
def seed_rng(s):
    np.random.seed(s)


@njit(cache=True)
def payoffs(types, exc, G, n, p, k, W0, aC, aD):
    """Payoffs of one group. exc: over-grazing of each member this period, 0 to 1."""
    nP = 0
    tot = 0.0
    for i in range(n):
        nP += types[i] == 2
        tot += exc[i]
    W = np.empty(n)
    for i in range(n):
        isP = types[i] == 2
        W[i] = W0 + 2.0 * (aC + (aD - aC) * exc[i]) * G - (p / n) * (nP - isP) * exc[i]
        if isP:
            W[i] -= (k / n) * (tot - exc[i])
    return W


@njit(cache=True)
def majority_model(types, members, own):
    """Index of a random member holding the commonest type. Ties: the own type if among them, else at random."""
    cnt = np.zeros(4, np.int64)
    for j in members:
        cnt[types[j]] += 1
    top = cnt.max()
    if cnt[own] == top:
        t = own
    else:
        pick = np.random.randint(0, (cnt == top).sum())
        t = -1
        for c in range(4):
            if cnt[c] == top:
                if pick == 0:
                    t = c
                    break
                pick -= 1
    pick = np.random.randint(0, cnt[t])
    for j in members:
        if types[j] == t:
            if pick == 0:
                return j
            pick -= 1
    return -1


@njit(cache=True)
def period(types, tags, rules, G, excess, n, N, k, p, e, m, mu, ntypes, eps, W0, aC, aD, r, coin, evolve, q, v, special):
    W = np.empty((N, n))
    exc = np.empty(n)
    allm = np.arange(n)
    for g in range(N):
        s = 0.0
        for i in range(n):
            t = types[g, i]
            exc[i] = excess[t]
            if (t == 0 or t == 2) and np.random.random() < e:
                exc[i] = 1.0
            s += exc[i]
        W[g] = payoffs(types[g], exc, G[g], n, p, k, W0, aC, aD)
        rate = aC + (aD - aC) * s / n
        G[g] = min(1.0, max(0.0, G[g] + r * G[g] * (1.0 - G[g]) - rate * G[g]))
    # learning, synchronous: everybody sees the types before learning
    nt, ng = types.copy(), tags.copy()
    three = np.empty(3, np.int64)
    for g in range(N):
        for i in range(n):
            ru = rules[g, i]
            if ru == 0:
                h = g
                if not evolve and np.random.random() < m:
                    h = np.random.randint(0, N - 1)
                    h += h >= g
                    j = np.random.randint(0, n)
                else:
                    j = np.random.randint(0, n - 1)
                    j += j >= i
                if np.random.random() < W[h, j] / (W[g, i] + W[h, j]):
                    nt[g, i], ng[g, i] = types[h, j], tags[h, j]
                continue
            if ru == 1:
                j = majority_model(types[g], allm, types[g, i])
            elif ru == 2:
                j = np.random.randint(0, n)  # may be itself, as in the majority rule
            else:
                for a in range(3):
                    b = np.random.randint(0, n - 1)
                    three[a] = b + (b >= i)
                j = majority_model(types[g], three, types[g, i])
            nt[g, i], ng[g, i] = types[g, j], tags[g, j]
    types[:] = nt
    tags[:] = ng
    if evolve:
        nr = rules.copy()
        for g in range(N):
            cum = np.cumsum(W[g])
            for i in range(n):
                if np.random.random() < q:  # dies; a child of a group member, in proportion to payoff, takes the place
                    j = min(np.searchsorted(cum, np.random.random() * cum[-1]), n - 1)
                    nt[g, i], ng[g, i], nr[g, i] = types[g, j], tags[g, j], rules[g, j]
                    if np.random.random() < v:
                        nr[g, i] = special if np.random.random() < 0.5 else 0
        types[:], tags[:], rules[:] = nt, ng, nr
        for g in range(N):
            for i in range(n):
                if np.random.random() < m:  # meets a stranger, who may take the place
                    h = np.random.randint(0, N - 1)
                    h += h >= g
                    j = np.random.randint(0, n)
                    if np.random.random() < W[h, j] / (W[g, i] + W[h, j]):
                        nt[g, i], ng[g, i], nr[g, i] = types[h, j], tags[h, j], rules[h, j]
        types[:], tags[:], rules[:] = nt, ng, nr
    perm = np.random.permutation(N)
    for a in range(0, N - 1, 2):
        if np.random.random() < eps:
            x, y = perm[a], perm[a + 1]
            px = 0.5 if coin else 0.5 * (1.0 + G[x] - G[y])
            if np.random.random() >= px:
                x, y = y, x
            types[y], tags[y] = types[x], tags[x]  # the loser's grass stays with the territory
            if evolve:
                rules[y] = rules[x]
    if mu > 0:
        for g in range(N):
            for i in range(n):
                if np.random.random() < mu:
                    types[g, i] = (types[g, i] + np.random.randint(1, ntypes)) % ntypes


def places(prm: Params) -> np.ndarray:
    """Learning rules by place: the first round(f n) places of every group have the special rule."""
    rules = np.zeros((prm.N, prm.n), np.int64)
    rules[:, : int(round(prm.f * prm.n))] = prm.rule
    return rules


def _args(prm: Params, mu: float):
    return (EXCESS, prm.n, prm.N, prm.k, prm.p, prm.e, prm.m, mu, 3, prm.eps, prm.W0, prm.aC, prm.aD, prm.r, prm.coin,
            prm.evolve, prm.q, prm.v, prm.rule)


def start(prm: Params, kind: str):
    """common: all punishers. allD: all defectors."""
    types = np.full((prm.N, prm.n), {"common": P, "allD": D}[kind], np.int64)
    return types, np.zeros_like(types), places(prm), np.ones(prm.N)


def run_mutation(prm: Params, kind: str, seed: int, periods: int = 2000) -> dict:
    """Three types (C, D, P) with continuing mutation. Long-run: second half; end: last tenth."""
    seed_rng(seed)
    types, tags, rules, G = start(prm, kind)
    args = _args(prm, prm.mu)
    rows = np.empty((periods, 5))
    for t in range(periods):
        period(types, tags, rules, G, *args)
        rows[t] = (*(np.bincount(types.ravel(), minlength=3)[:3] / types.size), G.mean(), (rules != 0).mean())
    lr, end = rows[periods // 2:].mean(0), rows[periods - periods // 10:].mean(0)
    out = {f"{k}{s}": float(x[i]) for s, x in (("", lr), ("_end", end))
           for i, k in enumerate(("fC", "fD", "fP", "grass", "special"))}
    return {**out, "rows": rows[::10].astype(np.float32), "state": (types, rules, G)}


def clean(types: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Every defector takes the type of a random cooperator of its group (of the population if the group has none).
    Fails if the whole population has none."""
    out = types.copy()
    pool = types[types != D]
    for g in range(types.shape[0]):
        own = types[g][types[g] != D]
        bad = types[g] == D
        out[g, bad] = rng.choice(own if own.size else pool, bad.sum())
    return out


@njit(cache=True)
def _trial(types, tags, rules, G, excess, n, N, k, p, e, m, eps, W0, aC, aD, r, coin, special, cap, marks):
    sizes = np.zeros((marks.size, 2), np.int64)
    done = 0
    a = b = 1
    t = 0
    while t < cap:
        period(types, tags, rules, G, excess, n, N, k, p, e, m, 0.0, 3, eps, W0, aC, aD, r, coin, False, 0.0, 0.0, special)
        t += 1
        a = (tags == 1).sum()
        b = (tags == 2).sum()
        while done < marks.size and marks[done] <= t:
            sizes[done] = a, b
            done += 1
        if (a == 0 and b == 0) or a == n * N or b == n * N:
            break
    for d in range(done, marks.size):
        sizes[d] = a, b
    return t, a, b, sizes


def trial(prm: Params, resident, invader: int, seed: int, cap: int, marks) -> tuple[str, int, np.ndarray]:
    """One invader and one neutral marker in a resident population, no mutation. Outcome: I, M, lost or censored."""
    types, G = resident[0].copy(), resident[1].copy()
    tags = np.zeros_like(types)
    rng = np.random.default_rng(seed + 2_000_003)
    i, j = rng.choice(types.size, 2, replace=False)
    types.flat[i], tags.flat[i], tags.flat[j] = invader, 1, 2
    seed_rng(seed)
    t, a, b, sizes = _trial(types, tags, places(prm), G, EXCESS, prm.n, prm.N, prm.k, prm.p, prm.e, prm.m, prm.eps, prm.W0,
                            prm.aC, prm.aD, prm.r, prm.coin, prm.rule, cap, np.asarray(marks, np.int64))
    size = types.size
    return ("I" if a == size else "M" if b == size else "lost" if a == b == 0 else "censored"), t, sizes


def arm(name: str, **kw) -> Params:
    """M majority copiers, R random copiers, P payoff learners only, X punishment off, N all payoffs equal."""
    base = Params(**kw)
    off = dict(p=0.0, k=0.0)
    return {
        "M": base,
        "M3": replace(base, rule=MAJORITY3),
        "R": replace(base, rule=RANDOM),
        "P": replace(base, f=0.0),
        "MX": replace(base, **off),
        "RX": replace(base, rule=RANDOM, **off),
        "MZ": replace(base, coin=True),
        "N": replace(base, f=0.0, aD=base.aC, coin=True, **off),
        "MN": replace(base, aD=base.aC, coin=True, **off),
        "ME": replace(base, evolve=True),
        "RE": replace(base, rule=RANDOM, evolve=True),
    }[name]
