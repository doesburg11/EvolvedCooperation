"""Why arising fails: what a rare, weak helper meets in four grid worlds (PredPreyGrass research_notes/why_arising_fails).

Diagnostic, not a rung: no model is changed; every world is called through its own rung's keyword function.
For each world and arm, per seed:
  1. burn-in: BURN states from rung 17c's start (all defectors), mutation off, no immigrants;
  2. probe: every living individual gets a help gene G drawn uniform in [0, GMAX] and leniency Bg = 0 (strict), then
     PROBE states with mutation off and no immigrants, in chunks of CHUNK states.
A first test showed that one lineage takes over within tens to hundreds of states (88 distinct genes, 30 after one
state, 6 after ten), so each run ends near fixation and the selection measure is a fixation measure.
Recorded at every chunk boundary: population n, distinct gene values (surviving founder lineages), occupied Moore
neighbours per individual, and the within-state regression slope of the neighbours' mean G on own G (relatedness on the
help gene, over individuals with at least one neighbour, pooled over the chunks before fixation).
The chunks continue the state: with init, run_sp makes no start draws and no view reset (model docstring); reseed
only gives each chunk its own random stream, as rung 17c's blocks do.
Selection measure: dG = mean G over the last CHUNK probe states minus the starting mean (neutral expectation 0); its
seed mean and SE, and grad = dG / Var(G at start) (neutral 0). Where runs end near fixation, grad is about the slope
of a founder's chance to win on its G; where most runs have not fixed by PROBE (the chase worlds), it is the
normalised change by state PROBE. Signs compare across worlds; sizes compare only within a group.
Neutral reference: rung 17c's world with b = c = 0 (G has no effect on anything).
Output: data/probe.json (set "base").

Set "dispersal" (added after the base results, prediction written before running it): rung 17c's own world through
rung 20a's model (team None: rung 17i's, rung 17c's with its switch off, tested), changing only pdisp (each newborn on a
random empty cell with that probability). pdisp 0 checks the identity with "17c_located_food"; 0.5 and 1.0 lower the
relatedness of neighbours. Prediction (2026-12-26, before running): at pdisp 1.0, grad below -5 in both arms ~70%; at
pdisp 0.5 grad below that of pdisp 0 in both arms ~75%; standing intact and shuffled within 3 SE of each other at every
pdisp ~80%. Output: data/probe_dispersal.json.

Set "bands" (asked for by the user 2026-12-26, after the dispersal results; prediction written before running it): rung
17c's own world (as "17c_located_food"), with the gene drawn uniform in a band of width GMAX starting at 0.2, 0.4 or
0.6 instead of 0, so grad stays comparable (same starting variance). Question: does standing intact (T) beat standing
shuffled (X) once help is stronger? The hypothesis from the base results is that relatives carry the first steps and
standing matters as helping grows (rung 17c's shuffled control never got past about 0.5). Predictions (2026-12-26,
before running): T grad above X grad by more than 3 SE (SE of the difference) in at least one band ~60%; in the
0.4-0.6 band X grad below 0 ~55%; T grad above 0 in every band ~50%. Output: data/probe_bands.json.

Set "nokin" (asked for by the user 2026-12-26, after the bands results; prediction written before running it): the
0.4-0.6 band in rung 17c's world through rung 20a's model (as set "dispersal"), with every newborn on a random empty cell
(pdisp 1.0, relatedness of neighbours about 0), and with pdisp 0 as a same-batch reference (should match
"17c_band0.4-0.6" within error). Question: can standing carry strong help without relatives as neighbours? Predictions
(2026-12-26, before running): at pdisp 1.0, T grad above 0 ~55%; X grad below 0 ~85%; T grad above X grad by more
than 3 SE of the gap ~75%. Output: data/probe_nokin.json.

Set "swap" (asked for by the user 2026-12-26, after the nokin results; prediction written before running it): newborn
placement changed relatedness, neighbour counts and population size together. Here rung 20a's model is replaced by its
copy model_swap.py (pswap 0: identical, tested), and with pswap 1.0 every newborn, after placement beside the parent,
exchanges cells with a random other individual: the occupied cells stay those of placement beside the parent, while
who sits next to whom is mixed. Rung 17c's world (pdisp 0), gene bands 0-0.2 and 0.4-0.6, pswap 0 (same-batch
reference) and 1.0, arms T and X. Predictions (2026-12-26, before running): r below 0.1 at pswap 1.0 in both bands and
arms ~80%; in the 0.4-0.6 band, T grad below 0 at pswap 1.0 ~55%; in the 0-0.2 band, grad below 0 in both arms at
pswap 1.0 ~60%; mean n at pswap 1.0 within 15% of pswap 0 in every cell ~60%. Output: data/probe_swap.json.

Set "swapdose" (asked for by the user 2026-12-26, with emerge_swap.py set "dose"; prediction written before running
it): band 0-0.2, pswap 0.25, 0.5 and 0.75, arm T only (relatedness for the dose series). Prediction: r falls with pswap
(0.46 at 0 and about 0 at 1 from set "swap") and grad turns negative at a pswap of 0.5 or below ~70%.
Output: data/probe_swapdose.json.

Set "swapfine" (asked for by the user 2026-12-26, with emerge_swap.py set "fine", after the dose results; prediction
written before running it): band 0-0.2, pswap 0.05 and 0.1, arm T only. Prediction: r between 0.30 and 0.42 at 0.05
and between 0.22 and 0.36 at 0.1 ~60% (an exponential fall through 0.46 at 0 and 0.14 at 0.25 gives about 0.36 and 0.29).
Output: data/probe_swapfine.json.

Set "swapmatch" (asked for by the user 2026-12-26, with emerge_swap.py set "match"; prediction written before running
it): band 0-0.2, pswap 1.0 with swapmatch (partner of the same strategy and nearest genes), arm T only. In this probe
clones share their genes exactly, so the partner is in practice a member of the same founder lineage. Prediction: r at
least 0.40 (summary r of the world, arm T; 0.46 unswapped, -0.01 with the random swap) ~70%; grad_mean above 0 ~60%.
Output: data/probe_swapmatch.json.
Set "copy" (asked for by the user 2026-12-27, with emerge_swap.py set "copy"; predictions there, written before
running): band 0-0.2, pswap 1.0 plus lifetime copying of a random neighbour's genes, neutral at p 0.25, 0.5 and 1.0
(arm T; at 1.0 also X) and rung 17b's energy rule at p 1.0 (arm T). Output: data/probe_copy.json.
Set "copyx" (2026-12-27, with emerge_swap.py set "copyx"; predictions there): rung 17b's energy rule at p 1.0 with
newborns swapped, arms T (same-batch reference for set "copy") and X. Output: data/probe_copyx.json.
Set "pre" (2026-12-28, with emerge_swap.py set "pre"; predictions there): the copyx world rerun (its rows must equal
data/probe_copyx.json: gate) and the same world with another copy signal (model_swap imit_sig): the store before births
at p 1.0 and 0.25, and this state's income at p P_INCOME; arms T and X. Output: data/probe_pre.json.
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import chase_run as C19A
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19b_chase_located_food import chase_run as C19B
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung20a_team_hunt import team_run as T20
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import model_swap as MS

L, R17 = E.L, E.R17
W, H = E.GRID
BURN, PROBE, CHUNK, GMAX = 1000, 400, 10, 0.2
SEEDS = 200
SEED0 = 31000
ARMS = {"T": 0, "X": 1, "NC": 3}
OUT = Path(__file__).resolve().parent / "data" / "probe.json"
P_INCOME = 0.25                                    # set "pre": copy probability of the income signal (rate-matched to E1)


def kw_17c(g):
    return C19A.kw(g, None)


def kw_neutral(g):
    k = C19A.kw(g, None)
    k.update(b=0.0, c=0.0)
    return k


def kw_17c_pdisp(g, pdisp):
    k = L._kw(g, b=3.0)
    k["pdisp"] = float(pdisp)
    return k


def kw_17c_swap(g, pswap):
    k = kw_17c_pdisp(g, 0.0)
    k["pswap"] = float(pswap)
    return k


def kw_17c_copy(g, p, neutral, sig="post"):
    """Set "copy": every newborn swapped to a random cell (pswap 1.0), then lifetime copying of a neighbour's genes.
    sig (set "pre"): the copy signal, model_swap imit_sig ("post" is rung 17b's)."""
    k = kw_17c_swap(g, 1.0)
    k.update(imit_p=float(p), imit_neutral=bool(neutral))
    if sig != "post":
        k["imit_sig"] = sig
    return k


def kw_17c_swapmatch(g, pswap):
    k = kw_17c_swap(g, pswap)
    k["swapmatch"] = True
    return k


WORLDS = {
    # name: (model module, keyword function, arms)
    "17c_located_food": (C19A.M, kw_17c, ("T", "X")),
    "neutral_17c_b0c0": (C19A.M, kw_neutral, ("T",)),
    "19a_chase_A": (C19A.M, lambda g: C19A.kw(g, (0.1, 0.8, 0.5, 1, 0)), ("T", "X")),
    "19a_V1_17c_help_chase_economy": (C19A.M, lambda g: C19A.kw(g, (0.1, 0.8, 0.5, 1, 1)), ("T", "X")),
    "19b_located_chase_A": (C19B.M, lambda g: C19B.kw(g, (0.4, 0.9, 8, 1280)), ("T", "X")),
    "20a_team_pdisp0": (T20.M, lambda g: T20.kw(g, T20.TEAM, 0.0), ("T", "X", "NC")),
    "20a_team_pdisp0.25": (T20.M, lambda g: T20.kw(g, T20.TEAM, 0.25), ("T", "X", "NC")),
    # set "dispersal" (appended, so the seeds of the base set are unchanged)
    "17c_pdisp0": (T20.M, lambda g: kw_17c_pdisp(g, 0.0), ("T", "X")),
    "17c_pdisp0.5": (T20.M, lambda g: kw_17c_pdisp(g, 0.5), ("T", "X")),
    "17c_pdisp1.0": (T20.M, lambda g: kw_17c_pdisp(g, 1.0), ("T", "X")),
    # set "bands" (appended)
    "17c_band0.2-0.4": (C19A.M, kw_17c, ("T", "X")),
    "17c_band0.4-0.6": (C19A.M, kw_17c, ("T", "X")),
    "17c_band0.6-0.8": (C19A.M, kw_17c, ("T", "X")),
    # set "nokin" (appended)
    "17c_band0.4-0.6_pdisp0": (T20.M, lambda g: kw_17c_pdisp(g, 0.0), ("T", "X")),
    "17c_band0.4-0.6_pdisp1.0": (T20.M, lambda g: kw_17c_pdisp(g, 1.0), ("T", "X")),
    # set "swap" (appended)
    "17c_swap0_band0-0.2": (MS, lambda g: kw_17c_swap(g, 0.0), ("T", "X")),
    "17c_swap1.0_band0-0.2": (MS, lambda g: kw_17c_swap(g, 1.0), ("T", "X")),
    "17c_swap0_band0.4-0.6": (MS, lambda g: kw_17c_swap(g, 0.0), ("T", "X")),
    "17c_swap1.0_band0.4-0.6": (MS, lambda g: kw_17c_swap(g, 1.0), ("T", "X")),
    # set "swapdose" (appended)
    "17c_swapdose0.25_band0-0.2": (MS, lambda g: kw_17c_swap(g, 0.25), ("T",)),
    "17c_swapdose0.5_band0-0.2": (MS, lambda g: kw_17c_swap(g, 0.5), ("T",)),
    "17c_swapdose0.75_band0-0.2": (MS, lambda g: kw_17c_swap(g, 0.75), ("T",)),
    # set "swapfine" (appended)
    "17c_swapfine0.05_band0-0.2": (MS, lambda g: kw_17c_swap(g, 0.05), ("T",)),
    "17c_swapfine0.1_band0-0.2": (MS, lambda g: kw_17c_swap(g, 0.1), ("T",)),
    # set "swapmatch" (appended)
    "17c_swapmatch1.0_band0-0.2": (MS, lambda g: kw_17c_swapmatch(g, 1.0), ("T",)),
    # set "copy" (appended)
    "17c_copy0.25_band0-0.2": (MS, lambda g: kw_17c_copy(g, 0.25, True), ("T",)),
    "17c_copy0.5_band0-0.2": (MS, lambda g: kw_17c_copy(g, 0.5, True), ("T",)),
    "17c_copy1.0_band0-0.2": (MS, lambda g: kw_17c_copy(g, 1.0, True), ("T", "X")),
    "17c_copyE1.0_band0-0.2": (MS, lambda g: kw_17c_copy(g, 1.0, False), ("T",)),
    # set "copyx" (appended): E1 with standing shuffled, and T again as a same-batch reference
    "17c_copyxE1.0_band0-0.2": (MS, lambda g: kw_17c_copy(g, 1.0, False), ("T", "X")),
    # set "pre" (appended): rung 17b's rule with the copy signal taken before births (imit_sig "pre", at p 1.0 and at
    # p 0.25, the copy rate of E1) or as this state's income (imit_sig "income", at the p matching E1's copy rate);
    # set "pre" also reruns the copyx world above (same seeds) as its gate and same-batch reference
    "17c_preP1.0_band0-0.2": (MS, lambda g: kw_17c_copy(g, 1.0, False, "pre"), ("T", "X")),
    "17c_preP0.25_band0-0.2": (MS, lambda g: kw_17c_copy(g, 0.25, False, "pre"), ("T", "X")),
    "17c_preI0.25_band0-0.2": (MS, lambda g: kw_17c_copy(g, P_INCOME, False, "income"), ("T", "X")),
}
GLO = {"17c_band0.2-0.4": 0.2, "17c_band0.4-0.6": 0.4, "17c_band0.6-0.8": 0.6,   # lower end of the gene band
       "17c_band0.4-0.6_pdisp0": 0.4, "17c_band0.4-0.6_pdisp1.0": 0.4,
       "17c_swap0_band0.4-0.6": 0.4, "17c_swap1.0_band0.4-0.6": 0.4}
SETS = {"base": [w for w in WORLDS if not w.startswith(("17c_pdisp", "17c_band", "17c_swap", "17c_copy", "17c_pre"))],
        "dispersal": [w for w in WORLDS if w.startswith("17c_pdisp")],
        "bands": [w for w in WORLDS if w.startswith("17c_band") and "_pdisp" not in w],
        "nokin": [w for w in WORLDS if w.startswith("17c_band") and "_pdisp" in w],
        "swap": [w for w in WORLDS if w.startswith("17c_swap") and not w.startswith(("17c_swapdose", "17c_swapfine", "17c_swapmatch"))],
        "swapdose": [w for w in WORLDS if w.startswith("17c_swapdose")],
        "swapfine": [w for w in WORLDS if w.startswith("17c_swapfine")],
        "swapmatch": [w for w in WORLDS if w.startswith("17c_swapmatch")],
        "copy": [w for w in WORLDS if w.startswith("17c_copy") and not w.startswith("17c_copyx")],
        "copyx": [w for w in WORLDS if w.startswith("17c_copyx")],
        "pre": ["17c_copyxE1.0_band0-0.2"] + [w for w in WORLDS if w.startswith("17c_pre")]}


def nb_stats(pos, G):
    """Mean occupied Moore neighbours, and the regression slope of neighbours' mean G on own G (with >= 1 neighbour):
    returns (mean neighbours, n_used, sum x, sum y, sum xy, sum xx) so slopes can be pooled within states."""
    n = len(G)
    grid = -np.ones(W * H, np.int64)
    grid[pos[:n]] = np.arange(n)
    x, y = pos[:n] % W, pos[:n] // W
    cnt = np.zeros(n)
    sg = np.zeros(n)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            j = grid[((y + dy) % H) * W + (x + dx) % W]
            occ = j >= 0
            cnt += occ
            sg[occ] += G[j[occ]]
    m = cnt > 0
    xs, ys = G[m], sg[m] / cnt[m]
    return float(cnt.mean()) if n else 0.0, int(m.sum()), float(xs.sum()), float(ys.sum()), float((xs * ys).sum()), \
        float((xs * xs).sum())


def slope(rows):
    num = den = 0.0
    for nu, sx, sy, sxy, sxx in rows:
        if nu < 2:
            continue
        num += sxy - sx * sy / nu
        den += sxx - sx * sx / nu
    return num / den if den > 1e-12 else float("nan")


def draw_genes(world, rng, n):
    """Help genes at the probe start: uniform in [lo, lo + GMAX], lo from GLO (0 outside the band set)."""
    lo = GLO.get(world, 0.0)
    return rng.uniform(lo, lo + GMAX, n)


def job(a):
    world, arm, i = a
    M, kwf, _ = WORLDS[world]
    seed = SEED0 + 10000 * list(WORLDS).index(world) + 1000 * ARMS[arm] + i
    ar = ARMS[arm]
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, E.START, ar, seed, E.GRID, return_state=True, **kwf(BURN))
    if out[10] >= 0:
        return dict(world=world, arm=arm, seed=seed, extinct_in="burn", at=int(out[10]))
    st = list(L.state_of(out))
    rng = np.random.default_rng((seed, 7))           # own stream for the gene draw (not the burn-in's seed)
    n0 = len(st[7])
    st[7] = draw_genes(world, rng, n0)
    st[8] = np.zeros(n0)
    g_start, var_start = float(st[7].mean()), float(st[7].var())
    if n0 < 2 or var_start <= 0.0:
        return dict(world=world, arm=arm, seed=seed, extinct_in=None, excluded="no gene variance at start")
    mean_g, ns, nbs, kin, uniq = [], [], [], [], []
    for ch in range(PROBE // CHUNK):
        o = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, None, ar, seed * 1000 + ch + 1, E.GRID, return_state=True,
                     init=tuple(st), reseed=True, **kwf(CHUNK))
        if o[10] >= 0:
            return dict(world=world, arm=arm, seed=seed, extinct_in="probe", at=ch * CHUNK + int(o[10]))
        mean_g.extend(float(v) for v in np.asarray(o[22])[1:, 0])
        st = list(L.state_of(o))
        G, pos = np.asarray(st[7]), np.asarray(st[4])
        nbm, *k = nb_stats(pos, G)
        ns.append(len(G))
        nbs.append(nbm)
        u = len(np.unique(G))
        uniq.append(u)
        if u > 1:
            kin.append(k)
    mg = np.asarray(mean_g)
    dg = float(mg[-CHUNK:].mean() - g_start)
    fix = next((CHUNK * (j + 1) for j, u in enumerate(uniq) if u == 1), None)
    return dict(world=world, arm=arm, seed=seed, extinct_in=None, n0=n0, g_start=g_start, var_start=var_start, dG=dg,
                grad=dg / var_start, n_mean=float(np.mean(ns)), nb_mean=float(np.mean(nbs)), r=slope(kin),
                r_first50=slope(kin[:5]), lineages=uniq, fixed_at=fix,
                mean_g_every_chunk=[float(v) for v in mg[CHUNK - 1::CHUNK]])


