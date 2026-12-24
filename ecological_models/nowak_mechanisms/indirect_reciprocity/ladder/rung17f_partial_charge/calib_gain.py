"""Rung 17f, calibration before registration (disclosed in PREREGISTRATION.md): the gain to the population in pure worlds
(all discriminators against all defectors, mutation off, Part B's pure runs) at a range of charge shares cfrac. It
measures no helping outcome (no runs from none, no runs from established helping); it only maps cfrac to the gain, so
that the registered shares can be chosen by their gain. Seeds 9600-9604 (discriminators) and 9610-9614 (defectors), not
used by the registered runs. Output: data/calib_gain.json.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17f_partial_charge.calib_gain
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17f_partial_charge import charge_run as CR

SHARES = (0.0, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
C_SEEDS = tuple(range(9600, 9605))
D_SEEDS = tuple(range(9610, 9615))
OUT = Path(__file__).resolve().parent / "data" / "calib_gain.json"


def job(args):
    kind, seed, f = args
    t0 = time.process_time()
    r = CR.run_pure(kind, seed, True, f)
    r.update(kind=kind, seed=seed, cfrac=f, cpu_s=time.process_time() - t0)
    return r


def main():
    jobs = [("C", s, f) for f in SHARES for s in C_SEEDS] + [("D", s, 1.0) for s in D_SEEDS]
    with ProcessPoolExecutor(max_workers=30) as ex:
        res = list(ex.map(job, jobs))
    d_mean = sum(r["mean_n"] for r in res if r["kind"] == "D") / len(D_SEEDS)
    table = []
    for f in SHARES:
        rs = [r for r in res if r["kind"] == "C" and r["cfrac"] == f]
        m = sum(r["mean_n"] for r in rs) / len(rs)
        table.append(dict(cfrac=f, mean_n=m, runs=[r["mean_n"] for r in rs], gain=m - d_mean,
                          gain_pct=100 * (m - d_mean) / d_mean, unpaid=sum(r["unpaid"] for r in rs),
                          due=sum(r["due"] for r in rs), extinct=sum(r["extinct"] for r in rs)))
    out = dict(d_mean=d_mean, d_runs=[r["mean_n"] for r in res if r["kind"] == "D"], table=table,
               cpu_s=sum(r["cpu_s"] for r in res))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    print(f"defectors {d_mean:.1f}")
    for t in table:
        print(f"cfrac {t['cfrac']:.1f}: {t['mean_n']:.1f} ({t['gain_pct']:+.0f}%), runs "
              f"{min(t['runs']):.1f}-{max(t['runs']):.1f}, unpaid {t['unpaid']:.3g}, extinct {t['extinct']}")


if __name__ == "__main__":
    main()
