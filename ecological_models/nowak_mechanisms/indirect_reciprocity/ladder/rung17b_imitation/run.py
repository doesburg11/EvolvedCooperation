"""Registered rung-17b run (rung17b_imitation/PREREGISTRATION.md): rung 17a2's runner with this rung's model, start
(ALLC, DISC, ALLD) = (0, 0.02, 0.98), conditions p0 (test, imit_p 0) and p02 (test and shuffled, imit_p 0.2), seeds
5700-5799 (p0 and p02 test arms paired by seed), two appended audit columns (imitation attempts, copies; 82 columns),
validated (0 <= copies <= attempts <= next n, zero for p0 and on the extinct and inactive rows), and the verdict an
exact one-sided McNemar test on discriminator takeover (late-window mean g >= 0.8 and discriminator share >= 0.8)
with the shuffled gate (p02 shuffled takeovers <= 20). Rung 17a2's docstring follows.

Registered rung-17a2 run (rung17a2_random_placement/PREREGISTRATION.md): rung 17a's runner with this rung's model
and RAND_PLACE = True (offspring placed in a random order), seeds 5600-5699, CPU limits 200 / 320; otherwise rung 17a.

Registered rung-17a run (rung17a_evolving_help/PREREGISTRATION.md): a copy of rung 16a's runner with this rung's
model and GENES = True, SIGMA = 0.05 (heritable help probabilities g, b; labels are founder lineages, never mutated),
seeds 5500-5599, CPU limits 200 / 320. Endpoints: mean g among the living in state 1,000 and its mean over states
3,001-4,000, recomputed from the saved float gene states (gens + 1 x 6, NaN from an extinct state). Eight appended
integer audit columns (ghist: mutants, mutation-eligible births, consultations, refusals, unable by former-ALLD donors,
intended helps, helps, execution failures incl. unable; 80 columns). Per transition: helps + execution failures +
refusals = encounters; the window gene summaries and final deciles are recomputed from the saved gene states and
final genes. Validation on the genes branch: label mutation columns zero; mutants <= eligible births =
births on remapped transitions, 0 at the terminal one; encounters = intended helps + refusals = helps + execution
failures + refusals; consultations and refusals equal their counters; unable per lineage <= its completed turns, total
unable <= execution failures and <= intended helps; fixed-label counters (ALLC intentions, DISC turns, consultation
splits, refusal observations) are 0; gene states finite and in [0, 1] on live states, NaN after extinction, the four
class shares summing to 1, row 0 the start. Label-based summaries are founder-lineage summaries.
Rung 16a's docstring follows.
Registered rung-16a run (rung16_prey_catches/PREREGISTRATION.md): a copy of rung 15's runner with this rung's
model and CATCH = 8 (250 catches of 8 units per step, at most one per cell), seeds 5400-5499, CPU limits 200 / 320.
Audit unchanged (72 columns). Every per-cell food cap of 4 in the validator is CELLCAP = CATCH = 8 (located-food rules
and the destination-food rule); lost, stock, strategy food and destination food are checked to be multiples of 8.
FCAP = 4 is kept: it selects located food (and caps rung 15's branch). Rung 15's docstring follows.
Registered rung-15 run (rung15_energy_death/PREREGISTRATION.md): a copy of rung 14's runner with this rung's model
and PDEATH = 0.1 (no survivor target: each non-starved individual survives with probability 0.9), seeds 5300-5399, CPU
limits 200 / 320. Audit unchanged (72 columns); the free-space target column holds U (non-starved count). Validation:
rung 14's half-population rules replaced by check_survival (target column = n - starved; survivors per block <=
non-starved). Summaries add turnover, background and starvation deaths, majority starvation computed directly.
Rung 14's docstring follows.
Registered rung-14 run (rung14_foraging/PREREGISTRATION.md): a copy of rung 13's runner with this rung's model
and FORAGE = True (each individual steps to an empty neighbouring cell with the most food, ties at random), seeds
5200-5299, CPU limits 200 / 320. One appended audit column (fghist: total stock at the cells moved to; 72 columns),
validated by check_forage_column: <= 4 x moves, <= the standing stock after eating, 0 without moves; saved total
matches. Rung 13's docstring follows.
Registered rung-13 run (rung13_food_sharing/PREREGISTRATION.md): a copy of rung 12's runner with this rung's model
and SHARE = True (eat first; help moves c/k from the donor's store to the recipient as b/k; an intending donor with
store < c/k cannot help, observed as a failed help), seeds 5100-5199, CPU limits 200 / 320. Two appended audit
columns (unhist: unable helps by ALLC, DISC donors; 71 columns), validated: unable ALLC <= k x ALLC count - ALLC skips
and unable DISC <= k x DISC count - DISC skips per generation; summed unable <= execution failures, unable ALLC <=
allc_intends, unable DISC <= disc_turns - intent_refusals (whole run and generation 1); inactive rows zero. Rung 12's
docstring follows.
Registered rung-12 run (rung12_located_food/PREREGISTRATION.md): a copy of rung 11's runner with this rung's model
and FCAP = 4 (food falls on random cells, stock per cell capped at 4, the occupant eats its cell's stock), seeds
5000-5099, CPU limits 200 / 320. Three appended audit columns (fohist: lost, eaten, stock after eating; 69 columns),
validated on active rows with n(g) before the transition: 0 <= lost <= F; eaten <= min(4 n(g), F + previous stock);
food per strategy sums to eaten, each <= 4 x that strategy's count; stock <= 4 (K - n(g)) and = previous + F - lost -
eaten; inactive rows zero. Rung 11's docstring follows.
Registered rung-11 run (rung11_local_observation/PREREGISTRATION.md): a copy of rung 10's runner with this rung's
model and RO = 1 (only the occupants of the donor's 8 neighbouring cells, other than the recipient, can observe),
seeds 4900-4999, CPU limits 200 / 320. Two appended audit columns (obshist: candidate observers, observations; 66
columns), validated: run records ro = 1; observations <= candidates <= 7 x encounters per generation; candidates in
generation 1 = 7 x encounters (full starting grid); summed observations = the observations counter, first row = the
generation-1 counter; observation bounds from the candidates. moves_per_individual divides by the post-transition
population (column 55; rung 10's runner used column 54 by mistake). Rung 10's docstring follows.
Registered rung-10 run (rung10_movement/PREREGISTRATION.md): a copy of rung 9's runner with this rung's model
(movement on a 50 x 40 wrap-around grid, encounters with the 8 neighbouring cells, births next to the parent, a
random-walk step each generation), seeds 4800-4899, CPU limits 200 / 320. Seven appended audit columns (sphist:
skipped turns by ALLC, DISC, ALLD donors; placement tiers 1, 2, 3; moves; 64 columns); validation with skipped turns
(encounters + skips = k x n(g); exposures = k x count - skips; observation bounds from actual encounters; placement
tiers sum to the births and moves <= n on remapped transitions, both 0 at an extinct one). Assortment every 50
generations is stored per run and reported. Rung 9's docstring follows.
Registered rung-9 run (rung10_free_space/PREREGISTRATION.md): a copy of rung 8's runner with this rung's model
(births only into free space, paid for by energy: KAPPA = 4, capacity N = 2,000, no unfunded births, extinction
below 3), seeds 4700-4799, CPU limits 200 / 320. Trajectories store (ALLD, ALLC, n) per state; endpoints are the
cooperator share among the living; an extinct run fails both endpoints. Ten appended audit columns (fshist: n, T, S,
V, sum B, births, pre-cleanup next ALLD, ALLC, n, empty slots; 57 columns) and population-dependent validation
(encounters k x n(g), exposures from the recorded n, births = min(K - S, sum B), inactive rows after extinction all
zero). Rung 8's docstring follows.
Registered rung-8 run (rung8_starvation/PREREGISTRATION.md): a copy of rung 7's runner with this rung's model
(starvation: individuals with energy below THETA = 1 cannot survive; survivors random among the rest; births fill the
remaining places), seeds 4600-4699, CPU limits 200 / 320, four appended audit columns (starved ALLC, DISC, ALLD and
unfunded births with a starved parent; 47 columns), validated (offspring + survivors = N, survivors <= N / 2 and <=
each strategy's non-starved count, starved <= counts, starved-parent unfunded <= unfunded), and starvation
summaries. Rung 7's docstring follows.
Registered rung-7 run (rung7_food/PREREGISTRATION.md): a copy of rung 6d2's runner with this rung's model (food
from the environment, F = 2,000 units per generation, f = 1), seeds 4500-4599, CPU limits 200 / 320, three appended
audit columns (food units per strategy: ALLC, DISC, ALLD; 43 columns) validated to be non-negative and to sum to F
in every generation, and mean food per strategy reported. Rung 6d2's docstring follows.
Registered rung-6d2 run (rung6d2_birth_cost/PREREGISTRATION.md): a copy of rung 6d1's runner with this rung's
model (births need energy, KAPPA = 1), 100 + 100 runs, seeds 4400-4499, CPU limits 200 / 320, and the funded /
unfunded / barred counts appended to the audit (columns 31-39: rows funded, unfunded, barred x ALLC, DISC, ALLD) and
validated. Rung 6d1's docstring follows.
Registered rung-6d1 run (rung6d1_parents/PREREGISTRATION.md): a copy of rung 6c's runner with this rung's model
(parents drawn individually), a small regression check (20 + 20 runs, seeds 4300-4319, met at 16/20 and 4/20), CPU
limits 40 / 64, and the births histogram appended to the audit (columns 13-30: strategies ALLC, DISC, ALLD x bins 0,
1, 2, 3, 4+, max) and validated. Rung 6c's docstring follows.
Registered rung-6c run (rung6c_energy/PREREGISTRATION.md): a copy of rung 6b's runner with this rung's model
(energy store, LAM = 0.5), N = 2,000, seeds 4200-4299, launch gate 200 and watcher 320 CPU-hours, and the signed
energy sums per strategy (validated as finite, reported as means over individual-generations). Rung 6b's docstring
follows.
Registered rung-6b run (rung6b_memory/PREREGISTRATION.md): a copy of rung 6a's runner with this rung's model and
survivor memory on (MEMORY), seeds 3800-3899, a launch gate of 50 projected CPU-hours and a watcher limit of 80, and
validation of the carried-view counters. Rung 6a's docstring follows.
Registered rung-6a run (rung6a_overlap/PREREGISTRATION.md): a copy of rung 5c's runner with this rung's model
(overlapping generations, R_REP = 0.5), empathy fixed at 0.75, seeds 3700-3799, 4,000 generations with endpoints at
generation 1,000 and over generations 3,001-4,000 (equal births). Rung 5c's step selection is removed.

Rung 5c's docstring follows.
Registered rung-5c run (rung5c_partial_empathy/PREREGISTRATION.md): a copy of rung 5b′'s runner with this rung's
model (partial empathy, probability P_EMP per observation). STEP selects C1 (p 0.5, seeds 3500-3599) or C2 (seeds
3600-3699; p 0.25 if C1 is MET, 0.75 if C1 is a valid NOT MET, derived at launch from C1's re-validated saved runs).
Each step has its own data folder and attempt marker; every row records step and p and validation checks them.

Rung 5b′'s docstring follows.
Registered rung-5b run (rung5b_empathy/PREREGISTRATION.md): a copy of rung 5a's runner with this rung's model
(empathetic judging), seeds 3400-3499, the main condition only (200 runs) and the reported summaries.

Rung 5a's docstring follows (its 600-run counts read 200 here).
Registered rung-5a run (README.md, "Rung 5a: private assessment, on rung 4b's base") and verdict.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung10_free_space.run

Steps (parameters are constants here, per AGENTS.md):
  1. benchmark: the fixed performance case outside the registered runs (main start, test arm, seed 9999, 100
     generations) in process CPU time; only the time is kept. Launch only if it projects the 600 runs to <= 40 CPU-h.
  2. the 600 registered runs over WORKERS processes, each writing a heartbeat (generation, CPU seconds) every 100
     generations. The runner stops the stage (no verdict) if a run raises, if a started run writes no heartbeat for
     15 minutes, or if the stage passes 40 CPU-hours. A run that loses cooperation is a result and runs to the end.
  3. validation of all 600 runs and the verdict: met if >= 80/100 test runs meet both endpoints and the shuffled arm
     meets each endpoint in <= 20/100; any stored-view check mismatch in any run, or a sanity violation in a test
     arm, makes the result invalid.
One attempt: an attempt marker is claimed before step 2.
"""