def summarise(res, worlds):
    s = {}
    for world in worlds:
        arms = WORLDS[world][2]
        for arm in arms:
            rr = [r for r in res if r["world"] == world and r["arm"] == arm]
            ok = [r for r in rr if r["extinct_in"] is None and "excluded" not in r]
            g = np.array([r["grad"] for r in ok])
            d = np.array([r["dG"] for r in ok])
            s[f"{world}/{arm}"] = dict(
                runs=len(rr), extinct=sum(r["extinct_in"] is not None for r in rr),
                excluded=sum("excluded" in r for r in rr),
                grad_se=float(g.std(ddof=1) / np.sqrt(len(g))) if len(g) > 1 else None,
                n0_mean=float(np.mean([r["n0"] for r in ok])) if ok else None,
                dG_mean=float(d.mean()) if len(d) else None,
                dG_se=float(d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 1 else None,
                grad_mean=float(np.mean([r["grad"] for r in ok])) if ok else None,
                n_mean=float(np.mean([r["n_mean"] for r in ok])) if ok else None,
                nb_mean=float(np.mean([r["nb_mean"] for r in ok])) if ok else None,
                r=float(np.nanmean([r["r"] for r in ok])) if ok and any(np.isfinite(r["r"]) for r in ok) else None,
                r_defined=int(sum(np.isfinite(r["r"]) for r in ok)),
                r_first50=float(np.nanmean([r["r_first50"] for r in ok])) if ok else None,
                lineages_at_10_50_100=[float(np.mean([r["lineages"][j] for r in ok])) for j in (0, 4, 9)] if ok else None,
                lineages_start=float(np.mean([r["n0"] for r in ok])) if ok else None,
                fixed_share=float(np.mean([r["fixed_at"] is not None for r in ok])) if ok else None,
                fixed_median=float(np.median([r["fixed_at"] for r in ok if r["fixed_at"] is not None]))
                if any(r["fixed_at"] is not None for r in ok) else None)
    return s


def main(workers=14, which="base"):
    worlds = SETS[which]
    jobs = [(w, a, i) for w in worlds for a in WORLDS[w][2] for i in range(SEEDS)]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(job, jobs))
    summ = summarise(res, worlds)
    out = OUT if which == "base" else OUT.with_name(f"probe_{which}.json")
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(dict(settings=dict(burn=BURN, probe=PROBE, chunk=CHUNK, gmax=GMAX, seeds=SEEDS,
                                                 seed0=SEED0, set=which,
                                                 gene_low={w: GLO.get(w, 0.0) for w in worlds}), summary=summ, runs=res), indent=1))
    for k, v in summ.items():
        print(f"{k:42s} ext {v['extinct']:2d}/{v['runs']}  dG {v['dG_mean']:+.4f} ± {v['dG_se']:.4f}  "
              f"grad {v['grad_mean']:+.2f} ± {v['grad_se']:.2f}  n0 {v['n0_mean']:.0f}  n {v['n_mean']:.0f}  nb {v['nb_mean']:.2f}  r {v['r']:.2f} (first 50: "
              f"{v['r_first50']:.2f})  lineages {v['lineages_start']:.0f}->{v['lineages_at_10_50_100']}  "
              f"fixed {v['fixed_share']:.2f} median {v['fixed_median']}"
              if v["dG_mean"] is not None else f"{k:42s} all extinct")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 14, sys.argv[2] if len(sys.argv) > 2 else "base")
