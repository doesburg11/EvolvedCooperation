"""Rung 19a (PREREGISTRATION.md in this folder): rung 17i's refuse_run.py (copied) with this folder's model copy and the
chase rule: every model call gets chase=True with ch = (p1, p2, pv), or chase off with ch = None (rung 17i's model with no
charge, which is rung 17c's: tested). run["mv"] sums the chase counts (model docstring); run["mvc"] is kept as in rung 17i.
"""

from __future__ import annotations

import time

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import level1 as V
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import model as M

L, R17 = E.L, E.R17
B3 = 3.0
GRID, N, START, MU, IMM_EVERY, BLOCK = E.GRID, E.N, E.START, E.MU, E.IMM_EVERY, E.BLOCK
new_run, to_arrays, from_arrays, block_seed, imm_rng = E.new_run, E.to_arrays, E.from_arrays, E.block_seed, E.imm_rng


PREY = N                            # rung 19a: prey passing per round (one per cell)
FOOD_REMNANT = 8                    # rung 19a: base food per state when chasing (one catch of 8; nearly all food is chased)


def kw(gens, ch=None):
    """Model keywords: rung 17c's (b = 3), or with ch = (p1, p2, pv[, m[, cvar]]) the chase rule (cvar: diagnostic variant, 0 = the rule) (m x N prey per round) and the remnant base food."""
    k = L._kw(gens, b=B3)
    k["moved"] = False
    if ch is not None:
        k.update(chase=True, p1=float(ch[0]), p2=float(ch[1]), pv=float(ch[2]), prey=int(ch[3]) * PREY if len(ch) > 3 else PREY,
                 food=FOOD_REMNANT, cvar=int(ch[4]) if len(ch) > 4 else 0)
    return k


def _add_mv(run, out):
    mv = np.asarray(out[-1]).sum(axis=0)
    run["mv"] = run.get("mv", np.zeros(M.NMV)) + mv


def run_block(arm, seed, run, ch, block=BLOCK, states=E.STATES):
    """Simulate block run["next_block"] of one run in place (rung 17d's run_block at b = 3, with the flag moved).
    Returns run."""
    if run["extinct_at"] >= 0 or run["next_block"] * block >= states:
        return run
    t0 = time.process_time()
    j = run["next_block"]
    t = j * block
    end = min(t + block, states)
    rng = imm_rng(seed, j)
    state = run["state"]
    rows, imm, mvc = [], [], []
    first = True
    while t < end:
        gens = min(IMM_EVERY, end - t)
        if state is None:
            if t != 0:
                raise RuntimeError("missing state")
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, MU, START, V._arm(arm), block_seed(seed, j), GRID,
                           return_state=True, **kw(gens, ch))
            c0 = np.asarray(out[0])[0]
            if not (c0[0] == N and c0[1] == 0 and c0[2] == N):
                raise RuntimeError("start does not match the registration")
        else:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, MU, None, V._arm(arm), block_seed(seed, j), GRID,
                           return_state=True, init=state, reseed=first, **kw(gens, ch))
        first = False
        mv0 = run.get("mv", np.zeros(M.NMV))[:2].copy()
        cum = mv0 + np.cumsum(np.asarray(out[-1])[:, :2], axis=0)       # rung 17i: due, unpaid after each state
        _add_mv(run, out)
        k_applied = t // IMM_EVERY
        c = np.asarray(out[0])
        gs = np.asarray(out[22])
        run["mean_g"][t:t + gens] = gs[1:, 0]
        for i in range(gens):
            tt = t + i + 1
            if tt % 100 == 0:
                a_, mk_, n_ = (int(v) for v in c[i + 1])
                d0, dh = (a_, mk_) if k_applied > 0 else (0, 0)
                rows.append([tt] + [float(v) for v in gs[i + 1]] + [d0, dh, n_])
                mvc.append([tt, float(cum[i, 0]), float(cum[i, 1])])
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
    run["state"] = state
    run["next_block"] = j + 1 if run["extinct_at"] < 0 else states // block
    if rows:
        run["rows"] = np.vstack([run["rows"], np.array(rows, np.float64)])
    if mvc:
        run["mvc"] = np.vstack([run.get("mvc", np.zeros((0, 3))), np.array(mvc, np.float64)])
    if imm:
        run["imm"] = np.vstack([run["imm"], np.array(imm, np.float64)])
    dt = time.process_time() - t0
    run["cpu_s"] += dt
    run["cpu_blocks"] = np.append(run["cpu_blocks"], dt)
    return run


def continuation(state, states):
    """Part 2: an empty run of `states` states that starts from a saved biological state."""
    if state is None:
        raise ValueError("no state to continue")
    run = new_run(states)
    run["state"] = state
    return run


# ------------------------------------------------------------------ Part B (level1.run_mixed / run_pure with b)

def run_mixed(seed, ch, states=V.B_MIX_STATES):
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, (0.0, 0.5, 0.5), 1, seed, GRID, **kw(states, ch))
    c = np.asarray(out[0])
    a, mk, n = (int(v) for v in c[-1])
    mv = np.asarray(out[-1]).sum(axis=0)
    pay = dict(due=float(mv[0]), unpaid=float(mv[1]))
    if out[10] >= 0 or n == 0:
        return dict(share=1.0, n=0, extinct=True, **pay)
    return dict(share=(n - a - mk) / n, n=n, extinct=False, **pay)


def run_pure(kind, seed, ch, states=V.B_PURE_STATES, mv_out=False):
    start = (0.0, 1.0, 0.0) if kind == "C" else (0.0, 0.0, 1.0)
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, start, 1, seed, GRID, **kw(states, ch))
    n = np.asarray(out[0])[:, 2].astype(float)
    mv = np.asarray(out[-1]).sum(axis=0)
    return dict(mean_n=float(n[501:].mean()), extinct=bool(out[10] >= 0), mv=[float(x) for x in mv])
