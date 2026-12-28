"""Analysis of set "pre" (emerge_swap.py main_pre, probe.py set "pre"), written before the run (with its registration
in the emerge_swap.py docstring). Prints no inference unless valid:
  1. gates: E1r holds seeds 2000-2019 once and equals the stored E1 rows (data/emerge_swap_copy.jsonl) in every outcome
     and copy field; the stored E1 rows hold seeds 2000-2199 once with 35 established; the probe's copyx rows (world
     17c_copyxE1.0_band0-0.2, arms T and X) equal data/probe_copyx.json run by run;
  2. validity: every arm in emerge_swap.PRE_ARMS holds seeds 2000-2199 once, with its registered p, signal, pswap 1.0
     and standing T, established states whole and within the horizon; the probe's signal worlds have finite grad;
  3. per arm: established, first rise, extinct, mean population, copies per individual-state; exact two-sided McNemar
     paired by seed against the stored E1; the probe's grad (SE) and r for every world and arm; the registered reading
     on P1 and P0.25 (co-primary), a band per arm, copy rates next to E1's; the seven registered predictions. Revised
     after the Codex design review (before the run): co-primary arms, reading wording, full probe coverage, finite SEs.
Output: data/emerge_swap_pre_analysis.json.
"""

from __future__ import annotations

import json

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import analyse_match as AM
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import probe as P

FIELDS = ("extinct_at", "first_rise", "established", "high_at_end", "w_max", "w_end", "n_mean", "copies", "attempts",
          "ind_states")
COPYX = "17c_copyxE1.0_band0-0.2"
PWORLD = {"P1": "17c_preP1.0_band0-0.2", "P0.25": "17c_preP0.25_band0-0.2", "I0.25": "17c_preI0.25_band0-0.2"}


def band(n_est, p):
    """Per-arm band (reported for P1, P0.25 and I0.25)."""
    if n_est <= 10 and p < 0.01:
        return "strongly reduced"
    if n_est >= 25:
        return "persisted"
    if p < 0.05:
        return "reduced"
    return "not shown to be reduced"


def reading(p1, p025):
    """Registered reading (fixed before the run; revised after the Codex design review, before the run), on the
    co-primary arms P1 and P0.25: each a pair (established, McNemar p against E1, direction below E1)."""
    (n1, q1, lo1), (n2, q2, lo2) = p1, p025
    if n1 <= 10 and n2 <= 10:
        return ("establishment by richer-neighbour copying was strongly reduced when funded births stopped counting "
                "against the copy signal, at E1's copy probability (P1) and at a probability chosen to match E1's copy "
                "rate (P0.25; realised rates reported, not tested): consistent with route b depending, in this world, "
                "on how births are charged in the copy signal; births lost to helping are not separated from other "
                "births")
    if n1 >= 25 or n2 >= 25:
        return "route b persisted in at least one arm without births charged in the copy signal"
    if q1 < 0.05 and q2 < 0.05 and lo1 and lo2:
        return "reduced in both arms"
    return "mixed or not shown to be reduced"


def gate_emerge(e1r, e1_rows):
    seeds = [r["seed"] for r in e1_rows]
    stored_ok = sorted(seeds) == list(ES.SEEDS) and sum(r["established"] is not None for r in e1_rows) == 35
    e1 = {r["seed"]: r for r in e1_rows}
    bad = []
    if sorted(r["seed"] for r in e1r) != list(ES.E1R_SEEDS):
        bad.append(dict(arm="E1r", problem="seeds"))
    for r in e1r:
        st = e1.get(r["seed"])
        for k in FIELDS:
            if st is None or r.get(k) != st.get(k):
                bad.append(dict(arm="E1r", seed=r["seed"], field=k))
                break
    return dict(stored_E1_ok=stored_ok, equal=stored_ok and not bad, mismatches=bad[:20])


def expected_seeds(world, arm, n=P.SEEDS):
    """probe.job's seeds of a world and arm."""
    return [P.SEED0 + 10000 * list(P.WORLDS).index(world) + 1000 * P.ARMS[arm] + i for i in range(n)]


def coverage(runs, world, arms=("T", "X"), n=P.SEEDS):
    """Each (arm, seed) of a probe world exactly once, with exactly probe.job's seeds."""
    ok = True
    for arm in arms:
        rr = [r for r in runs if r["world"] == world and r["arm"] == arm]
        ok &= sorted(r["seed"] for r in rr) == expected_seeds(world, arm, n)
    return ok and all(r["arm"] in arms for r in runs if r["world"] == world)


def gate_probe(runs_new, runs_old, n=P.SEEDS):
    """The copyx world's rows of set "pre" must equal the stored set "copyx" rows, run by run, each world, arm and seed
    exactly once in both."""
    key = lambda r: (r["world"], r["arm"], r["seed"])
    new = {key(r): r for r in runs_new if r["world"] == COPYX}
    old = {key(r): r for r in runs_old if r["world"] == COPYX}
    full = coverage(runs_new, COPYX, n=n) and coverage(runs_old, COPYX, n=n)
    bad = [k for k in old if k not in new or json.dumps(new[k], sort_keys=True) != json.dumps(old[k], sort_keys=True)]
    return dict(rows=len(new), stored_rows=len(old), complete=full,
                equal=bool(old) and full and set(new) == set(old) and not bad, mismatches=[list(k) for k in bad[:10]])


