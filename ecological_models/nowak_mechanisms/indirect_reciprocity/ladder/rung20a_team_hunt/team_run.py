"""Rung 20a: rung 17c's run_block (../rung17c_emergence/emergence.py, copied) with this folder's model, team hunting
(TEAM) and dispersal pdisp passed to every model call, and the arm NOCHOICE (3) allowed. Start all shirkers (genes
(0, 0), views all good, energy 0), mutation on (rung 17c's rate and step), every 200 states an immigrant (D0, then
Dhalf, alternating), blocks of BLOCK states with reseeding at absolute boundaries. Rows every 100 states: state, the
gene-state row (mean G first), D0 and Dhalf lineage sizes, n, and the hunt summary of the last 100 states (members per
hunt, workers per hunt, success, turned away per hunt, kin regression within states over candidates and over accepted
team-mates).

Imports rung 17c's and the level-1 test's code without editing it.
"""

from __future__ import annotations

import time

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import level1 as V
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung20a_team_hunt import model as M

L, R17 = E.L, E.R17
GRID, N, START, MU, IMM_EVERY, BLOCK = E.GRID, E.N, E.START, E.MU, E.IMM_EVERY, E.BLOCK
block_seed, imm_rng = E.block_seed, E.imm_rng
TEAM = (4, 2.0, 4.0, 10.0, 1.0, 0.25)          # tn, th, ta, tV, tc, tph (calibration, data/calib_gain.json)
ARMS = {"T": 0, "X": 1, "NC": 3}


def kw(gens, team=TEAM, pdisp=0.0):
    k = L._kw(gens, b=3.0)
    k["team"] = tuple(team)
    k["pdisp"] = float(pdisp)
    return k


def slope(th, c0):
    num = den = 0.0
    for s in th:
        n = s[c0]
        if n < 2:
            continue
        num += s[c0 + 3] - s[c0 + 1] * s[c0 + 2] / n
        den += s[c0 + 4] - s[c0 + 1] ** 2 / n
    return num / den if den > 1e-12 else np.nan


def new_run(states):
    return dict(state=None, next_block=0, extinct_at=-1, mean_g=np.full(states, np.nan, np.float32),
                rows=np.zeros((0, 17), np.float64), imm=np.zeros((0, 3), np.float64), cpu_s=0.0)


def run_block(arm, seed, run, states, pdisp, team=TEAM, block=BLOCK):
    """Simulate block run["next_block"] of one run in place (rung 17c's run_block, copied, with team and pdisp)."""
    if run["extinct_at"] >= 0 or run["next_block"] * block >= states:
        return run
    t0 = time.process_time()
    j = run["next_block"]
    t = j * block
    end = min(t + block, states)
    rng = imm_rng(seed, j)
    state = run["state"]
    rows, imm = [], []
    first = True
    a = ARMS[arm]
    while t < end:
        gens = min(IMM_EVERY, end - t)
        if state is None:
            if t != 0:
                raise RuntimeError("missing state")
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, MU, START, a, block_seed(seed, j), GRID,
                           return_state=True, **kw(gens, team, pdisp))
            c0 = np.asarray(out[0])[0]
            if not (c0[0] == N and c0[1] == 0 and c0[2] == N):
                raise RuntimeError("start does not match")
        else:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, MU, None, a, block_seed(seed, j), GRID,
                           return_state=True, init=state, reseed=first, **kw(gens, team, pdisp))
        first = False
        k_applied = t // IMM_EVERY
        c = np.asarray(out[0])
        gs = np.asarray(out[22])
        th = np.asarray(out[-1])
        run["mean_g"][t:t + gens] = gs[1:, 0]
        for i in range(gens):
            tt = t + i + 1
            if tt % 100 == 0:
                a_, mk_, n_ = (int(v) for v in c[i + 1])
                d0, dh = (a_, mk_) if k_applied > 0 else (0, 0)
                h = th[max(0, i - 99):i + 1]
                hs = h.sum(0)
                nh = max(hs[0], 1.0)
                # columns: 0 state, 1-6 gene state (M.NGS = 6, mean G first), 7 D0 lineage, 8 Dhalf lineage, 9 n,
                # 10 members/hunt, 11 workers/hunt, 12 success, 13 turned away/hunt, 14 kin slope (candidates),
                # 15 kin slope (team-mates), 16 energy created
                rows.append([tt] + [float(v) for v in gs[i + 1]] + [d0, dh, n_, hs[1] / nh, hs[2] / nh,
                             hs[3] / nh, hs[4] / nh, slope(h, 7), slope(h, 15), hs[13]])
        if out[10] >= 0:
            run["extinct_at"] = t + int(out[10])
            state = None
            break
        t += gens
        st = L.state_of(out)
        if t >= states:
            state = st
            break
        k = t // IMM_EVERY - 1
        if k == 0:
            st = (0, 0) + st[2:]
        kind = "D0" if k % 2 == 0 else "Dhalf"
        st, _ = V.immigrate(st, kind, rng)
        imm.append((t, 0 if kind == "D0" else 1, float(st[7][st[0] - 1] if kind == "D0" else st[7][st[0] + st[1] - 1])))
        state = st
    if rows and len(rows[0]) != 17:
        raise RuntimeError("row layout check failed")
    run["state"] = state
    run["next_block"] = j + 1 if run["extinct_at"] < 0 else states // block
    if rows:
        r = np.array(rows, np.float64)
        if run["rows"].shape[1] != r.shape[1]:
            run["rows"] = np.zeros((0, r.shape[1]))
        run["rows"] = np.vstack([run["rows"], r])
    if imm:
        run["imm"] = np.vstack([run["imm"], np.array(imm, np.float64)])
    run["cpu_s"] += time.process_time() - t0
    return run


def full_run(arm, seed, states, pdisp, team=TEAM):
    run = new_run(states)
    while run["extinct_at"] < 0 and run["next_block"] * BLOCK < states:
        run_block(arm, seed, run, states, pdisp, team)
    return run
