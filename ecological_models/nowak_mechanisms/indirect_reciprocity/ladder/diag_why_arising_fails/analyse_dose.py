"""Analysis of set "dose" (emerge_swap.py main_dose), written after the run finished and before the per-seed rows were
read beyond the printed summary. Adds to that summary, without changing it:
  1. validity: each arm must hold exactly seeds 2000-2199 once, with no duplicates; otherwise no inference is printed;
  2. established runs by state 160,000 per pswap, with rung 17c's stored T runs (pswap 0, recomputed from raw data)
     and S1 (pswap 1, data/emerge_swap.jsonl) at the ends; per arm against rung 17c an exact McNemar test paired by
     seed (the primary test, since the arms share seeds) and, as in analyse_emerge.py, an unpaired Fisher test for
     comparison only (it assumes independent arms); and
     the relatedness of neighbours at each pswap (probe.py sets "swap" and "swapdose", arm T, weak band);
  3. the four registered dose predictions (emerge_swap.py docstring), judged mechanically.
Output: data/emerge_swap_dose_analysis.json.
"""

from __future__ import annotations

import json

import numpy as np
from scipy.stats import binomtest, fisher_exact

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES

ARMS = ("S0.25", "S0.5", "S0.75")


def relatedness():
    """r of neighbours (arm T, weak band 0-0.2) at each pswap, from the probe outputs."""
    sw = json.loads((ES.DATA / "probe_swap.json").read_text())
    sd = json.loads((ES.DATA / "probe_swapdose.json").read_text())
    def r_of(d, world):
        return d["summary"][world + "/T"]["r"]
    return {0.0: r_of(sw, "17c_swap0_band0-0.2"), 0.25: r_of(sd, "17c_swapdose0.25_band0-0.2"),
            0.5: r_of(sd, "17c_swapdose0.5_band0-0.2"), 0.75: r_of(sd, "17c_swapdose0.75_band0-0.2"),
            1.0: r_of(sw, "17c_swap1.0_band0-0.2")}


def verdict_bracket(bracket, lo=0.2, hi=0.4):
    """Prediction 4: met if the relatedness bracket of the crossing lies inside [lo, hi], not met if it lies wholly
    outside, otherwise not resolved by the pswap grid."""
    if bracket is None:
        return "not met: never below half"
    a, b = sorted(bracket)
    if lo <= a and b <= hi:
        return "met"
    if b < lo or a > hi:
        return "not met"
    return "not resolved: crossing between r %.2f and %.2f" % (a, b)


def ref_17c():
    """Rung 17c's stored T runs: established by HORIZON, per seed, recomputed from raw data."""
    ref = {}
    for s in ES.SEEDS:
        g = np.load(ES.RAW17C / f"T_{s}.npz")["mean_g"][:ES.HORIZON]
        ref[s] = ES.summarise_g(g, -1 if not np.isnan(g).any() else 0)["established"] is not None
    return ref


def mcnemar(by, ref):
    """Exact McNemar per arm against rung 17c's stored T runs, paired by seed (established by HORIZON). The pairing
    is weak: with swaps on, the random streams diverge from the first swap, so seeds share only their starting draws."""
    res = {}
    for a in ARMS:
        arm = {r["seed"]: r["established"] is not None for r in by[a]}
        b = sum(ref[s] and not arm[s] for s in ES.SEEDS)
        c = sum(arm[s] and not ref[s] for s in ES.SEEDS)
        res[a] = dict(discordant=[b, c], p=float(binomtest(b, b + c, 0.5).pvalue) if b + c else 1.0)
    return res


def main():
    rows = [json.loads(x) for x in (ES.DATA / "emerge_swap_dose.jsonl").read_text().splitlines()]
    by = {a: [r for r in rows if r["arm"] == a] for a in ARMS}
    s1 = json.loads((ES.DATA / "emerge_swap_analysis.json").read_text())
    valid = (all(sorted(r["seed"] for r in by[a]) == list(ES.SEEDS) for a in ARMS)      # exact seed sets
             and len(rows) == 3 * len(ES.SEEDS)
             and all(r["pswap"] == ES.PSWAP[r["arm"]] for r in rows)                      # recorded pswap
             and all(r["established"] is None or r["established"] <= ES.HORIZON for r in rows)
             and s1["valid"] and s1["s0_identical"] == len(ES.S0_SEEDS))                  # S0/S1 run valid
    ref = ref_17c()
    valid = valid and sum(ref.values()) == s1["ref_17c"]["established"]                  # cached 17c count agrees
    out = dict(valid=valid, runs={a: len(by[a]) for a in ARMS})
    if valid:
        e17 = s1["ref_17c"]["established"]
        est = {0.0: e17}
        for a in ARMS:
            est[ES.PSWAP[a]] = sum(r["established"] is not None for r in by[a])
        est[1.0] = s1["s1"]["established"]
        n = len(ES.SEEDS)
        rel = relatedness()
        ps = sorted(est)
        mono = all(est[ps[i + 1]] <= est[ps[i]] for i in range(len(ps) - 1))
        below = [p for p in ps if est[p] < e17 / 2]
        first_below = below[0] if below else None
        # relatedness bracket in which the share first falls below half of rung 17c's
        prev = ps[ps.index(first_below) - 1] if first_below not in (None, 0.0) else None
        bracket = (rel[first_below], rel[prev]) if prev is not None else None
        out.update(
            established=est, extinct={a: sum(r["extinct_at"] >= 0 for r in by[a]) for a in ARMS},
            first_rise={a: sum(r["first_rise"] is not None for r in by[a]) for a in ARMS},
            n_mean={a: sum(r["n_mean"] for r in by[a]) / n for a in ARMS},
            relatedness=rel,
            mcnemar_exact_vs_17c=mcnemar(by, ref),
            fisher_unpaired_vs_17c_for_comparison={a: float(fisher_exact([[est[ES.PSWAP[a]], n - est[ES.PSWAP[a]]], [e17, n - e17]])[1])
                           for a in ARMS},
            predictions=dict(
                not_increasing=mono,
                s025_at_least_20=est[0.25] >= 20,
                s05_at_most_10=est[0.5] <= 10,
                half_crossing_r_bracket=bracket,
                half_crossing_in_0_2_to_0_4=verdict_bracket(bracket)),
            cpu_hours=sum(r["cpu_s"] for r in rows) / 3600)
    (ES.DATA / "emerge_swap_dose_analysis.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
