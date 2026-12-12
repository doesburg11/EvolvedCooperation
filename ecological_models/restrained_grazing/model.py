"""Pepper & Smuts (2000) feeding-restraint model, as reconstructed in PREREG.md (rules R1-R9).

A torus grid; each cell holds at most one plant and at most one forager. Plants grow logistically.
Foragers move to the largest adjacent plant if their harvest there covers the metabolic cost, otherwise
to a random free adjacent cell; they eat (restrained 50%, unrestrained 99% of the plant), pay the
metabolic cost, give birth above the fertility threshold, and die at energy 0 or below (removed at the
end of the time step). All plants and foragers are activated once per step in one random order.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numba import njit

RESTRAINED = 0
UNRESTRAINED = 1


@dataclass(frozen=True)
class Params:
    w: int = 4  # patch width (cells)
    g: int = 5  # gap width (cells)
    min_plants: int = 500
    r: float = 0.2
    K: float = 10.0
    n_restrained: int = 20
    n_unrestrained: int = 20
    rate_restrained: float = 0.5
    rate_unrestrained: float = 0.99
    metabolic: float = 2.0
    fertility: float = 100.0
    birth_energy: float = 50.0
    init_energy_max: float = 100.0
    random_placement: bool = False
    steps: int = 10_000
    mu: float = 0.0  # step 2: probability that an offspring takes the other type


def world_side_and_patches(w: int, g: int, min_plants: int) -> tuple[int, int]:
    """R1: smallest n with n*n*w*w >= min_plants patches per axis; side L = n*(w+g)."""
    n = 1
    while n * n * w * w < min_plants:
        n += 1
    return n * (w + g), n


def plant_mask(w: int, g: int, min_plants: int) -> np.ndarray:
    L, n = world_side_and_patches(w, g, min_plants)
    mask = np.zeros((L, L), dtype=np.bool_)
    for a in range(n):
        for b in range(n):
            x0, y0 = a * (w + g), b * (w + g)
            mask[x0 : x0 + w, y0 : y0 + w] = True
    return mask


@njit(cache=True)
def _seed(s):
    np.random.seed(s)


@njit(cache=True)
def _torus_d2(dx, dy, L):
    dx = abs(dx) % L
    dy = abs(dy) % L
    if dx > L - dx:
        dx = L - dx
    if dy > L - dy:
        dy = L - dy
    return dx * dx + dy * dy


@njit(cache=True)
def _nearest_free(px, py, occ, L):
    """R4: unoccupied cell nearest to (px, py) by toroidal Euclidean distance, ties at random.
    Returns -1 if the grid is full."""
    best_d2 = -1
    best = -1
    nties = 0
    half = L // 2
    for d in range(1, half + 1):
        if best_d2 >= 0 and d * d > best_d2:
            break
        for dx in range(-d, d + 1):
            if L % 2 == 0 and dx == half and d == half:
                continue  # +half and -half are the same column
            for dy in range(-d, d + 1):
                if max(abs(dx), abs(dy)) != d:
                    continue
                if L % 2 == 0 and dy == half and d == half:
                    continue
                x = (px + dx) % L
                y = (py + dy) % L
                c = x * L + y
                if occ[c] != -1:
                    continue
                d2 = dx * dx + dy * dy
                if best_d2 < 0 or d2 < best_d2:
                    best_d2 = d2
                    best = c
                    nties = 1
                elif d2 == best_d2:
                    nties += 1
                    if np.random.random() * nties < 1.0:
                        best = c
    return best


@njit(cache=True)
def _random_free(occ, L):
    n = L * L
    for _ in range(64):
        c = np.random.randint(0, n)
        if occ[c] == -1:
            return c
    free = np.empty(n, dtype=np.int64)
    k = 0
    for c in range(n):
        if occ[c] == -1:
            free[k] = c
            k += 1
    if k == 0:
        return -1
    return free[np.random.randint(0, k)]


@njit(cache=True)
def _choose_target(i, cell, occ, S, has_plant, L, rate, metabolic, cand):
    """R3: largest plant among own cell and free neighbours; go there if the harvest covers the metabolic
    cost, otherwise to a random free neighbour (stay if none)."""
    px = cell // L
    py = cell % L
    best_s = -1.0
    nb = 0
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            c = ((px + dx) % L) * L + (py + dy) % L
            if occ[c] != -1 and occ[c] != i:
                continue
            s = S[c] if has_plant[c] else 0.0
            if s > best_s:
                best_s = s
                nb = 0
                cand[nb] = c
                nb += 1
            elif s == best_s:
                cand[nb] = c
                nb += 1
    target = cand[np.random.randint(0, nb)]
    if rate * best_s < metabolic:
        nb = 0
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                if dx == 0 and dy == 0:
                    continue
                c = ((px + dx) % L) * L + (py + dy) % L
                if occ[c] == -1:
                    cand[nb] = c
                    nb += 1
        target = cand[np.random.randint(0, nb)] if nb > 0 else cell
    return target


@njit(cache=True)
def _run(L, has_plant, S0, pos0, E0, typ0, r, K, rates, metabolic, fertility, birth_energy,
         random_placement, steps, seed, mu=0.0, watch=-1):
    _seed(seed)
    ncell = L * L
    S = S0.copy()
    plant_cells = np.empty(ncell, dtype=np.int64)
    P = 0
    for c in range(ncell):
        if has_plant[c]:
            plant_cells[P] = c
            P += 1
    plant_cells = plant_cells[:P]

    occ = -np.ones(ncell, dtype=np.int64)
    cap = ncell
    pos = np.empty(cap, dtype=np.int64)
    E = np.empty(cap)
    typ = np.empty(cap, dtype=np.int64)
    dead = np.zeros(cap, dtype=np.bool_)
    n = pos0.shape[0]
    for i in range(n):
        pos[i] = pos0[i]
        E[i] = E0[i]
        typ[i] = typ0[i]
        occ[pos0[i]] = i

    counts = np.zeros((steps, 2), dtype=np.int64)
    births = np.zeros(steps, dtype=np.int64)
    deaths = np.zeros(steps, dtype=np.int64)
    cand = np.empty(9, dtype=np.int64)

    for t in range(steps):
        n_start = n  # R2: newborns of this step are not activated until the next one
        order = np.random.permutation(P + n_start)
        for k in range(order.shape[0]):
            a = order[k]
            if a < P:
                c = plant_cells[a]
                s = S[c]
                S[c] = s + r * s * (K - s) / K
                continue
            i = a - P
            rate = rates[typ[i]]
            # 1. move (R3)
            target = _choose_target(i, pos[i], occ, S, has_plant, L, rate, metabolic, cand)
            if target != pos[i]:
                occ[pos[i]] = -1
                occ[target] = i
                pos[i] = target
            # 2. eat
            c = pos[i]
            if has_plant[c]:
                take = rate * S[c]
                S[c] -= take
                E[i] += take
            # 3. pay
            E[i] -= metabolic
            # 4. birth (R4)
            if E[i] > fertility:
                if random_placement:
                    cc = _random_free(occ, L)
                else:
                    cc = _nearest_free(c // L, c % L, occ, L)
                if cc >= 0:
                    E[i] -= birth_energy
                    pos[n] = cc
                    E[n] = birth_energy
                    typ[n] = typ[i]
                    if mu > 0.0 and np.random.random() < mu:
                        typ[n] = 1 - typ[i]
                    dead[n] = False
                    occ[cc] = n
                    n += 1
                    births[t] += 1
            # 5. death, removed at the end of the step (R5)
            if E[i] <= 0.0:
                dead[i] = True
        # remove the dead and compact
        m = 0
        for i in range(n):
            if dead[i]:
                occ[pos[i]] = -1
                deaths[t] += 1
                continue
            if m != i:
                pos[m] = pos[i]
                E[m] = E[i]
                typ[m] = typ[i]
                occ[pos[m]] = m
            dead[m] = False
            m += 1
        n = m
        for i in range(n):
            counts[t, typ[i]] += 1
        if watch >= 0 and (counts[t, watch] == 0 or counts[t, 1 - watch] == 0):
            # step 2 lineage trials: stop once either type has no living forager
            return (counts[:t + 1], births[:t + 1], deaths[:t + 1], S, pos[:n].copy(), E[:n].copy(),
                    typ[:n].copy())
    return counts, births, deaths, S, pos[:n].copy(), E[:n].copy(), typ[:n].copy()


def initial_state(prm: Params, seed: int):
    """Plants uniform on (0, K); foragers on distinct random plant cells, energy uniform on (0, max)."""
    mask = plant_mask(prm.w, prm.g, prm.min_plants)
    L = mask.shape[0]
    rng = np.random.default_rng(seed)
    has_plant = mask.ravel()
    S0 = np.where(has_plant, rng.random(L * L) * prm.K, 0.0)
    plant_cells = np.flatnonzero(has_plant)
    nf = prm.n_restrained + prm.n_unrestrained
    pos0 = rng.permutation(plant_cells)[:nf].astype(np.int64)
    E0 = rng.random(nf) * prm.init_energy_max
    typ0 = np.array([RESTRAINED] * prm.n_restrained + [UNRESTRAINED] * prm.n_unrestrained, dtype=np.int64)
    return L, has_plant, S0, pos0, E0, typ0


def run_state(prm: Params, L, has_plant, S0, pos0, E0, typ0, seed: int, steps: int | None = None,
              watch: int = -1):
    rates = np.array([prm.rate_restrained, prm.rate_unrestrained])
    return _run(L, has_plant, S0, pos0, E0, typ0, prm.r, prm.K, rates, prm.metabolic, prm.fertility,
                prm.birth_energy, prm.random_placement, prm.steps if steps is None else steps, seed, prm.mu,
                watch)


def simulate(prm: Params, seed: int) -> dict:
    L, has_plant, S0, pos0, E0, typ0 = initial_state(prm, seed)
    counts, births, deaths, *_ = run_state(prm, L, has_plant, S0, pos0, E0, typ0, seed)
    return summarise(counts, births, deaths, L, int(has_plant.sum()))


def summarise(counts: np.ndarray, births: np.ndarray, deaths: np.ndarray, L: int, plants: int) -> dict:
    """R7: final frequency = mean restrained share over the last 1,000 steps with any forager alive."""
    T = counts.shape[0]
    win = counts[max(0, T - 1000):]
    tot = win.sum(axis=1)
    alive = tot > 0
    extinct = bool(counts[-1].sum() == 0)
    freq = float(np.mean(win[alive, 0] / tot[alive])) if alive.any() else float("nan")
    return {
        "L": L,
        "plants": plants,
        "extinct": extinct,
        "final_freq": float("nan") if extinct else freq,
        "nR_end": int(counts[-1, 0]),
        "nU_end": int(counts[-1, 1]),
        "R_alive_end": bool(counts[-1, 0] > 0),
        "U_alive_end": bool(counts[-1, 1] > 0),
        "mean_pop_window": float(tot.mean()),
        "births": int(births.sum()),
        "deaths": int(deaths.sum()),
        "series": counts[::10].copy(),
    }


def window_d_share(counts: np.ndarray, start: int, stop: int) -> float:
    """Step 2: mean over-grazer share U / (R + U) over steps start..stop-1 (0-based) with a forager alive."""
    win = counts[start:stop]
    tot = win.sum(axis=1)
    alive = tot > 0
    return float(np.mean(win[alive, 1] / tot[alive])) if alive.any() else float("nan")


def simulate_step2(prm: Params, seed: int, typ_start: tuple[int, int]) -> dict:
    """Step 2 run: typ_start = (restrained, unrestrained) at the start. Windows as in PREREG_STEP2.md."""
    p = Params(**{**prm.__dict__, "n_restrained": typ_start[0], "n_unrestrained": typ_start[1]})
    L, has_plant, S0, pos0, E0, typ0 = initial_state(p, seed)
    counts, births, deaths, *_ = run_state(p, L, has_plant, S0, pos0, E0, typ0, seed)
    T = counts.shape[0]
    tot = counts.sum(axis=1)
    return {
        "extinct": bool(tot[-1] == 0),
        "d_long": window_d_share(counts, T // 2, T),
        "d_end": window_d_share(counts, T - T // 20, T),
        "pop_long": float(tot[T // 2:].mean()),
        "births_per_step": float(births.sum() / T),
        "R_end": int(counts[-1, 0]),
        "U_end": int(counts[-1, 1]),
        "series": counts[::100].copy(),
    }


def burn_in(prm: Params, seed: int, resident: int, steps: int = 20_000):
    """Step 2 part A: 40 foragers of the resident type, mu = 0, run `steps`. Returns the state or None if extinct."""
    n_r, n_u = (40, 0) if resident == RESTRAINED else (0, 40)
    p = Params(**{**prm.__dict__, "n_restrained": n_r, "n_unrestrained": n_u, "mu": 0.0})
    L, has_plant, S0, pos0, E0, typ0 = initial_state(p, seed)
    counts, _, _, S, pos, E, typ = run_state(p, L, has_plant, S0, pos0, E0, typ0, seed, steps)
    if len(pos) == 0:
        return None
    return L, has_plant, S, pos, E, typ


def lineage_trial(prm: Params, state, trial_seed: int, horizon: int) -> dict:
    """Switch one random living forager to the other type and run with mu = 0 until either type is gone or the
    horizon. Outcome: fixed, lost, unresolved or extinct."""
    L, has_plant, S, pos, E, typ = state
    rng = np.random.default_rng(trial_seed)
    j = int(rng.integers(len(pos)))
    typ2 = typ.copy()
    typ2[j] = 1 - typ2[j]
    watch = int(typ2[j])
    p = Params(**{**prm.__dict__, "mu": 0.0})
    counts, *_ = run_state(p, L, has_plant, S.copy(), pos.copy(), E.copy(), typ2, trial_seed, horizon, watch)
    last = counts[-1]
    if last.sum() == 0:
        outcome = "extinct"
    elif last[watch] == 0:
        outcome = "lost"
    elif last[1 - watch] == 0:
        outcome = "fixed"
    else:
        outcome = "unresolved"
    tot = counts.sum(axis=1)
    share = np.where(tot > 0, counts[:, watch] / np.maximum(tot, 1), 0.0)
    return {"outcome": outcome, "steps": int(counts.shape[0]), "reached_half": bool((share >= 0.5).any()),
            "resident_n": int(len(pos))}
