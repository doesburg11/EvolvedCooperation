"""Analysis of set "emerge" (emerge_swap.py), written after the Codex review of that script and before its results were
read; seed-set check, rung 17c's X reference and the per-run rise added after the review of the results (no number
of the first version changed). Adds two things to emerge_swap.py's printed summary, without changing it:
  1. validity: the run is invalid unless S0 reproduced rung 17c's stored T runs on all 20 seeds; if invalid, no
     inference is printed;
  2. a paired comparison by seed (exact McNemar on established by 160,000, rung 17c T vs S1, same seeds), next to the
     registered unpaired Fisher test. The pairing is weak: with pswap 1 the runs' random streams diverge from the first
     birth, so seeds share only their starting draws.
Output: data/emerge_swap_analysis.json.
"""

from __future__ import annotations

import json

import numpy as np
from scipy.stats import binomtest, fisher_exact

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES


def main():
    res = [json.loads(x) for x in (ES.DATA / "emerge_swap.jsonl").read_text().splitlines()]
    s0 = [r for r in res if r["arm"] == "S0"]
    s1_rows = [r for r in res if r["arm"] == "S1"]
    s1 = {r["seed"]: r for r in s1_rows}
    s0_seeds = [r["seed"] for r in s0]
    valid = (sorted(s0_seeds) == sorted(ES.S0_SEEDS) and len(set(s0_seeds)) == len(s0_seeds)       # exact seed sets,
             and all(r["identical_to_17c"] for r in s0)                                             # no duplicates
             and len(s1_rows) == len(ES.SEEDS) and sorted(s1) == sorted(ES.SEEDS))
    out = dict(valid=valid, s0_identical=sum(r["identical_to_17c"] for r in s0), s0_runs=len(s0),
               s0_n_mean_not_established=[round(r["n_mean"], 1) for r in s0 if r["established"] is None])
    if valid:
        ref, refx = {}, {}
        for s in ES.SEEDS:
            gx = np.load(ES.RAW17C / f"X_{s}.npz")["mean_g"][:ES.HORIZON]
            refx[s] = ES.summarise_g(gx, -1 if not np.isnan(gx).any() else 0)
            g = np.load(ES.RAW17C / f"T_{s}.npz")["mean_g"][:ES.HORIZON]
            ref[s] = ES.summarise_g(g, -1 if not np.isnan(g).any() else 0)
        def cnt(d, key):
            return sum((d[s][key] is not None) if key != "high_at_end" else bool(d[s][key]) for s in ES.SEEDS)
        r_est = {s: ref[s]["established"] is not None for s in ES.SEEDS}
        s_est = {s: s1[s]["established"] is not None for s in ES.SEEDS}
        b = sum(r_est[s] and not s_est[s] for s in ES.SEEDS)
        c = sum(s_est[s] and not r_est[s] for s in ES.SEEDS)
        e17, e1 = cnt(ref, "established"), cnt(s1, "established")
        out.update(
            ref_17c=dict(first_rise=cnt(ref, "first_rise"), established=e17, high_at_end=cnt(ref, "high_at_end"),
                         extinct=sum(ref[s]["extinct_at"] >= 0 for s in ES.SEEDS)),
            ref_17c_X=dict(first_rise=cnt(refx, "first_rise"), established=cnt(refx, "established"),
                           high_at_end=cnt(refx, "high_at_end"), extinct=sum(refx[s]["extinct_at"] >= 0 for s in ES.SEEDS)),
            s1_rises=[(s, s1[s]["first_rise"], round(s1[s]["w_max"], 3)) for s in ES.SEEDS if s1[s]["first_rise"]],
            s1=dict(first_rise=cnt(s1, "first_rise"), established=e1, high_at_end=cnt(s1, "high_at_end"),
                    extinct=sum(s1[s]["extinct_at"] >= 0 for s in ES.SEEDS),
                    w_max_quartiles=[float(q) for q in np.nanpercentile(
                        [s1[s]["w_max"] if s1[s]["w_max"] is not None else np.nan for s in ES.SEEDS], [25, 50, 75])],
                    n_mean=float(np.mean([s1[s]["n_mean"] for s in ES.SEEDS]))),
            s0_n_mean=float(np.mean([r["n_mean"] for r in s0])),
            fisher_unpaired_p=float(fisher_exact([[e1, len(ES.SEEDS) - e1], [e17, len(ES.SEEDS) - e17]])[1]),
            mcnemar_exact_p=float(binomtest(b, b + c, 0.5).pvalue) if b + c else 1.0, discordant=[b, c],
            predictions=dict(first_rise_at_most_20=cnt(s1, "first_rise") <= 20, established_at_most_5=e1 <= 5,
                             fisher_p_below_0_001=None))
        out["predictions"]["fisher_p_below_0_001"] = out["fisher_unpaired_p"] < 1e-3 and e1 < e17
    (ES.DATA / "emerge_swap_analysis.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
