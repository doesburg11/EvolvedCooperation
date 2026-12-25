"""Rung 17i (PREREGISTRATION.md in this folder): rung 17h's refuse_run.py (copied) with this folder's model copy, the
charge mode rmode passed to every model call (0: refusals by standing, rung 17h; 1: every meeting with a receiver seen in
bad standing, the matched-drain control), and run["mvc"]: rows [state, cumulative charges due, cumulative unpaid] every
100 states, for the validity measure up to a run's first fall. Rung 17h's docstring follows.

Rung 17h (PREREGISTRATION.md in ../rung17h_refusal_debt): rung 17g's refuse_run.py (copied) with this folder's model copy (an unpaid
charge becomes a debt). Rung 17g's docstring follows.

Rung 17g: rung 17f's charge_run.py (copied) with this folder's model copy and the
refusal charge rcost passed to every model call; moved is always False and cfrac stays at its default (rung 17f's not-moved
path, which is rung 17c's: tested). Rung 17f's docstring follows.

Rung 17f: rung 17e's moved_run.py (copied) with rung 17f's model copy and the share cfrac passed with the flag moved to
every model call. Rung 17e's docstring follows.

Rung 17e: rung 17d's run_block (../rung17d_benefit_threshold/threshold.py, a copy
of rung 17c's) with this folder's model copy and the flag moved passed explicitly to every model call; b stays at 3.
With moved False it reproduces rung 17d at b = 3 (tests). Each run also accumulates mvhist sums in run["mv"] (model.NMV
columns: due, unpaid, paid by g >= 0.5, paid by g < 0.5, charged acts, payers).

Imports rung 17c's, rung 17d's and the level-1 test's code without editing it.
"""

from __future__ import annotations

import time

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import level1 as V
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17i_refusal_matched_drain import model as M

L, R17 = E.L, E.R17
B3 = 3.0
GRID, N, START, MU, IMM_EVERY, BLOCK = E.GRID, E.N, E.START, E.MU, E.IMM_EVERY, E.BLOCK
new_run, to_arrays, from_arrays, block_seed, imm_rng = E.new_run, E.to_arrays, E.from_arrays, E.block_seed, E.imm_rng


def kw(gens, rcost, rmode=0):
    k = L._kw(gens, b=B3)
    k["moved"] = False
    k["rcost"] = float(rcost)
    k["rmode"] = int(rmode)
    return k


def _add_mv(run, out):
    mv = np.asarray(out[-1]).sum(axis=0)
    run["mv"] = run.get("mv", np.zeros(M.NMV)) + mv


def run_block(arm, seed, run, rcost, block=BLOCK, states=E.STATES, rmode=0):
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
                           return_state=True, **kw(gens, rcost, rmode))
            c0 = np.asarray(out[0])[0]
            if not (c0[0] == N and c0[1] == 0 and c0[2] == N):
                raise RuntimeError("start does not match the registration")
        else:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, MU, None, V._arm(arm), block_seed(seed, j), GRID,
                           return_state=True, init=state, reseed=first, **kw(gens, rcost, rmode))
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

def run_mixed(seed, rcost, states=V.B_MIX_STATES):
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, (0.0, 0.5, 0.5), 1, seed, GRID, **kw(states, rcost))
    c = np.asarray(out[0])
    a, mk, n = (int(v) for v in c[-1])
    mv = np.asarray(out[-1]).sum(axis=0)
    pay = dict(due=float(mv[0]), unpaid=float(mv[1]))
    if out[10] >= 0 or n == 0:
        return dict(share=1.0, n=0, extinct=True, **pay)
    return dict(share=(n - a - mk) / n, n=n, extinct=False, **pay)


def run_pure(kind, seed, rcost, states=V.B_PURE_STATES):
    start = (0.0, 1.0, 0.0) if kind == "C" else (0.0, 0.0, 1.0)
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, start, 1, seed, GRID, **kw(states, rcost))
    n = np.asarray(out[0])[:, 2].astype(float)
    mv = np.asarray(out[-1]).sum(axis=0)
    return dict(mean_n=float(n[501:].mean()), extinct=bool(out[10] >= 0), due=float(mv[0]), unpaid=float(mv[1]))