from __future__ import annotations

import csv
import json
import math
import os
import subprocess
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import numpy as np
from scipy.stats import binom

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
N, K, GENS = 2000, 10, 4000
B_, C_, S_ = 3.0, 1.0, 0.1
Q, O, E, A = 0.8, 0.5, 0.1, 0.02
STEP = "17b"
SEEDS = tuple(range(5700, 5800))
GENES = True                                    # evolving help probabilities (pre-registration)
SIGMA = 0.05                                    # mutation step (pre-registration)
RAND_PLACE = True                               # rung 17a2: offspring placed in a random order
KAPPA = 4.0
FOOD_F = 1.0
FOOD = 2000                                     # F = f x N units per generation
STARVE = True
THETA = 1.0
FREE_SPACE = True
SPACE = True
GRID = (50, 40)
RADIUS = 1
PDEATH = 0.1                                    # background death per step (pre-registration)
FORAGE = True                                   # foraging movement (pre-registration)
SHARE = True                                    # help paid from the store (pre-registration)
CATCH = 8                                       # catch size (pre-registration)
CELLCAP = CATCH                                 # per-cell food cap in the catch branch
FCAP = 4                                        # food stock cap per cell (pre-registration)
RO = 1                                          # observation radius (pre-registration)
MEMORY = True
LAM = 0.5
LAUNCH_MAX_CPU_H = 200.0
P_EMP = 0.75
R_REP = 0.5
DATA = HERE / "data"
G_END, WIN = 1000, (3001, 4000)
ENDPOINT, T_MIN, SH_MAX = 0.8, 80, 20
WORKERS = 28
BUDGET_CPU_H, STALL_S, BENCH_SEED, BENCH_GENS = 320.0, 900.0, 9999, 100   # watcher limit (pre-registration)
POLL_S = 60.0
ARMS = {"test": 0, "shuffled": 1, "image": 2}
START = (0.0, 0.02, 0.98)                       # rung 17b: 2% discriminators, rest defectors
CONDITIONS = {  # name: (mu, start (ALLC, DISC, ALLD), arms)
    "p0": (0.001, START, ("test",)),
    "p02": (0.001, START, ("test", "shuffled")),
}
IMIT = {"p0": 0.0, "p02": 0.2}                  # imitation probability per condition (pre-registration)
ALPHA = 0.05                                    # one-sided exact McNemar


def git_state():
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", str(HERE.parent.relative_to(ROOT))],
                           capture_output=True, text=True).stdout.strip()
    return commit, dirty == ""


def jobs():
    return [(c, arm, s) for c, (_, _, arms) in CONDITIONS.items() for arm in arms for s in SEEDS]


def endpoints(counts):
    """Cooperator share among the living per state (nan when extinct); endpoint values None if undefined."""
    n = counts[:, 2].astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        coop = np.where(n > 0, (n - counts[:, 0]) / np.where(n > 0, n, 1.0), np.nan)
    g = coop[G_END]
    w = coop[WIN[0]:WIN[1] + 1]
    return (None if np.isnan(g) else float(g)), (None if np.isnan(w).any() else float(w.mean())), coop


def gene_endpoints(gs):
    """Mean g per state (nan when extinct); endpoint values None if undefined (rung 17a)."""
    g_ = np.asarray(gs, float)[:, 0]
    g = g_[G_END]
    w = g_[WIN[0]:WIN[1] + 1]
    return (None if np.isnan(g) else float(g)), (None if np.isnan(w).any() else float(w.mean())), g_


def gene_summ(gs, Gf, Bf):
    """Gene summaries: late-window means of the gene-state columns, final deciles of g and b."""
    gs = np.asarray(gs, float)
    w = gs[WIN[0]:WIN[1] + 1]
    ok = not np.isnan(w).any()
    names = ("mean_g", "mean_b", "share_disc", "share_uncond", "share_defect", "share_other")
    out = {f"win_{nm}": (float(w[:, u].mean()) if ok else None) for u, nm in enumerate(names)}
    q = np.linspace(0.1, 0.9, 9)
    out["final_g_deciles"] = [float(v) for v in np.quantile(Gf, q)] if len(Gf) else None
    out["final_b_deciles"] = [float(v) for v in np.quantile(Bf, q)] if len(Bf) else None
    out["final_mean_b"] = None if np.isnan(gs[-1, 1]) else float(gs[-1, 1])       # rung 17a2 forecast
    return out


def share(x, n):
    """Mean share of x among the living over the given states (None if any state is empty)."""
    n = np.asarray(n, float)
    return None if (n <= 0).any() else float((np.asarray(x) / n).mean())


def summ_traj(cnt):
    """Strategy and population summaries of a (gens + 1, 3) trajectory (shares among the living)."""
    cnt = np.asarray(cnt).astype(np.int64)
    n = cnt[:, 2]
    w = slice(WIN[0], WIN[1] + 1)
    last = cnt[-1]
    alive = n > 0
    return {"final_n": int(last[2]),
            "final_alld": float(last[0] / last[2]) if last[2] else None,
            "final_allc": float(last[1] / last[2]) if last[2] else None,
            "final_disc": float((last[2] - last[0] - last[1]) / last[2]) if last[2] else None,
            "win_alld": share(cnt[w, 0], n[w]), "win_allc": share(cnt[w, 1], n[w]),
            "max_alld": float((cnt[alive, 0] / n[alive]).max()),
            "win_mean_n": float(n[w].mean()), "min_n": int(n.min()), "mean_n": float(n[1:].mean())}


def _hb_path(job):
    c, arm, seed = job
    return DATA / "heartbeats" / f"{c}_{arm}_{seed}.hb"


def _key(job):
    return f"{job[0]}_{job[1]}_{job[2]}"


