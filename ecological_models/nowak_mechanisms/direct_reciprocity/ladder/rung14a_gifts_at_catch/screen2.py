#!/usr/bin/env python3
"""Rung 14a pilot screen, second attempt: a looser tie between a gift and a catch (stated in SCREEN_RUNG14A.md,
"Second attempt", before the run; unregistered).

Variants (a gate on each donor turn; a closed gate means no act: no decision, no draw, no record, no payoff):
- ("window", K): the donor caught a prey in one of the last K food phases (K = 1 is the first attempt);
- ("store", L): the donor's store at the start of the step is at least L.
Gift size x1 (cost c, worth b). Built on `screen.py` (`CatchGateMixin`), with its own copy of the loop.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung14a_gifts_at_catch.screen2
(`check` as the only argument runs the equivalence checks alone; `report` rebuilds the text).
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    STRATEGY_NAMES,
)

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung13d_prey_grass import run as r13d
from . import screen as s1

SEEDS = (17990, 17991, 17992)
STEPS = 50_000
VARIANTS = (("window", 3), ("window", 7), ("store", 50))   # in the order of the rule: tightest tie first
ARMS = r13d.ARMS
HERE = Path(__file__).resolve().parent
OUT = HERE / "screen2_output.jsonl"
TXT = HERE / "screen2_output.txt"


class LooseGateMixin(s1.CatchGateMixin):
    def __init__(self, cfg):
        self.gate_kind = cfg.pop("gate_kind")
        self.gate_value = cfg.pop("gate_value")
        if self.gate_kind not in ("window", "store"):
            raise ValueError("unknown gate")
        cfg["gift_scale"] = 1
        super().__init__(cfg)
        self.last_catch: dict[int, int] = {}   # uid -> step index of its latest catch
        self.late_open = 0

    def _draw_food(self):
        food = super()._draw_food()            # GateMixin sets caught_uids for this step's food phase
        for u in self.caught_uids:
            self.last_catch[u] = self.step_index
        if self.step_index % 500 == 0:         # forget the dead
            alive = set(self.uid.tolist())
            self.last_catch = {u: t for u, t in self.last_catch.items() if u in alive}
        return food

    def _eligible(self, store):
        if not self.gate_on:
            return np.ones(self.n_sites, dtype=bool)
        if self.gate_kind == "store":
            return store >= self.gate_value
        # games of step t come before its food phase: the latest food phase is step t - 1
        t, k = self.step_index, int(self.gate_value)
        return np.fromiter((t - self.last_catch.get(int(u), -10**9) <= k for u in self.uid), dtype=bool,
                           count=self.n_sites)

    def _play_pair_games(self):
        # As screen.py's loop, with the gate read from `_eligible`.
        self.step_acts = 0
        self.step_gives = 0
        self.gave_this_step[:] = False
        self.individual_steps += np.bincount(self.strategy, minlength=N_STRATEGIES)
        n = self.n_sites
        open_gate = self._eligible(self.store.copy())
        late = self.step_index >= self.late_start
        if late:
            self.late_individual_steps += n
            self.late_open += int(open_gate.sum())
        payoff = np.zeros(n, dtype=float)
        gives = 0
        donor_acts = 0
        pairs = self._sample_interaction_pairs()
        first_member_first = self._draw_first_donor(len(pairs))
        for turn in range(self.turns_per_step):
            self._before_turn()
            acts = []
            for k, (i, j) in enumerate(pairs):
                donor, recipient = (i, j) if (turn % 2 == 0) == bool(first_member_first[k]) else (j, i)
                if not open_gate[donor]:
                    continue
                act = self._choose_action(donor, recipient, self.last_action, self.last_payoff)
                acts.append((donor, recipient, act))
            for donor, recipient, act in acts:
                self.last_action[donor, recipient] = act
                if act == COOPERATE:
                    payoff[donor] -= self.gift
                    payoff[recipient] += self.recipient_gain
                    gives += 1
                donor_acts += 1
            self._after_turn(acts)
        if late:
            self.late_turns += donor_acts
        return payoff, gives / max(1, donor_acts)


CLASSES = {arm: type(f"LooseGate{r13d.ARM_CLASS[arm].__name__}", (LooseGateMixin, r13d.ARM_CLASS[arm]), {})
           for arm in ARMS}


def build(arm, seed, steps, kind, value):
    cfg = r13d.model_config(arm, seed, steps)
    cfg["gate_kind"], cfg["gate_value"] = kind, value
    return CLASSES[arm](cfg)


def _same(a, b) -> bool:
    return (np.array_equal(a.strategy, b.strategy) and np.array_equal(a.store, b.store)
            and np.array_equal(a.uid, b.uid) and np.array_equal(a.prey_cell, b.prey_cell)
            and np.array_equal(a.prey_store, b.prey_store) and np.array_equal(a.grass, b.grass)
            and a.history == b.history and a.rng.random() == b.rng.random()
            and a.food_rng.random() == b.food_rng.random())


def check() -> None:
    """Window 1 is the first attempt's model; gate off is rung 13d's registered model."""
    for arm in ARMS:
        first = s1.build(arm, 17999, 300, 1)
        ref = r13d.ARM_CLASS[arm](r13d.model_config(arm, 17999, 300))
        w1 = build(arm, 17999, 300, "window", 1)
        off = build(arm, 17999, 300, "store", 50)
        off.gate_on = False
        for _ in range(300):
            for m in (first, ref, w1, off):
                m.step()
        if not _same(first, w1):
            raise RuntimeError(f"window 1 does not reproduce the first attempt in arm {arm}")
        if not _same(ref, off):
            raise RuntimeError(f"gate off does not reproduce rung 13d in arm {arm}")
    print("check: window 1 reproduces the first attempt and gate off reproduces rung 13d (300 steps, four arms)",
          flush=True)


def run(task):
    kind, value, arm, seed = task
    t0 = time.time()
    model = build(arm, seed, STEPS, kind, value)
    for _ in range(STEPS):
        model.step()
        if model.extinct_step is not None:
            break
    out = {"kind": kind, "value": value, "arm": arm, "seed": seed, "extinct_step": model.extinct_step,
           "seconds": round(time.time() - t0, 1)}
    if model.extinct_step is not None:
        out.update(e1=0, e2=0)
        return out
    final = model.history[-1]
    shares = {name: float(final[f"{name}_frequency"]) for name in STRATEGY_NAMES}
    coop = float(final["mean_cooperation_rate"])
    recip = float(final["reciprocal_strategy_frequency"])
    late = max(1, model.late_individual_steps)
    c = model.count_late
    steps_late = max(1, c["steps"])
    out.update(
        e1=int(coop >= 0.60 and recip >= 0.50 and shares["ALLD"] <= 0.25), e2=int(coop >= 0.60),
        final_cooperation=coop, reciprocal=recip, **shares,
        pooled_cooperation_last_1000=model.pooled_gives / max(1, model.pooled_acts),
        turns_per_individual_step_late=model.late_turns / late, gate_open_late=model.late_open / late,
        n_late=late / steps_late, prey_standing_late=c["standing"] / steps_late,
        prey_caught_late=c["caught"] / steps_late,
        fam_r_late=(model.fam_same_pair_steps_late / max(1, model.fam_pair_steps_late)
                    - model.fam_q_sum_pair_steps_late / max(1, model.fam_pair_steps_late))
        if hasattr(model, "fam_same_pair_steps_late") else None)
    return out


def summary(rows) -> str:
    name = lambda k, v: f"{'W' if k == 'window' else 'S'}{v}"  # noqa: E731
    L = [f"Rung 14a pilot screen, second attempt; {STEPS:,} steps; seeds {SEEDS}; variants "
         f"{[name(*v) for v in VARIANTS]}", ""]
    for r in sorted(rows, key=lambda r: (VARIANTS.index((r["kind"], r["value"])), ARMS.index(r["arm"]), r["seed"])):
        tag = f"{name(r['kind'], r['value']):4s} {r['arm']:14s} {r['seed']}"
        if r["extinct_step"] is not None:
            L.append(f"{tag} predators died out at step {r['extinct_step']}")
            continue
        L.append(f"{tag} E1 {r['e1']} E2 {r['e2']} coop {r['final_cooperation']:.3f} ALLD {r['ALLD']:.3f} recip "
                 f"{r['reciprocal']:.3f} ALLC {r['ALLC']:.3f} coop last 1,000 {r['pooled_cooperation_last_1000']:.3f} "
                 f"N {r['n_late']:.0f} prey {r['prey_standing_late']:.0f} caught {r['prey_caught_late']:.1f} gate open "
                 f"{r['gate_open_late']:.3f} donor turns per individual-step {r['turns_per_individual_step_late']:.3f}"
                 + (f" fam r {r['fam_r_late']:.3f}" if r.get("fam_r_late") is not None else ""))
    L.append("")
    held = []
    for kind, value in VARIANTS:
        ok = True
        for arm in ARMS:
            rs = [r for r in rows if (r["kind"], r["value"]) == (kind, value) and r["arm"] == arm]
            e1, e2 = sum(r["e1"] for r in rs), sum(r["e2"] for r in rs)
            ok = ok and len(rs) == len(SEEDS) and (e1 == len(SEEDS) if arm.endswith("test") else e1 == 0 and e2 == 0)
            L.append(f"{name(kind, value):4s} {arm:14s}: E1 {e1}/{len(rs)} E2 {e2}/{len(rs)}")
        L.append(f"  -> {name(kind, value)}: {'pattern held in 3/3 of every arm' if ok else 'pattern not held'}")
        if ok:
            held.append(name(kind, value))
    complete = sorted((r["kind"], r["value"], r["arm"], r["seed"]) for r in rows) == sorted(
        (k, v, a, x) for k, v in VARIANTS for a in ARMS for x in SEEDS)
    L += ["", ("Incomplete set of runs: no verdict" if not complete else
               f"Rule: GO, register {held[0]} (held: {held})" if held else
               "Rule: STOP, no variant held the pattern (rung 14a: two attempts, hard stop)")]
    return "\n".join(L) + "\n"


def main() -> None:
    check()
    tasks = [(k, v, arm, seed) for k, v in VARIANTS for arm in ARMS for seed in SEEDS]
    OUT.write_text("")
    with Pool(16) as pool:
        for row in pool.imap_unordered(run, tasks):
            with OUT.open("a") as f:
                f.write(json.dumps(row) + "\n")
    txt = summary([json.loads(line) for line in OUT.read_text().splitlines()])
    TXT.write_text(txt)
    print(txt)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        check()
    elif len(sys.argv) > 1 and sys.argv[1] == "report":
        print(summary([json.loads(line) for line in OUT.read_text().splitlines()]))
    else:
        main()
