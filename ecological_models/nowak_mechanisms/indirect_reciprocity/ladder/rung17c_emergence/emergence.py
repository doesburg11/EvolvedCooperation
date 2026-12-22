"""Rung 17c (PREREGISTRATION.md in this folder): helping by reputation arising from no helping at all.

Part C of the level-1 test (../level1/level1.py, run_level1) with three changes: the start is all defectors (320 cells,
genes (0, 0), views all good, energy zero), the run lasts STATES states, and it is simulated in blocks of BLOCK states
at absolute boundaries. At the start of block j the model's compiled generator is reseeded with block_seed(seed, j)
and the immigration generator restarted as default_rng((seed, j, 17)), so a run's result depends only on its seed,
whether it runs in one process or is resumed from a checkpoint in another.

A checkpoint at a block boundary t holds the biological state at state t after the immigrant of state t has been
applied (t < STATES), and all observations up to state t. Nothing else carries over between blocks.

Imports the level-1 test's code (immigrate, window_means) and through it the lasts test's model and settings,
without editing them.
"""

from __future__ import annotations

import time

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import level1 as V

L, M, R17 = V.L, V.M, V.R17
GRID, N = V.GRID, V.N
START = (0.0, 0.0, 1.0)                   # (ALLC, DISC, ALLD) shares: all defectors
MU = V.MU                                 # rung 17a2's mutation rate
IMM_EVERY = V.IMM_EVERY                   # states between immigrants (200)
BLOCK = 20_000                            # states per block (reseeding boundary)
STATES = 600_000                          # run length
N_BLOCKS = STATES // BLOCK

assert STATES % BLOCK == 0 and BLOCK % IMM_EVERY == 0 and BLOCK % 100 == 0


def block_seed(seed, j):
    return int(seed) * 1000 + int(j)


def imm_rng(seed, j):
    return np.random.default_rng((int(seed), int(j), 17))


def new_run(states=STATES):
    """Empty observations of a run that has not started."""
    return dict(state=None, next_block=0, extinct_at=-1, mean_g=np.full(states, np.nan, np.float32),
                rows=np.zeros((0, 10), np.float64), imm=np.zeros((0, 3), np.float64), cpu_s=0.0,
                cpu_blocks=np.zeros(0, np.float64))


def run_block(arm, seed, run, block=BLOCK, states=STATES):
    """Simulate block run["next_block"] of one run in place. run: dict from new_run or a loaded checkpoint.
    Returns run. Rows: (state, mean g, mean b, disc, uncond, defect, other, d0 lineage, dhalf lineage, n) every 100
    states, recorded before the immigrant of that state, as in Part C."""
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
                           return_state=True, **L._kw(gens))
            c0 = np.asarray(out[0])[0]
            if not (c0[0] == N and c0[1] == 0 and c0[2] == N):
                raise RuntimeError("start does not match the registration")
        else:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, MU, None, V._arm(arm), block_seed(seed, j), GRID,
                           return_state=True, init=state, reseed=first, **L._kw(gens))
        first = False
        k_applied = t // IMM_EVERY                   # immigrants applied so far (states 200, ..., t)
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
        if t >= states:                              # no immigrant at the last state
            state = st
            break
        k = t // IMM_EVERY - 1                       # index of the immigrant at state t (0 at state 200)
        if k == 0:
            st = (0, 0) + st[2:]                     # first immigration: everyone relabelled DISC (bookkeeping)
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


STATE_KEYS = ("na", "nc", "VT", "Ecar", "pos", "grid", "stock", "G", "Bg")


def to_arrays(run):
    """Checkpoint contents as named arrays (for np.savez)."""
    d = dict(next_block=run["next_block"], extinct_at=run["extinct_at"], mean_g=run["mean_g"], rows=run["rows"],
             imm=run["imm"], cpu_s=run["cpu_s"], cpu_blocks=run["cpu_blocks"], has_state=run["state"] is not None)
    if run["state"] is not None:
        for k, v in zip(STATE_KEYS, run["state"]):
            d["st_" + k] = np.asarray(v)
    return d


def from_arrays(d):
    run = dict(next_block=int(d["next_block"]), extinct_at=int(d["extinct_at"]),
               mean_g=np.array(d["mean_g"], np.float32), rows=np.array(d["rows"], np.float64),
               imm=np.array(d["imm"], np.float64), cpu_s=float(d["cpu_s"]),
               cpu_blocks=np.array(d["cpu_blocks"], np.float64), state=None)
    if bool(d["has_state"]):
        st = [np.array(d["st_" + k]) for k in STATE_KEYS]
        st[0], st[1] = int(st[0]), int(st[1])
        run["state"] = tuple(st)
    return run
