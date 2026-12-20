"""Runner and analysis for the level-3 "arises" test, Part B (ecological_models/level3_arises/README.md).

Rung 17b's setting (its runner's constants), imitation off, start 40 discriminators (DISC label), 40 markers
(ALLC label, genes (0, 0)) and 1,920 defectors (ALLD label), 1,000 states. From the repo root, per stage:
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level3_markers.run <stage>

Stages, in order (each refuses to start without the previous summary in data/):
  "0"        calibration: the DISC block also starts as defectors (disc_defect), test arm, seeds 5900-5999;
             STOP if the two neutral groups differ (two-sided exact sign test p < 0.05).
  "1a"       seeds 5800-5849, arms test and shuffled.
  "interim"  registered futility check on the test arm of 1a (D > M in fewer than 25 of 50 runs: STOP).
  "1b"       seeds 5850-5899, only after CONTINUE.
  "analyse"  registered criteria on all 100 + 100 runs.
Raw output: ~/simulation_results/ir_level3/ (one .npz per run, outside the repository).
"""

from __future__ import annotations

import hashlib
import inspect
import json
import os
import subprocess
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, fisher_exact

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import run as R17

STAGE = "0"
WORKERS = 28

HERE = Path(__file__).resolve().parent
RAW = Path.home() / "simulation_results" / "ir_level3"
DATA = HERE / "data"
GENS = 1000
T_PRIMARY = 1000
T_REPORT = (100, 300, 1000)
START = (0.02, 0.02, 0.96)                    # (ALLC label = markers, DISC, ALLD)
MU = 0.001
ARMS = {"test": 0, "shuffled": 1}
SEEDS_0 = list(range(5900, 6000))
SEEDS_1A = list(range(5800, 5850))
SEEDS_1B = list(range(5850, 5900))
N, GRID, FOOD = R17.N, R17.GRID, R17.FOOD
INTERIM_MIN = 25
A_MIN, P_A, P_S, P_FISHER, P_CAL = 60, 0.01, 0.05, 0.01, 0.05


def code_sha():
    """Provenance: the model code and the registered settings, not execution controls (STAGE, WORKERS, paths)."""
    r17 = {k: getattr(R17, k) for k in ("Q", "O", "E", "A", "K", "B_", "C_", "S_", "P_EMP", "R_REP", "MEMORY", "LAM",
                                        "KAPPA", "STARVE", "THETA", "FREE_SPACE", "SPACE", "RO", "FCAP", "SHARE",
                                        "FORAGE", "PDEATH", "CATCH", "SIGMA", "RAND_PLACE")}
    settings = json.dumps(dict(GENS=GENS, T_PRIMARY=T_PRIMARY, START=START, MU=MU, ARMS=ARMS, SEEDS_0=SEEDS_0,
                               SEEDS_1A=SEEDS_1A, SEEDS_1B=SEEDS_1B, N=N, GRID=GRID, FOOD=FOOD, R17=r17),
                          sort_keys=True)
    job_src = inspect.getsource(_job)                     # the call into the model (flags, imit_p)
    return hashlib.sha256((HERE / "model.py").read_bytes() + settings.encode() + job_src.encode()).hexdigest()[:16]


def git_commit():
    return subprocess.run(["git", "-C", str(HERE.parents[4]), "rev-parse", "HEAD"], capture_output=True,
                          text=True).stdout.strip()


def _job(stage, arm, seed, path):
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level3_markers import model
    t0 = time.time()
    out = model.run(R17.Q, R17.O, R17.E, R17.A, MU, START, ARMS[arm], seed, gens=GENS, n=N, k=R17.K, b=R17.B_,
                    c=R17.C_, s=R17.S_, pe=R17.P_EMP, r=R17.R_REP, memory=R17.MEMORY, lam=R17.LAM, kappa=R17.KAPPA,
                    food=FOOD, starve=R17.STARVE, theta=R17.THETA, free_space=R17.FREE_SPACE, space=R17.SPACE,
                    grid=GRID, ro=R17.RO, fcap=R17.FCAP, share=R17.SHARE, forage=R17.FORAGE, pdeath=R17.PDEATH,
                    catch=R17.CATCH, genes=True, sigma=R17.SIGMA, rand_place=R17.RAND_PLACE, imit_p=0.0,
                    markers=True, disc_defect=(stage == "0"))
    counts, genestate, ghist = np.asarray(out[0]), np.asarray(out[17]), np.asarray(out[18])
    validate_run(counts, genestate, ghist, stage == "0")
    meta = dict(stage=stage, arm=arm, seed=seed, gens=GENS, code_sha=code_sha(), commit=git_commit(),
                wall_s=time.time() - t0)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, counts=counts, genestate=genestate, ghist=ghist, meta=json.dumps(meta))
    os.replace(tmp, path)
    return path.name


