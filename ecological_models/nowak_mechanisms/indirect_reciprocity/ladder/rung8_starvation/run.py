"""Registered rung-8 run (rung8_starvation/PREREGISTRATION.md): a copy of rung 7's runner with this rung's model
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

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung8_starvation.run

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
STEP = "8"
SEEDS = tuple(range(4600, 4700))
KAPPA = 1.0
FOOD_F = 1.0
FOOD = 2000                                     # F = f x N units per generation
STARVE = True
THETA = 1.0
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
MAIN = (0.1, 0.8, 0.1)
CONDITIONS = {  # name: (mu, start (ALLC, DISC, ALLD), arms)
    "main": (0.001, MAIN, ("test", "shuffled")),
}


def git_state():
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", str(HERE.parent.relative_to(ROOT))],
                           capture_output=True, text=True).stdout.strip()
    return commit, dirty == ""


def jobs():
    return [(c, arm, s) for c, (_, _, arms) in CONDITIONS.items() for arm in arms for s in SEEDS]


def endpoints(counts):
    coop = (N - counts[:, 0]) / N
    return float(coop[G_END]), float(coop[WIN[0]:WIN[1] + 1].mean()), coop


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
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung8_starvation import model
    c, arm, seed = job
    mu, start, _ = CONDITIONS[c]
    counts, audit, st, g1, esum, bhist, fhist, fdhist, svhist = model.run(Q, O, E, A, mu, start, ARMS[arm], seed, gens=GENS, n=N, k=K, b=B_, c=C_,
                                      s=S_, heartbeat=heartbeat, pe=P_EMP, r=R_REP, memory=MEMORY, lam=LAM, kappa=KAPPA, food=FOOD, starve=STARVE, theta=THETA)
    g500, win, coop = endpoints(counts)
    below = np.nonzero(coop < 0.5)[0]
    mutants = audit[:, 3:6].sum(1)
    row = {"condition": c, "arm": arm, "seed": seed, "step": STEP, "p": P_EMP, "r": R_REP, "n_rep": int(round(R_REP * N)), "memory": MEMORY, "lam": LAM, "kappa": KAPPA, "food_f": FOOD_F, "food": FOOD, "starve": STARVE, "theta": THETA, "q": Q, "o": O, "e": E, "a": A, "mu": mu,
           "n": N, "k": K, "b": B_, "c": C_, "s": S_,
           "start_allc": start[0], "start_disc": start[1], "start_alld": start[2], "gens": len(counts) - 1,
           "coop_g500": g500, "coop_window": win,
           "final_alld": counts[-1, 0] / N, "final_allc": counts[-1, 1] / N,
           "final_disc": (N - counts[-1, 0] - counts[-1, 1]) / N,
           "win_alld": float(counts[WIN[0]:WIN[1] + 1, 0].mean() / N),
           "win_allc": float(counts[WIN[0]:WIN[1] + 1, 1].mean() / N),
           "max_alld": float(counts[:, 0].max() / N), "first_below_05": int(below[0]) if len(below) else -1,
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
    audit = np.concatenate([audit, bhist.reshape(len(audit), 18), fhist.reshape(len(audit), 9), fdhist, svhist], axis=1)
    np.savez_compressed(tmp, row=json.dumps(row), counts=counts.astype(np.int16), audit=audit.astype(np.int32))
    os.replace(tmp, part)
    return row, counts.astype(np.int16), audit.astype(np.int32)


def validate(rows, counts, audits):
    """Raise ValueError on any failure of the registered validity rules (all 600 runs)."""
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung8_starvation import model
    keys = [(r["condition"], r["arm"], r["seed"]) for r in rows]
    if len(keys) != len(set(keys)) or set(keys) != set(jobs()):
        raise ValueError("run set incomplete or duplicated")
    enc_run, enc_gen = N * K * GENS, N * K
    for r in rows:
        key = (r["condition"], r["arm"], r["seed"])
        mu, start, _ = CONDITIONS[r["condition"]]
        if r.get("step") != STEP or r.get("p") != P_EMP or r.get("r") != R_REP or r.get("memory") != MEMORY or r.get("lam") != LAM or r.get("kappa") != KAPPA or r.get("food") != FOOD or r.get("starve") != STARVE or r.get("theta") != THETA or r.get("food_f") != FOOD_F or \
                r.get("n_rep") != int(round(R_REP * N)) or r["seed"] not in SEEDS or \
                (r["n"], r["k"], r["b"], r["c"], r["s"]) != (N, K, B_, C_, S_) or \
                (r["q"], r["o"], r["e"], r["a"], r["mu"]) != (Q, O, E, A, mu) or \
                (r["start_allc"], r["start_disc"], r["start_alld"]) != start or r["gens"] != GENS:
            raise ValueError(f"{key}: frozen settings differ")
        raw = np.asarray(counts[key])
        if raw.shape != (GENS + 1, 2) or not np.issubdtype(raw.dtype, np.integer):
            raise ValueError(f"{key}: trajectory shape or type")
        cnt = raw.astype(np.int64)
        if (cnt < 0).any() or (cnt.sum(1) > N).any() or cnt[0, 0] != round(start[2] * N) or \
                cnt[0, 1] != round(start[0] * N):
            raise ValueError(f"{key}: bad trajectory")
        au = np.asarray(audits[key])
        if au.shape != (GENS, 47) or not np.issubdtype(au.dtype, np.integer):
            raise ValueError(f"{key}: audit shape or type")
        au = au.astype(np.int64)
        pre_c, pre_d, pre_a, m_c, m_d, m_a, c_d, d_c, a_c, enc, s_c, s_d, s_a = au[:, :13].T
        bh = au[:, 13:31].reshape(GENS, 3, 6)
        fh = au[:, 31:40].reshape(GENS, 3, 3)               # funded, unfunded, barred x ALLC, DISC, ALLD                 # strategies ALLC, DISC, ALLD; bins 0..3, 4+, max
        pv_a, pv_c = cnt[:-1, 0], cnt[:-1, 1]
        pv_d = N - pv_a - pv_c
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
            if not (np.array_equal(fh[:, 0, ti] + fh[:, 1, ti], off) and (fh[:, 2, ti] <= pop).all()
                    and ((fh[:, 2, ti] < pop) | (fh[:, 0, ti] == 0)).all()):
                raise ValueError(f"{key}: funded / unfunded / barred counts inconsistent")
        fd = au[:, 40:43]                                    # food units per strategy (ALLC, DISC, ALLD)
        if not ((fd >= 0).all() and (fd.sum(1) == FOOD).all()):
            raise ValueError(f"{key}: food units inconsistent")
        if KAPPA == 0.0 and (fh[:, 1:, :] != 0).any():
            raise ValueError(f"{key}: unfunded or barred counts without a birth cost")
        n_surv = N - int(round(R_REP * N))
        if (au < 0).any() or (pre_c + pre_d + pre_a + s_c + s_d + s_a != N).any():
            raise ValueError(f"{key}: offspring accounting")
        prev_a, prev_c = cnt[:-1, 0], cnt[:-1, 1]
        prev_d = N - prev_a - prev_c
        sv = au[:, 43:47]                                    # starved ALLC, DISC, ALLD; unfunded with starved parent
        st_c, st_d, st_a = sv[:, 0], sv[:, 1], sv[:, 2]
        if (st_c > prev_c).any() or (st_d > prev_d).any() or (st_a > prev_a).any() or \
                (sv[:, 3] > fh[:, 1, :].sum(1)).any() or (not STARVE and (sv != 0).any()):
            raise ValueError(f"{key}: starvation counts inconsistent")
        u_c, u_d, u_a = prev_c - st_c, prev_d - st_d, prev_a - st_a
        surv = s_c + s_d + s_a
        if (surv != np.minimum(n_surv, u_c + u_d + u_a)).any() or (s_a > u_a).any() or (s_c > u_c).any() or \
                (s_d > u_d).any():
            raise ValueError(f"{key}: survivor accounting")
        if (m_c > pre_c).any() or (m_d > pre_d).any() or (m_a > pre_a).any() or \
                (c_d > m_c).any() or (d_c > m_d).any() or (a_c > m_a).any():
            raise ValueError(f"{key}: mutants exceed their source")
        if not (np.array_equal(s_a + pre_a - m_a + (m_c - c_d) + (m_d - d_c), cnt[1:, 0])
                and np.array_equal(s_c + pre_c - m_c + d_c + a_c, cnt[1:, 1])):
            raise ValueError(f"{key}: transfers do not balance with the trajectory")
        if not (enc == enc_gen).all():
            raise ValueError(f"{key}: a generation did not play all encounters")
        if r.get("births_total") != int((pre_c + pre_d + pre_a).sum()):
            raise ValueError(f"{key}: births total does not match the audit")
        if r["mutants_total"] != int((m_c + m_d + m_a).sum()) or r["mutants_max_gen"] != int((m_c + m_d + m_a).max()):
            raise ValueError(f"{key}: mutant summaries do not match the audit")
        g500, win, coop = endpoints(cnt)
        if g500 != r["coop_g500"] or win != r["coop_window"]:
            raise ValueError(f"{key}: endpoints do not match the trajectory")
        below = np.nonzero(coop < 0.5)[0]
        recomputed = {"final_alld": cnt[-1, 0] / N, "final_allc": cnt[-1, 1] / N,
                      "final_disc": (N - cnt[-1, 0] - cnt[-1, 1]) / N,
                      "win_alld": float(cnt[WIN[0]:WIN[1] + 1, 0].mean() / N),
                      "win_allc": float(cnt[WIN[0]:WIN[1] + 1, 1].mean() / N),
                      "max_alld": float(cnt[:, 0].max() / N),
                      "first_below_05": int(below[0]) if len(below) else -1}
        if any(r[f] != v for f, v in recomputed.items()):
            raise ValueError(f"{key}: strategy summaries do not match the trajectory")
        n_disc_g = N - cnt[:-1, 0] - cnt[:-1, 1]          # DISC at the start of each generation
        if r["disc_turns"] != K * int(n_disc_g.sum()) or r["g1_disc_turns"] != K * int(n_disc_g[0]):
            raise ValueError(f"{key}: DISC donor turns do not match the trajectory")
        if r["allc_intends"] != K * int(cnt[:-1, 1].sum()):
            raise ValueError(f"{key}: ALLC intentions do not match the trajectory")
        n0 = {"allc": int(cnt[0, 1]), "disc": int(N - cnt[0, 0] - cnt[0, 1]), "alld": int(cnt[0, 0])}
        for t, nt in n0.items():
            if r["g1_views_" + t] != (N - 1) * nt * N * K or r["views_" + t] != r["g1_views_" + t]:
                raise ValueError(f"{key}: generation-1 view denominators ({t})")
            if r["g1_goodview_" + t] > r["g1_views_" + t] or r["goodview_" + t] != r["g1_goodview_" + t]:
                raise ValueError(f"{key}: good views above views ({t})")
        for pre in ("", "g1_"):
            enc_cap = enc_run if pre == "" else enc_gen
            v = {f: r[pre + f] for f in model.STATS}
            if any(not (math.isfinite(x) and x >= 0 and x == int(x)) for x in v.values()):
                raise ValueError(f"{key}: {pre}counter not a non-negative integer")
            if v["encounters"] != enc_cap:
                raise ValueError(f"{key}: {pre}encounters")
            if not (v["disc_turns"] <= enc_cap and v["consult_disc"] <= v["disc_turns"]
                    and v["consult_good"] <= v["consult_disc"] and v["helps"] <= enc_cap
                    and v["allc_intends"] <= enc_cap and v["exec_fail"] <= enc_cap
                    and v["intent_refusals"] <= v["consult_disc"]
                    and v["observations"] <= (N - 2) * enc_cap and v["flips"] <= v["observations"]
                    and v["intent_refusal_obs_recgood"] <= v["intent_refusal_obs"] <= (N - 2) * v["intent_refusals"]
                    and v["shuffled_refusal_obs_recgood"] <= v["shuffled_refusal_obs"] <= (N - 2) * v["intent_refusals"]
                    and v["consult_alld"] + v["consult_disc_rec"] + v["consult_allc"] == v["consult_disc"]
                    and v["consult_alld_good"] <= v["consult_alld"]
                    and v["consult_disc_rec_good"] <= v["consult_disc_rec"]
                    and v["consult_allc_good"] <= v["consult_allc"]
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
        S_g = (s_c + s_d + s_a).astype(np.int64)            # survivors per transition (variable with starvation)
        if r["carried_pairs"] != (int((S_g * (S_g - 1)).sum()) if MEMORY else 0) or r["g1_carried_pairs"] != 0:
            raise ValueError(f"{key}: carried pairs")
        if MEMORY and not (r["carried_pairs_allc"] == int(((S_g - 1) * s_c).sum())
                           and r["carried_pairs_disc"] == int(((S_g - 1) * s_d).sum())
                           and r["carried_pairs_alld"] == int(((S_g - 1) * s_a).sum())):
            raise ValueError(f"{key}: carried pairs per target strategy do not match the survivor audit")
        if r["g1_allc_intends"] != round(start[0] * N) * K:
            raise ValueError(f"{key}: ALLC intentions in generation 1")
        if r["arm"] != "shuffled" and r["shuffled_refusal_obs"] > 0:
            raise ValueError(f"{key}: shuffled refusals outside the shuffled arm")


def verdict(rows):
    if any(r["check_mismatch"] > 0 for r in rows):
        return "INVALID (stored-view check mismatch; inspection pending)", None, None, None
    if any(r["arm"] == "test" and r["sanity_violations"] > 0 for r in rows):
        return "INVALID (sanity violation in a test arm; inspection pending)", None, None, None
    main = {(r["arm"], r["seed"]): r for r in rows if r["condition"] == "main"}
    ok = lambda v: v >= ENDPOINT - 1e-12
    t_joint = sum(ok(main[("test", s)]["coop_g500"]) and ok(main[("test", s)]["coop_window"]) for s in SEEDS)
    sh5 = sum(ok(main[("shuffled", s)]["coop_g500"]) for s in SEEDS)
    shw = sum(ok(main[("shuffled", s)]["coop_window"]) for s in SEEDS)
    return ("MET" if t_joint >= T_MIN and sh5 <= SH_MAX and shw <= SH_MAX else "NOT MET"), t_joint, sh5, shw


def describe(rows):
    ok = lambda v: v >= ENDPOINT - 1e-12
    out = {}
    for c, (mu, start, arms) in CONDITIONS.items():
        for arm in arms:
            rr = [r for r in rows if r["condition"] == c and r["arm"] == arm]

            def ratio(num, den, pre=""):
                d = sum(r[pre + den] for r in rr)
                return float(sum(r[pre + num] for r in rr) / d) if d else None

            # mutation exposure per run = its audited births (variable with starvation)
            rng = [(binom.ppf(0.0005, r["births_total"], mu), binom.ppf(0.9995, r["births_total"], mu)) for r in rr]
            lo = min((a for a, _ in rng), default=0.0)
            hi = max((b for _, b in rng), default=0.0)
            out[f"{c}_{arm}"] = dict(
                runs=len(rr), g500=int(sum(ok(r["coop_g500"]) for r in rr)),
                window=int(sum(ok(r["coop_window"]) for r in rr)),
                joint=int(sum(ok(r["coop_g500"]) and ok(r["coop_window"]) for r in rr)),
                mean_coop_g500=float(np.mean([r["coop_g500"] for r in rr])),
                mean_coop_window=float(np.mean([r["coop_window"] for r in rr])),
                mean_win_allc=float(np.mean([r["win_allc"] for r in rr])),
                mean_win_alld=float(np.mean([r["win_alld"] for r in rr])),
                mean_max_alld=float(np.mean([r["max_alld"] for r in rr])),
                ever_below_05=int(sum(r["first_below_05"] >= 0 for r in rr)),
                help_rate_g1=ratio("helps", "encounters", "g1_"), help_rate_pooled=ratio("helps", "encounters"),
                disagreement_penalty=ratio("intent_refusal_obs_recgood", "intent_refusal_obs"),
                shuffled_refusal_recgood=ratio("shuffled_refusal_obs_recgood", "shuffled_refusal_obs"),
                g1_good_views_allc=ratio("goodview_allc", "views_allc", "g1_"),
                g1_good_views_disc=ratio("goodview_disc", "views_disc", "g1_"),
                g1_good_views_alld=ratio("goodview_alld", "views_alld", "g1_"),
                mean_mutants=float(np.mean([r["mutants_total"] for r in rr])), mutant_range_999=[float(lo), float(hi)],
                mutants_outside_range=int(sum(not (a <= r["mutants_total"] <= b) for r, (a, b) in zip(rr, rng))),
                mean_cpu_s=float(np.mean([r["cpu_s"] for r in rr])))
    return out


def extra_summaries(rows, counts, audits=None):
    """Registered reported summaries: DISC shares, ALLC/ALLD window means, first drop below 0.8 after generation 500."""
    out = {"per_run": []}
    for arm in ("test", "shuffled"):
        g500, win, drops = [], [], []
        for r in rows:
            if r["arm"] != arm:
                continue
            c = np.asarray(counts[(r["condition"], arm, r["seed"])]).astype(np.int64)
            disc = (N - c[:, 0] - c[:, 1]) / N
            coop = (N - c[:, 0]) / N
            g500.append(float(disc[G_END]))
            win.append(float(disc[WIN[0]:WIN[1] + 1].mean()))
            later = np.nonzero(coop[G_END + 1:] < ENDPOINT - 1e-12)[0]
            drops.append(int(later[0]) + G_END + 1 if len(later) else None)
            out["per_run"].append({"arm": arm, "seed": r["seed"], "DISC_g500": g500[-1], "DISC_window": win[-1],
                                   "first_drop_below_08_after_500": drops[-1]})
        d = [x for x in drops if x is not None]
        rr = [r for r in rows if r["arm"] == arm]
        obs = sum(r["observations"] for r in rr)
        def share(t):
            den = sum(r["carried_pairs_" + t] for r in rr)
            return float(sum(r["carried_good_" + t] for r in rr) / den) if den else None
        carried = {f"carried_good_share_{t}": share(t) for t in ("allc", "disc", "alld")}
        if audits is not None:                               # births per individual-generation, per strategy
            for ti, t in enumerate(("allc", "disc", "alld")):
                hs = np.zeros(5)
                mx = 0
                for r in rr:
                    bh = np.asarray(audits[(r["condition"], arm, r["seed"])])[:, 13:31].reshape(-1, 3, 6)
                    hs += bh[:, ti, :5].sum(0)
                    mx = max(mx, int(bh[:, ti, 5].max()))
                tot = hs.sum()
                off = sum(int(np.asarray(audits[(r["condition"], arm, r["seed"])])[:, ti].sum()) for r in rr)
                carried[f"births_share_0_1_2_3_4plus_{t}"] = [float(v / tot) for v in hs] if tot else None
                carried[f"mean_births_{t}"] = float(off / tot) if tot else None
                carried[f"births_max_{t}"] = mx if tot else None
                fhs = sum((np.asarray(audits[(r["condition"], arm, r["seed"])])[:, 31:40].reshape(-1, 3, 3)[:, :, ti].sum(0)
                           for r in rr), np.zeros(3, np.int64))
                carried[f"funded_births_{t}"] = int(fhs[0])
                carried[f"unfunded_births_{t}"] = int(fhs[1])
                carried[f"barred_share_{t}"] = float(fhs[2] / tot) if tot else None
                svs = sum(int(np.asarray(audits[(r["condition"], arm, r["seed"])])[:, 43 + ti].sum()) for r in rr)
                carried[f"starved_share_{t}"] = float(svs / tot) if tot else None
        if audits is not None:
            n_surv = N - int(round(R_REP * N))
            short = sum(int((np.asarray(audits[(r["condition"], arm, r["seed"])])[:, 10:13].sum(1) < n_surv).sum())
                        for r in rr)
            carried["generations_more_than_half_starving"] = short
            carried["unfunded_births_starved_parent"] = sum(
                int(np.asarray(audits[(r["condition"], arm, r["seed"])])[:, 46].sum()) for r in rr)
        dens = {"allc": 0, "disc": 0, "alld": 0}          # individual-generations per strategy (counts[:-1])
        for r in rr:
            c = np.asarray(counts[(r["condition"], arm, r["seed"])]).astype(np.int64)[:-1]
            dens["alld"] += int(c[:, 0].sum())
            dens["allc"] += int(c[:, 1].sum())
            dens["disc"] += int((N - c[:, 0] - c[:, 1]).sum())
        for t in ("allc", "disc", "alld"):
            num = sum(r["energy_sum_" + t] for r in rr)
            carried[f"mean_energy_{t}"] = float(num / dens[t]) if dens[t] else None
            if audits is not None:
                ti = ("allc", "disc", "alld").index(t)
                fsum = sum(int(np.asarray(audits[(r["condition"], arm, r["seed"])])[:, 40 + ti].sum()) for r in rr)
                carried[f"mean_food_{t}"] = float(fsum / dens[t]) if dens[t] else None
        out[arm] = dict(**carried, realised_empathetic_share=float(sum(r["empathetic_obs"] for r in rr) / obs) if obs else None,
                        mean_disc_g500=float(np.mean(g500)), mean_disc_window=float(np.mean(win)),
                        runs_disc_g500_ge_05=int(sum(v >= 0.5 for v in g500)),
                        runs_disc_window_ge_05=int(sum(v >= 0.5 for v in win)),
                        runs_drop_below_08_after_500=len(d),
                        median_first_drop_after_500=float(np.median(d)) if d else None)
    return out


def benchmark():
    """The fixed performance case outside the registered runs; only its CPU time is kept."""
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung8_starvation import model
    mu, start, _ = CONDITIONS["main"]
    model.run(Q, O, E, A, mu, start, 0, 1, gens=2, n=50, pe=P_EMP, r=R_REP, memory=MEMORY, lam=LAM, kappa=KAPPA, food=50, starve=STARVE, theta=THETA)       # compile
    c0 = time.process_time()
    model.run(Q, O, E, A, mu, start, ARMS["test"], BENCH_SEED, gens=BENCH_GENS, n=N, k=K, b=B_, c=C_, s=S_, pe=P_EMP, r=R_REP, memory=MEMORY, lam=LAM, kappa=KAPPA, food=FOOD, starve=STARVE, theta=THETA)
    cpu = time.process_time() - c0
    return cpu, cpu / BENCH_GENS * GENS * len(jobs()) / 3600


def main():
    import multiprocessing
    if multiprocessing.get_start_method() != "fork":
        raise SystemExit("workers must be forked (as for the earlier rungs)")
    summ = DATA / "rung8_summary.json"
    commit, clean = git_state()
    if not clean:
        raise SystemExit("ladder tree not clean; commit first")
    DATA.mkdir(parents=True, exist_ok=True)
    if summ.exists() or (DATA / "rung8_runs.csv").exists() or (DATA / "rung8.attempt").exists():
        raise SystemExit("rung 5a was already started; a rerun needs a documented repair")
    cpu, proj = benchmark()
    (DATA / "rung8_benchmark.json").write_text(json.dumps({"cpu_s": cpu, "gens": BENCH_GENS, "seed": BENCH_SEED,
                                                            "projected_cpu_h": proj}))
    print(f"benchmark: {cpu:.1f} CPU-s for {BENCH_GENS} generations -> projected {proj:.1f} CPU-h", flush=True)
    if proj > LAUNCH_MAX_CPU_H:
        raise SystemExit(f"projected {proj:.1f} CPU-h > {LAUNCH_MAX_CPU_H} (launch gate); not launched")
    with open(DATA / "rung8.attempt", "x") as fh:
        fh.write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
    (DATA / "heartbeats").mkdir(exist_ok=True)
    (DATA / "runs").mkdir(exist_ok=True)
    t0 = time.time()
    res = {"endpoint_generation": G_END, "window": list(WIN), "note": "fields named g500 / after_500 refer to the "
           "endpoint generation G_END (1,000 here)", "commit": commit, "seeds": [SEEDS[0], SEEDS[-1]], "gens": GENS, "thresholds": [T_MIN, SH_MAX],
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
        print(f"rung 8: {res['verdict']}", flush=True)
        return res
    rows = [out[j][0] for j in js]
    counts = {j: out[j][1] for j in js}
    audits = {j: out[j][2] for j in js}
    with open(DATA / "rung8_runs.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    np.savez_compressed(DATA / "rung8_counts.npz", **{f"{c}_{a}_{s}": counts[(c, a, s)] for c, a, s in js},
                        **{f"audit_{c}_{a}_{s}": audits[(c, a, s)] for c, a, s in js})
    try:
        validate(rows, counts, audits)
        v, t, sh5, shw = verdict(rows)
        res.update(verdict=v, test_joint=t, shuffled_g500=sh5, shuffled_window=shw,
                   reported=describe(rows) if not v.startswith("INVALID") else None,
                   reported_5b=extra_summaries(rows, counts, audits) if not v.startswith("INVALID") else None)
    except Exception as exc:
        res.update(verdict=f"NO VERDICT ({exc!r})", reported=None)
    res["seconds"] = time.time() - t0
    summ.write_text(json.dumps(res, indent=1))
    print(f"rung 8: test (both endpoints) {res.get('test_joint')}/100, shuffled {res.get('shuffled_g500')}/100 "
          f"(gen {G_END}) and {res.get('shuffled_window')}/100 (window) -> {res['verdict']}", flush=True)
    return res


if __name__ == "__main__":
    main()