def run_one(job):
    hb = _hb_path(job)
    c0 = time.process_time()

    def heartbeat(g):
        tmp = hb.with_suffix(".tmp")
        tmp.write_text(f"{g} {time.process_time() - c0:.1f}\n")
        os.replace(tmp, hb)

    heartbeat(0)                                    # first thing: the run is visible to the watcher at once
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import model
    c, arm, seed = job
    mu, start, _ = CONDITIONS[c]
    counts, audit, st, g1, esum, bhist, fhist, fdhist, svhist, fshist, ext, sphist, asshist, obshist, fohist, unhist, fghist, genestate, ghist, Gf, Bf, imhist = model.run(
        Q, O, E, A, mu, start, ARMS[arm], seed, gens=GENS, n=N, k=K, b=B_, c=C_, s=S_, heartbeat=heartbeat, pe=P_EMP,
        r=R_REP, memory=MEMORY, lam=LAM, kappa=KAPPA, food=FOOD, starve=STARVE, theta=THETA, free_space=FREE_SPACE,
        space=SPACE, grid=GRID, ro=RO, fcap=FCAP, share=SHARE, forage=FORAGE, pdeath=PDEATH, catch=CATCH,
        genes=GENES, sigma=SIGMA, rand_place=RAND_PLACE, imit_p=IMIT[c])
    g500, win, coop = gene_endpoints(genestate)
    below = np.nonzero(coop < 0.5)[0]
    mutants = ghist[:, 0]
    nn = counts[:, 2]
    states = (np.arange(len(asshist)) + 1) * model.ASS_EVERY
    inwin = (states >= WIN[0]) & (states <= WIN[1])
    mnan = lambda v: None if np.isnan(v).all() else float(np.nanmean(v))
    row = {"imit_p": IMIT[c], "imit_attempts": int(imhist[:, 0].sum()), "imit_copies": int(imhist[:, 1].sum()),
           "takeover": bool(takeover(genestate)),
           "takeover_1000": takeover_at(genestate, G_END), "first_state_g08": first_state_g08(genestate), "genes": GENES, "sigma": SIGMA, "rand_place": RAND_PLACE, "births_eligible_total": int(ghist[:, 1].sum()),
           "unable_alld_total": int(ghist[:, 4].sum()), **gene_summ(genestate, Gf, Bf), "catch": CATCH, "pdeath": PDEATH, "forage": FORAGE, "forage_food_total": int(fghist[:, 0].sum()), "share": SHARE, "unable_allc_total": int(unhist[:, 0].sum()), "unable_disc_total": int(unhist[:, 1].sum()), "fcap": FCAP, "food_lost_total": int(fohist[:, 0].sum()), "ro": RO, "obs_candidates_total": int(obshist[:, 0].sum()), "space": SPACE, "grid_w": GRID[0], "grid_h": GRID[1], "radius": RADIUS,
           "skips_total": int(sphist[:, :3].sum()), "moves_total": int(sphist[:, 6].sum()),
           "assort_coop_win": mnan(asshist[inwin, 0]), "assort_def_win": mnan(asshist[inwin, 1]),
           "isolates_win": mnan(asshist[inwin, 2]), "free_space": FREE_SPACE, "extinct_at": int(ext), "condition": c, "arm": arm, "seed": seed, "step": STEP, "p": P_EMP, "r": R_REP, "memory": MEMORY, "lam": LAM, "kappa": KAPPA, "food_f": FOOD_F, "food": FOOD, "starve": STARVE, "theta": THETA, "q": Q, "o": O, "e": E, "a": A, "mu": mu,
           "n": N, "k": K, "b": B_, "c": C_, "s": S_,
           "start_allc": start[0], "start_disc": start[1], "start_alld": start[2], "gens": len(counts) - 1,
           "coop_g500": g500, "coop_window": win,
           **summ_traj(counts), "first_below_05": int(below[0]) if len(below) else -1,
           "mutants_total": int(mutants.sum()), "births_total": int(audit[:, :3].sum()), "mutants_max_gen": int(mutants.max()),
           "cpu_s": time.process_time() - c0}
    for i, t in enumerate(("allc", "disc", "alld")):
        row["energy_sum_" + t] = float(esum[i])
    for i, f in enumerate(model.STATS):
        row[f] = float(st[i] + g1[i])
        row["g1_" + f] = float(g1[i])
    # saved at once, so that a stopped stage keeps its completed runs
    part = DATA / "runs" / f"{_key(job)}.npz"
    tmp = part.with_name(part.stem + ".partial.npz")
    audit = np.concatenate([audit, bhist.reshape(len(audit), 18), fhist.reshape(len(audit), 9), fdhist, svhist, fshist,
                            sphist, obshist, fohist, unhist, fghist, ghist, imhist], axis=1)
    np.savez_compressed(tmp, row=json.dumps(row), counts=counts.astype(np.int16), audit=audit.astype(np.int32),
                        assort=asshist, genestate=genestate, final_g=Gf, final_b=Bf)
    os.replace(tmp, part)
    return row, counts.astype(np.int16), audit.astype(np.int32), genestate, Gf, Bf


def check_unable(key, r, un_c, un_d, un_a, pv_c, pv_d, pv_a, sk_c, sk_d, sk_a, intended):
    """Rung 17a's unable-help rules (every donor may intend): per founder lineage unable <= completed turns; totals
    match the row; total unable <= execution failures and <= intended helps (run and generation 1)."""
    if (un_c > K * pv_c - sk_c).any() or (un_d > K * pv_d - sk_d).any() or (un_a > K * pv_a - sk_a).any():
        raise ValueError(f"{key}: unable helps exceed a lineage's completed turns")
    if r.get("unable_allc_total") != int(un_c.sum()) or r.get("unable_disc_total") != int(un_d.sum()) or \
            r.get("unable_alld_total") != int(un_a.sum()):
        raise ValueError(f"{key}: unable totals do not match the audit")
    tot = un_c + un_d + un_a
    if (tot > intended).any():
        raise ValueError(f"{key}: unable helps above intended helps")
    for pre, u_ in (("", int(tot.sum())), ("g1_", int(tot[0]))):
        if u_ > r[pre + "exec_fail"]:
            raise ValueError(f"{key}: {pre}unable helps above execution failures")


def check_genes_audit(key, r, gs, gh, births, n_act, term, enc, cons_run, ref_run, cons_g1, ref_g1):
    """Rung 17a's gene rules (PREREGISTRATION.md, data contract); raises ValueError on a failure."""
    gs = np.asarray(gs)
    if gs.shape != (GENS + 1, 6) or not np.issubdtype(gs.dtype, np.floating):
        raise ValueError(f"{key}: gene states shape or type")
    last = n_act if term else GENS                       # last live state index
    live = gs[:last + 1] if not term else gs[:n_act]
    if np.isnan(live).any() or (live < 0).any() or (live > 1).any() or \
            (np.abs(live[:, 2:].sum(1) - 1.0) > 1e-9).any():
        raise ValueError(f"{key}: gene states not finite in [0, 1] or class shares not summing to 1")
    if term and not np.isnan(gs[n_act:]).all():
        raise ValueError(f"{key}: gene states after extinction are not NaN")
    mu_, start, _ = CONDITIONS[r["condition"]]
    na0, nc0 = round(start[2] * N), round(start[0] * N)
    row0 = [(N - na0) / N, nc0 / N, (N - na0 - nc0) / N, nc0 / N, na0 / N, 0.0]
    if not np.allclose(gs[0], row0, rtol=0, atol=1e-12):
        raise ValueError(f"{key}: gene state 0 is not the start")
    mut, elig, cons, ref, una, intd, hlp, efl = gh.T
    body = slice(0, n_act - 1) if term else slice(0, n_act)
    if (mut > elig).any() or not np.array_equal(elig[body], births[body]) or (term and (elig[-1] or mut[-1])):
        raise ValueError(f"{key}: mutants / mutation-eligible births inconsistent")
    if not np.array_equal(intd + ref, enc) or (cons > enc).any():
        raise ValueError(f"{key}: intended helps + refusals differ from encounters, or consultations above them")
    if not np.array_equal(hlp + efl + ref, enc) or (hlp + efl != intd).any():
        raise ValueError(f"{key}: helps + execution failures + refusals differ from encounters (per transition)")
    if int(hlp.sum()) != r["helps"] or int(efl.sum()) != r["exec_fail"] or int(hlp[0]) != r["g1_helps"] or \
            int(efl[0]) != r["g1_exec_fail"]:
        raise ValueError(f"{key}: help / failure columns do not match the counters")
    if int(cons.sum()) != cons_run or int(ref.sum()) != ref_run or int(cons[0]) != cons_g1 or int(ref[0]) != ref_g1:
        raise ValueError(f"{key}: consultation / refusal columns do not match the counters")
    if r["mutants_total"] != int(mut.sum()) or r["mutants_max_gen"] != int(mut.max()) or \
            r["births_eligible_total"] != int(elig.sum()):
        raise ValueError(f"{key}: gene mutant summaries do not match the audit")


