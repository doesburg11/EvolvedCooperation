"""Step 3 (registered in PREREG_STEP3.md): does restraint carry an individual cost inside a patch (a dilemma)?

Part P (Price decomposition): per window of T steps, the covariance between over-grazing (z = 1) and fitness
(w = survival to the window's end + own births in the window) among foragers on a patch at the window's start is
split exactly into a between-patch part and a within-patch part (gap foragers excluded). Divided by mean w, each part
is the selection differential on that window's starting cohort; parts are summed over windows per run. (Movement
between patches and gaps means the sums do not telescope into the change in patch-resident frequency.)

Part L (lifetime): in a fresh burn-in of one type, one random forager is switched to the other type and followed
with its patch-mates at the switch until death (cap L_HORIZON): own births after the switch, focal minus mates' mean.
Counterfactual: the same burn-in state and trial seed without the switch gives the focal forager's own births had it
kept its type; switched minus unswitched is the private lifetime payoff of switching.

    python -m ecological_models.restrained_grazing.dilemma --out ecological_models/restrained_grazing/data/step3
"""
from __future__ import annotations

import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.restrained_grazing.analysis.within_patch import MAX_BIRTHS, _run_ids, patch_of
from ecological_models.restrained_grazing.model import (
    RESTRAINED,
    UNRESTRAINED,
    Params,
    burn_in,
    initial_state,
    run_state,
)
from ecological_models.restrained_grazing.run import PRIMARY, WIDE

# ---- registered settings (PREREG_STEP3.md) ----
P_WINDOWS = (10, 100, 1000)  # primary window first; 10 steps: births ~ offspring alive at the window's end
P_STEPS = 10_000  # mixed-start runs: windows until this step or until one type is gone
P_SEEDS = 100
E_BURNIN = 20_000  # equilibrium runs (descriptive): burn-in with mutation, then windows
E_STEPS = 80_000
E_SEEDS = 20
E_MU = 0.01
L_BURNINS = 40
L_TRIALS = 50
L_HORIZON = 5_000
N_BOOT = 10_000

# Price arms: (cell, rates (R, U), random placement, kind) ; kind "mixed" = 20 R + 20 U start, mu 0;
# "equil" = 40 R start with mutation E_MU (descriptive)
P_ARMS = {}
L_ARMS = {}
for _pl, _rand in (("near", False), ("rand", True)):
    P_ARMS[f"PX_P_{_pl}"] = (PRIMARY, (0.5, 0.99), _rand, "mixed")
    P_ARMS[f"PX_N_{_pl}"] = (PRIMARY, (0.5, 0.5), _rand, "mixed")
    P_ARMS[f"PX_W_{_pl}"] = (WIDE, (0.5, 0.99), _rand, "mixed")
    P_ARMS[f"PE_P_{_pl}"] = (PRIMARY, (0.5, 0.99), _rand, "equil")
    # lifetime arms: (cell, resident type, rates, random placement)
    L_ARMS[f"L_D_P_{_pl}"] = (PRIMARY, RESTRAINED, (0.5, 0.99), _rand)
    L_ARMS[f"L_D_N_{_pl}"] = (PRIMARY, RESTRAINED, (0.5, 0.5), _rand)
    L_ARMS[f"L_D_W_{_pl}"] = (WIDE, RESTRAINED, (0.5, 0.99), _rand)
    L_ARMS[f"L_R_P_{_pl}"] = (PRIMARY, UNRESTRAINED, (0.5, 0.99), _rand)
    L_ARMS[f"L_R_N_{_pl}"] = (PRIMARY, UNRESTRAINED, (0.99, 0.99), _rand)
P_INDEX = {k: i + 1 for i, k in enumerate(P_ARMS)}
L_INDEX = {k: i + 1 for i, k in enumerate(L_ARMS)}


def p_seed(arm: str, T: int, s: int) -> int:
    # fresh seeds, disjoint from steps 1-2 (all below 1e9) and from the timing pilot (bases 3.0e9 / 3.5e9);
    # < 2**32 for numpy
    return 3_100_000_000 + 10_000_000 * P_INDEX[arm] + 3_000_000 * P_WINDOWS.index(T) + 10_000 * s  # windows < 10,000


def l_seed(arm: str, b: int) -> int:
    return 3_600_000_000 + 10_000_000 * L_INDEX[arm] + 1_000 * b


