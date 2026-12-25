"""Rung 20a calibration (before any evolving run): gain of team hunting. Pure worlds with mutation off: all workers
(G = 1, Bg = 0, strict) or all shirkers (G = 0); mean population over states 1001-3000, hunt statistics.
Output: data/calib_gain.json.
"""
import json
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung20a_team_hunt import model as M

L, R17 = E.L, E.R17
HERE = Path(__file__).resolve().parent
TEAMS = {"V10": (4, 2.0, 4.0, 10.0, 1.0, 0.25), "V6": (4, 2.0, 4.0, 6.0, 1.0, 0.25), "V15": (4, 2.0, 4.0, 15.0, 1.0, 0.25)}


def pure(team, start, pdisp, seed, arm=0):
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, start, arm, seed, E.GRID, team=team, pdisp=pdisp,
                   **L._kw(3000, b=3.0))
    c = np.asarray(out[0])
    th = np.asarray(out[-1])[1000:].sum(0)
    return dict(n=float(c[1001:, 2].mean()) if out[10] < 0 else 0.0, extinct=int(out[10]),
                members=float(th[1] / max(th[0], 1)), workers=float(th[2] / max(th[0], 1)),
                success=float(th[3] / max(th[0], 1)))


if __name__ == "__main__":
    res = {}
    for name, team in TEAMS.items():
        for pd in (0.0, 0.5):
            w = [pure(team, (0.0, 1.0, 0.0), pd, 9100 + s) for s in range(3)]
            d = [pure(team, (0.0, 0.0, 1.0), pd, 9200 + s) for s in range(3)]
            res[f"{name}_p{pd}"] = dict(workers=w, shirkers=d)
            nw, nd = np.mean([x["n"] for x in w]), np.mean([x["n"] for x in d])
            print(f"{name} pdisp {pd}: workers n {nw:.0f} (members/hunt {np.mean([x['members'] for x in w]):.2f}, "
                  f"success {np.mean([x['success'] for x in w]):.2f}), shirkers n {nd:.0f}, gain {nw / nd - 1:+.0%}",
                  flush=True)
    (HERE / "data" / "calib_gain.json").write_text(json.dumps(res, indent=1))
