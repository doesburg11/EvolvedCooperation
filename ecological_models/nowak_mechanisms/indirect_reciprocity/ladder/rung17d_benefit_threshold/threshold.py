"""Rung 17d (PREREGISTRATION.md in this folder): rung 17c's run with the benefit of help b as a parameter.

run_block is a copy of ../rung17c_emergence/emergence.py run_block, with b passed explicitly to every model call
(lasts._kw(gens, b=b)); with b = 3 it reproduces rung 17c exactly (tests). A run either starts from all defectors
(Part 1: state None at block 0) or from a saved biological state (Part 2: run["state"] set before block 0, as a
continuation of a rung-17c end state). Part B: the level-1 test's mixed and pure runs (../level1/level1.py run_mixed,
run_pure) with b passed explicitly.

Imports rung 17c's and the level-1 test's code without editing it.
"""

from __future__ import annotations

import time

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import level1 as V
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E

L, M, R17 = E.L, E.M, E.R17
GRID, N, START, MU, IMM_EVERY, BLOCK = E.GRID, E.N, E.START, E.MU, E.IMM_EVERY, E.BLOCK
new_run, to_arrays, from_arrays, block_seed, imm_rng = E.new_run, E.to_arrays, E.from_arrays, E.block_seed, E.imm_rng


def kw(gens, b):
    return L._kw(gens, b=float(b))


def run_block(arm, seed, run, b, block=BLOCK, states=E.STATES):
    """Simulate block run["next_block"] of one run in place (rung 17c's run_block with benefit b). Returns run."""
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
    while t < end:
        gens = min(IMM_EVERY, end - t)
        if state is None:
            if t != 0:
                raise RuntimeError("missing state")
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, MU, START, V._arm(arm), block_seed(seed, j), GRID,
                           return_state=True, **kw(gens, b))
            c0 = np.asarray(out[0])[0]
            if not (c0[0] == N and c0[1] == 0 and c0[2] == N):
                raise RuntimeError("start does not match the registration")
        else:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, MU, None, V._arm(arm), block_seed(seed, j), GRID,
                           return_state=True, init=state, reseed=first, **kw(gens, b))
        first = False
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

def run_mixed(seed, b, states=V.B_MIX_STATES):
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, (0.0, 0.5, 0.5), 1, seed, GRID, **kw(states, b))
    c = np.asarray(out[0])
    a, mk, n = (int(v) for v in c[-1])
    if out[10] >= 0 or n == 0:
        return dict(share=1.0, n=0, extinct=True)
    return dict(share=(n - a - mk) / n, n=n, extinct=False)


def run_pure(kind, seed, b, states=V.B_PURE_STATES):
    start = (0.0, 1.0, 0.0) if kind == "C" else (0.0, 0.0, 1.0)
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, start, 1, seed, GRID, **kw(states, b))
    n = np.asarray(out[0])[:, 2].astype(float)
    return dict(mean_n=float(n[501:].mean()), extinct=bool(out[10] >= 0))
