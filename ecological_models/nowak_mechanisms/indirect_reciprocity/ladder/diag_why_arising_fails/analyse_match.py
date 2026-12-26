"""Analysis of set "match" (emerge_swap.py main_match), written before the run (with its registration). Prints no
inference unless valid:
  1. validity: M1 holds seeds 2000-2199 once and S1c seeds 2000-2019 once, recorded pswap 1.0, established whole
     states within the horizon, counters present; S1c's outcome fields (extinct_at, first_rise, established,
     high_at_end, w_max, w_end, n_mean) equal the stored S1 rows of data/emerge_swap.jsonl; the S0/S1 analysis valid;
     rung 17c's count recomputed from its raw runs equals the cached 75;
  2. counters pooled over runs (sums, then ratios), M1 on S1C_SEEDS against S1c: newborns, share of individuals moved
     per newborn, mean move, share of occupied cells whose strategy block changed, mean |G| and |Bg| key change per
     occupied cell; the gate (no reading if S1c's G change is 0 or M1's is at least half of S1c's);
  3. established by 160,000 for M1 against S1 and rung 17c (exact two-sided McNemar paired by seed), the probe's r and
     grad (set "swapmatch"), and the four registered predictions and the reading band.
Output: data/emerge_swap_match_analysis.json.
"""

from __future__ import annotations

import json

import numpy as np
from scipy.stats import binomtest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import analyse_dose as AD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES

FIELDS = ("extinct_at", "first_rise", "established", "high_at_end", "w_max", "w_end", "n_mean")


def mcnemar(x, y):
    """Exact two-sided McNemar on two dicts seed -> bool."""
    b = sum(x[s] and not y[s] for s in ES.SEEDS)
    c = sum(y[s] and not x[s] for s in ES.SEEDS)
    return dict(discordant=[b, c], p=float(binomtest(b, b + c, 0.5).pvalue) if b + c else 1.0)


def pooled(rows):
    t = np.sum([r["swstat"] for r in rows], axis=0)
    return dict(newborns=float(t[0]), moved_per_newborn=t[1] / t[0], mean_move=t[2] / t[1] if t[1] else None,
                block_change_per_cell=t[4] / t[3], g_change_per_cell=t[5] / t[3], b_change_per_cell=t[6] / t[3])


def ok_est(r):
    e = r["established"]
    return e is None or (type(e) is int and 0 <= e <= ES.HORIZON)


def main():
    rows = [json.loads(x) for x in (ES.DATA / "emerge_swap_match.jsonl").read_text().splitlines()]
    m1 = [r for r in rows if r["arm"] == "M1"]
    s1c = [r for r in rows if r["arm"] == "S1c"]
    s1_rows = {r["seed"]: r for r in (json.loads(x) for x in (ES.DATA / "emerge_swap.jsonl").read_text().splitlines())
               if r["arm"] == "S1"}
    prev = json.loads((ES.DATA / "emerge_swap_analysis.json").read_text())
    ref = AD.ref_17c()
    valid = (sorted(r["seed"] for r in m1) == list(ES.SEEDS) and sorted(r["seed"] for r in s1c) == list(ES.S1C_SEEDS)
             and len(rows) == len(m1) + len(s1c) and all(r["pswap"] == 1.0 for r in rows)
             and all(ok_est(r) for r in rows) and all(len(r.get("swstat", [])) == 7 for r in rows)
             and all(all(r[f] == s1_rows[r["seed"]][f] for f in FIELDS) for r in s1c)
             and prev["valid"] and sum(ref.values()) == prev["ref_17c"]["established"] == 75)
    out = dict(valid=valid, runs=dict(M1=len(m1), S1c=len(s1c)))
    if valid:
        m1d = {r["seed"]: r for r in m1}
        cm1 = pooled([m1d[s] for s in ES.S1C_SEEDS])
        cs1 = pooled(s1c)
        gate = cs1["g_change_per_cell"] > 0 and cm1["g_change_per_cell"] < 0.5 * cs1["g_change_per_cell"]
        est_m1 = {s: m1d[s]["established"] is not None for s in ES.SEEDS}
        est_s1 = {s: s1_rows[s]["established"] is not None for s in ES.SEEDS}
        e = sum(est_m1.values())
        mc_s1, mc_17 = mcnemar(est_m1, est_s1), mcnemar(ref, est_m1)
        pr = json.loads((ES.DATA / "probe_swapmatch.json").read_text())["summary"]["17c_swapmatch1.0_band0-0.2/T"]
        reading = None
        if gate:
            reading = ("arising largely kept under M1" if e >= 38 else
                       "arising stayed uncommon with the trait map nearly kept" if e <= 10 else "not decided by the count")
        out.update(
            M1=dict(established=e, first_rise=sum(r["first_rise"] is not None for r in m1),
                    extinct=sum(r["extinct_at"] >= 0 for r in m1), n_mean=float(np.mean([r["n_mean"] for r in m1]))),
            S1_established=sum(est_s1.values()), ref_17c_established=sum(ref.values()),
            counters=dict(M1_on_S1c_seeds=cm1, S1c=cs1, M1_all=pooled(m1)), gate=gate,
            mcnemar_M1_vs_S1=mc_s1, mcnemar_17c_vs_M1=mc_17,
            probe=dict(r=pr["r"], grad=pr["grad_mean"], grad_se=pr["grad_se"]),
            predictions=dict(
                m1_at_least_38=e >= 38,
                m1_more_than_s1_p001=mc_s1["discordant"][0] > mc_s1["discordant"][1] and mc_s1["p"] < 0.001,
                m1_fewer_than_17c_p05=mc_17["discordant"][0] > mc_17["discordant"][1] and mc_17["p"] < 0.05,
                g_change_below_fifth=cm1["g_change_per_cell"] < 0.2 * cs1["g_change_per_cell"],
                probe_r_at_least_040=pr["r"] >= 0.40, probe_grad_above_0=pr["grad_mean"] > 0),
            reading=reading, cpu_hours=sum(r["cpu_s"] for r in rows) / 3600)
    (ES.DATA / "emerge_swap_match_analysis.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
