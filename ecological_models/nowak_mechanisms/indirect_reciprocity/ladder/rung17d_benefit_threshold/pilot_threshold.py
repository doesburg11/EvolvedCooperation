"""Pilot before the pre-registration of rung 17d (disclosed in PREREGISTRATION.md; entry check 6: let the traits evolve
in a few settings with the screen's own mutation before registering).

Rung 17c's run (../rung17c_emergence/emergence.py, all defectors at the start, D0 and Dhalf immigrants every 200 states,
mutation on, reseeding in blocks of 20,000 states) with the benefit of help b changed (cost c = 1 unchanged), for
PILOT_SEEDS (outside rung 17c's 2000-2199 and rung 17d's registered seeds), T and X arms, PILOT_STATES states.
Also Part B of the level-1 test (dilemma, shuffled arm, mutation off) at each b, with seeds 950-979 as there.

Check first: with b = 3 passed explicitly, block 0 of rung 17c's T run of seed 2000 is reproduced exactly from its
saved checkpoint, so the override changes nothing else.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold.pilot_threshold
Writes data/pilot.json. Reads rung 17c's checkpoint for the check; writes nothing there.
"""

from __future__ import annotations

import functools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import level1 as V
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import run_emergence as RE

L = E.L
HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
B_VALUES = (2.0, 1.5, 1.25)
PILOT_SEEDS = tuple(range(9000, 9010))
PILOT_STATES = 160_000                     # 8 blocks
WORKERS = 30
_ORIG_KW = L._kw


def set_b(b):
    """Point lasts._kw (used by emergence.run_block and level1's Part B) at benefit b, in this process only."""
    L._kw = functools.partial(_ORIG_KW, b=float(b))


def check_b3():
    set_b(3.0)
    run = E.run_block("T", 2000, E.new_run())
    saved = np.load(Path.home() / "simulation_results" / "ir_rung17c" / "T_2000.npz")
    ok = bool(np.array_equal(run["mean_g"][:E.BLOCK], saved["mean_g"][:E.BLOCK]))
    L._kw = _ORIG_KW
    return ok


def job(b, arm, seed):
    set_b(b)
    run = E.new_run(PILOT_STATES)
    while run["next_block"] * E.BLOCK < PILOT_STATES and run["extinct_at"] < 0:
        run = E.run_block(arm, seed, run, states=PILOT_STATES)
    r = RE.summarise(run["mean_g"], run["extinct_at"], PILOT_STATES, run["rows"], run["cpu_s"])
    r.update(b=b, arm=arm, seed=seed)
    return r


def part_b(b):
    set_b(b)
    mixed = [V.run_mixed(s) for s in range(950, 970)]
    pc = [V.run_pure("C", s) for s in range(970, 980)]
    pd = [V.run_pure("D", s) for s in range(970, 980)]
    return dict(b=b, mixed_share_mean=float(np.mean([m["share"] for m in mixed])),
                mixed_extinct=sum(m["extinct"] for m in mixed),
                pure_C_mean_n=float(np.mean([p["mean_n"] for p in pc])),
                pure_D_mean_n=float(np.mean([p["mean_n"] for p in pd])),
                pure_extinct=sum(p["extinct"] for p in pc + pd))


def main():
    if not check_b3():
        raise SystemExit("b = 3 override does not reproduce rung 17c: stop")
    print("check b=3: reproduced", flush=True)
    todo = [(b, arm, s) for b in B_VALUES for s in PILOT_SEEDS for arm in ("T", "X")]
    with ProcessPoolExecutor(WORKERS) as ex:
        fb = [ex.submit(part_b, b) for b in (3.0,) + B_VALUES]
        fr = [ex.submit(job, *t) for t in todo]
        runs = []
        for f in fr:
            runs.append(f.result())
            r = runs[-1]
            print(r["b"], r["arm"], r["seed"], "rise", r["s_rise"], "E", r["s_E"], "w_end", r["w_end"],
                  "ext", r["extinct"], f"cpu {r['cpu_s']:.0f}", flush=True)
        dil = [f.result() for f in fb]
    DATA.mkdir(exist_ok=True)
    (DATA / "pilot.json").write_text(json.dumps(dict(states=PILOT_STATES, seeds=PILOT_SEEDS, part_b=dil, runs=runs,
                                                     rung17c_code_sha=RE.code_sha()),
                                                default=lambda o: o.item() if hasattr(o, "item") else str(o),
                                                indent=1))
    print(json.dumps(dil, indent=1))


if __name__ == "__main__":
    sys.exit(main())