def main():
    rows = [json.loads(x) for x in (ES.DATA / "emerge_swap_pre.jsonl").read_text().splitlines()]
    by = {a: [r for r in rows if r["arm"] == a] for a in ("E1r",) + ES.PRE_ARMS}
    e1_rows = [r for r in (json.loads(x) for x in (ES.DATA / "emerge_swap_copy.jsonl").read_text().splitlines())
               if r["arm"] == "E1"]
    pnew = json.loads((ES.DATA / "probe_pre.json").read_text())
    pold = json.loads((ES.DATA / "probe_copyx.json").read_text())
    ge, gp = gate_emerge(by["E1r"], e1_rows), gate_probe(pnew["runs"], pold["runs"])
    res = dict(gate_emerge=ge, gate_probe=gp, runs={a: len(v) for a, v in by.items()},
               predictions=dict(p1_gates_pass=bool(ge["equal"] and gp["equal"])))
    out = ES.DATA / "emerge_swap_pre_analysis.json"

    def stop(valid):
        res["valid"] = valid
        print(json.dumps(res, indent=1))
        out.write_text(json.dumps(res, indent=1))

    if not (ge["equal"] and gp["equal"]):
        return stop(False)
    ps = pnew["summary"]
    valid = (len(rows) == sum(len(v) for v in by.values())
             and all(AM.ok_est(r) for r in rows)
             and all(sorted(r["seed"] for r in by[a]) == list(ES.SEEDS) for a in ES.PRE_ARMS)
             and all(r["pswap"] == 1.0 and r["imit_p"] == ES.IMIT[a][0] and r["imit_neutral"] is False
                     and r["imit_sig"] == ES.IMIT[a][2] and r["standing"] == "T" for a in ES.PRE_ARMS for r in by[a])
             and all(coverage(pnew["runs"], w) for w in PWORLD.values())
             and all(ps[f"{w}/{arm}"][f] is not None and np.isfinite(ps[f"{w}/{arm}"][f])
                     for w in list(PWORLD.values()) + [COPYX] for arm in ("T", "X") for f in ("grad_mean", "grad_se")))
    if not valid:
        return stop(False)
    res["valid"] = True
    est = lambda r: r["established"] is not None
    e1 = {r["seed"]: est(r) for r in e1_rows}
    arms = {}
    for a in ES.PRE_ARMS:
        rr = by[a]
        x = {r["seed"]: est(r) for r in rr}
        mc = AM.mcnemar(e1, x)
        n_est = sum(x.values())
        arms[a] = dict(established=n_est, first_rise=sum(r["first_rise"] is not None for r in rr),
                       high_at_end=sum(r["high_at_end"] for r in rr), extinct=sum(r["extinct_at"] >= 0 for r in rr),
                       n_mean=float(np.mean([r["n_mean"] for r in rr])),
                       copies_per_ind_state=sum(r["copies"] for r in rr) / max(1, sum(r["ind_states"] for r in rr)),
                       mcnemar_vs_E1=mc, band=band(n_est, mc["p"]))
    probe = {f"{w}/{arm}": dict(grad=ps[f"{w}/{arm}"]["grad_mean"], grad_se=ps[f"{w}/{arm}"]["grad_se"],
                                r=ps[f"{w}/{arm}"]["r"], extinct=ps[f"{w}/{arm}"]["extinct"])
             for w in [COPYX] + list(PWORLD.values()) for arm in ("T", "X")}
    pt, ct = probe[f"{PWORLD['P0.25']}/T"], probe[f"{COPYX}/T"]
    gap_se = float(np.hypot(pt["grad_se"], ct["grad_se"]))     # worlds have their own seeds: independent samples
    res["predictions"].update(
        p2_P025_at_most_10=arms["P0.25"]["established"] <= 10,
        p3_E1_above_P025_p01=sum(e1.values()) > arms["P0.25"]["established"] and arms["P0.25"]["mcnemar_vs_E1"]["p"] < 0.01,
        p4_I025_at_most_10=arms["I0.25"]["established"] <= 10,
        p5_P1_at_most_10=arms["P1"]["established"] <= 10,
        p6a_probe_X_P025_grad_below_0=probe[f"{PWORLD['P0.25']}/X"]["grad"] < 0,
        p6b_probe_X_I025_grad_below_0=probe[f"{PWORLD['I0.25']}/X"]["grad"] < 0,
        p7_probe_T_P025_below_copyx_by_3se=ct["grad"] - pt["grad"] > 3 * gap_se)
    n_e1 = sum(e1.values())
    rd = lambda a: (arms[a]["established"], arms[a]["mcnemar_vs_E1"]["p"], arms[a]["established"] < n_e1)
    e1_rate = sum(r["copies"] for r in e1_rows) / max(1, sum(r["ind_states"] for r in e1_rows))
    res.update(E1_established=n_e1, E1_copies_per_ind_state=e1_rate, arms=arms, probe=probe,
               probe_T_gap=dict(gap=ct["grad"] - pt["grad"], se=gap_se), reading=reading(rd("P1"), rd("P0.25")))
    stop(True)


if __name__ == "__main__":
    main()
