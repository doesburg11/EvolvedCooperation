#!/usr/bin/env python3
"""Rung 11c screen with the model: rung 11b's arms at lower movement (drafted 2026-12-06, after rung 11b).

Rung 11b's neutral screen gave a family-identity assortment among partners of 0.48 at movement m = 0.05 with
parent-cell births at the control-like density, above the reference benchmark c / b = 1/3. Rung 11b then measured
about half the screened values at m = 0.2. This screen therefore runs rung 11b's model itself (classes and
configuration unchanged except `move_probability`) on unregistered seeds:

- `sweep`: parent-cell test and shuffled arms at m = 0.1, 0.05, 0.02 and 0.01, and the random-birth arms at
  m = 0.05; seeds 14960-14961; 10,000 steps;
- `full`: the four registered arm types at m = 0.05; seeds 14960-14962; 50,000 steps (the registered horizon).

It is a pilot of the real model, so it shows outcomes as well as assortment; the registered seeds are not used.

Run from the repo root (sweep about 3 min, full about 15 min):
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11c_slow_movement.screen sweep
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11c_slow_movement.screen full
"""

from __future__ import annotations

import sys
from multiprocessing import Pool

from ..rung11b_local_births import run as r11b

MODES = {
    "sweep": (10_000, (14960, 14961),
              [(a, m) for m in (0.1, 0.05, 0.02, 0.01) for a in ("local_test", "local_shuffled")]
              + [(a, 0.05) for a in ("grid_test", "grid_shuffled")]),
    "full": (50_000, (14960, 14961, 14962),
             [(a, 0.05) for a in ("grid_test", "grid_shuffled", "local_test", "local_shuffled")]),
}


def job(task):
    arm, m, seed, steps = task
    cfg = r11b.model_config(arm, seed, steps)
    cfg["move_probability"] = m
    model = r11b.ARM_CLASS[arm](cfg)
    for _ in range(steps):
        model.step()
        if model.extinct_step is not None:
            break
    row = r11b.rung11a.build_row(model, r11b.RUNG11A_ARM[arm], seed, cfg)
    row.update(r11b.family_diagnostics(model))
    if arm in r11b.SHUFFLED_ARMS:
        row.update(r11b.source_diagnostics(model))
    row.update(arm=arm, m=m, seed=seed)
    return row


def e1_entries(row) -> tuple[int, int]:
    """History entries from step 10,000 on (every 1,000 steps) whose shares meet E1's two share conditions
    (reciprocal >= 0.50, ALLD <= 0.25); the cooperation rate is not in the share history."""
    entries = [e for e in row["share_history"] if e[0] >= 10_000]
    return sum(1 for e in entries if sum(e[1][2:]) >= 0.50 and e[1][1] <= 0.25), len(entries)


def line(row) -> str:
    f = lambda k: "   n/a" if row[k] == "" else f"{row[k]:6.3f}"  # noqa: E731
    e1 = int(row["extinct_step"] == "" and r11b.meets_endpoints(
        row["final_mean_cooperation_rate"], row["final_reciprocal_strategy_frequency"], row["final_ALLD_frequency"]))
    e2 = int(row["extinct_step"] == "" and r11b.meets_e2(row["final_mean_cooperation_rate"]))
    ok, n = e1_entries(row)
    out = (f"{row['arm']:14s} m {row['m']:<4} seed {row['seed']}  E1 {e1} E2 {e2}  coop {f('final_mean_cooperation_rate')}"
           f" last-1000 {f('pooled_cooperation_last_1000')}  recip {f('final_reciprocal_strategy_frequency')}"
           f" ALLD {f('final_ALLD_frequency')} ALLC {f('final_ALLC_frequency')}  N late {row['n_before_mean_late']:6.0f}"
           f"  r {f('fam_r_pair_steps')} r late {f('fam_r_pair_steps_late')} r new {f('fam_r_new_pairs')}"
           f" po {f('fam_po_share')}  retention {f('retention')} unpaired {f('unpaired_share')}"
           f" remeet {row['remeet_both'] / row['new_pairs']:.3f}  share entries ok {ok}/{n}")
    if row["arm"] in r11b.SHUFFLED_ARMS:
        out += (f"  source: same family {f('source_same_family_share')} equal record {f('source_equal_record_share')}"
                f" equal act {f('source_equal_partner_act_share')}")
    return out


def main() -> None:
    mode = sys.argv[1]
    steps, seeds, settings = MODES[mode]
    tasks = [(a, m, s, steps) for a, m in settings for s in seeds]
    with Pool(len(tasks)) as pool:
        rows = pool.map(job, tasks, chunksize=1)
    print(f"Rung 11c screen ({mode}): rung 11b's model with move_probability changed; {steps:,} steps; seeds {seeds}")
    print("E1/E2 from the last history entry; r = family-identity assortment among partners (pair-steps; late = last "
          "10,000 steps; new = new pairs); po = parent-offspring share of pair-steps; share entries ok = history "
          "entries from step 10,000 with reciprocal >= 0.50 and ALLD <= 0.25")
    for row in rows:
        print(line(row))


if __name__ == "__main__":
    main()