def _params(cell, rates, rand, **kw) -> Params:
    (w, g), (rr, ru) = cell, rates
    return Params(w=w, g=g, rate_restrained=rr, rate_unrestrained=ru, random_placement=rand, **kw)


def price_terms(w: np.ndarray, z: np.ndarray, grp: np.ndarray) -> tuple[float, float, float, int]:
    """Exact split cov(w, z) = between + within over foragers with grp >= 0. Returns (between, within, mean w, n)."""
    m = grp >= 0
    w, z, grp = w[m].astype(float), z[m].astype(float), grp[m]
    n = len(w)
    if n == 0:
        return 0.0, 0.0, 0.0, 0
    W, Z = w.mean(), z.mean()
    between = within = 0.0
    for k in np.unique(grp):
        idx = grp == k
        Wk, Zk = w[idx].mean(), z[idx].mean()
        between += idx.sum() * (Wk - W) * (Zk - Z)
        within += float(np.sum((w[idx] - Wk) * (z[idx] - Zk)))
    return between / n, within / n, float(W), n


def price_window(prm: Params, state, T: int, seed: int):
    """One window from `state`: replay with ids for fitness, the registered simulator for the next state."""
    L, hp, S, pos, E, typ = state
    rates = np.array([prm.rate_restrained, prm.rate_unrestrained])
    counts, _bsteps, nb, death = _run_ids(L, hp, S.copy(), pos.copy(), E.copy(), typ.copy(), prm.r, prm.K, rates,
                                          prm.metabolic, prm.fertility, prm.birth_energy, prm.random_placement, T,
                                          seed, prm.mu, -1)
    ref = run_state(prm, L, hp, S.copy(), pos.copy(), E.copy(), typ.copy(), seed, T)
    assert np.array_equal(counts, ref[0]), "id replay diverged from the registered simulator"
    n0 = len(pos)
    w = (death[:n0] < 0).astype(np.int64) + nb[:n0]
    z = (typ == UNRESTRAINED).astype(np.int64)
    grp = np.array([patch_of(int(c), L, prm.w, prm.g) for c in pos], dtype=np.int64)
    b, wi, W, n = price_terms(w, z, grp)
    new_state = (L, hp, ref[3], ref[4], ref[5], ref[6])
    return {"between": b, "within": wi, "W": W, "n": n, "z": float(z[grp >= 0].mean()) if n else 0.0}, new_state


