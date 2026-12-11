"""Boyd, Gintis, Bowles & Richerson (2003) altruistic punishment model, plus a grass-commons variant.

Step 1 (commons=False) follows the paper's base model; step 2 (commons=True) replaces the fixed cost of
cooperating and the defector-count conflict odds with a regrowing grass patch per group. See PREREG.md.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

C, D, P = 0, 1, 2  # contributor, defector, punisher


@dataclass(frozen=True)
class Params:
    n: int  # group size
    N: int = 128  # number of groups
    c: float = 0.2  # cost of cooperating (step 1); fixed punisher cost in the FIX arm
    k: float = 0.2  # cost to the punisher per punished defector (times 1/n)
    p: float = 0.8  # cost to the punished per punisher (times 1/n)
    e: float = 0.02  # error rate of C and P
    m: float = 0.01  # probability the imitation model comes from another group
    mu: float = 0.01  # mutation rate
    eps: float = 0.015  # conflict probability per pair of groups per period
    periods: int = 2000
    W0: float = 1.0  # baseline payoff (not stated in the paper)
    start: str = "foothold"  # foothold | common | allD
    fixed_cost: bool = False  # FIX arm: punishers pay c per period, whatever the defectors
    coin_conflict: bool = False  # Z2 arm: conflict winner by a fair coin
    commons: bool = False  # step 2
    aC: float = 0.25  # restrained grazing rate
    aD: float = 0.45  # over-grazing rate
    r: float = 0.5  # grass regrowth rate
    births: bool = False  # step 3: births at an energy threshold replace imitation and mutation
    B: float = 2.5  # energy needed for (and paid at) a birth
    mu_b: float = 0.02  # mutation probability per birth

    def as_dict(self) -> dict:
        return asdict(self)


def initial_types(prm: Params) -> np.ndarray:
    if prm.start == "foothold":
        types = np.full((prm.N, prm.n), D, dtype=np.int8)
        types[0] = P
    elif prm.start == "common":
        types = np.full((prm.N, prm.n), P, dtype=np.int8)
    elif prm.start == "allD":
        types = np.full((prm.N, prm.n), D, dtype=np.int8)
    else:
        raise ValueError(f"unknown start {prm.start!r}")
    return types


def payoffs(types: np.ndarray, coop: np.ndarray, G: np.ndarray, prm: Params) -> np.ndarray:
    """Payoff of every individual this period (stage 1 + stage 2)."""
    n = prm.n
    isP = types == P
    defect = ~coop
    nP = isP.sum(axis=1, keepdims=True)
    nDef = defect.sum(axis=1, keepdims=True)
    # each punisher other than i punishes i if i defected
    received = (prm.p / n) * (nP - isP) * defect
    if prm.fixed_cost:
        punish_cost = prm.c * isP
    else:
        # a punisher punishes every other member that defected
        punish_cost = (prm.k / n) * (nDef - defect) * isP
    if prm.commons:
        rate = np.where(coop, prm.aC, prm.aD)
        # harvest h_i = rate * G / n, scaled by 2n  ->  2 * rate * G
        base = prm.W0 + 2.0 * rate * G[:, None]
    else:
        base = prm.W0 - prm.c * coop
    W = base - received - punish_cost
    if not np.all(W > 0):
        raise AssertionError("non-positive payoff; imitation rule undefined")
    return W


def grazing_rate(coop: np.ndarray, prm: Params) -> np.ndarray:
    return np.where(coop, prm.aC, prm.aD).mean(axis=1)


def update_grass(G: np.ndarray, mean_rate: np.ndarray, prm: Params) -> np.ndarray:
    return np.clip(G + prm.r * G * (1.0 - G) - mean_rate * G, 0.0, 1.0)


def imitate(types: np.ndarray, W: np.ndarray, rng: np.random.Generator, prm: Params) -> np.ndarray:
    N, n = types.shape
    rows = np.broadcast_to(np.arange(N)[:, None], (N, n))
    cols = np.broadcast_to(np.arange(n)[None, :], (N, n))
    own = rng.random((N, n)) >= prm.m
    j_own = rng.integers(0, n - 1, size=(N, n))
    j_own = j_own + (j_own >= cols)  # another member of the own group
    g_other = rng.integers(0, N - 1, size=(N, n))
    g_other = g_other + (g_other >= rows)  # another group
    j_other = rng.integers(0, n, size=(N, n))
    mg = np.where(own, rows, g_other)
    mj = np.where(own, j_own, j_other)
    Wj = W[mg, mj]
    adopt = rng.random((N, n)) < Wj / (W + Wj)
    return np.where(adopt, types[mg, mj], types)


def conflict_pairs(types: np.ndarray, G: np.ndarray, rng: np.random.Generator, prm: Params):
    """Winner and loser group indices of this period's conflicts (disjoint pairs)."""
    N = types.shape[0]
    perm = rng.permutation(N)
    a, b = perm[0::2], perm[1::2]
    fight = rng.random(a.size) < prm.eps
    if prm.coin_conflict:
        pa = np.full(a.size, 0.5)
    elif prm.commons:
        pa = 0.5 * (1.0 + G[a] - G[b])
    else:
        d = (types == D).mean(axis=1)
        pa = 0.5 * (1.0 + d[b] - d[a])
    a_wins = rng.random(a.size) < pa
    winners = np.where(a_wins, a, b)[fight]
    losers = np.where(a_wins, b, a)[fight]
    return winners, losers


