"""Post-hoc analysis (not registered): does an over-grazer out-reproduce the foragers that share its patch?

Replays the registered step-2 lineage trials (same burn-in seeds, trial seeds and random stream, checked against
data/step2/trials.csv) with individual ids, and compares the switched focal forager with the foragers in the same
patch at the moment of the switch: survival and own births (offspring, not lineage) within A steps.

    python -m ecological_models.restrained_grazing.analysis.within_patch
"""
from __future__ import annotations

import csv
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from numba import njit

from ecological_models.restrained_grazing.model import (  # noqa: F401
    _choose_target,
    _nearest_free,
    _random_free,
    _seed,
    burn_in,
)
from ecological_models.restrained_grazing.run import BURNIN_STEPS, N_TRIALS, TRIAL_ARMS, burnin_seed, trial_params

HERE = Path(__file__).resolve().parents[1]
HORIZONS = (100, 300, 1000)
MAX_BIRTHS = 256  # births stored per forager; asserted not exceeded
ARMS = ["D_P_near", "D_P_rand", "D_N_near", "D_W_near", "R_P_near", "R_N_near"]


@njit(cache=True)
def _run_ids(L, has_plant, S0, pos0, E0, typ0, r, K, rates, metabolic, fertility, birth_energy,
         random_placement, steps, seed, mu=0.0, watch=-1):
    # analysis copy of model._run with individual ids (RNG use identical)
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
    ident = np.empty(cap, dtype=np.int64)
    maxid = 200_000
    id_births = np.zeros(maxid, dtype=np.int64)
    id_birth_steps = -np.ones((pos0.shape[0], MAX_BIRTHS), dtype=np.int64)  # initial foragers only
    id_death = -np.ones(maxid, dtype=np.int64)
    next_id = 0
    n = pos0.shape[0]
    for i in range(n):
        ident[i] = next_id
        next_id += 1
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
                    pid = ident[i]
                    if pid < pos0.shape[0] and id_births[pid] < MAX_BIRTHS:
                        id_birth_steps[pid, id_births[pid]] = t
                    id_births[pid] += 1
                    if next_id < maxid:
                        ident[n] = next_id
                        next_id += 1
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
                id_death[ident[i]] = t
                continue
            if m != i:
                pos[m] = pos[i]
                E[m] = E[i]
                typ[m] = typ[i]
                ident[m] = ident[i]
                occ[pos[m]] = m
            dead[m] = False
            m += 1
        n = m
        for i in range(n):
            counts[t, typ[i]] += 1
        if watch >= 0 and (counts[t, watch] == 0 or counts[t, 1 - watch] == 0):
            # step 2 lineage trials: stop once either type has no living forager
            return counts[:t + 1], id_birth_steps, id_births, id_death
    return counts, id_birth_steps, id_births, id_death




def patch_of(cell: int, L: int, w: int, g: int) -> int:
    x, y = divmod(cell, L)
    if x % (w + g) >= w or y % (w + g) >= w:
        return -1
    n = L // (w + g)
    return (x // (w + g)) * n + y // (w + g)


def one_burnin(args):
    arm, b = args
    prm = trial_params(arm)
    bs = burnin_seed(arm, b)
    state = burn_in(prm, bs, TRIAL_ARMS[arm][1], BURNIN_STEPS)
    if state is None:
        return []
    L, has_plant, S, pos, E, typ = state
    rates = np.array([prm.rate_restrained, prm.rate_unrestrained])
    out = []
    for k in range(N_TRIALS):
        ts = bs + 1 + k
        rng = np.random.default_rng(ts)
        j = int(rng.integers(len(pos)))
        typ2 = typ.copy()
        typ2[j] = 1 - typ2[j]
        watch = int(typ2[j])
        counts, bsteps, nb, death = _run_ids(L, has_plant, S.copy(), pos.copy(), E.copy(), typ2, prm.r, prm.K,
                                             rates, prm.metabolic, prm.fertility, prm.birth_energy,
                                             prm.random_placement, max(HORIZONS), ts, 0.0, -1)
        # replay check: where the registered trial stopped (lineage lost or fixed), this run shows the same state
        stop = None
        for t in range(counts.shape[0]):
            if counts[t, watch] == 0 or counts[t, 1 - watch] == 0:
                stop = t + 1
                outcome = "extinct" if counts[t].sum() == 0 else ("lost" if counts[t, watch] == 0 else "fixed")
                break
        else:
            outcome = None
        # every birth time must be stored, else the counts below would be truncated
        assert int(nb[:len(pos)].max()) <= MAX_BIRTHS, (arm, b, k, int(nb.max()))
        pj = patch_of(int(pos[j]), L, prm.w, prm.g)
        mates = [i for i in range(len(pos)) if i != j and pj >= 0 and patch_of(int(pos[i]), L, prm.w, prm.g) == pj]

        def stats(i):
            d = int(death[i])
            return {A: (bool(d < 0 or d >= A), int(np.sum((bsteps[i] >= 0) & (bsteps[i] < A)))) for A in HORIZONS}

        out.append({"arm": arm, "burnin": b, "trial": k, "stop": stop, "outcome": outcome, "in_patch": pj >= 0,
                    "n_mates": len(mates), "focal": stats(j), "mates": [stats(i) for i in mates]})
    return out


def summarise(rows):
    res = {}
    for A in HORIZONS:
        diffs_b, diffs_s, by_burnin = [], [], {}
        for r in rows:
            if not r["n_mates"]:
                continue
            fs, fb = r["focal"][A]
            ms = [m[A] for m in r["mates"]]
            db = fb - np.mean([m[1] for m in ms])
            ds = float(fs) - np.mean([float(m[0]) for m in ms])
            diffs_b.append(db)
            diffs_s.append(ds)
            by_burnin.setdefault(r["burnin"], []).append(db)
        keys = sorted(by_burnin)
        rng = np.random.default_rng(0)
        boot = []
        for _ in range(2000):
            pick = rng.choice(keys, len(keys))
            vals = [v for kk in pick for v in by_burnin[kk]]
            boot.append(np.mean(vals))
        res[A] = {"trials_with_mates": len(diffs_b),
                  "births_focal_minus_mates": float(np.mean(diffs_b)) if diffs_b else None,
                  "ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))] if boot else None,
                  "survival_focal_minus_mates": float(np.mean(diffs_s)) if diffs_s else None}
    return res


def main():
    tasks = [(arm, b) for arm in ARMS for b in range(40)]
    with Pool(30) as pool:
        rows = [r for chunk in pool.map(one_burnin, tasks) for r in chunk]
    # consistency with the registered trials
    reg = {(r["arm"], int(r["burnin"]), int(r["trial"])): (r["outcome"], int(r["steps"]))
           for r in csv.DictReader(open(HERE / "data" / "step2" / "trials.csv")) if r["trial"] != ""}
    # registered stop within the replay: same stop step and outcome; later: the replay must not have stopped
    mismatch = 0
    for r in rows:
        outcome, steps = reg[(r["arm"], r["burnin"], r["trial"])]
        if steps <= max(HORIZONS):
            mismatch += (r["stop"], r["outcome"]) != (steps, outcome)
        else:
            mismatch += r["stop"] is not None
    out = {"replay_mismatches": mismatch, "trials": len(rows),
           "registered_stop_within_replay": sum(1 for r in rows
                                                if reg[(r["arm"], r["burnin"], r["trial"])][1] <= max(HORIZONS)),
           "arms": {arm: summarise([r for r in rows if r["arm"] == arm]) for arm in ARMS}}
    (HERE / "data" / "step2" / "within_patch_posthoc.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