def price_run(args) -> dict:
    arm, T, s = args
    cell, rates, rand, kind = P_ARMS[arm]
    seed = p_seed(arm, T, s)
    if kind == "mixed":
        prm = _params(cell, rates, rand)
        L, hp, S0, pos0, E0, typ0 = initial_state(prm, seed)
        state, steps = (L, hp, S0, pos0, E0, typ0), P_STEPS
    else:
        prm = _params(cell, rates, rand, mu=E_MU)
        p0 = Params(**{**prm.__dict__, "n_restrained": 40, "n_unrestrained": 0})
        L, hp, S0, pos0, E0, typ0 = initial_state(p0, seed)
        _, _, _, S, pos, E, typ = run_state(p0, L, hp, S0, pos0, E0, typ0, seed, E_BURNIN)
        state, steps = (L, hp, S, pos, E, typ), E_STEPS
    tot_b = tot_w = 0.0
    windows = 0
    for k in range(steps // T):
        typ = state[5]
        if len(typ) == 0 or (kind == "mixed" and (np.all(typ == 0) or np.all(typ == 1))):
            break
        r, state = price_window(prm, state, T, seed + 1 + k)
        if r["W"] > 0:
            tot_b += r["between"] / r["W"]
            tot_w += r["within"] / r["W"]
        windows += 1
    typ = state[5]
    return {"arm": arm, "T": T, "seed": s, "windows": windows, "between": tot_b, "within": tot_w,
            "end_n": int(len(typ)), "end_u_share": float(np.mean(typ == 1)) if len(typ) else None}


def lifetime_burnin(args) -> list[dict]:
    arm, b = args
    cell, resident, rates, rand = L_ARMS[arm]
    prm = _params(cell, rates, rand)
    bs = l_seed(arm, b)
    state = burn_in(prm, bs, resident, 20_000)
    if state is None:
        return [{"arm": arm, "burnin": b, "alive": False}]
    L, hp, S, pos, E, typ = state
    rates_a = np.array([prm.rate_restrained, prm.rate_unrestrained])
    out = []
    for k in range(L_TRIALS):
        ts = bs + 1 + k
        rng = np.random.default_rng(ts)
        j = int(rng.integers(len(pos)))
        typ2 = typ.copy()
        typ2[j] = 1 - typ2[j]
        _counts, _bsteps, nb, death = _run_ids(L, hp, S.copy(), pos.copy(), E.copy(), typ2, prm.r, prm.K, rates_a,
                                               prm.metabolic, prm.fertility, prm.birth_energy, prm.random_placement,
                                               L_HORIZON, ts, 0.0, -1)
        n0 = len(pos)
        assert int(nb[:n0].max()) <= MAX_BIRTHS
        _c, _b, nb_cf, death_cf = _run_ids(L, hp, S.copy(), pos.copy(), E.copy(), typ.copy(), prm.r, prm.K, rates_a,
                                           prm.metabolic, prm.fertility, prm.birth_energy, prm.random_placement,
                                           L_HORIZON, ts, 0.0, -1)
        pj = patch_of(int(pos[j]), L, prm.w, prm.g)
        mates = [i for i in range(n0) if i != j and pj >= 0 and patch_of(int(pos[i]), L, prm.w, prm.g) == pj]
        rec = {"arm": arm, "burnin": b, "alive": True, "trial": k, "n_mates": len(mates),
               "focal_births": int(nb[j]), "focal_censored": bool(death[j] < 0),
               "focal_births_cf": int(nb_cf[j]), "focal_cf_censored": bool(death_cf[j] < 0),
               "mates_births_mean": float(np.mean([nb[i] for i in mates])) if mates else None,
               "mates_censored": int(sum(death[i] < 0 for i in mates))}
        out.append(rec)
    return out


def boot_ci(values_by_unit: list[list[float]], seed: int = 0) -> tuple[float, float, float]:
    """Mean of all values; 95% interval resampling units (runs or burn-ins) with replacement."""
    units = [np.asarray(v, float) for v in values_by_unit if len(v)]
    allv = np.concatenate(units)
    rng = np.random.default_rng(seed)
    sums = np.array([u.sum() for u in units])
    lens = np.array([len(u) for u in units])
    idx = rng.integers(len(units), size=(N_BOOT, len(units)))
    boot = sums[idx].sum(1) / lens[idx].sum(1)
    return float(allv.mean()), float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))


