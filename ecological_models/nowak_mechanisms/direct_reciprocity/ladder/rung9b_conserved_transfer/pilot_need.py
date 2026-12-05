#!/usr/bin/env python3
"""Rung 9b1 screen pilot: gifts on need (drafted 2026-12-04; part of the theory screen, not a registered run).

Rung 9a's model (sigma = 25, bar kappa + 25) with one change: in rung 3's turn game a donor acts toward its partner
only if the partner's store at the start of the step (stores change only after the turns) is below a need line nu.
Otherwise the turn has no act for that pair: no decision, no random draw, no record written, no payoff. The rules
are unchanged (TFT/GTFT read the partner's last act toward me when I was in need; WSLS its cycle value), b = 1.5,
c = 0.5 kept. Seeds 90001-90004 (outside every registered range); 50,000 steps; arms test and shuffled at nu = 50
and nu = 75, plus the unconditional start (100% ALLC) at nu = 50 (batch 1; output pilot_need_output.txt), then test
and shuffled at nu = 50 with partner persistence 0.99 and 0.999 (batch 2; pilot_need_output_batch2.txt).

Reported per run: final shares; the cooperation rate pooled over the last 1,000 steps (gives / donor acts) and in
the final history entry; donor acts per step; the share of individuals below nu and below 50 at the start of the
step; starvations per step.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9b_conserved_transfer.pilot_need
"""

from __future__ import annotations

import time
from multiprocessing import Pool

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    STRATEGY_NAMES,
)

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung9a_starvation import run as rung9a
from ..rung9a_starvation.model import (
    StarvationLumpyFoodFailedHelpAsyncModel,
    StarvationLumpyFoodShuffledFailedHelpAsyncModel,
)

SEEDS = (90001, 90002, 90003, 90004)
STEPS = 50_000
LAST = 1_000


class NeedMixin:
    def __init__(self, cfg):
        self.need_line = float(cfg.pop("need_line"))
        super().__init__(cfg)
        self.acts_total = 0
        self.gives_total = 0
        self.acts_last = 0
        self.gives_last = 0
        self.below_need_sum = 0.0
        self.below_50_sum = 0.0

    def _play_pair_games(self):
        # The prefixes of rungs 9a and 7b, then rung 3's loop with the need gate.
        self.gave_this_step[:] = False
        self.individual_steps += np.bincount(self.strategy, minlength=N_STRATEGIES)
        needy = self.store < self.need_line
        self.below_need_sum += float(needy.mean())
        self.below_50_sum += float(np.mean(self.store < 50.0))
        payoff = np.zeros(self.n_sites, dtype=float)
        gives = 0
        donor_acts = 0
        pairs = self._sample_interaction_pairs()
        first_member_first = self._draw_first_donor(len(pairs))
        for turn in range(self.turns_per_step):
            self._before_turn()
            acts = []
            for k, (i, j) in enumerate(pairs):
                donor, recipient = (i, j) if (turn % 2 == 0) == bool(first_member_first[k]) else (j, i)
                if not needy[recipient]:
                    continue
                act = self._choose_action(donor, recipient, self.last_action, self.last_payoff)
                acts.append((donor, recipient, act))
            for donor, recipient, act in acts:
                self.last_action[donor, recipient] = act
                if act == COOPERATE:
                    payoff[donor] -= self.cost
                    payoff[recipient] += self.benefit
                    gives += 1
                donor_acts += 1
            self._after_turn(acts)
        self.acts_total += donor_acts
        self.gives_total += gives
        if self.step_index >= STEPS - LAST:
            self.acts_last += donor_acts
            self.gives_last += gives
        return payoff, gives / max(1, donor_acts)


class NeedTest(NeedMixin, StarvationLumpyFoodFailedHelpAsyncModel):
    pass


class NeedShuffled(NeedMixin, StarvationLumpyFoodShuffledFailedHelpAsyncModel):
    pass


def run(task):
    arm, nu, seed, persistence = task
    started = time.time()
    cfg = rung9a.model_config(arm, seed, STEPS)
    cfg["need_line"] = nu
    if persistence is not None:
        cfg["partner_persistence_probability"] = persistence
    model = (NeedShuffled if arm == "shuffled" else NeedTest)(cfg)
    for _ in range(STEPS):
        model.step()
    final = model.history[-1]
    shares = np.bincount(model.strategy, minlength=N_STRATEGIES) / model.n_sites
    return {
        "arm": arm, "nu": nu, "seed": seed, "persistence": cfg["partner_persistence_probability"],
        "shares": dict(zip(STRATEGY_NAMES, shares.round(3).tolist())),
        "coop_final_entry": round(float(final["mean_cooperation_rate"]), 3),
        "coop_last_1000": round(model.gives_last / model.acts_last, 3) if model.acts_last else None,
        "acts_per_step": round(model.acts_total / STEPS, 1),
        "acts_per_step_last": round(model.acts_last / LAST, 1),
        "below_nu": round(model.below_need_sum / STEPS, 4),
        "below_50": round(model.below_50_sum / STEPS, 4),
        "starved_per_step": round(int(model.starved_by_strategy.sum()) / STEPS, 3),
        "minutes": round((time.time() - started) / 60, 1),
    }


# Batch 1 (2026-12-04): persistence 0.9 (rung 9a's), nu = 50 and 75, plus the unconditional start at nu = 50.
BATCH_1 = ([(arm, nu, seed, None) for nu in (50.0, 75.0) for arm in ("test", "shuffled") for seed in SEEDS]
           + [("unconditional", 50.0, seed, None) for seed in SEEDS])
# Batch 2 (2026-12-04, after batch 1): longer partnerships at nu = 50.
BATCH_2 = [(arm, 50.0, seed, w) for w in (0.99, 0.999) for arm in ("test", "shuffled") for seed in SEEDS]
BATCH = BATCH_2


def main():
    tasks = BATCH
    with Pool(len(tasks)) as pool:
        for r in pool.imap_unordered(run, tasks):
            print(r, flush=True)


if __name__ == "__main__":
    main()
