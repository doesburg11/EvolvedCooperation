"""Rung 19a, calibration before registration (disclosed in PREREGISTRATION.md): the gain to the population in pure worlds
(all discriminators against all defectors, mutation off, 1,000 states, mean population over states 501-1,000, as rung
17f's calibration) and the measured value of an act of help, over a range of chase settings. It measures no helping outcome
(no runs from none, no runs from established helping). Seeds 9700-9702 (discriminators) and 9710-9712 (defectors), not
used by any registered run. Output: data/calib_gain.json.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help.calib_gain

A setting is (p1, p2, beta): N prey per round, prey value pv = beta / (k p1), so that at a full grid the defectors' expected
catch is beta units per state (beta = 1: the grid model's food per cell).
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import chase_run as CR

K = 10
SETTINGS = [(p1, p2, be) for p1 in (0.1, 0.2, 0.3) for p2 in (0.8, 1.0) for be in (1.0, 0.7, 0.5)]
C_SEEDS = (9700, 9701, 9702)
D_SEEDS = (9710, 9711, 9712)
OUT = Path(__file__).resolve().parent / "data" / "calib_gain.json"


def ch_of(p1, p2, be):
    return (p1, p2, be / (K * p1))


def job(a):
    kind, seed, st = a
    t0 = time.process_time()
    r = CR.run_pure(kind, seed, ch_of(*st))
    r.update(kind=kind, seed=seed, setting=list(st), cpu_s=time.process_time() - t0)
    return r


def main():
    jobs = [(k_, s, st) for st in SETTINGS for k_, seeds in (("C", C_SEEDS), ("D", D_SEEDS)) for s in seeds]
    with ProcessPoolExecutor(max_workers=30) as ex:
        res = list(ex.map(job, jobs))
    table = []
    for st in SETTINGS:
        p1, p2, be = st
        pv = be / (K * p1)
        C = [r for r in res if r["kind"] == "C" and r["setting"] == list(st)]
        D = [r for r in res if r["kind"] == "D" and r["setting"] == list(st)]
        nc = sum(r["mean_n"] for r in C) / len(C)
        nd = sum(r["mean_n"] for r in D) / len(D)
        mv = [sum(r["mv"][i] for r in C) for i in range(8)]
        extra = (mv[3] - p1 * mv[2]) * pv                      # energy the helps added, against catching alone
        value = extra / (mv[6] * 1.0 / K) if mv[6] else 0.0    # per unit of cost (c / k = 0.1 per help)
        table.append(dict(p1=p1, p2=p2, beta=be, pv=pv, n_C=nc, n_D=nd, gain_pct=100 * (nc - nd) / nd if nd else None,
                          ext_C=sum(r["extinct"] for r in C), ext_D=sum(r["extinct"] for r in D),
                          unused_share=mv[4] / mv[6] if mv[6] else None, value_per_cost=value,
                          helped_share=mv[2] / mv[0] if mv[0] else None, rare_ratio=K * (p2 - p1) * pv,
                          skipped_per_help=mv[7] / mv[6] if mv[6] else None))
    out = dict(table=table, cpu_s=sum(r["cpu_s"] for r in res))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    for t in table:
        print(f"p1 {t['p1']:.2f} p2 {t['p2']:.1f} beta {t['beta']}: C {t['n_C']:.0f} D {t['n_D']:.0f} gain {t['gain_pct']:+.0f}% "
              f"ext {t['ext_C']}/{t['ext_D']}  value/cost common {t['value_per_cost']:.2f} (rare at most {t['rare_ratio']:.1f})"
              f"  helped {t['helped_share']:.2f}")


if __name__ == "__main__":
    main()