def check_located_food(key, f_lost, f_eat, f_stock, fd, pv_n, pv_c, pv_d, pv_a):
    """Rung 12's located-food rules (moved into a function in rung 15 so each clause can be tested; unchanged)."""
    prev_stock = np.concatenate([[0], f_stock[:-1]])             # P = 0 on the first transition
    if not ((f_lost <= FOOD).all() and (f_eat <= np.minimum(CELLCAP * pv_n, FOOD + prev_stock)).all()
            and np.array_equal(fd.sum(1), f_eat)
            and (fd[:, 0] <= CELLCAP * pv_c).all() and (fd[:, 1] <= CELLCAP * pv_d).all()
            and (fd[:, 2] <= CELLCAP * pv_a).all()
            and (f_stock <= CELLCAP * (N - pv_n)).all()
            and np.array_equal(f_stock, prev_stock + FOOD - f_lost - f_eat)):
        raise ValueError(f"{key}: located food inconsistent (loss, eating, stock recurrence or bounds)")
    if (f_lost % CATCH).any() or (f_stock % CATCH).any() or (fd % CATCH).any():
        raise ValueError(f"{key}: food not in whole catches")


def check_survival(key, f_T, u_a, u_c, u_d, s_a, s_c, s_d):
    """Rung 15's survivor rules (replacing rung 14's floor(n / 2) target): the target column equals the non-starved
    count, and survivors per block do not exceed the block's non-starved count."""
    if not np.array_equal(f_T, u_a + u_c + u_d):
        raise ValueError(f"{key}: target column is not the non-starved count")
    if (s_a > u_a).any() or (s_c > u_c).any() or (s_d > u_d).any():
        raise ValueError(f"{key}: survivor accounting")


def check_forage_column(key, r, fg_, mv, f_stock):
    """Rung 14's destination-food rules (PREREGISTRATION.md, runner's validator); raises ValueError on a failure."""
    if (fg_ > CELLCAP * mv).any() or (fg_ % CATCH).any():
        raise ValueError(f"{key}: destination food above 8 x moves or not whole catches")
    if (fg_ > f_stock).any():
        raise ValueError(f"{key}: destination food above the standing stock")
    if ((mv == 0) & (fg_ != 0)).any():
        raise ValueError(f"{key}: destination food without moves")
    if r.get("forage_food_total") != int(fg_.sum()):
        raise ValueError(f"{key}: destination food total does not match the audit")


def takeover(gs):
    """Discriminator takeover (pre-registration): over states WIN, the equal-weight average of the per-state mean g
    is >= 0.8 and that of the per-state discriminator share is >= 0.8; a NaN (extinct) state in the window: no."""
    w = np.asarray(gs, float)[WIN[0]:WIN[1] + 1]
    if np.isnan(w[:, [0, 2]]).any():
        return False
    return bool(w[:, 0].mean() >= ENDPOINT - 1e-12 and w[:, 2].mean() >= ENDPOINT - 1e-12)


def takeover_at(gs, t):
    """Reported (not tested): mean g >= 0.8 and discriminator share >= 0.8 in state t; extinct: False."""
    v = np.asarray(gs, float)[t]
    return bool(not np.isnan(v[[0, 2]]).any() and v[0] >= ENDPOINT - 1e-12 and v[2] >= ENDPOINT - 1e-12)


def first_state_g08(gs):
    """Reported time to takeover: first state with mean g >= 0.8 (-1 if none)."""
    w = np.nonzero(np.asarray(gs, float)[:, 0] >= ENDPOINT - 1e-12)[0]
    return int(w[0]) if len(w) else -1


def check_imitation_audit(key, r, au, cnt, n_act, term):
    """Imitation columns 80 (attempts), 81 (copies): 0 <= copies <= attempts <= n of the next state on remapped
    transitions; zero on the extinct transition, the inactive rows and for imit_p 0; totals match the row."""
    im = au[:, 80:82]
    if (im < 0).any() or (im[:, 1] > im[:, 0]).any():
        raise ValueError(f"{key}: imitation copies exceed attempts")
    body = n_act - 1 if term else n_act                 # remapped transitions
    if (im[:body, 0] > cnt[1:body + 1, 2]).any():
        raise ValueError(f"{key}: imitation attempts exceed the population")
    if (im[body:] != 0).any():
        raise ValueError(f"{key}: imitation on the extinct transition or an inactive row")
    if IMIT[r["condition"]] == 0.0 and (im != 0).any():
        raise ValueError(f"{key}: imitation in a P = 0 run")
    if r.get("imit_attempts") != int(im[:, 0].sum()) or r.get("imit_copies") != int(im[:, 1].sum()):
        raise ValueError(f"{key}: imitation totals do not match the audit")


def mcnemar_one_sided(n_ba, n_ab):
    """P(X >= n_ba), X ~ Binomial(n_ba + n_ab, 0.5); 1.0 with no discordant pairs."""
    m = n_ba + n_ab
    return 1.0 if m == 0 else float(binom.sf(n_ba - 1, m, 0.5))


