"""Analysis of set "copyx" (emerge_swap.py main_copyx), written before the run (with its registration). Prints no
inference unless valid:
  1. validity: E1X and E1v hold seeds 2000-2199 once, S0r seeds 2000-2019 once; all with established whole states;
     E1X and E1v record rung 17b's rule (imit_p 1.0, not neutral) and pswap 1.0, E1X standing X, E1v standing T;
     E1v's outcome and copy fields equal the stored E1 rows of data/emerge_swap_copy.jsonl; S0r identical to rung 17c's
     stored T runs; every arm recorded relatedness in at least one state; probe set "copyx" has finite r and grad;
  2. per arm: established, first rise, extinct, mean population; relatedness during runs by phase (pooled over runs),
     and for the rare phase also over established runs only;
  3. exact two-sided McNemar paired by seed: E1 (stored) against E1X; the six registered predictions; the registered
     reading. Revised after the Codex design review (before the run): the gate (prediction 1) is recorded on its own with
     any mismatch; the stored E1 rows must hold seeds 2000-2199 once and 35 established; undefined estimates are null and
     make predictions 4-5 unevaluable; reading bands reworded.
Output: data/emerge_swap_copyx_analysis.json.
"""

from __future__ import annotations

import json

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import analyse_match as AM
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES

FIELDS = ("extinct_at", "first_rise", "established", "high_at_end", "w_max", "w_end", "n_mean", "copies", "attempts",
          "ind_states")


def reading(e_x, e_1):
    """Registered reading of E1X (fixed before the run; revised after the Codex design review, before the run)."""
    if e_x <= 5:
        return "establishment was strongly reduced when standing was shuffled"
    if e_x <= 17:
        return "establishment persisted at a reduced frequency under shuffled standing"
    d = "above" if e_x > e_1 else ("equal to" if e_x == e_1 else "below")
    return f"at least half of E1's count persisted under shuffled standing (E1X {d} E1)"


def pooled(rows, phase, only=None):
    num = den = 0.0
    used = 0
    for r in rows:
        if only is not None and not only(r):
            continue
        a, b, k = r["rel"][phase]
        num += a
        den += b
        used += k
    return (num / den if den > 1e-12 else None), used


def gate(by, e1_rows):
    """Prediction 1 / validity gate, recorded on its own: the reruns against the stored runs, with any mismatch."""
    bad = []
    seeds = [r["seed"] for r in e1_rows]
    stored_ok = (sorted(seeds) == list(ES.SEEDS) and sum(r["established"] is not None for r in e1_rows) == 35)
    e1 = {r["seed"]: r for r in e1_rows}
    if sorted(r["seed"] for r in by["E1v"]) != list(ES.SEEDS):
        bad.append(dict(arm="E1v", problem="seeds"))
    for r in by["E1v"]:
        st = e1.get(r["seed"])
        for k in FIELDS:
            if st is None or r.get(k) != st.get(k):
                bad.append(dict(arm="E1v", seed=r["seed"], field=k))
                break
    if sorted(r["seed"] for r in by["S0r"]) != list(ES.S0_SEEDS):
        bad.append(dict(arm="S0r", problem="seeds"))
    bad += [dict(arm="S0r", seed=r["seed"], field="mean_g") for r in by["S0r"] if not r.get("identical_to_17c")]
    mism = [b for b in bad if "field" in b]
    complete = not any(b.get("problem") == "seeds" for b in bad)
    return dict(stored_E1_ok=stored_ok, complete=complete, reruns_equal=not bad, mismatches=bad[:20],
                p1=(False if mism else (True if complete else None)))


