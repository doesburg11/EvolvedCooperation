"""Rung 19a, diagnostic after the pilot (asked for by the user on 2026-12-25; RESULTS.md section 5). Setting A of the pilot
(p1 0.1, p2 0.8, beta 0.5), one change at a time:
  V1 (cvar 1): the chase economy (prey met by random living individuals, remnant base food 8), but help is rung 17c's fixed
      b = 3 given directly to a random neighbour (no chase joined; every chase caught with p1);
  V2 (cvar 2): the chase rule, but each chase pays its expected value (p2 or p1) x pv, with no draw.
For each: pure-world gain (helpers vs defectors, 3 seeds each, 1,000 states) and an evolving run from no helping as in the
pilot (12 runs with standing intact, 150,000 states). Seeds 9600 + 20 x variant + i (evolving), 9690-9695 (pure), used by no
registered run. Predictions written before running (RESULTS.md section 5). Output: data/diag_variants.json.
"""

from __future__ import annotations

import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import chase_run as CR
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import pilot_evolve as P

P1, P2, BETA = 0.1, 0.8, 0.5
PV = BETA / (P.K * P1)
VARIANTS = {"V1": 1, "V2": 2}
RUNS = 12
OUT = Path(__file__).resolve().parent / "data" / "diag_variants.json"


def ch_of(v):
    return (P1, P2, PV, 1, VARIANTS[v])


def evolve(a):
    v, i = a
    seed = 9600 + 20 * list(VARIANTS).index(v) + i
    t0 = time.process_time()
    run = CR.new_run(P.STATES)
    run["mv"] = np.zeros(CR.M.NMV)
    while run["next_block"] * CR.BLOCK < P.STATES and run["extinct_at"] < 0:
        run = CR.run_block("T", seed, run, ch_of(v), states=P.STATES)
    g = np.nan_to_num(np.asarray(run["mean_g"][:P.STATES]))
    w = np.convolve(g, np.ones(1000) / 1000, mode="valid")
    est = np.flatnonzero(w >= 0.9)
    rows = np.asarray(run["rows"])
    last = rows[:, 0] > P.STATES - 5000
    return dict(kind="evolve", variant=v, seed=seed, extinct_at=int(run["extinct_at"]),
                first_established=int(est[0]) + 1000 if len(est) else None, g_last5000=float(g[-5000:].mean()),
                n_last5000=float(rows[last, 9].mean()), cpu_s=time.process_time() - t0)


def pure(a):
    v, kind, s = a
    r = CR.run_pure(kind, 9690 + s + (3 if kind == "D" else 0), ch_of(v), states=1000)
    return dict(kind="pure", variant=v, type=kind, seed=9690 + s + (3 if kind == "D" else 0), mean_n=r["mean_n"],
                extinct=r["extinct"])


def main():
    jobs_p = [(v, kd, s) for v in VARIANTS for kd in ("C", "D") for s in range(3)]
    jobs_e = [(v, i) for v in VARIANTS for i in range(RUNS)]
    with ProcessPoolExecutor(max_workers=30) as ex:
        res_p = list(ex.map(pure, jobs_p))
        res_e = list(ex.map(evolve, jobs_e))
    OUT.write_text(json.dumps(dict(pure=res_p, evolve=res_e, states=P.STATES), indent=1))
    for v in VARIANTS:
        nc = np.mean([r["mean_n"] for r in res_p if r["variant"] == v and r["type"] == "C"])
        nd = np.mean([r["mean_n"] for r in res_p if r["variant"] == v and r["type"] == "D"])
        ev = [r for r in res_e if r["variant"] == v]
        print(v, "pure C", round(nc, 1), "D", round(nd, 1), "gain %", round(100 * (nc / nd - 1)),
              "established", sum(r["first_established"] is not None for r in ev), "/", len(ev),
              "G last", [round(r["g_last5000"], 4) for r in ev])


if __name__ == "__main__":
    main()