def validate_run(counts, gs, gh, calibration):
    """Reduced validation (registered in the README instead of rung 17b's full validator, whose start check assumes
    ALLC = (1, 1)): the model's own in-run checks plus the checks below; raises ValueError on a failure."""
    counts, gs, gh = np.asarray(counts), np.asarray(gs, float), np.asarray(gh)
    if counts.shape != (GENS + 1, 3) or gs.shape != (GENS + 1, 6) or gh.shape != (GENS, 8):
        raise ValueError("shapes")
    na, nc, n = counts.T
    if (counts < 0).any() or (na + nc > n).any() or (n > N).any():
        raise ValueError("label counts inconsistent")
    dead = np.nonzero(n == 0)[0]
    live = slice(0, dead[0]) if len(dead) else slice(0, GENS + 1)
    if len(dead) and ((n[dead[0]:] != 0).any() or not np.isnan(gs[dead[0]:]).all()):
        raise ValueError("states after extinction not empty / NaN")
    L = gs[live]
    if np.isnan(L).any() or (L < 0).any() or (L > 1).any() or (np.abs(L[:, 2:].sum(1) - 1.0) > 1e-9).any():
        raise ValueError("gene states not in [0, 1] or class shares not summing to 1")
    nd = round(START[1] * N)
    row0 = [0.0, 0.0, 0.0, 0.0, 1.0, 0.0] if calibration else [nd / N, 0.0, nd / N, 0.0, 1.0 - nd / N, 0.0]
    if not np.allclose(gs[0], row0, rtol=0, atol=1e-12):
        raise ValueError("gene state 0 is not the registered start")
    mut, elig, cons, ref, una, intd, hlp, efl = gh.T
    if (mut > elig).any() or (cons > intd + ref).any() or (hlp + efl != intd).any():
        raise ValueError("gene audit inconsistent")


def load(path):
    d = np.load(path)
    meta = json.loads(str(d["meta"]))
    c = d["counts"]
    if meta["code_sha"] != code_sha() or c.shape != (GENS + 1, 3) or tuple(c[0]) != (round(START[2] * N), round(START[0] * N), N):
        raise RuntimeError(f"{path.name}: other code, length or start")
    return d, meta


def took_over(gs):
    """Rung 17b's takeover rule on the last 100 states: mean g >= 0.8 and discriminator share >= 0.8 (averages over
    states), no extinction."""
    w = np.asarray(gs, float)[-100:]
    return bool(not np.isnan(w).any() and w[:, 0].mean() >= 0.8 and w[:, 2].mean() >= 0.8)


def DM(counts, t):
    """(discriminator-label count, marker-label count) at state t; 0, 0 after an extinction."""
    a, m, n = (int(v) for v in counts[t])
    return n - a - m, m


def execute(stage, arms, seeds):
    d = RAW / f"stage{stage[0]}"
    d.mkdir(parents=True, exist_ok=True)
    todo = []
    for arm in arms:
        for s in seeds:
            p = d / f"{arm}_{s}.npz"
            if p.exists():
                load(p)
            else:
                todo.append((stage[0], arm, s, p))
    print(f"stage {stage}: {len(todo)} runs to do on {WORKERS} workers")
    _pool(todo, _job)


def _pool(todo, fn):
    """Run jobs with at most WORKERS in flight; a new job is submitted only after one finishes without error, so
    the first failure stops all launching (jobs already running finish) and is re-raised."""
    todo = list(todo)
    with ProcessPoolExecutor(WORKERS) as ex:
        live = {ex.submit(fn, *args) for args in todo[:WORKERS]}
        nxt = len(live)
        while live:
            done, live = wait(live, return_when=FIRST_COMPLETED)
            names = [f.result() for f in done]              # any failure raises here, before any new submission
            for name in names:
                print("finished", name, flush=True)
                if nxt < len(todo):
                    live.add(ex.submit(fn, *todo[nxt]))
                    nxt += 1


