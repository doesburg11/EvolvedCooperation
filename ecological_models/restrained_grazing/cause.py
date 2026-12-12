"""Step 5 (registered in PREREG_STEP5.md): what keeps costly restraint in step 4's setting, and against which invaders?

Part K (kinship): newborns are exchanged between birth sites. SWAP_OUT sends a newborn to the site of a recent birth in
another patch, so every birth site still receives one newborn but not its own; SWAP_IN exchanges within the patch.
Part I (invaders): over-grazers that take 60, 70, 80 or 90% of a plant instead of 99%.
Part E (reported): the harvest rate evolves as a continuous trait.

    python -m ecological_models.restrained_grazing.cause --out ecological_models/restrained_grazing/data/step5
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from numba import njit

from ecological_models.restrained_grazing import costly as c
from ecological_models.restrained_grazing.model import (
    Params,
    _choose_target,
    _nearest_free,
    _random_free,
    _seed,
    initial_state,
    window_d_share,
)
from ecological_models.restrained_grazing.run import burnin_counts, keeps_down, perm_greater, takeover, trial_summary

# ---- registered settings (PREREG_STEP5.md) ----
W, G, METABOLIC, CONTROL_W = 5, 6, 2.0, 10
R0 = 0.5  # restrained harvest rate
TOP = 0.99
MILD = (0.6, 0.7, 0.8, 0.9)
NEAR, RAND, SWAP_OUT, SWAP_IN = 0, 1, 2, 3
MODES = {"near": NEAR, "rand": RAND, "swap_out": SWAP_OUT, "swap_in": SWAP_IN}
Q = 20  # birth sites waiting for a newborn (SWAP_OUT)
MU = 0.01
BURN = 20_000
T_BURNINS, T_TRIALS, T_HORIZON = 100, 100, 400_000
L_BURNINS, L_TRIALS, L_HORIZON = 40, 50, 50_000
M_RUNS, M_STEPS = 20, 100_000
E_RUNS, E_STEPS, E_MU, E_SD = 10, 300_000, 0.05, 0.05
MAXID = 200_000


@njit(cache=True)
def _block(cell, L, w, g):
    """Patch whose centre is nearest along each axis (gap cells belong to the closest patch)."""
    n = L // (w + g)
    x = ((cell // L + g // 2) // (w + g)) % n
    y = ((cell % L + g // 2) // (w + g)) % n
    return x * n + y


@njit(cache=True)
def _sim(L, has_plant, S0, pos0, E0, typ0, rate0, sites0, r, K, metabolic, fertility, birth_energy, w, g, mode, steps,
         seed, mu, sd, rates, watch, track, sample):
    """model._run with a harvest rate per forager and the swap placements. Random draws are those of model._run when
    mode is NEAR or RAND and sd = 0. sites0: waiting birth sites (-1 = empty): Q global slots (SWAP_OUT) or one per
    patch (SWAP_IN). sample > 0: every `sample` steps add to the patch-mate assortment of type 1."""
    _seed(seed)
    ncell = L * L
    S = S0.copy()
    sites = sites0.copy()
    plant_cells = np.flatnonzero(has_plant)
    P = plant_cells.shape[0]
    nblock = (L // (w + g)) ** 2
    occ = -np.ones(ncell, dtype=np.int64)
    pos = np.empty(ncell, dtype=np.int64)
    E = np.empty(ncell)
    typ = np.empty(ncell, dtype=np.int64)
    rate = np.empty(ncell)
    dead = np.zeros(ncell, dtype=np.bool_)
    ident = np.empty(ncell, dtype=np.int64)
    n = n0 = pos0.shape[0]
    size = MAXID if track else 1
    nb = np.zeros(size, dtype=np.int64)
    died = -np.ones(size, dtype=np.int64)
    parent = -np.ones(size, dtype=np.int64)
    next_id = n0
    for i in range(n):
        pos[i], E[i], typ[i], rate[i], ident[i] = pos0[i], E0[i], typ0[i], rate0[i], i
        occ[pos0[i]] = i
    counts = np.zeros((steps, 2), dtype=np.int64)
    rsum = np.zeros(steps)
    births = 0
    fallback = 0
    num = den = 0.0
    cand = np.empty(9, dtype=np.int64)
    t = 0
    for t in range(steps):
        order = np.random.permutation(P + n)
        for k in range(order.shape[0]):
            a = order[k]
            if a < P:
                cc = plant_cells[a]
                s = S[cc]
                S[cc] = s + r * s * (K - s) / K
                continue
            i = a - P
            target = _choose_target(i, pos[i], occ, S, has_plant, L, rate[i], metabolic, cand)
            if target != pos[i]:
                occ[pos[i]] = -1
                occ[target] = i
                pos[i] = target
            here = pos[i]
            if has_plant[here]:
                take = rate[i] * S[here]
                S[here] -= take
                E[i] += take
            E[i] -= metabolic
            if E[i] > fertility:
                at = here
                slot = -1
                if mode == 2:
                    home = _block(here, L, w, g)
                    ne = 0
                    for q in range(sites.shape[0]):
                        if sites[q] >= 0 and _block(sites[q], L, w, g) != home:
                            ne += 1
                            if np.random.random() * ne < 1.0:
                                slot = q
                    empty = -1
                    for q in range(sites.shape[0]):
                        if sites[q] < 0:
                            empty = q
                            break
                    if empty >= 0 or slot < 0:
                        slot = empty  # still filling, or no site in another patch: newborn stays at home
                    else:
                        at = sites[slot]
                elif mode == 3:
                    slot = _block(here, L, w, g)
                    if sites[slot] >= 0:
                        at = sites[slot]
                if mode == 1:
                    cell = _random_free(occ, L)
                elif occ[at] == -1:
                    cell = at  # a waiting site that is free (never the parent's own cell)
                else:
                    cell = _nearest_free(at // L, at % L, occ, L)
                if cell >= 0:
                    if mode >= 2 and (_block(cell, L, w, g) == _block(here, L, w, g)) == (mode == 2):
                        fallback += 1  # landed on the wrong side: at home (SWAP_OUT), in another patch (SWAP_IN)
                    if slot >= 0:
                        sites[slot] = here
                    E[i] -= birth_energy
                    pos[n], E[n], typ[n], rate[n] = cell, birth_energy, typ[i], rate[i]
                    if track:
                        if next_id >= size:
                            raise ValueError("id store full")
                        nb[ident[i]] += 1
                        parent[next_id] = ident[i]
                        ident[n] = next_id
                        next_id += 1
                    if mu > 0.0 and np.random.random() < mu:
                        if sd > 0.0:
                            rate[n] = min(0.99, max(0.05, rate[i] + sd * np.random.normal()))
                        else:
                            typ[n] = 1 - typ[i]
                            rate[n] = rates[typ[n]]
                    dead[n] = False
                    occ[cell] = n
                    n += 1
                    births += 1
            if E[i] <= 0.0:
                dead[i] = True
        m = 0
        for i in range(n):
            if dead[i]:
                occ[pos[i]] = -1
                if track:
                    died[ident[i]] = t
                continue
            if m != i:
                pos[m], E[m], typ[m], rate[m], ident[m] = pos[i], E[i], typ[i], rate[i], ident[i]
                occ[pos[m]] = m
            dead[m] = False
            m += 1
        n = m
        for i in range(n):
            counts[t, typ[i]] += 1
            rsum[t] += rate[i]
        if sample > 0 and t % sample == 0 and n > 1:
            size_b = np.zeros(nblock)
            ones_b = np.zeros(nblock)
            for i in range(n):
                b = _block(pos[i], L, w, g)
                size_b[b] += 1
                ones_b[b] += typ[i]
            p = counts[t, 1] / n
            for i in range(n):
                b = _block(pos[i], L, w, g)
                if size_b[b] > 1:
                    num += (typ[i] - p) * ((ones_b[b] - typ[i]) / (size_b[b] - 1) - p)
                    den += (typ[i] - p) ** 2
        if n == 0 or (watch >= 0 and (counts[t, watch] == 0 or counts[t, 1 - watch] == 0)):
            break
        if track:
            alive = False
            for i in range(n):
                if ident[i] < n0 or parent[ident[i]] < n0:
                    alive = True
                    break
            if not alive:
                break
    return (counts[:t + 1], rsum[:t + 1], S, pos[:n].copy(), E[:n].copy(), typ[:n].copy(), rate[:n].copy(), sites,
            births, fallback, num, den, nb[:next_id], died[:next_id], parent[:next_id])


def world(w: int = W) -> Params:
    return Params(w=w, g=G, metabolic=METABOLIC)


def empty_sites(mode: int, prm: Params, L: int) -> np.ndarray:
    k = Q if mode == SWAP_OUT else (L // (prm.w + prm.g)) ** 2 if mode == SWAP_IN else 1
    return -np.ones(k, dtype=np.int64)


def sim(prm: Params, mode: int, st: dict, steps: int, seed: int, mu=0.0, sd=0.0, rates=(R0, TOP), watch=-1,
        track=False, sample=0) -> dict:
    o = _sim(st["L"], st["hp"], st["S"], st["pos"], st["E"], st["typ"], st["rate"], st["sites"], prm.r, prm.K,
             prm.metabolic, prm.fertility, prm.birth_energy, prm.w, prm.g, mode, steps, seed, mu, sd,
             np.array(rates, dtype=float), watch, track, sample)
    keys = ("counts", "rsum", "S", "pos", "E", "typ", "rate", "sites", "births", "fallback", "num", "den", "nb", "died",
            "parent")
    return {"L": st["L"], "hp": st["hp"], **dict(zip(keys, o, strict=True))}


def start(prm: Params, mode: int, seed: int, n_res: int, n_inv: int, rates) -> dict:
    p = Params(**{**prm.__dict__, "n_restrained": n_res, "n_unrestrained": n_inv})
    L, hp, S, pos, E, typ = initial_state(p, seed)
    return {"L": L, "hp": hp, "S": S, "pos": pos, "E": E, "typ": typ, "rate": np.asarray(rates, float)[typ],
            "sites": empty_sites(mode, prm, L)}


def burned(prm: Params, mode: int, seed: int) -> dict | None:
    s = sim(prm, mode, start(prm, mode, seed, 40, 0, (R0, R0)), BURN, seed)
    return s if len(s["pos"]) else None


def switched(st: dict, j: int, rate: float) -> dict:
    typ, rt = st["typ"].copy(), st["rate"].copy()
    typ[j], rt[j] = 1, rate
    return {**st, "typ": typ, "rate": rt}


# ---- arms: (kind, width, placement, invader rate) ----
ARMS: dict[str, tuple] = {}
for _m in MODES:
    ARMS[f"D_{_m}_99"] = ("trial", W, _m, TOP)
    ARMS[f"N_{_m}"] = ("trial", W, _m, R0)
    ARMS[f"L_{_m}_99"] = ("life", W, _m, TOP)
    ARMS[f"M_{_m}_99"] = ("maint", W, _m, TOP)
    ARMS[f"A_{_m}"] = ("assort", W, _m, R0)
ARMS["N_wide"] = ("trial", CONTROL_W, "near", R0)
for _u in MILD:
    _t = f"{round(_u * 100)}"
    ARMS[f"D_near_{_t}"] = ("trial", W, "near", _u)
    ARMS[f"L_near_{_t}"] = ("life", W, "near", _u)
    ARMS[f"M_near_{_t}"] = ("maint", W, "near", _u)
for _u in MILD + (TOP,):
    _t = f"{round(_u * 100)}"
    ARMS[f"D_wide_{_t}"] = ("trial", CONTROL_W, "near", _u)
    ARMS[f"M_wide_{_t}"] = ("maint", CONTROL_W, "near", _u)
for _m, _w in (("near", W), ("swap_out", W), ("near", CONTROL_W)):
    for _u in (0.5, 0.9):
        ARMS[f"E_{_m}_w{_w}_from{round(_u * 100)}"] = ("evolve", _w, _m, _u)
INDEX = {a: i for i, a in enumerate(ARMS)}
UNITS = {"trial": T_BURNINS, "life": L_BURNINS, "maint": M_RUNS, "assort": M_RUNS, "evolve": E_RUNS}


def seed_of(arm: str, b: int) -> int:
    return 4_000_000_000 + 1_000_000 * INDEX[arm] + 1_000 * b


def lifetime(prm: Params, mode: int, seed: int, u: float, n_trials: int) -> dict:
    st = burned(prm, mode, seed)
    if st is None:
        return {"alive": False, "n": 0, "trials": []}
    n0 = len(st["pos"])
    blocks = np.array([_block(int(x), st["L"], prm.w, prm.g) for x in st["pos"]])
    out = []
    for k in range(n_trials):
        ts = seed + 1 + k
        j = int(np.random.default_rng(ts).integers(n0))
        mates = np.flatnonzero((blocks == blocks[j]) & (np.arange(n0) != j))
        rec = {"mates": int(len(mates))}
        for tag, s in (("sw", switched(st, j, u)), ("cf", st)):
            o = sim(prm, mode, {**s, "typ": s["typ"]}, L_HORIZON, ts, track=True)
            bred = np.bincount(o["parent"][(o["parent"] >= 0) & (o["nb"] > 0)], minlength=n0)
            rec.update({f"{tag}_births": int(o["nb"][j]), f"{tag}_breeders": int(bred[j]),
                        f"{tag}_cens": bool(o["died"][j] < 0), f"{tag}_kids_cens": int((o["died"][o["parent"] == j] < 0).sum()),
                        f"{tag}_mates": float(o["nb"][mates].mean()) if len(mates) else None,
                        f"{tag}_mates_breeders": float(bred[mates].mean()) if len(mates) else None,
                        f"{tag}_mates_cens": int((o["died"][mates] < 0).sum())})
        out.append(rec)
    return {"alive": True, "n": n0, "trials": out}


def one(task) -> dict:
    arm, b = task
    kind, w, m, u = ARMS[arm]
    prm, mode, seed = world(w), MODES[m], seed_of(arm, b)
    if kind == "life":
        return {"arm": arm, "b": b, "r": lifetime(prm, mode, seed, u, L_TRIALS)}
    if kind == "trial":
        st = burned(prm, mode, seed)
        r: dict = {"burnin_alive": st is not None, "trials": []}
        if st is not None:
            r["resident_n"] = int(len(st["pos"]))
            r["births"] = r["fallback"] = 0
            for k in range(T_TRIALS):
                ts = seed + 1 + k
                j = int(np.random.default_rng(ts).integers(len(st["pos"])))
                o = sim(prm, mode, switched(st, j, u), T_HORIZON, ts, watch=1)
                r["births"] += int(o["births"])
                r["fallback"] += int(o["fallback"])
                a, z = (int(x) for x in o["counts"][-1])
                tot = o["counts"].sum(1)
                r["trials"].append({
                    "outcome": "extinct" if a + z == 0 else "lost" if z == 0 else "fixed" if a == 0 else "unresolved",
                    "steps": len(tot), "reached_half": bool((o["counts"][:, 1] * 2 >= np.maximum(tot, 1)).any())})
        return {"arm": arm, "b": b, "r": r}
    if kind == "evolve":
        o = sim(prm, mode, start(prm, mode, seed, 40, 0, (u, u)), E_STEPS, seed, mu=E_MU, sd=E_SD)
        tot = o["counts"].sum(1)
        mean = o["rsum"] / np.maximum(tot, 1)
        third = E_STEPS // 3
        full = len(tot) == E_STEPS and tot[-1] > 0
        return {"arm": arm, "b": b, "r": {
            "extinct": not full, "rate_end": float(mean[-third:].mean()) if full else None,
            "rate_mid": float(mean[third:2 * third].mean()) if full else None,
            "pop": float(tot[-third:].mean()) if full else 0.0, "series": [round(float(x), 3) for x in mean[::3000]]}}
    neutral = kind == "assort"
    o = sim(prm, mode, start(prm, mode, seed, 20 if neutral else 36, 20 if neutral else 4, (R0, u)), M_STEPS, seed,
            mu=MU, rates=(R0, u), sample=100)
    n = o["counts"]
    tot = n.sum(1)
    full = len(tot) == M_STEPS and tot[-1] > 0
    r = {"extinct": not full, "d_long": window_d_share(n, M_STEPS // 2, M_STEPS) if full else float("nan"),
         "d_end": window_d_share(n, M_STEPS - M_STEPS // 20, M_STEPS) if full else float("nan"),
         "pop_long": float(tot[M_STEPS // 2:].mean()) if full else 0.0, "R_end": int(n[-1, 0]), "U_end": int(n[-1, 1]),
         "births": int(o["births"]), "fallback": int(o["fallback"]),
         "assort": float(o["num"] / o["den"]) if o["den"] > 0 else None}
    return {"arm": arm, "b": b, "r": r}


def judge(results: list[dict]) -> dict:
    rows = {a: [r["r"] for r in sorted((r for r in results if r["arm"] == a), key=lambda r: r["b"])] for a in ARMS}
    kind = {a: v[0] for a, v in ARMS.items()}
    trials = {a: trial_summary(rows[a]) for a in ARMS if kind[a] == "trial"}
    for a, t in trials.items():
        t["extinct_share"] = t["extinct"] / t["trials"] if t["trials"] else 1.0
    maint = {a: {"kept": sum(map(keeps_down, rows[a])), "takeover": sum(map(takeover, rows[a])),
                 "extinct": sum(r["extinct"] for r in rows[a]),
                 "share": float(np.mean([r["d_long"] for r in rows[a] if not r["extinct"]] or [np.nan])),
                 "pop": float(np.mean([r["pop_long"] for r in rows[a]]))} for a in ARMS if kind[a] == "maint"}
    assort = {}
    for a in (a for a in ARMS if kind[a] == "assort"):
        v = [[r["assort"]] for r in rows[a] if r["assort"] is not None]
        assort[a] = {"assortment": c.boot(v), "runs": len(v)}
    # share of newborns on the wrong side of the swap, per arm that uses one
    missed = {}
    for a in (a for a in ARMS if kind[a] in ("trial", "maint", "assort") and "swap" in a):
        births = sum(r.get("births", 0) for r in rows[a])
        missed[a] = sum(r.get("fallback", 0) for r in rows[a]) / births if births else 1.0

    def gt(a, b):  # unresolved trials count against the claim
        return perm_greater(burnin_counts(rows[a]), c.counts_against(rows[b]))

    def ok_trial(a):
        t = trials[a]
        return bool(t["burnins_alive"] >= 75 and t["trials"] and t["unresolved"] <= 0.05 * t["trials"]
                    and t["extinct_share"] <= 0.05)

    def ok_neutral(a):
        t = trials[a]
        return bool(ok_trial(a) and 0.25 / t["resident_N"] <= t["rho"] <= 4 / t["resident_N"])

    def read(d, n, m, bar):
        """RESISTS: fixes less often than neutral and is kept down; TAKES OVER: fixes more often and takes over."""
        out = {"p_below": gt(n, d), "p_above": gt(d, n), "kept": maint[m]["kept"], "takeover": maint[m]["takeover"]}
        if not (ok_trial(d) and ok_neutral(n)):
            out["reading"] = "INVALID"
        elif out["p_below"] < bar and out["kept"] >= 15:
            out["reading"] = "RESISTS"
        elif out["p_above"] < bar and out["takeover"] >= 15:
            out["reading"] = "TAKES OVER"
        elif out["p_above"] < bar:
            out["reading"] = "INVADES"
        else:
            out["reading"] = "MIXED"
        return out

    # part K
    kin = {m: read(f"D_{m}_99", f"N_{m}", f"M_{m}_99", 0.01) for m in MODES}
    f_near, f_out, f_in = (assort[f"A_{m}"]["assortment"] for m in ("near", "swap_out", "swap_in"))
    checks = {
        "near_replicates": kin["near"]["reading"] == "RESISTS",
        "swap_out_removes_assortment": bool(f_near and f_out and f_near[1] >= 0.05 and f_out[2] <= 0.02),
        "swap_in_keeps_assortment": bool(f_near and f_in and f_in[1] >= 0.5 * f_near[2]),
        "missed_swaps_le_10pct": all(x <= 0.10 for x in missed.values()),
    }
    o, i = kin["swap_out"]["reading"], kin["swap_in"]["reading"]
    if not all(checks.values()) or "INVALID" in (o, i):
        verdict_k = "INVALID"
    elif o == "RESISTS":
        verdict_k = "NOT NEEDED"
    elif o == "TAKES OVER" and i == "RESISTS":
        verdict_k = "NEEDED"
    else:
        verdict_k = "UNRESOLVED"
    # part I
    inv = {}
    bar = 0.01 / len(MILD)
    for u in MILD:
        t = f"{round(u * 100)}"
        r = read(f"D_near_{t}", "N_near", f"M_near_{t}", bar)
        w = read(f"D_wide_{t}", "N_wide", f"M_wide_{t}", bar)
        life = c.life_summary(rows[f"L_near_{t}"], 0.05 / len(MILD))
        r.update(control=w["reading"], control_detail=w, life=life,
                 dilemma="INVALID" if not (c.cens_ok(life) and life["alive"] >= 30)
                 else "YES" if c.is_dilemma(life) else "NO",
                 level2="INVALID" if "INVALID" in (r["reading"], w["reading"])
                 else "MET" if r["reading"] == "RESISTS" and w["reading"] == "TAKES OVER" else "NOT MET")
        inv[t] = r
    lv = [r["level2"] for r in inv.values()]
    verdict_i = "INVALID" if "INVALID" in lv else "MET" if all(x == "MET" for x in lv) else "NOT MET"
    evolve = {a: {"extinct": sum(r["extinct"] for r in rows[a]),
                  "rate_end": c.boot([[r["rate_end"]] for r in rows[a] if not r["extinct"]]),
                  "rate_mid": c.boot([[r["rate_mid"]] for r in rows[a] if not r["extinct"]]),
                  "pop": float(np.mean([r["pop"] for r in rows[a]]))} for a in ARMS if kind[a] == "evolve"}
    return {"kinship": verdict_k, "kinship_checks": checks, "kinship_readings": kin,
            "kinship_life": {m: c.life_summary(rows[f"L_{m}_99"]) for m in MODES}, "assortment": assort,
            "missed_swaps": missed,
            "invaders": verdict_i, "invader_readings": inv,
            "control_99": read("D_wide_99", "N_wide", "M_wide_99", 0.01), "trials": trials, "maintenance": maint,
            "evolved_rate": evolve}


def tasks() -> list[tuple]:
    return [(a, b) for a, v in ARMS.items() for b in range(UNITS[v[0]])]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=30)
    a = ap.parse_args()
    v = judge(c.run_tasks(one, tasks(), a.out, a.workers))
    (a.out / "verdict.json").write_text(json.dumps(v, indent=1))
    print("done", flush=True)


if __name__ == "__main__":
    main()
