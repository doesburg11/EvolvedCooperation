"""Analysis of set "copy" (emerge_swap.py main_copy), written before the run (with its registration). Prints no
inference unless valid:
  1. validity: each copy arm (C0.25, C0.5, C1, C1X, E1) holds seeds 2000-2199 once, S1v seeds 2000-2019 once, all with
     recorded pswap 1.0, established whole states within the horizon; each copy arm records its imit_p, neutral flag,
     standing and copy counters; S1v's outcome fields equal the stored S1 rows of data/emerge_swap.jsonl; the S0/S1
     analysis valid; rung 17c's count recomputed from its raw runs equals the cached 75;
  2. per arm: established, first rise, extinct, mean population, copies per individual-state (pooled);
  3. exact two-sided McNemar paired by seed: C1 against S1, against rung 17c's T runs and against C1X; the probe's r
     and grad (set "copy"); the six registered predictions and the registered reading.
Revised after the Codex design review (2026-12-27, before the run): C1X no longer vetoes the reading; the low band
separates a detectable improvement over S1; validity requires copying to have happened (attempts equal
individual-states at p = 1, copies > 0 in every arm), finite probe r, and S1's 200 stored rows (unique seeds, 0
established) rechecked.
Output: data/emerge_swap_copy_analysis.json.
"""

from __future__ import annotations

import json

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import analyse_dose as AD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import analyse_match as AM
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES

COPY_ARMS = ("C0.25", "C0.5", "C1", "C1X", "E1")
PROBE_KEY = {"C0.25": "17c_copy0.25_band0-0.2/T", "C0.5": "17c_copy0.5_band0-0.2/T", "C1": "17c_copy1.0_band0-0.2/T",
             "C1X": "17c_copy1.0_band0-0.2/X", "E1": "17c_copyE1.0_band0-0.2/T"}


def reading(e_c1, p_c1_vs_s1, r_c1):
    """Registered reading of C1 (fixed before the run; revised after the Codex design review, before the run).
    C1X is reported separately and does not veto it."""
    if e_c1 >= 38:
        c = "arising largely restored: at least half of rung 17c's count, with copying and standing intact"
    elif e_c1 >= 11:
        c = "arising partly restored (11-37 of 200)"
    elif e_c1 > 0 and p_c1_vs_s1 < 0.05:
        c = "a small but detectable improvement over S1 (at most 10 of 200)"
    else:
        c = "no detectable improvement over S1"
    rr = "reached" if r_c1 >= 0.30 else "did not reach"
    return f"{c}; the probe's relatedness for C1 {rr} 0.30 (measured in the probe, not in the emergence runs)"


def main():
    rows = [json.loads(x) for x in (ES.DATA / "emerge_swap_copy.jsonl").read_text().splitlines()]
    by = {a: [r for r in rows if r["arm"] == a] for a in COPY_ARMS + ("S1v",)}
    s1_rows = {r["seed"]: r for r in (json.loads(x) for x in (ES.DATA / "emerge_swap.jsonl").read_text().splitlines())
               if r["arm"] == "S1"}
    s1_list = [json.loads(x) for x in (ES.DATA / "emerge_swap.jsonl").read_text().splitlines()]
    s1_list = [r for r in s1_list if r["arm"] == "S1"]
    prev = json.loads((ES.DATA / "emerge_swap_analysis.json").read_text())
    ref = AD.ref_17c()
    pr = json.loads((ES.DATA / "probe_copy.json").read_text())["summary"]
    valid = (all(sorted(r["seed"] for r in by[a]) == list(ES.SEEDS) for a in COPY_ARMS)
             and sorted(r["seed"] for r in by["S1v"]) == list(ES.S1V_SEEDS)
             and len(rows) == sum(len(v) for v in by.values()) and all(r["pswap"] == 1.0 for r in rows)
             and all(AM.ok_est(r) for r in rows)
             and all((r["imit_p"], r["imit_neutral"]) == ES.IMIT[a] and r["standing"] == ES.STAND.get(a, "T")
                     and r["ind_states"] > 0 and 0 <= r["copies"] <= r["attempts"] <= r["ind_states"]
                     for a in COPY_ARMS for r in by[a])
             and all(r["attempts"] == r["ind_states"] for a in COPY_ARMS if ES.IMIT[a][0] == 1.0 for r in by[a])
             and all(sum(r["copies"] for r in by[a]) > 0 for a in COPY_ARMS)
             and sorted(r["seed"] for r in s1_list) == list(ES.SEEDS)
             and sum(r["established"] is not None for r in s1_list) == 0
             and all(np.isfinite(pr[PROBE_KEY[a]]["r"] if pr[PROBE_KEY[a]]["r"] is not None else np.nan)
                     for a in COPY_ARMS)
             and all(all(r[f] == s1_rows[r["seed"]][f] for f in AM.FIELDS) for r in by["S1v"])
             and prev["valid"] and sum(ref.values()) == prev["ref_17c"]["established"] == 75)
    out = dict(valid=valid, runs={a: len(v) for a, v in by.items()})
    if valid:
        est = {a: {r["seed"]: r["established"] is not None for r in by[a]} for a in COPY_ARMS}
        est_s1 = {s: s1_rows[s]["established"] is not None for s in ES.SEEDS}
        arms = {}
        for a in COPY_ARMS:
            rr = by[a]
            p = pr[PROBE_KEY[a]]
            arms[a] = dict(established=sum(est[a].values()), first_rise=sum(r["first_rise"] is not None for r in rr),
                           extinct=sum(r["extinct_at"] >= 0 for r in rr),
                           n_mean=float(np.mean([r["n_mean"] for r in rr])),
                           copies_per_ind_state=sum(r["copies"] for r in rr) / sum(r["ind_states"] for r in rr),
                           probe_r=p["r"], probe_grad=p["grad_mean"], probe_grad_se=p["grad_se"])
        e = {a: arms[a]["established"] for a in COPY_ARMS}
        r_ = {a: arms[a]["probe_r"] for a in COPY_ARMS}
        mc_s1, mc_17 = AM.mcnemar(est["C1"], est_s1), AM.mcnemar(ref, est["C1"])
        mc_x = AM.mcnemar(est["C1"], est["C1X"])
        out.update(
            arms=arms, S1_established=sum(est_s1.values()), ref_17c_established=sum(ref.values()),
            mcnemar_C1_vs_S1=mc_s1, mcnemar_17c_vs_C1=mc_17, mcnemar_C1_vs_C1X=mc_x,
            predictions=dict(
                p1_probe_r_C1_at_least_030=r_["C1"] >= 0.30,
                p2_probe_r_rises_with_rate=r_["C0.25"] < r_["C0.5"] < r_["C1"],
                p3_C1_at_least_20=e["C1"] >= 20,
                p4_C1_more_than_S1_p05=e["C1"] > sum(est_s1.values()) and mc_s1["p"] < 0.05,
                p5_C1X_at_most_2=e["C1X"] <= 2,
                p6_E1_at_most_5=e["E1"] <= 5),
            reading=reading(e["C1"], mc_s1["p"], r_["C1"]),
            note_C1X=("more than 5 established with copying and standing shuffled (no no-copy X arm here)" if e["C1X"] > 5
                      else "at most 5 established with standing shuffled"), cpu_hours=sum(r["cpu_s"] for r in rows) / 3600)
    (ES.DATA / "emerge_swap_copy_analysis.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
