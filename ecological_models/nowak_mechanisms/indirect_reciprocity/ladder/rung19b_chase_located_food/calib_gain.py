"""Rung 19b, calibration before any evolving run: pure helper (G = Bg = 1) and pure defector worlds under the located chase,
3 seeds each (helpers 9700-9702, defectors 9710-9712), 1,000 states, mean population from state 501. Value of one help per
cost: (p2 - p1) x 8 / (hreq x c / k), whether helping is rare or common (if the help joins a held catch). Output:
data/calib_gain.json.
"""

from __future__ import annotations

import itertools
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19b_chase_located_food import chase_run as CR
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import level1 as V

M = CR.M
OUT = Path(__file__).resolve().parent / "data" / "calib_gain.json"
GRIDSET = (list(itertools.product((0.3, 0.5), (0.8, 1.0), (4, 8), (320, 640, 960)))
           + list(itertools.product((0.4, 0.5), (0.9, 1.0), (8,), (1280, 1920)))
           + [(0.4, 0.7, 8, 1280), (0.4, 0.7, 8, 1600), (0.35, 0.65, 8, 1600), (0.3, 0.6, 8, 1920)])


def pure(a):
    p1, p2, hreq, food, kind, s = a
    start = (0.0, 1.0, 0.0) if kind == "C" else (0.0, 0.0, 1.0)
    seed = (9700 if kind == "C" else 9710) + s
    out = M.run_sp(CR.R17.Q, CR.R17.O, CR.R17.E, CR.R17.A, 0.0, start, 1, seed, CR.GRID,
                   **CR.kw(1000, (p1, p2, hreq, food)))
    n = np.asarray(out[0])[:, 2].astype(float)
    mv = np.asarray(out[-1]).sum(axis=0)
    un = np.asarray(out[15]).sum()
    return dict(p1=p1, p2=p2, hreq=hreq, food=food, kind=kind, seed=seed, extinct=bool(out[10] >= 0),
                mean_n=float(n[501:].mean()) if out[10] < 0 else 0.0, mv=[float(x) for x in mv], unable=float(un),
                acts=float(mv[6]))


def main():
    jobs = [g + (kd, s) for g in GRIDSET for kd in "CD" for s in range(3)]
    with ProcessPoolExecutor(max_workers=30) as ex:
        res = list(ex.map(pure, jobs))
    table = []
    for g in GRIDSET:
        c = [r for r in res if (r["p1"], r["p2"], r["hreq"], r["food"]) == g and r["kind"] == "C"]
        d = [r for r in res if (r["p1"], r["p2"], r["hreq"], r["food"]) == g and r["kind"] == "D"]
        nc, nd = np.mean([r["mean_n"] for r in c]), np.mean([r["mean_n"] for r in d])
        mvc = np.sum([r["mv"] for r in c], axis=0)
        row = dict(p1=g[0], p2=g[1], hreq=g[2], food=g[3], n_C=nc, n_D=nd,
                   gain_pct=100 * (nc / nd - 1) if nd > 0 else None,
                   ext_C=sum(r["extinct"] for r in c), ext_D=sum(r["extinct"] for r in d),
                   value_per_cost=(g[1] - g[0]) * 8 / (g[2] * 0.1),
                   full_help_share=mvc[4] / mvc[0] if mvc[0] else None,
                   unable_per_help=sum(r["unable"] for r in c) / max(1.0, mvc[6]))
        table.append(row)
        print(g, "C", round(nc), "D", round(nd), "gain", None if row["gain_pct"] is None else round(row["gain_pct"]),
              "ext", row["ext_C"], row["ext_D"], "ratio", round(row["value_per_cost"], 1),
              "full", None if row["full_help_share"] is None else round(row["full_help_share"], 2),
              "unable/help", round(row["unable_per_help"], 3), flush=True)
    OUT.write_text(json.dumps(dict(table=table, runs=res), indent=1))


if __name__ == "__main__":
    main()
