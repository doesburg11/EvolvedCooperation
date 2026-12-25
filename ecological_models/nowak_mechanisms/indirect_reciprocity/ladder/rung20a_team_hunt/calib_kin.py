"""Rung 20a calibration (before any evolving run): relatedness at the hunt against dispersal of newborns.

Team hunting on but neutral (effort cost 0, catch 0), so the work gene G is neutral; G and Bg start uniform at random
after one state of the all-defector start. Relatedness = regression slope of the candidates' mean G on the leader's G
(model.play_team, t_row 7-11), within each state, pooled over states BURN to STATES, per run. Output: data/calib_kin.json.
"""
import json
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung20a_team_hunt import model as M

L, R17 = E.L, E.R17
HERE = Path(__file__).resolve().parent
NEUTRAL = (4, 2.0, 4.0, 0.0, 0.0, 0.25)
BURN, STATES = 2000, 12000


def kw(g, **x):
    k = L._kw(g, b=3.0)
    k.update(x)
    return k


def slope(th, c0=7):
    """Within-state regression slope, pooled: sum over states of n_t cov_t / sum of n_t var_t (columns c0..c0+4:
    n, sum G, sum mean-G of companions, sum products, sum G^2). Pooling the raw sums over states would count the
    drift of the population's mean G over time as covariance."""
    num = den = 0.0
    for s in th:
        n = s[c0]
        if n < 2:
            continue
        num += s[c0 + 3] - s[c0 + 1] * s[c0 + 2] / n
        den += s[c0 + 4] - s[c0 + 1] ** 2 / n
    return float(num / den) if den > 0 else float("nan")


def one(pdisp, seed):
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, E.START, 0, seed, E.GRID, return_state=True,
                   team=NEUTRAL, pdisp=pdisp, **kw(1))
    st = list(L.state_of(out))
    rng = np.random.default_rng(seed)
    st[7] = rng.random(len(st[7]))
    st[8] = rng.random(len(st[8]))
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, None, 0, seed + 1, E.GRID, init=tuple(st),
                   team=NEUTRAL, pdisp=pdisp, **kw(STATES))
    th = np.asarray(out[-1])
    c = np.asarray(out[0])
    return dict(r=slope(th[BURN:]), r_early=slope(th[:BURN]), n=float(c[BURN:, 2].mean()),
                members=float(th[BURN:, 1].sum() / th[BURN:, 0].sum()), extinct=int(out[10]))


if __name__ == "__main__":
    res = {}
    for pd in (0.0, 0.25, 0.5, 0.75, 0.9, 1.0):
        res[str(pd)] = [one(pd, 9000 + s) for s in range(3)]
        rs = [x["r"] for x in res[str(pd)]]
        print(f"pdisp {pd}: r {np.mean(rs):.3f} ({min(rs):.3f}-{max(rs):.3f}), n {np.mean([x['n'] for x in res[str(pd)]]):.0f}, "
              f"members/hunt {np.mean([x['members'] for x in res[str(pd)]]):.2f}", flush=True)
    (HERE / "data").mkdir(exist_ok=True)
    (HERE / "data" / "calib_kin.json").write_text(json.dumps(res, indent=1))
