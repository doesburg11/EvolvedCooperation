"""Second pilot before the pre-registration of rung 17d (disclosed in PREREGISTRATION.md). Two parts:

A. Arising from none at b = 2.5 (as pilot_threshold.py: rung 17c's run with b changed; seeds 9000-9009, T and X,
   160,000 states).
B. Holding at a lower benefit: the end states (state 600,000) of the first 10 rung-17c T runs that held are continued
   for HOLD_STATES states at b = 3 (reference), 2, 1.5 and 1.25, reputations intact, mutation and D0/Dhalf immigrants
   as in rung 17c, with fresh seeds (9100 + index). Reports min w and w at the end.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold.pilot2_threshold
Writes data/pilot2.json. Reads rung 17c's checkpoints and analysis; writes nothing there.
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import run_emergence as RE
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import pilot_threshold as P

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
HOLD_STATES = 100_000
HOLD_B = (3.0, 2.0, 1.5, 1.25)


def held_seeds(k=10):
    a = json.loads((RE.DATA / "analysis.json").read_text())
    return [r["seed"] for r in a["runs"]["T"] if RE.holds(r)][:k]


def hold_job(b, i, src_seed):
    P.set_b(b)
    old = RE.load_run("T", src_seed, must_exist=True)
    if old["next_block"] != E.N_BLOCKS or old["state"] is None:
        raise RuntimeError("source run not at its end")
    run = E.new_run(HOLD_STATES)
    run["state"] = old["state"]
    seed = 9100 + i
    while run["next_block"] * E.BLOCK < HOLD_STATES and run["extinct_at"] < 0:
        run = E.run_block("T", seed, run, states=HOLD_STATES)
    g = run["mean_g"]
    live = g[~np.isnan(g)]
    w = RE.w_of(live) if len(live) >= RE.W else np.zeros(0)
    n = run["rows"][:, 9]
    return dict(b=b, src_seed=src_seed, seed=seed, extinct=run["extinct_at"] >= 0, min_w=float(w.min()) if len(w) else None,
                w_end=float(w[-1]) if len(w) else None, first_below=int(np.argmax(w < RE.FLOOR) + RE.W)
                if len(w) and (w < RE.FLOOR).any() else None, n_mean=float(n.mean()), cpu_s=run["cpu_s"])


def main():
    srcs = held_seeds()
    with ProcessPoolExecutor(P.WORKERS) as ex:
        fa = [ex.submit(P.job, 2.5, arm, s) for s in P.PILOT_SEEDS for arm in ("T", "X")]
        fh = [ex.submit(hold_job, b, i, s) for b in HOLD_B for i, s in enumerate(srcs)]
        hold = [f.result() for f in fh]
        for r in hold:
            print("hold", r, flush=True)
        arise = [f.result() for f in fa]
        for r in arise:
            print(r["b"], r["arm"], r["seed"], "rise", r["s_rise"], "E", r["s_E"], "w_end", r["w_end"], flush=True)
    DATA.mkdir(exist_ok=True)
    (DATA / "pilot2.json").write_text(json.dumps(dict(hold_states=HOLD_STATES, src_seeds=srcs, hold=hold, arise=arise),
                                                 default=lambda o: o.item() if hasattr(o, "item") else str(o),
                                                 indent=1))


if __name__ == "__main__":
    sys.exit(main())
