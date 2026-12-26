"""Analysis of set "fine" (emerge_swap.py, arms S0.05 and S0.1), written while the run was going and before its
results were read. Reuses analyse_dose.py's checks and tests:
  1. validity: each arm holds seeds 2000-2199 once, recorded pswap correct, established within the horizon, the dose
     analysis valid (which includes section 3e's run and rung 17c's recomputed count);
  2. the full curve of established runs by state 160,000 against the share mixed (0, 0.05, 0.1, 0.25, 0.5, 0.75, 1)
     with the relatedness of neighbours at each share (probe sets "swap", "swapfine", "swapdose"); exact McNemar
     against rung 17c paired by seed (primary) and the unpaired Fisher test for comparison only;
  3. the four registered predictions of set "fine" (emerge_swap.py docstring), judged mechanically; the fourth uses
     analyse_dose.verdict_bracket on the bracket in which the count first falls below half of rung 17c's.
Output: data/emerge_swap_fine_analysis.json.
"""

from __future__ import annotations

import json

from scipy.stats import binomtest, fisher_exact

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import analyse_dose as AD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES

ARMS = ("S0.05", "S0.1")


def main():
    rows = [json.loads(x) for x in (ES.DATA / "emerge_swap_fine.jsonl").read_text().splitlines()]
    by = {a: [r for r in rows if r["arm"] == a] for a in ARMS}
    dose = json.loads((ES.DATA / "emerge_swap_dose_analysis.json").read_text())
    valid = (all(sorted(r["seed"] for r in by[a]) == list(ES.SEEDS) for a in ARMS)
             and len(rows) == len(ARMS) * len(ES.SEEDS)
             and all(r["pswap"] == ES.PSWAP[r["arm"]] for r in rows)
             and all(r["established"] is None or (type(r["established"]) is int and 0 <= r["established"] <= ES.HORIZON)
                     for r in rows)
             and dose["valid"])
    out = dict(valid=valid, runs={a: len(by[a]) for a in ARMS})
    if valid:
        n = len(ES.SEEDS)
        est = {float(k): v for k, v in dose["established"].items()}
        for a in ARMS:
            est[ES.PSWAP[a]] = sum(r["established"] is not None for r in by[a])
        e17 = est[0.0]
        fine = json.loads((ES.DATA / "probe_swapfine.json").read_text())["summary"]
        rel = {float(k): v for k, v in dose["relatedness"].items()}
        rel[0.05] = fine["17c_swapfine0.05_band0-0.2/T"]["r"]
        rel[0.1] = fine["17c_swapfine0.1_band0-0.2/T"]["r"]
        ps = sorted(est)
        first_below = next((p for p in ps if est[p] < e17 / 2), None)
        prev = ps[ps.index(first_below) - 1] if first_below not in (None, 0.0) else None
        bracket = (rel[first_below], rel[prev]) if prev is not None else None
        ref = AD.ref_17c()
        if sum(ref.values()) != e17:                 # cached and recomputed rung 17c counts must agree
            raise SystemExit("invalid: rung 17c count in the dose analysis does not match its raw runs")
        mc = {}  # AD.mcnemar iterates its own ARMS, so the same test is written out here
        for a in ARMS:
            arm = {r["seed"]: r["established"] is not None for r in by[a]}
            b = sum(ref[s] and not arm[s] for s in ES.SEEDS)
            c = sum(arm[s] and not ref[s] for s in ES.SEEDS)
            mc[a] = dict(discordant=[b, c], p=float(binomtest(b, b + c, 0.5).pvalue) if b + c else 1.0)
        mono = all(est[q] <= est[p] for p, q in zip([0.0, 0.05, 0.1], [0.05, 0.1, 0.25]))
        out.update(
            established=est, relatedness=rel,
            first_rise={a: sum(r["first_rise"] is not None for r in by[a]) for a in ARMS},
            extinct={a: sum(r["extinct_at"] >= 0 for r in by[a]) for a in ARMS},
            n_mean={a: sum(r["n_mean"] for r in by[a]) / n for a in ARMS},
            mcnemar_exact_vs_17c=mc,
            fisher_unpaired_vs_17c_for_comparison={
                a: float(fisher_exact([[est[ES.PSWAP[a]], n - est[ES.PSWAP[a]]], [e17, n - e17]])[1]) for a in ARMS},
            probe_grad={k: (fine[k]["grad_mean"], fine[k]["grad_se"]) for k in fine},
            predictions=dict(
                r_in_ranges=(0.30 <= rel[0.05] <= 0.42) and (0.22 <= rel[0.1] <= 0.36),
                not_increasing_0_to_0_25=mono,
                s005_fewer_than_17c_p05=(est[0.05] < e17) and mc["S0.05"]["discordant"][0] > mc["S0.05"]["discordant"][1]
                and mc["S0.05"]["p"] < 0.05,
                s01_at_most_37=est[0.1] <= 37,
                half_crossing_r_bracket=bracket,
                half_crossing_in_0_2_to_0_4=AD.verdict_bracket(bracket)),
            cpu_hours=sum(r["cpu_s"] for r in rows) / 3600)
    (ES.DATA / "emerge_swap_fine_analysis.json").write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
