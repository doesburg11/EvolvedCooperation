"""Analysis of set "rate" (emerge_swap.py main_rate), written before the run with its registration in the emerge_swap.py
docstring; revised after the Codex design review, before the run. Prints no inference unless valid:
  1. validity: the file is the 80 calibration rows (E@ and P@ at CAL_P, CAL_SEEDS once each), then one "chosen" line,
     then the 400 test rows (E@p* and P@p* on seeds 2000-2199 once each); the chosen p and the recorded calibration rates
     equal those recomputed (choose_p) from the calibration rows; every row has its p and signal, pswap 1.0, standing T,
     copies and individual-states in order, established states whole and within the horizon; the stored comparators
     (E1, P0.25, P1) hold seeds 2000-2199 once with 35, 0 and 13 established and their registered settings;
  2. match check per test arm, with the relative difference from its target, and whether p* was interpolated,
     extrapolated or clipped;
  3. the two registered pairs (exact two-sided McNemar paired by seed), per-pair and overall readings, the secondary
     comparisons and the six predictions.
Output: data/emerge_swap_rate_analysis.json.
"""

from __future__ import annotations

import json

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import analyse_match as AM
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES

COMPARATORS = {"E1": ("emerge_swap_copy.jsonl", 35, 1.0, "post"), "P0.25": ("emerge_swap_pre.jsonl", 0, 0.25, "pre"),
               "P1": ("emerge_swap_pre.jsonl", 13, 1.0, "pre")}


def pair_reading(matched, n_old, n_new, p):
    if not matched:
        return None
    if p < 0.01 and n_old != n_new:
        return "difference persisted" if n_old > n_new else "reversed"
    return "no difference shown"


def reading(low, high):
    """low, high: per-pair readings (None if the pair's arm was not matched)."""
    if low is None or high is None:
        got = low or high
        return "incomplete" + (f": only the {'low' if low else 'high'}-rate pair matched, {got}" if got else
                               ": neither pair matched")
    if low == high == "difference persisted":
        return ("at similar whole-run copy rates the old signal (energy kept after births) gave more establishment than "
                "the store before births, in both pairs: matching the aggregate copy rate did not remove the difference; "
                "consistent with the copy signal mattering beyond the aggregate rate; the timing of copying and births "
                "lost to helping are not separated")
    if low == high == "no difference shown":
        return ("at similar whole-run copy rates no difference was shown in either pair (not a test of equivalence): "
                "the drop in set pre was not shown to depend on the signal beyond the aggregate copy rate")
    return f"split: low-rate pair {low}, high-rate pair {high}"


def stored(fname, arm):
    return [r for r in (json.loads(x) for x in (ES.DATA / fname).read_text().splitlines()) if r["arm"] == arm]


def p_kind(p_pair, rates, target):
    (p0, p1), (r0, r1) = p_pair, rates
    raw = p0 + (target - r0) * (p1 - p0) / (r1 - r0)            # unrounded, unclipped p (as in choose_p)
    lo, hi = sorted(rates)
    if not 0.05 <= raw <= 1.0:
        return "clipped"
    return "interpolated" if lo <= target <= hi else "extrapolated"


