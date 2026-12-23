"""Pilot before the registration of rung 17e (disclosed in PREREGISTRATION.md; entry check 6, and decision 3 of the
draft, chosen by the user on 2026-12-23: "run the pilot first, then register").

All runs at b / c = 3 with the moved benefit (moved_run.py). Same seeds, starts and lengths as rung 17d's pilots, whose
runs without the charge serve as the reference (the model copy reproduces them with moved False, tests):
A. Established helping (Part 2 design): the end states of rung 17c's T runs 2000-2009, run seeds 9100 + i, 100,000
   states (rung 17d pilot2, "hold" at b = 3: same starts and seeds).
B. Arising from none (Part 1 design): T and X, seeds 9000-9009, 160,000 states (rung 17d pilot3: T at b = 3, same seeds).
C. Part B: 20 mixed runs (seeds 9500-9519), 10 pure all-discriminator (9520-9529) and 10 all-defector (9530-9539).

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit.pilot_moved

Writes data/pilot.json. Reads rung 17c's checkpoints; writes nothing there.
"""

from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import run_emergence as RE
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit import moved_run as MR

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
HOLD_STATES = 100_000
ARISE_STATES = 160_000
SRC = tuple(range(2000, 2010))
SEEDS = tuple(range(9000, 9010))
WORKERS = 30


def _pop(run, lo, hi):
    rows = run["rows"]
    m = (rows[:, 0] > lo) & (rows[:, 0] <= hi)
    return float(rows[m, 9].mean()) if m.any() else None


def hold_job(i, src_seed):
    old = RE.load_run("T", src_seed, must_exist=True)
    if old["next_block"] != MR.E.N_BLOCKS or old["state"] is None:
        raise RuntimeError("source run not at its end")
    run = MR.continuation(old["state"], HOLD_STATES)
    seed = 9100 + i
    while run["next_block"] * MR.BLOCK < HOLD_STATES and run["extinct_at"] < 0:
        run = MR.run_block("T", seed, run, True, states=HOLD_STATES)
    g = run["mean_g"]
    live = g[~np.isnan(g)]
    w = RE.w_of(live) if len(live) >= RE.W else np.zeros(0)
    below = np.flatnonzero(w < RE.FLOOR)
    mv = run["mv"]
    return dict(part="A", src_seed=src_seed, seed=seed, extinct=bool(run["extinct_at"] >= 0),
                min_w=float(w.min()) if len(w) else None, w_end=float(w[-1]) if len(w) else None,
                first_below=int(below[0] + RE.W) if len(below) else None,
                lasts=bool(len(w) and not len(below) and run["extinct_at"] < 0 and live[-100:].mean() >= RE.FLOOR),
                n_mean=_pop(run, 0, HOLD_STATES), n_last_half=_pop(run, HOLD_STATES // 2, HOLD_STATES),
                due=float(mv[0]), unpaid=float(mv[1]), paid_hi=float(mv[2]), paid_lo=float(mv[3]),
                acts=float(mv[4]), payers=float(mv[5]), cpu_s=float(run["cpu_s"]))


def arise_job(arm, seed):
    run = MR.new_run(ARISE_STATES)
    while run["next_block"] * MR.BLOCK < ARISE_STATES and run["extinct_at"] < 0:
        run = MR.run_block(arm, seed, run, True, states=ARISE_STATES)
    r = RE.summarise(run["mean_g"], run["extinct_at"], ARISE_STATES, run["rows"], run["cpu_s"])
    mv = run["mv"]
    r.update(part="B", arm=arm, seed=seed, n_window=_pop(run, 100_000, ARISE_STATES),
             due=float(mv[0]), unpaid=float(mv[1]), acts=float(mv[4]))
    return r


def b_job(kind, seed):
    if kind == "mixed":
        r = MR.run_mixed(seed, True)
    else:
        r = MR.run_pure(kind, seed, True)
    r.update(part="C", kind=kind, seed=seed)
    return r


def main():
    DATA.mkdir(exist_ok=True)
    with ProcessPoolExecutor(WORKERS) as ex:
        fa = [ex.submit(hold_job, i, s) for i, s in enumerate(SRC)]
        fb = [ex.submit(arise_job, arm, s) for s in SEEDS for arm in ("T", "X")]
        fc = ([ex.submit(b_job, "mixed", s) for s in range(9500, 9520)]
              + [ex.submit(b_job, "C", s) for s in range(9520, 9530)]
              + [ex.submit(b_job, "D", s) for s in range(9530, 9540)])
        res = dict(C=[f.result() for f in fc])
        print("Part B done", flush=True)
        res["A"] = [f.result() for f in fa]
        print("hold done", flush=True)
        res["B"] = [f.result() for f in fb]
    (DATA / "pilot.json").write_text(json.dumps(dict(hold_states=HOLD_STATES, arise_states=ARISE_STATES, **res),
                                                indent=1, default=float))
    print("written", flush=True)


if __name__ == "__main__":
    main()