def validate(rows, counts, audits, genestates, finals=None):
    """Raise ValueError on any failure of the registered validity rules (all 200 runs)."""
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import model
    keys = [(r["condition"], r["arm"], r["seed"]) for r in rows]
    if len(keys) != len(set(keys)) or set(keys) != set(jobs()):
        raise ValueError("run set incomplete or duplicated")
    for r in rows:
        key = (r["condition"], r["arm"], r["seed"])
        mu, start, _ = CONDITIONS[r["condition"]]
        if r.get("step") != STEP or r.get("p") != P_EMP or r.get("r") != R_REP or r.get("memory") != MEMORY or \
                r.get("lam") != LAM or r.get("kappa") != KAPPA or r.get("food") != FOOD or r.get("starve") != STARVE \
                or r.get("theta") != THETA or r.get("food_f") != FOOD_F or r.get("free_space") != FREE_SPACE or \
                r.get("space") != SPACE or r.get("ro") != RO or r.get("fcap") != FCAP or r.get("share") != SHARE or r.get("forage") != FORAGE or r.get("pdeath") != PDEATH or r.get("catch") != CATCH or r.get("genes") != GENES or r.get("sigma") != SIGMA or r.get("rand_place") is not RAND_PLACE or r.get("imit_p") != IMIT[r["condition"]] or (r.get("grid_w"), r.get("grid_h"), r.get("radius")) != (*GRID, RADIUS) or \
                r["seed"] not in SEEDS or (r["n"], r["k"], r["b"], r["c"], r["s"]) != (N, K, B_, C_, S_) or \
                (r["q"], r["o"], r["e"], r["a"], r["mu"]) != (Q, O, E, A, mu) or \
                (r["start_allc"], r["start_disc"], r["start_alld"]) != start or r["gens"] != GENS:
            raise ValueError(f"{key}: frozen settings differ")
        raw = np.asarray(counts[key])
        if raw.shape != (GENS + 1, 3) or not np.issubdtype(raw.dtype, np.integer):
            raise ValueError(f"{key}: trajectory shape or type")
        cnt = raw.astype(np.int64)
        n_st = cnt[:, 2]
        if (cnt < 0).any() or (cnt[:, 0] + cnt[:, 1] > n_st).any() or (n_st > N).any() or \
                tuple(cnt[0]) != (round(start[2] * N), round(start[0] * N), N):
            raise ValueError(f"{key}: bad trajectory")
        au = np.asarray(audits[key])
        if au.shape != (GENS, 82) or not np.issubdtype(au.dtype, np.integer):
            raise ValueError(f"{key}: audit shape or type")
        au = au.astype(np.int64)
        if (au < 0).any():
            raise ValueError(f"{key}: negative audit entry")
        x = r["extinct_at"]
        live = np.nonzero(n_st == 0)[0]
        if x == -1:
            if (n_st < 3).any():
                raise ValueError(f"{key}: a state below 3 without an extinction marker")
            n_act = GENS
        else:
            if not (1 <= x <= GENS) or (n_st[:x] < 3).any() or (cnt[x:] != 0).any():
                raise ValueError(f"{key}: extinction marker inconsistent with the trajectory")
            n_act = x                                        # transitions 0 .. x-1 are active
            if (au[x:] != 0).any():
                raise ValueError(f"{key}: an inactive row after extinction is not zero")
        A_ = au[:n_act]
        check_imitation_audit(key, r, au, cnt, n_act, x != -1)
        if r.get("takeover") is not bool(takeover(genestates[key])):
            raise ValueError(f"{key}: takeover flag does not match the gene states")
        pv = cnt[:n_act]                                     # state before each active transition
        pv_a, pv_c, pv_n = pv[:, 0], pv[:, 1], pv[:, 2]
        pv_d = pv_n - pv_a - pv_c
        pre_c, pre_d, pre_a, m_c, m_d, m_a, c_d, d_c, a_c, enc, s_c, s_d, s_a = A_[:, :13].T
        bh = A_[:, 13:31].reshape(n_act, 3, 6)
        fh = A_[:, 31:40].reshape(n_act, 3, 3)
        fd = A_[:, 40:43]
        sv = A_[:, 43:47]
        f_n, f_T, f_S, f_V, f_B, f_br, p_a, p_c, p_n, f_empty = A_[:, 47:57].T
        sk_c, sk_d, sk_a, t1, t2, t3, mv = A_[:, 57:64].T
        ob_c, ob_o = A_[:, 64:66].T
        f_lost, f_eat, f_stock = A_[:, 66:69].T
        un_c, un_d = A_[:, 69:71].T
        fg_ = A_[:, 71]
        gh = A_[:, 72:80]
        if (au[:, 3:9] != 0).any():
            raise ValueError(f"{key}: label mutation columns not zero (labels are founder lineages)")
        for ti, (pop, off) in enumerate(((pv_c, pre_c), (pv_d, pre_d), (pv_a, pre_a))):
            h = bh[:, ti, :5]
            mx = bh[:, ti, 5]
            low = h[:, 1] + 2 * h[:, 2] + 3 * h[:, 3] + 4 * h[:, 4]
            top = np.where(h[:, 3] > 0, 3, np.where(h[:, 2] > 0, 2, np.where(h[:, 1] > 0, 1, 0)))
            low_max = h[:, 1] + 2 * h[:, 2] + 3 * h[:, 3] + 4 * np.maximum(h[:, 4] - 1, 0) + np.where(h[:, 4] > 0, mx, 0)
            if not (np.array_equal(h.sum(1), pop) and (low <= off).all() and (mx <= off).all()
                    and ((h[:, 4] > 0) | ((low == off) & (mx == top))).all()
                    and ((h[:, 4] == 0) | ((mx >= 4) & (low_max <= off)
                                           & (off <= h[:, 1] + 2 * h[:, 2] + 3 * h[:, 3] + mx * h[:, 4]))).all()):
                raise ValueError(f"{key}: births histogram inconsistent with the offspring and strategy counts")
            if not (np.array_equal(fh[:, 0, ti], off) and (fh[:, 1, ti] == 0).all() and (fh[:, 2, ti] <= pop).all()
                    and ((fh[:, 2, ti] < pop) | (fh[:, 0, ti] == 0)).all()):
                raise ValueError(f"{key}: funded / unfunded / barred counts inconsistent (no unfunded births)")
        check_located_food(key, f_lost, f_eat, f_stock, fd, pv_n, pv_c, pv_d, pv_a)
        if r.get("food_lost_total") != int(f_lost.sum()):
            raise ValueError(f"{key}: food lost total does not match the audit")
        check_unable(key, r, un_c, un_d, gh[:, 4], pv_c, pv_d, pv_a, sk_c, sk_d, sk_a, gh[:, 5])
        check_forage_column(key, r, fg_, mv, f_stock)
        st_c, st_d, st_a = sv[:, 0], sv[:, 1], sv[:, 2]
        for ti, (pop, stv) in enumerate(((pv_c, st_c), (pv_d, st_d), (pv_a, st_a))):
            if ((pop == 0) & (fd[:, ti] != 0)).any():
                raise ValueError(f"{key}: food to an absent strategy")
            # theta <= kappa: every starved individual has budget 0 (barred), and barred individuals have no births
            if (THETA <= KAPPA and (fh[:, 2, ti] < stv).any()) or (fh[:, 2, ti] > bh[:, ti, 0]).any():
                raise ValueError(f"{key}: barred counts inconsistent with starvation or births")
        if (st_c > pv_c).any() or (st_d > pv_d).any() or (st_a > pv_a).any() or (sv[:, 3] != 0).any():
            raise ValueError(f"{key}: starvation counts inconsistent")
        u_c, u_d, u_a = pv_c - st_c, pv_d - st_d, pv_a - st_a
        surv = s_c + s_d + s_a
        births = pre_c + pre_d + pre_a
        if not (np.array_equal(f_n, pv_n) and np.array_equal(f_S, surv)
                and np.array_equal(f_V, N - surv) and np.array_equal(f_br, births)
                and np.array_equal(births, np.minimum(N - surv, f_B)) and np.array_equal(p_n, surv + births)):
            raise ValueError(f"{key}: free-space accounting (n, T, S, V, births = min(K - S, sum B))")
        check_survival(key, f_T, u_a, u_c, u_d, s_a, s_c, s_d)
        if (m_c > pre_c).any() or (m_d > pre_d).any() or (m_a > pre_a).any() or \
                (c_d > m_c).any() or (d_c > m_d).any() or (a_c > m_a).any():
            raise ValueError(f"{key}: mutants exceed their source")
        if not (np.array_equal(s_a + pre_a - m_a + (m_c - c_d) + (m_d - d_c), p_a)
                and np.array_equal(s_c + pre_c - m_c + d_c + a_c, p_c)):
            raise ValueError(f"{key}: transfers do not balance with the pre-cleanup counts")
        nxt = cnt[1:n_act + 1]
        term = (x != -1)
        body = slice(0, n_act - 1) if term else slice(0, n_act)
        if not (np.array_equal(nxt[body, 0], p_a[body]) and np.array_equal(nxt[body, 1], p_c[body])
                and np.array_equal(nxt[body, 2], p_n[body])):
            raise ValueError(f"{key}: stored states differ from the transitions")
        if term and not (p_n[-1] < 3 and (p_n[:-1] >= 3).all()):
            raise ValueError(f"{key}: terminal transition does not end below 3")
        if not term and (p_n < 3).any():
            raise ValueError(f"{key}: a transition below 3 without extinction")
        if not np.array_equal(f_empty, N - nxt[:, 2]):
            raise ValueError(f"{key}: empty-slot column")
        if not (enc + sk_c + sk_d + sk_a == K * pv_n).all():
            raise ValueError(f"{key}: encounters + skipped turns differ from k x n")
        if (sk_c > K * pv_c).any() or (sk_d > K * pv_d).any() or (sk_a > K * pv_a).any():
            raise ValueError(f"{key}: skipped turns exceed a strategy's turns")
        if (sk_c % K).any() or (sk_d % K).any() or (sk_a % K).any() or sk_c[0] or sk_d[0] or sk_a[0]:
            raise ValueError(f"{key}: skips not whole isolates (k per isolated donor) or skips on the full start grid")
        if not (np.array_equal((t1 + t2 + t3)[body], births[body]) and (mv[body] <= p_n[body]).all()):
            raise ValueError(f"{key}: placement tiers or moves inconsistent with the births / population")
        if term and (t1[-1] or t2[-1] or t3[-1] or mv[-1]):
            raise ValueError(f"{key}: placement or moves at the extinct transition")
        enc_run, enc_gen = int(enc.sum()), int(enc[0])
        if not ((ob_o <= ob_c).all() and (ob_c <= 7 * enc).all() and ob_c[0] == 7 * enc[0]):
            raise ValueError(f"{key}: local observation counts (observations <= candidates <= 7 x encounters)")
        if int(ob_o.sum()) != r["observations"] or int(ob_o[0]) != r["g1_observations"] or \
                r.get("obs_candidates_total") != int(ob_c.sum()):
            raise ValueError(f"{key}: observation columns do not match the counters")
        obs_run = int(ob_c.sum())                              # local: observations bounded by the candidates
        nmax2 = 7                                              # at most 7 observers of any encounter
        for f_ in ("assort_coop_win", "assort_def_win"):
            if r[f_] is not None and not (0.0 <= r[f_] <= 1.0):
                raise ValueError(f"{key}: assortment outside [0, 1]")
        if r["isolates_win"] is not None and not (0.0 <= r["isolates_win"] <= N):
            raise ValueError(f"{key}: isolates outside [0, N]")
        if r.get("births_total") != int(births.sum()):
            raise ValueError(f"{key}: births total does not match the audit")
        check_genes_audit(key, r, genestates[key], gh, births, n_act, term, enc, r["consult_disc"],
                          r["intent_refusals"], r["g1_consult_disc"], r["g1_intent_refusals"])
        Gf, Bf = finals[key] if finals is not None else (None, None)
        if finals is None:
            raise ValueError(f"{key}: final genes missing")
        Gf, Bf = np.asarray(Gf), np.asarray(Bf)
        nf = int(cnt[-1, 2])
        if Gf.shape != (nf,) or Bf.shape != (nf,) or (nf and ((Gf < 0).any() or (Gf > 1).any() or (Bf < 0).any()
                                                             or (Bf > 1).any())):
            raise ValueError(f"{key}: final genes shape or range")
        if nf and not np.allclose([Gf.mean(), Bf.mean()], np.asarray(genestates[key])[-1, :2], rtol=0, atol=1e-9):
            raise ValueError(f"{key}: final genes do not match the last gene state")
        if nf:                                              # rung 17b: all six final statistics from the final genes
            fs = np.zeros(model.NGS)
            model.gene_stats(Gf, Bf, fs)
            if not np.allclose(fs, np.asarray(genestates[key])[-1], rtol=0, atol=1e-9):
                raise ValueError(f"{key}: final class shares do not match the final genes")
        if r.get("takeover_1000") is not takeover_at(genestates[key], G_END) or \
                r.get("first_state_g08") != first_state_g08(genestates[key]):
            raise ValueError(f"{key}: takeover at state G_END or time to mean g >= 0.8 does not match the gene states")
        gsm = gene_summ(genestates[key], Gf, Bf)
        if any(r[f_] != v_ for f_, v_ in gsm.items()):
            raise ValueError(f"{key}: gene summaries do not match the gene states / final genes")
        g500, win, coop = gene_endpoints(genestates[key])
        if g500 != r["coop_g500"] or win != r["coop_window"]:
            raise ValueError(f"{key}: endpoints do not match the gene states")
        below = np.nonzero(coop < 0.5)[0]
        recomputed = dict(summ_traj(cnt), first_below_05=int(below[0]) if len(below) else -1)
        if any(r[f] != v for f, v in recomputed.items()):
            raise ValueError(f"{key}: strategy summaries do not match the trajectory")
        zero_f = ("disc_turns", "allc_intends", "consult_good", "consult_alld", "consult_alld_good", "consult_disc_rec",
                  "consult_disc_rec_good", "consult_allc", "consult_allc_good", "intent_refusal_obs",
                  "intent_refusal_obs_recgood", "shuffled_refusal_obs", "shuffled_refusal_obs_recgood")
        if any(r[pre + f] != 0 for f in zero_f for pre in ("", "g1_")):
            raise ValueError(f"{key}: a fixed-label counter is not 0 on the genes branch")
        if r["skips_total"] != int((sk_c + sk_d + sk_a).sum()) or r["moves_total"] != int(mv.sum()):
            raise ValueError(f"{key}: spatial totals do not match the audit")
        n0 = {"allc": int(cnt[0, 1]), "disc": int(N - cnt[0, 0] - cnt[0, 1]), "alld": int(cnt[0, 0])}
        for t, nt in n0.items():
            if r["g1_views_" + t] != (N - 1) * nt * enc_gen or r["views_" + t] != r["g1_views_" + t]:
                raise ValueError(f"{key}: generation-1 view denominators ({t})")
            if r["g1_goodview_" + t] > r["g1_views_" + t] or r["goodview_" + t] != r["g1_goodview_" + t]:
                raise ValueError(f"{key}: good views above views ({t})")
        for pre in ("", "g1_"):
            enc_cap = enc_run if pre == "" else enc_gen
            obs_cap = obs_run if pre == "" else int(ob_c[0])
            m2 = nmax2
            v = {f: r[pre + f] for f in model.STATS}
            if any(not (math.isfinite(x_) and x_ >= 0 and x_ == int(x_)) for x_ in v.values()):
                raise ValueError(f"{key}: {pre}counter not a non-negative integer")
            if v["encounters"] != enc_cap:
                raise ValueError(f"{key}: {pre}encounters")
            if v["helps"] + v["exec_fail"] + v["intent_refusals"] != v["encounters"]:
                raise ValueError(f"{key}: {pre}helps + failures + refusals differ from encounters (all donors)")
            if not (v["consult_disc"] <= enc_cap and v["helps"] <= enc_cap and v["exec_fail"] <= enc_cap
                    and v["intent_refusals"] <= enc_cap
                    and v["observations"] <= obs_cap and v["flips"] <= v["observations"]
                    and v["empathetic_obs"] <= v["observations"]
                    and v["carried_good_allc"] <= v["carried_pairs_allc"]
                    and v["carried_good_disc"] <= v["carried_pairs_disc"]
                    and v["carried_good_alld"] <= v["carried_pairs_alld"]
                    and v["carried_pairs_allc"] + v["carried_pairs_disc"] + v["carried_pairs_alld"]
                    == v["carried_pairs"]):
                raise ValueError(f"{key}: {pre}counter bounds")
        if any(r["g1_" + f] > r[f] for f in model.STATS):
            raise ValueError(f"{key}: generation-1 counter above the run total")
        if any(not math.isfinite(r["energy_sum_" + t]) for t in ("allc", "disc", "alld")):
            raise ValueError(f"{key}: energy sums not finite")
        S_g = surv[body].astype(np.int64)                  # remapped transitions only (none at the terminal one)
        sc_b, sd_b, sa_b = s_c[body], s_d[body], s_a[body]
        if r["carried_pairs"] != int((S_g * (S_g - 1)).sum()) or r["g1_carried_pairs"] != 0:
            raise ValueError(f"{key}: carried pairs")
        if not (r["carried_pairs_allc"] == int(((S_g - 1) * sc_b).sum())
                and r["carried_pairs_disc"] == int(((S_g - 1) * sd_b).sum())
                and r["carried_pairs_alld"] == int(((S_g - 1) * sa_b).sum())):
            raise ValueError(f"{key}: carried pairs per target strategy do not match the survivor audit")
        if r["arm"] != "shuffled" and r["shuffled_refusal_obs"] > 0:
            raise ValueError(f"{key}: shuffled refusals outside the shuffled arm")