def conflict(types: np.ndarray, G: np.ndarray, rng: np.random.Generator, prm: Params) -> tuple[np.ndarray, int]:
    winners, losers = conflict_pairs(types, G, rng, prm)
    out = types.copy()
    out[losers] = types[winners]  # pairs are disjoint; grass stays with the territory
    return out, int(winners.size)


def conflict_births(types: np.ndarray, E: np.ndarray, G: np.ndarray, rng: np.random.Generator, prm: Params) -> int:
    """Step 3 conflict, in place: losers become copies of winners (types and energy); G is not touched."""
    winners, losers = conflict_pairs(types, G, rng, prm)
    types[losers] = types[winners]
    E[losers] = E[winners]
    return int(winners.size)


def reproduce(types: np.ndarray, E: np.ndarray, rng: np.random.Generator, prm: Params):
    """Births at the energy threshold; each offspring replaces another individual. Returns types, E, births."""
    N, n = types.shape
    born = E >= prm.B
    g, i = np.nonzero(born)
    nb = g.size
    E = E - prm.B * born
    types = types.copy()
    if nb == 0:
        return types, E, 0
    child = types[g, i]
    mut = rng.random(nb) < prm.mu_b
    shift = rng.integers(1, 3, size=nb).astype(np.int8)
    child = np.where(mut, (child + shift) % 3, child).astype(np.int8)
    disperse = rng.random(nb) < prm.m
    g_other = rng.integers(0, N - 1, size=nb)
    g_other = g_other + (g_other >= g)  # another group
    j_own = rng.integers(0, n - 1, size=nb)
    j_own = j_own + (j_own >= i)  # another member of the parent's group
    j_other = rng.integers(0, n, size=nb)
    tg = np.where(disperse, g_other, g)
    tj = np.where(disperse, j_other, j_own)
    order = rng.permutation(nb)  # applied in random order; a later offspring keeps a shared place
    for q in order:
        types[tg[q], tj[q]] = child[q]
        E[tg[q], tj[q]] = 0.0
    return types, E, nb


def mutate(types: np.ndarray, rng: np.random.Generator, prm: Params) -> np.ndarray:
    mut = rng.random(types.shape) < prm.mu
    shift = rng.integers(1, 3, size=types.shape).astype(np.int8)
    return np.where(mut, (types + shift) % 3, types).astype(np.int8)


def simulate(prm: Params, seed: int) -> dict:
    """Run one simulation. Returns per-period population frequencies of C, P, D and mean grass."""
    rng = np.random.default_rng(seed)
    types = initial_types(prm)
    G = np.ones(prm.N)
    T = prm.periods
    freq = np.empty((T, 3))
    grass = np.empty(T)
    conflicts = 0
    births = 0
    if prm.births:
        if not prm.commons:
            raise ValueError("births are defined for the commons model only")
        E = rng.random(types.shape) * prm.B
    for t in range(T):
        coop = (types != D) & (rng.random(types.shape) >= prm.e)
        W = payoffs(types, coop, G, prm)
        if prm.commons:
            G = update_grass(G, grazing_rate(coop, prm), prm)
        if prm.births:
            E = E + W
            types, E, nb = reproduce(types, E, rng, prm)
            births += nb
            conflicts += conflict_births(types, E, G, rng, prm)
        else:
            types = imitate(types, W, rng, prm)
            types, nf = conflict(types, G, rng, prm)
            conflicts += nf
            types = mutate(types, rng, prm)
        counts = np.bincount(types.ravel(), minlength=3) / types.size
        freq[t] = counts[[C, P, D]]
        grass[t] = G.mean()
    half = T // 2
    lr = freq[half:].mean(axis=0)
    end = freq[T - T // 10:].mean(axis=0)  # last 200 of 2,000 periods
    return {
        "coop": float(lr[0] + lr[1]),
        "fC": float(lr[0]),
        "fP": float(lr[1]),
        "fD": float(lr[2]),
        "fP_end": float(end[1]),
        "fD_end": float(end[2]),
        "grass": float(grass[half:].mean()),
        "conflicts": conflicts,
        "birth_rate": births / (types.size * T),
        "series": np.column_stack([freq, grass])[::10].astype(np.float32),
    }