def main():
    lines = [json.loads(x) for x in (ES.DATA / "emerge_swap_rate.jsonl").read_text().splitlines()]
    out = ES.DATA / "emerge_swap_rate_analysis.json"
    res = dict(n_lines=len(lines))

    def stop(valid, why=None):
        res["valid"] = valid
        if why:
            res["invalid_because"] = why
        print(json.dumps(res, indent=1))
        out.write_text(json.dumps(res, indent=1))

    ncal = 20 * 4
    if len(lines) != ncal + 1 + 400 or lines[ncal].get("phase") != "chosen":
        return stop(False, "file shape")
    cal_rows, chosen, test_rows = lines[:ncal], lines[ncal]["chosen"], lines[ncal + 1:]
    if not (all(r.get("phase") == "calibration" for r in cal_rows) and all(r.get("phase") == "test" for r in test_rows)):
        return stop(False, "phases")
    rows = cal_rows + test_rows
    if not all(AM.ok_est(r) and r["pswap"] == 1.0 and r["standing"] == "T" and r["imit_neutral"] is False
               and ES.rate_arm(r["arm"]) == (r["imit_p"], False, r["imit_sig"])
               and 0 <= r["copies"] <= r["attempts"] and r["ind_states"] > 0 for r in rows):
        return stop(False, "row settings")
    targets, kinds = {}, {}
    for sig in ("E", "P"):
        for p in ES.CAL_P[sig]:
            if sorted(r["seed"] for r in cal_rows if r["arm"] == f"{sig}@{p}") != list(ES.CAL_SEEDS):
                return stop(False, f"calibration seeds {sig}@{p}")
        rates = [ES.pooled_rate([r for r in cal_rows if r["arm"] == f"{sig}@{p}"]) for p in ES.CAL_P[sig]]
        targets[sig] = ES.pooled_rate(stored(*ES.RATE_TARGET_FROM[sig]))
        if (len(chosen[sig]["cal_rates"]) != 2 or abs(targets[sig] - chosen[sig]["target"]) > 1e-12
                or any(abs(a - b) > 1e-12 for a, b in zip(rates, chosen[sig]["cal_rates"]))
                or ES.choose_p(ES.CAL_P[sig], rates, targets[sig]) != chosen[sig]["p"]):
            return stop(False, f"chosen p {sig}")
        kinds[sig] = p_kind(ES.CAL_P[sig], rates, targets[sig])
    test = {sig: [r for r in test_rows if r["arm"] == f"{sig}@{chosen[sig]['p']}"] for sig in "EP"}
    if not all(sorted(r["seed"] for r in test[sig]) == list(ES.SEEDS) for sig in "EP"):
        return stop(False, "test seeds")
    est = lambda r: r["established"] is not None
    comp = {}
    for a, (f, n_est, p, sig) in COMPARATORS.items():
        rr = stored(f, a)
        if (sorted(r["seed"] for r in rr) != list(ES.SEEDS) or sum(est(r) for r in rr) != n_est
                or any(r["imit_p"] != p or r.get("imit_sig", "post") != sig or r["pswap"] != 1.0 or not AM.ok_est(r)
                       or r["standing"] != "T" or r["imit_neutral"] is not False for r in rr)):
            return stop(False, f"comparator {a}")
        comp[a] = {r["seed"]: est(r) for r in rr}
    e1, p025, p1 = comp["E1"], comp["P0.25"], comp["P1"]
    em, pm = ({r["seed"]: est(r) for r in test[sig]} for sig in "EP")
    rate = {sig: ES.pooled_rate(test[sig]) for sig in "EP"}
    rel = {sig: rate[sig] / targets[sig] - 1.0 for sig in "EP"}
    matched = {sig: abs(rel[sig]) <= ES.MATCH_TOL for sig in "EP"}
    n = lambda d: sum(d.values())
    low_mc, high_mc = AM.mcnemar(em, p025), AM.mcnemar(e1, pm)
    low = pair_reading(matched["E"], n(em), n(p025), low_mc["p"])
    high = pair_reading(matched["P"], n(e1), n(pm), high_mc["p"])
    cal = {a: dict(established=sum(est(r) for r in cal_rows if r["arm"] == a),
                   first_rise=sum(r["first_rise"] is not None for r in cal_rows if r["arm"] == a),
                   rate=ES.pooled_rate([r for r in cal_rows if r["arm"] == a]))
           for a in sorted({r["arm"] for r in cal_rows})}
    sec_e = AM.mcnemar(em, e1)
    res.update(valid=True, chosen=chosen, p_kind=kinds, calibration=cal, targets=targets, realised_rate=rate,
               relative_rate_difference=rel, matched=matched,
               established=dict(E_test=n(em), P_test=n(pm), E1=n(e1), P025=n(p025), P1=n(p1)),
               first_rise=dict(E_test=sum(r["first_rise"] is not None for r in test["E"]),
                               P_test=sum(r["first_rise"] is not None for r in test["P"])),
               extinct=dict(E_test=sum(r["extinct_at"] >= 0 for r in test["E"]),
                            P_test=sum(r["extinct_at"] >= 0 for r in test["P"])),
               pair_low=dict(old="E@p*", new="P0.25", mcnemar=low_mc, reading=low),
               pair_high=dict(old="E1", new="P@p*", mcnemar=high_mc, reading=high),
               secondary=dict(E_test_vs_E1=sec_e, P_test_vs_P1=AM.mcnemar(pm, p1),
                              P_test_vs_P025=AM.mcnemar(pm, p025)),
               reading=reading(low, high))
    res["predictions"] = dict(
        p1a_E_matched=matched["E"], p1b_P_matched=matched["P"],
        p2_E_above_P025_p01=n(em) > n(p025) and low_mc["p"] < 0.01, p2_eligible=matched["E"],
        p3_E1_above_P_p01=n(e1) > n(pm) and high_mc["p"] < 0.01, p3_eligible=matched["P"],
        p4_P_at_most_10=n(pm) <= 10,
        p5_E_below_E1_p05=n(em) < n(e1) and sec_e["p"] < 0.05,
        p6_reading_both_persisted=low == high == "difference persisted")
    stop(True)


if __name__ == "__main__":
    main()