def verdict(rows):
    """Registered verdict: exact one-sided McNemar on the seed pairs (p0 test, p02 test), p < ALPHA, and the p02
    shuffled arm with takeover in <= SH_MAX runs. Returns (verdict, details)."""
    if any(r["check_mismatch"] > 0 for r in rows):
        return "INVALID (stored-view check mismatch; inspection pending)", None
    if any(r["arm"] == "test" and r["sanity_violations"] > 0 for r in rows):
        return "INVALID (sanity violation in a test arm; inspection pending)", None
    by = {}
    for r in rows:
        k_ = (r["condition"], r["arm"], r["seed"])
        if k_ in by:
            raise ValueError(f"duplicate run {k_}")
        by[k_] = r
    for s_ in SEEDS:
        for k_ in (("p0", "test", s_), ("p02", "test", s_), ("p02", "shuffled", s_)):
            if k_ not in by:
                raise ValueError(f"missing run {k_}")
    if len(by) != 3 * len(SEEDS):
        raise ValueError("unexpected runs")
    A_ = {s_: bool(by[("p0", "test", s_)]["takeover"]) for s_ in SEEDS}
    B_t = {s_: bool(by[("p02", "test", s_)]["takeover"]) for s_ in SEEDS}
    C_t = sum(bool(by[("p02", "shuffled", s_)]["takeover"]) for s_ in SEEDS)
    n_ba = sum(B_t[s_] and not A_[s_] for s_ in SEEDS)
    n_ab = sum(A_[s_] and not B_t[s_] for s_ in SEEDS)
    p = mcnemar_one_sided(n_ba, n_ab)
    det = dict(takeover_A=sum(A_.values()), takeover_B=sum(B_t.values()), takeover_C=C_t, n_BA=n_ba, n_AB=n_ab,
               both=sum(A_[s_] and B_t[s_] for s_ in SEEDS), neither=sum(not A_[s_] and not B_t[s_] for s_ in SEEDS),
               p_one_sided=p)
    return ("MET" if p < ALPHA and C_t <= SH_MAX else "NOT MET"), det


def describe(rows):
    ok = lambda v: v is not None and v >= ENDPOINT - 1e-12
    out = {}
    for c, (mu, start, arms) in CONDITIONS.items():
        for arm in arms:
            rr = [r for r in rows if r["condition"] == c and r["arm"] == arm]

            def ratio(num, den, pre=""):
                d = sum(r[pre + den] for r in rr)
                return float(sum(r[pre + num] for r in rr) / d) if d else None

            # mutation exposure per run = its audited births (variable with starvation)
            rng = [(binom.ppf(0.0005, r["births_eligible_total"], mu), binom.ppf(0.9995, r["births_eligible_total"], mu))
                   for r in rr]
            lo = min((a for a, _ in rng), default=0.0)
            hi = max((b for _, b in rng), default=0.0)
            alive = lambda r: r["extinct_at"] == -1
            mn = lambda f: (lambda v: float(np.mean(v)) if v else None)([r[f] for r in rr if r[f] is not None])
            out[f"{c}_{arm}"] = dict(
                runs=len(rr), extinct=int(sum(not alive(r) for r in rr)),
                extinct_at=sorted(r["extinct_at"] for r in rr if not alive(r)),
                g500=int(sum(alive(r) and ok(r["coop_g500"]) for r in rr)),
                window=int(sum(alive(r) and ok(r["coop_window"]) for r in rr)),
                joint=int(sum(alive(r) and ok(r["coop_g500"]) and ok(r["coop_window"]) for r in rr)),
                mean_coop_g500=mn("coop_g500"), mean_coop_window=mn("coop_window"),
                mean_win_allc=mn("win_allc"), mean_win_alld=mn("win_alld"), mean_max_alld=mn("max_alld"),
                mean_win_n=mn("win_mean_n"), mean_n=mn("mean_n"), min_min_n=int(min(r["min_n"] for r in rr)),
                mean_final_n=mn("final_n"),
                ever_below_05=int(sum(r["first_below_05"] >= 0 for r in rr)),
                help_rate_g1=ratio("helps", "encounters", "g1_"), help_rate_pooled=ratio("helps", "encounters"),
                disagreement_penalty=ratio("intent_refusal_obs_recgood", "intent_refusal_obs"),
                shuffled_refusal_recgood=ratio("shuffled_refusal_obs_recgood", "shuffled_refusal_obs"),
                g1_good_views_allc=ratio("goodview_allc", "views_allc", "g1_"),
                g1_good_views_disc=ratio("goodview_disc", "views_disc", "g1_"),
                g1_good_views_alld=ratio("goodview_alld", "views_alld", "g1_"),
                mean_mutants=float(np.mean([r["mutants_total"] for r in rr])), mutant_range_999=[float(lo), float(hi)],
                mutants_outside_range=int(sum(not (a <= r["mutants_total"] <= b) for r, (a, b) in zip(rr, rng))),
                mean_cpu_s=float(np.mean([r["cpu_s"] for r in rr])),
                **{f"mean_{f}": mn(f) for f in ("win_mean_g", "win_mean_b", "win_share_disc", "win_share_uncond",
                                                "win_share_defect", "win_share_other")},
                runs_final_b_median_below_01=int(sum(r["final_b_deciles"] is not None and r["final_b_deciles"][4] < 0.1
                                                     for r in rr)),
                # rung 17a2 registered descriptive estimand: equal weight over all runs, an extinct run counts as 0
                uncond_share_ext0=float(np.mean([r["win_share_uncond"] if alive(r) else 0.0 for r in rr])),
                runs_final_mean_b_below_01=int(sum(alive(r) and r["final_mean_b"] is not None
                                                   and r["final_mean_b"] < 0.1 for r in rr)),
                takeovers=int(sum(bool(r["takeover"]) for r in rr)),
                takeovers_state_1000=int(sum(bool(r["takeover_1000"]) for r in rr)),
                median_first_state_g08=(lambda v: float(np.median(v)) if v else None)(
                    [r["first_state_g08"] for r in rr if r["first_state_g08"] >= 0]),
                runs_reaching_g08=int(sum(r["first_state_g08"] >= 0 for r in rr)),
                imit_attempts_per_individual_step=(float(sum(r["imit_attempts"] for r in rr) /
                                                         sum(r["mean_n"] * GENS
                                                             for r in rr))),
                imit_copies_per_individual_step=(float(sum(r["imit_copies"] for r in rr) /
                                                       sum(r["mean_n"] * GENS
                                                           for r in rr))),
                note_lineage="win_allc / win_alld / max_alld / final_* label shares are founder-lineage shares")
    return out