def tally(stage_dir, arm, seeds, t):
    """Per run (D, M) at t, and counts of D > M, D < M, ties."""
    rows = [DM(load(RAW / stage_dir / f"{arm}_{s}.npz")[0]["counts"], t) for s in seeds]
    gt = int(sum(dd > m for dd, m in rows))
    lt = int(sum(dd < m for dd, m in rows))
    return rows, gt, lt, len(rows) - gt - lt


def calibrate():
    execute("0", ["test"], SEEDS_0)
    _, gt, lt, ties = tally("stage0", "test", SEEDS_0, T_PRIMARY)
    p = binomtest(gt, gt + lt, 0.5).pvalue if gt + lt else 1.0
    out = dict(verdict="OK" if p >= P_CAL else "STOP: block position biases the comparison", D_gt_M=gt, D_lt_M=lt,
               ties=ties, p_two_sided=float(p), code_sha=code_sha(), commit=git_commit())
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "stage0_summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def interim():
    _, gt, lt, ties = tally("stage1", "test", SEEDS_1A, T_PRIMARY)
    out = dict(decision="STOP (futility)" if gt < INTERIM_MIN else "CONTINUE", test_D_gt_M_of_50=gt)
    (DATA / "interim.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def analyse():
    seeds = SEEDS_1A + SEEDS_1B
    res = {}
    for arm in ARMS:
        rows, gt, lt, ties = tally("stage1", arm, seeds, T_PRIMARY)
        res[arm] = dict(D_gt_M=gt, D_lt_M=lt, ties=ties,
                        p_D_gt_M=binomtest(gt, gt + lt, 0.5, alternative="greater").pvalue if gt + lt else 1.0,
                        p_M_gt_D=binomtest(lt, gt + lt, 0.5, alternative="greater").pvalue if gt + lt else 1.0,
                        report={str(t): tally("stage1", arm, seeds, t)[1:] for t in T_REPORT},
                        late_n=[float(load(RAW / "stage1" / f"{arm}_{s}.npz")[0]["counts"][-100:, 2].mean())
                                for s in seeds],
                        took_over=[took_over(load(RAW / "stage1" / f"{arm}_{s}.npz")[0]["genestate"]) for s in seeds])
    A, S = res["test"], res["shuffled"]
    late_A = [v for v, t in zip(A.pop("late_n"), A["took_over"]) if t]
    late_S = S.pop("late_n")
    A["took_over"], S["took_over"] = int(sum(A["took_over"])), int(sum(S["took_over"]))
    group = dict(note="measured with the mechanism on (descriptive)", mean_late_n_test_takeover_runs=(
        float(np.mean(late_A)) if late_A else None), mean_late_n_shuffled=float(np.mean(late_S)),
        larger=bool(late_A and np.mean(late_A) > np.mean(late_S)))
    a = A["D_gt_M"] >= A_MIN and A["p_D_gt_M"] < P_A
    b = S["p_D_gt_M"] >= P_S
    # registered: ties (including both 0 and extinct runs) are excluded, as in the sign tests
    pf = fisher_exact([[A["D_gt_M"], A["D_lt_M"]], [S["D_gt_M"], S["D_lt_M"]]],
                      alternative="greater")[1]
    a, b, c = bool(a), bool(b), bool(pf < P_FISHER)
    pf = float(pf)
    dilemma = bool(S["p_M_gt_D"] < 0.05)
    out = dict(verdict="arises: passed" if (a and b and c) else "arises: failed", a=a, b=b, c=c, p_fisher=pf,
               dilemma_part_shuffled_markers_beat_discriminators=dilemma, group_comparison_mechanism_on=group,
               dilemma_yes=bool(dilemma and group["larger"]), arms=res, code_sha=code_sha(),
               commit=git_commit())
    (DATA / "stage1_summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def main(stage=None):
    global STAGE
    if stage is not None:
        STAGE = stage
    if STAGE == "0":
        calibrate()
        return
    if json.loads((DATA / "stage0_summary.json").read_text())["verdict"] != "OK":
        raise RuntimeError("calibration did not pass")
    if STAGE == "1a":
        execute("1a", list(ARMS), SEEDS_1A)
    elif STAGE == "interim":
        interim()
    elif STAGE == "1b":
        if json.loads((DATA / "interim.json").read_text())["decision"] != "CONTINUE":
            raise RuntimeError("interim check said STOP")
        execute("1b", list(ARMS), SEEDS_1B)
    elif STAGE == "analyse":
        analyse()
    else:
        raise ValueError(STAGE)


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else None)