def main():
    rows = [json.loads(x) for x in (ES.DATA / "emerge_swap_copyx.jsonl").read_text().splitlines()]
    by = {a: [r for r in rows if r["arm"] == a] for a in ("E1X", "E1v", "S0r")}
    e1_rows = [r for r in (json.loads(x) for x in (ES.DATA / "emerge_swap_copy.jsonl").read_text().splitlines())
               if r["arm"] == "E1"]
    g = gate(by, e1_rows)
    res = dict(gate=g, runs={a: len(v) for a, v in by.items()},
               predictions=dict(p1_reruns_equal_stored=g["p1"] if g["stored_E1_ok"] else None))
    out = ES.DATA / "emerge_swap_copyx_analysis.json"
    if not (g["stored_E1_ok"] and g["reruns_equal"]):
        res["valid"] = False
        print(json.dumps(res, indent=1))
        out.write_text(json.dumps(res, indent=1))
        return
    e1 = {r["seed"]: r for r in e1_rows}
    pr = json.loads((ES.DATA / "probe_copyx.json").read_text())["summary"]
    pkey = {"T": "17c_copyxE1.0_band0-0.2/T", "X": "17c_copyxE1.0_band0-0.2/X"}
    valid = (sorted(r["seed"] for r in by["E1X"]) == list(ES.SEEDS)
             and len(rows) == sum(len(v) for v in by.values())
             and all(AM.ok_est(r) for r in rows)
             and all(r["pswap"] == 1.0 and r["imit_p"] == 1.0 and r["imit_neutral"] is False for a in ("E1X", "E1v")
                     for r in by[a])
             and all(r["standing"] == "X" for r in by["E1X"]) and all(r["standing"] == "T" for r in by["E1v"])
             and all(r["pswap"] == 0.0 for r in by["S0r"])
             and all(sum(r["rel"][p][2] for r in by[a] for p in r["rel"]) > 0 for a in by)
             and all(np.isfinite(pr[k]["r"]) and np.isfinite(pr[k]["grad_mean"]) for k in pkey.values()))
    res["valid"] = bool(valid)
    if not valid:
        print(json.dumps(res, indent=1))
        out.write_text(json.dumps(res, indent=1))
        return
    est = lambda r: r["established"] is not None
    arms = {}
    for a, rr in by.items():
        d = dict(established=sum(est(r) for r in rr), first_rise=sum(r["first_rise"] is not None for r in rr),
                 extinct=sum(r["extinct_at"] >= 0 for r in rr), n_mean=float(np.mean([r["n_mean"] for r in rr])))
        for _, _, ph in ES.PHASES:
            d[f"r_{ph}"], d[f"states_{ph}"] = pooled(rr, ph)
        d["r_rare_established_runs"], d["states_rare_established_runs"] = pooled(rr, "rare", est)
        arms[a] = d
    for arm, k in pkey.items():
        arms[f"probe_{arm}"] = dict(r=pr[k]["r"], grad=pr[k]["grad_mean"], grad_se=pr[k]["grad_se"])
    x_e1 = {s: est(e1[s]) for s in ES.SEEDS}
    x_x = {r["seed"]: est(r) for r in by["E1X"]}
    mc = AM.mcnemar(x_e1, x_x)
    e_x, e_1 = arms["E1X"]["established"], sum(x_e1.values())
    r1, r0 = arms["E1v"]["r_rare"], arms["S0r"]["r_rare"]
    res["predictions"].update(
        p2_E1X_at_most_5=e_x <= 5,
        p3_E1_above_E1X_p01=e_1 > e_x and mc["p"] < 0.01,
        p4_E1_rare_r_at_least_030=None if r1 is None else r1 >= 0.30,
        p5_E1_rare_r_below_S0r=None if (r1 is None or r0 is None) else r1 < r0,
        p6_probe_E1X_grad_below_0=arms["probe_X"]["grad"] < 0)
    res.update(arms=arms, E1_established=e_1, mcnemar_E1_vs_E1X=mc, reading=reading(e_x, e_1),
               rare_r=("undefined" if r1 is None else
                       ("E1's pooled pre-immigration rare-phase relatedness reached 0.30" if r1 >= 0.30
                        else "E1's pooled pre-immigration rare-phase relatedness did not reach 0.30")))
    print(json.dumps(res, indent=1))
    out.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