def extra_summaries(rows, counts, audits, gs_all):
    """Registered reported summaries (shares among the living; per-strategy denominators from the recorded n)."""
    out = {"per_run": []}
    for cond, arm in [(c_, a_) for c_, (_, _, arms_) in CONDITIONS.items() for a_ in arms_]:
        rr = [r for r in rows if r["arm"] == arm and r["condition"] == cond]
        g500, win, drops = [], [], []
        for r in rr:
            c = np.asarray(counts[(r["condition"], arm, r["seed"])]).astype(np.int64)
            n = c[:, 2]
            with np.errstate(invalid="ignore", divide="ignore"):
                disc = np.where(n > 0, (n - c[:, 0] - c[:, 1]) / np.where(n > 0, n, 1), np.nan)
                coop = np.where(n > 0, (n - c[:, 0]) / np.where(n > 0, n, 1), np.nan)
            dg = None if np.isnan(disc[G_END]) else float(disc[G_END])
            ww = disc[WIN[0]:WIN[1] + 1]
            dw = None if np.isnan(ww).any() else float(ww.mean())
            coop = gene_endpoints(gs_all[(r["condition"], arm, r["seed"])])[2]   # rung 17a: mean g
            later = np.nonzero(~(coop[G_END + 1:] >= ENDPOINT - 1e-12))[0]       # nan (extinct) counts as a drop
            drops.append(int(later[0]) + G_END + 1 if len(later) else None)
            g500.append(dg)
            win.append(dw)
            out["per_run"].append({"condition": cond, "arm": arm, "seed": r["seed"], "extinct_at": r["extinct_at"], "lineage_DISC_g1000": dg,
                                   "lineage_DISC_window": dw, "first_drop_below_08_after_1000": drops[-1],
                                   "win_mean_n": r["win_mean_n"], "min_n": r["min_n"]})
        d = [x for x in drops if x is not None]
        obs = sum(r["observations"] for r in rr)

        def cshare(t):
            den = sum(r["carried_pairs_" + t] for r in rr)
            return float(sum(r["carried_good_" + t] for r in rr) / den) if den else None
        rep_ = {f"carried_good_share_{t}": cshare(t) for t in ("allc", "disc", "alld")}
        AU = [np.asarray(audits[(r["condition"], arm, r["seed"])]).astype(np.int64) for r in rr]
        CN = [np.asarray(counts[(r["condition"], arm, r["seed"])]).astype(np.int64) for r in rr]
        dens = {"allc": 0, "disc": 0, "alld": 0}            # individual-generations per strategy (active states)
        for r, c in zip(rr, CN):
            m = GENS if r["extinct_at"] == -1 else r["extinct_at"]
            c = c[:m]
            dens["alld"] += int(c[:, 0].sum())
            dens["allc"] += int(c[:, 1].sum())
            dens["disc"] += int((c[:, 2] - c[:, 0] - c[:, 1]).sum())
        for ti, t in enumerate(("allc", "disc", "alld")):
            hs = sum((au[:, 13:31].reshape(-1, 3, 6)[:, ti, :5].sum(0) for au in AU), np.zeros(5, np.int64))
            mx = max(int(au[:, 13:31].reshape(-1, 3, 6)[:, ti, 5].max()) for au in AU)
            tot = int(hs.sum())
            off = sum(int(au[:, ti].sum()) for au in AU)
            fhs = sum((au[:, 31:40].reshape(-1, 3, 3)[:, :, ti].sum(0) for au in AU), np.zeros(3, np.int64))
            svs = sum(int(au[:, 43 + ti].sum()) for au in AU)
            fsum = sum(int(au[:, 40 + ti].sum()) for au in AU)
            rep_[f"births_share_0_1_2_3_4plus_{t}"] = [float(v / tot) for v in hs] if tot else None
            rep_[f"mean_births_{t}"] = float(off / tot) if tot else None
            rep_[f"births_max_{t}"] = mx if tot else None
            rep_[f"funded_births_{t}"] = int(fhs[0])
            rep_[f"unfunded_births_{t}"] = int(fhs[1])
            rep_[f"barred_share_{t}"] = float(fhs[2] / tot) if tot else None
            rep_[f"starved_share_{t}"] = float(svs / tot) if tot else None
            rep_[f"mean_energy_{t}"] = float(sum(r["energy_sum_" + t] for r in rr) / dens[t]) if dens[t] else None
            rep_[f"mean_food_{t}"] = float(fsum / dens[t]) if dens[t] else None
        act = [au[au[:, 47] > 0] for au in AU]              # active transitions (n before > 0)
        V = sum(int(a_[:, 50].sum()) for a_ in act)
        rep_["empty_share_of_free_slots"] = float(sum(int((a_[:, 50] - a_[:, 52]).sum()) for a_ in act) / V) if V else None
        rep_["empty_share_of_capacity"] = float(sum(int(a_[:, 56].sum()) for a_ in act) /
                                                (N * sum(len(a_) for a_ in act))) if act else None
        rep_["budget_to_free_slots"] = float(sum(int(a_[:, 51].sum()) for a_ in act) / V) if V else None
        rep_["generations_budget_limited"] = sum(int((a_[:, 51] < a_[:, 50]).sum()) for a_ in act)
        rep_["steps_more_than_half_starving"] = sum(int((2 * a_[:, 43:46].sum(1) > a_[:, 47]).sum()) for a_ in act)
        n_act_tot = sum(int(a_[:, 47].sum()) for a_ in act)
        rep_["turnover_births_per_individual_step"] = (float(sum(int(a_[:, 52].sum()) for a_ in act) / n_act_tot)
                                                       if n_act_tot else None)
        rep_["replacement_time_proxy"] = (1.0 / rep_["turnover_births_per_individual_step"]
                                          if rep_["turnover_births_per_individual_step"] else None)
        rep_["background_deaths_per_individual_step"] = (float(sum(int((a_[:, 48] - a_[:, 49]).sum()) for a_ in act)
                                                         / n_act_tot) if n_act_tot else None)
        rep_["starvation_deaths_per_individual_step"] = (float(sum(int(a_[:, 43:46].sum()) for a_ in act) / n_act_tot)
                                                         if n_act_tot else None)
        rep_["cumulative_births_per_capacity"] = float(sum(int(a_[:, 52].sum()) for a_ in act) / (N * len(rr)))
        rep_["terminal_cleanup_total"] = sum(int(au[r["extinct_at"] - 1, 55]) for r, au in zip(rr, AU)
                                             if r["extinct_at"] != -1)
        sp_ = sum((a_[:, 57:64].sum(0) for a_ in act), np.zeros(7, np.int64))
        turns = sum(int((K * a_[:, 47]).sum()) for a_ in act)
        rep_["skipped_turn_share"] = float(sp_[:3].sum() / turns) if turns else None
        rep_["skipped_by_strategy_allc_disc_alld"] = [int(v) for v in sp_[:3]]
        pl = int(sp_[3:6].sum())
        rep_["placement_tier_shares_r1_r2_any"] = [float(v / pl) for v in sp_[3:6]] if pl else None
        nmov = sum(int(a_[:, 55].sum()) for a_ in act)       # post-transition population (rung 10 used 54)
        rep_["moves_per_individual"] = float(sp_[6] / nmov) if nmov else None
        mn_ = lambda f: (lambda v: float(np.mean(v)) if v else None)([r[f] for r in rr if r[f] is not None])
        rep_["assort_coop_focal_window"] = mn_("assort_coop_win")
        rep_["assort_defector_focal_window"] = mn_("assort_def_win")
        rep_["isolates_window"] = mn_("isolates_win")
        oc_ = sum(int(a_[:, 64].sum()) for a_ in act)
        oo_ = sum(int(a_[:, 65].sum()) for a_ in act)
        ee_ = sum(int(a_[:, 9].sum()) for a_ in act)
        rep_["candidates_per_encounter"] = float(oc_ / ee_) if ee_ else None
        rep_["observers_per_encounter"] = float(oo_ / ee_) if ee_ else None
        rep_["food_lost_share"] = float(sum(int(a_[:, 66].sum()) for a_ in act) / (FOOD * sum(len(a_) for a_ in act))) if act else None
        rep_["food_eaten_share"] = float(sum(int(a_[:, 67].sum()) for a_ in act) / (FOOD * sum(len(a_) for a_ in act))) if act else None
        una = sum(int(a_[:, 69].sum() + a_[:, 70].sum() + a_[:, 76].sum()) for a_ in act)
        intd = sum(int(a_[:, 77].sum()) for a_ in act)
        rep_["unable_share_pooled"] = float(una / intd) if intd else None
        rep_["consultation_share"] = float(sum(int(a_[:, 74].sum()) for a_ in act) /
                                           max(1, sum(int(a_[:, 9].sum()) for a_ in act)))
        mv_ = sum(int(a_[:, 63].sum()) for a_ in act)
        rep_["food_at_destination_per_move"] = float(sum(int(a_[:, 71].sum()) for a_ in act) / mv_) if mv_ else None
        rep_["mean_standing_stock"] = float(np.mean(np.concatenate([a_[:, 68] for a_ in act]))) if act else None
        gv = [v for v in g500 if v is not None]
        wv = [v for v in win if v is not None]
        out[f"{cond}_{arm}"] = dict(**rep_, realised_empathetic_share=float(sum(r["empathetic_obs"] for r in rr) / obs) if obs else None,
                        mean_lineage_disc_g1000=float(np.mean(gv)) if gv else None,
                        mean_lineage_disc_window=float(np.mean(wv)) if wv else None,
                        runs_drop_below_08_after_1000=len(d),
                        median_first_drop_after_1000=float(np.median(d)) if d else None)
    return out