def judge3(price_rows: list[dict], life_rows: list[dict]) -> dict:
    res: dict = {"price": {}, "lifetime": {}, "validity": {}, "verdicts": {}}
    for arm in P_ARMS:
        for T in P_WINDOWS:
            rows = [r for r in price_rows if r["arm"] == arm and r["T"] == T]
            if not rows:
                continue
            res["price"][f"{arm}_T{T}"] = {
                "runs": len(rows),
                "within": boot_ci([[r["within"]] for r in rows]),
                "between": boot_ci([[r["between"]] for r in rows]),
                "windows_mean": float(np.mean([r["windows"] for r in rows])),
                "end_u_share_mean": float(np.mean([r["end_u_share"] for r in rows if r["end_u_share"] is not None]))
                if any(r["end_u_share"] is not None for r in rows) else None,
                "extinct": sum(r["end_n"] == 0 for r in rows),
            }
    for arm in L_ARMS:
        rows = [r for r in life_rows if r["arm"] == arm]
        alive = sorted({r["burnin"] for r in rows if r["alive"]})
        trials = [r for r in rows if r["alive"]]
        withm = [r for r in trials if r["n_mates"]]
        by_b = [[r["focal_births"] - r["mates_births_mean"] for r in withm if r["burnin"] == b] for b in alive]
        by_b_cf = [[r["focal_births"] - r["focal_births_cf"] for r in trials if r["burnin"] == b] for b in alive]
        n_m = sum(r["n_mates"] for r in withm)
        res["lifetime"][arm] = {
            "burnins_alive": len(alive), "trials": len(trials), "trials_with_mates": len(withm),
            "diff": boot_ci(by_b) if withm else None,
            "self_diff": boot_ci(by_b_cf) if trials else None,
            "focal_censored_share": (sum(r["focal_censored"] or r["focal_cf_censored"] for r in trials) / len(trials))
            if trials else None,
            "mates_censored_share": sum(r["mates_censored"] for r in withm) / n_m if n_m else None,
        }
    # validity (V1-V3 in PREREG_STEP3.md)
    pr, lf = res["price"], res["lifetime"]
    for pl in ("near", "rand"):
        n = pr[f"PX_N_{pl}_T{P_WINDOWS[0]}"]
        res["validity"][f"V1_{pl}"] = bool(n["within"][1] <= 0 <= n["within"][2]
                                           and n["between"][1] <= 0 <= n["between"][2])
        d = lf[f"L_D_N_{pl}"]["diff"]
        res["validity"][f"V2_{pl}"] = bool(d is not None and d[1] <= 0 <= d[2])
        res["validity"][f"V3_{pl}"] = bool(
            all(lf[a][c] is not None and lf[a][c] <= 0.05
                for a in (f"L_D_P_{pl}", f"L_R_P_{pl}") for c in ("focal_censored_share", "mates_censored_share"))
            and lf[f"L_D_P_{pl}"]["burnins_alive"] >= 30 and lf[f"L_R_P_{pl}"]["burnins_alive"] >= 30)
        valid = res["validity"][f"V1_{pl}"] and res["validity"][f"V2_{pl}"] and res["validity"][f"V3_{pl}"]
        px = pr[f"PX_P_{pl}_T{P_WINDOWS[0]}"]
        ld = lf[f"L_D_P_{pl}"]["diff"]
        cd = lf[f"L_D_P_{pl}"]["self_diff"]
        lr = lf[f"L_R_P_{pl}"]["diff"]
        cr = lf[f"L_R_P_{pl}"]["self_diff"]
        P1 = px["within"][1] > 0  # within-patch selection favours over-grazers
        P0 = px["within"][2] <= 0  # ... it does not (interval at or below zero)
        P2 = px["between"][2] < 0  # between-patch selection favours restraint
        C1 = cd is not None and cd[1] > 0  # switching to over-grazing raises the forager's own lifetime births
        C0 = cd is not None and cd[2] <= 0  # ... it does not
        L1 = ld is not None and ld[1] > 0  # lone over-grazer out-breeds its restrained patch-mates over life
        L0 = ld is not None and ld[2] <= 0
        CR = cr is not None and cr[1] > 0  # switching to restraint among over-grazers raises own lifetime births
        LR = lr is not None and lr[1] > 0  # lone restrainer out-breeds its over-grazing patch-mates
        if not valid:
            dil = "INVALID"
        elif P1 and C1:
            dil = "DILEMMA"
        elif P1 and C0:
            dil = "SHORT_RUN_TEMPTATION"
        elif P0 and C0:
            dil = "NO_DILEMMA"
        else:
            dil = "UNRESOLVED"
        res["verdicts"][pl] = {"valid": valid, "P1": bool(P1), "P0": bool(P0), "P2": bool(P2), "C1": bool(C1),
                               "C0": bool(C0), "L1": bool(L1), "L0": bool(L0),
                               "CR_restraint_pays_rare_individual": bool(CR),
                               "LR_rare_restrainer_outbreeds_mates": bool(LR), "dilemma": dil}
    return res


def run_step3(out: Path, workers: int = 30) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    p_tasks = [(arm, T, s) for arm in P_ARMS for T in P_WINDOWS
               for s in range(P_SEEDS if P_ARMS[arm][3] == "mixed" else E_SEEDS)]
    l_tasks = [(arm, b) for arm in L_ARMS for b in range(L_BURNINS)]
    with Pool(workers) as pool:
        price_rows = pool.map(price_run, p_tasks, chunksize=1)
        life_rows = [r for chunk in pool.map(lifetime_burnin, l_tasks, chunksize=1) for r in chunk]
    (out / "price_runs.json").write_text(json.dumps(price_rows))
    (out / "lifetime_trials.json").write_text(json.dumps(life_rows))
    res = judge3(price_rows, life_rows)
    res["minutes"] = (time.time() - t0) / 60
    (out / "verdict.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=30)
    a = ap.parse_args()
    (a.out).mkdir(parents=True, exist_ok=True)
    (a.out / "meta.json").write_text(json.dumps({"started": time.strftime("%Y-%m-%d %H:%M:%S")}))
    r = run_step3(a.out, a.workers)
    print(json.dumps(r["verdicts"], indent=1))