def benchmark():
    """The fixed performance case outside the registered runs; only its CPU time is kept."""
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import model
    mu, start, _ = CONDITIONS["p02"]
    model.run(Q, O, E, A, mu, start, 0, 1, gens=2, n=50, pe=P_EMP, r=R_REP, memory=MEMORY, lam=LAM, kappa=KAPPA, food=48, starve=STARVE, theta=THETA, free_space=FREE_SPACE, space=SPACE, grid=(10, 5), ro=RO, fcap=FCAP, share=SHARE, forage=FORAGE, pdeath=PDEATH, catch=CATCH, genes=GENES, sigma=SIGMA, rand_place=RAND_PLACE, imit_p=IMIT["p02"])       # compile
    c0 = time.process_time()
    model.run(Q, O, E, A, mu, start, ARMS["test"], BENCH_SEED, gens=BENCH_GENS, n=N, k=K, b=B_, c=C_, s=S_, pe=P_EMP, r=R_REP, memory=MEMORY, lam=LAM, kappa=KAPPA, food=FOOD, starve=STARVE, theta=THETA, free_space=FREE_SPACE, space=SPACE, grid=GRID, ro=RO, fcap=FCAP, share=SHARE, forage=FORAGE, pdeath=PDEATH, catch=CATCH, genes=GENES, sigma=SIGMA, rand_place=RAND_PLACE, imit_p=IMIT["p02"])
    cpu = time.process_time() - c0
    return cpu, cpu / BENCH_GENS * GENS * len(jobs()) / 3600


def main():
    import multiprocessing
    if multiprocessing.get_start_method() != "fork":
        raise SystemExit("workers must be forked (as for the earlier rungs)")
    summ = DATA / "rung17b_summary.json"
    commit, clean = git_state()
    if not clean:
        raise SystemExit("ladder tree not clean; commit first")
    DATA.mkdir(parents=True, exist_ok=True)
    if summ.exists() or (DATA / "rung17b_runs.csv").exists() or (DATA / "rung17b.attempt").exists():
        raise SystemExit("rung 5a was already started; a rerun needs a documented repair")
    cpu, proj = benchmark()
    (DATA / "rung17b_benchmark.json").write_text(json.dumps({"cpu_s": cpu, "gens": BENCH_GENS, "seed": BENCH_SEED,
                                                            "projected_cpu_h": proj}))
    print(f"benchmark: {cpu:.1f} CPU-s for {BENCH_GENS} generations -> projected {proj:.1f} CPU-h", flush=True)
    if proj > LAUNCH_MAX_CPU_H:
        raise SystemExit(f"projected {proj:.1f} CPU-h > {LAUNCH_MAX_CPU_H} (launch gate); not launched")
    with open(DATA / "rung17b.attempt", "x") as fh:
        fh.write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
    (DATA / "heartbeats").mkdir(exist_ok=True)
    (DATA / "runs").mkdir(exist_ok=True)
    t0 = time.time()
    res = {"endpoint_generation": G_END, "window": list(WIN), "note": "fields named g500 / after_500 refer to the "
           "endpoint generation G_END (1,000 here); endpoints are the mean g among the living (gene states); an extinct run fails both", "commit": commit, "seeds": [SEEDS[0], SEEDS[-1]], "gens": GENS, "thresholds": [T_MIN, SH_MAX],
           "benchmark_projected_cpu_h": proj}
    js = jobs()
    out = {}
    stop = None
    ex = ProcessPoolExecutor(max_workers=WORKERS)
    try:
        futs = {ex.submit(run_one, j): j for j in js}
        pending = set(futs)
        last_progress = time.time()
        while pending and stop is None:
            done, pending = wait(pending, timeout=POLL_S, return_when=FIRST_COMPLETED)
            for f in done:
                exc = f.exception()
                if exc is not None:
                    stop = f"run {futs[f]} raised {exc!r}"
                    break
                out[futs[f]] = f.result()
                last_progress = time.time()
            now = time.time()
            cpu_total = 0.0
            for j in js:
                hb = _hb_path(j)
                if j in out:
                    cpu_total += out[j][0]["cpu_s"]
                elif hb.exists():
                    g, c = hb.read_text().split()
                    cpu_total += float(c)        # CPU since the last heartbeat (<= 100 generations) not yet counted
                    mt = hb.stat().st_mtime
                    last_progress = max(last_progress, mt)
                    if now - mt > STALL_S:
                        stop = stop or f"run {j} wrote no heartbeat for {STALL_S:.0f} s"
            if now - last_progress > STALL_S:   # also catches a worker that hangs before its first heartbeat
                stop = stop or f"no progress anywhere for {STALL_S:.0f} s"
            if cpu_total / 3600 > BUDGET_CPU_H:
                stop = stop or f"stage passed {BUDGET_CPU_H} CPU-hours"
            print(time.strftime("%H:%M:%S"), f"{len(out)}/{len(js)} runs done, {cpu_total / 3600:.2f} CPU-h", flush=True)
    except BaseException as exc:                 # any watcher failure or interruption: stop, keep outputs
        stop = stop or f"watcher interrupted: {exc!r}"
    finally:
        if stop:
            for p in list(getattr(ex, "_processes", {}).values()):
                p.terminate()
            ex.shutdown(wait=True, cancel_futures=True)
            if "check failed" in stop or "sanity rule violated" in stop:
                res.update(verdict=f"INVALID (stopped: {stop}; inspection pending)", reported=None, runs_kept=len(out))
            else:
                res.update(verdict=f"NO VERDICT (stopped: {stop})", reported=None, runs_kept=len(out))
            res["seconds"] = time.time() - t0
            summ.write_text(json.dumps(res, indent=1))
        else:
            ex.shutdown(wait=True)
    if stop:
        print(f"rung 17b: {res['verdict']}", flush=True)
        return res
    rows = [out[j][0] for j in js]
    counts = {j: out[j][1] for j in js}
    audits = {j: out[j][2] for j in js}
    gstates = {j: out[j][3] for j in js}
    finals = {j: (out[j][4], out[j][5]) for j in js}
    with open(DATA / "rung17b_runs.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    np.savez_compressed(DATA / "rung17b_counts.npz", **{f"{c}_{a}_{s}": counts[(c, a, s)] for c, a, s in js},
                        **{f"audit_{c}_{a}_{s}": audits[(c, a, s)] for c, a, s in js},
                        **{f"genes_{c}_{a}_{s}": gstates[(c, a, s)] for c, a, s in js},
                        **{f"finalg_{c}_{a}_{s}": finals[(c, a, s)][0] for c, a, s in js},
                        **{f"finalb_{c}_{a}_{s}": finals[(c, a, s)][1] for c, a, s in js})
    try:
        validate(rows, counts, audits, gstates, finals)
        v, det = verdict(rows)
        res.update(verdict=v, primary=det,
                   reported=describe(rows) if not v.startswith("INVALID") else None,
                   reported_5b=extra_summaries(rows, counts, audits, gstates) if not v.startswith("INVALID") else None)
    except Exception as exc:
        res.update(verdict=f"NO VERDICT ({exc!r})", reported=None)
    res["seconds"] = time.time() - t0
    summ.write_text(json.dumps(res, indent=1))
    print(f"rung 17b: {res.get('primary')} -> {res['verdict']}", flush=True)
    return res


if __name__ == "__main__":
    main()
