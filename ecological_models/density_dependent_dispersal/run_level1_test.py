"""Runner and analysis for the Kanwal & Gardner level-1 test at 1,000 breeders (ecological_models/level1_kg/README.md).

From the repo root, per stage:
    ./.conda/bin/python -m ecological_models.density_dependent_dispersal.run_level1_test <stage>

Stages, in this order (each refuses to start without the previous one's summary in data/level1/):
  "prep"     Part A residents (five burn-ins per cell, z = 0, b1 and b2 mutating), Part B (dilemma, 10 runs per cell)
             and the Part C speed benchmark (speed only). -> prep.json
  "stage0"   neutral calibration (two markers per trial) per cell and arm; K per cell-arm; budget. -> stage0.json
  "main"     Part A trials (K per cell and arm, chunks in a registered random order) and Part C runs (20 per cell and
             arm, segments of SEG_LEN generations, at most WORKERS // 4 in flight), in one scheduler; Part A futility
             and budget checks at half K of each T arm and the Part C hard-failure check (interim.json); first looks
             (first_look.json, first_look_c.json).
  "analyse"  registered criteria, verdicts and label. -> verdict.json
Raw output goes to ~/simulation_results/kg_level1/. Every launched job is written to a ledger first; on restart,
launched jobs without output are run first. A crashed job stops all launching.
"""

from __future__ import annotations

import hashlib
import inspect
import json
import math
import multiprocessing
import os
import subprocess
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import numpy as np

from ecological_models.density_dependent_dispersal.run_lasts_test import cp_interval, p_fewer, p_more, power_half

STAGE = "prep"
WORKERS = 30

HERE = Path(__file__).resolve().parent
RAW = Path.home() / "simulation_results" / "kg_level1"
DATA = HERE / "data" / "level1"
R2_VERDICT = HERE / "data" / "lasts_r2" / "verdict.json"

# ---- registered settings (README Parts A-C, interim checks, compute)
TOTAL = 1000
K_OFF = 100
CELLS = [(2, 0.8), (5, 0.8)]
PRIMARY = (2, 0.8)
BURN_SEEDS = {2: [650, 651, 652, 653, 654], 5: [660, 661, 662, 663, 664]}
G_BURN = 5_000
Z_H = {2: 0.384, 5: 0.306}                   # Stage M T-arm endpoint means (run_lineage_test.z_primary)
ARMS = {"T": False, "X": True}               # value: shuffle
G_MAX = 200_000
T_GROWTH = 50
T_REPORT = 100
STAGE0_SEED0 = 5_000_000
STAGE0_FIX = 40
STAGE0_CPU_H = 8.0
CENS_MAX = 0.01
MIN_FIX = 10
E_FIX = 40
K_STEP = 1_000
PARTA_SEED0 = 6_000_000
ORDER_SEED = 2
B_SEEDS = list(range(700, 710))
B_G = 100
C_SEEDS = {2: list(range(800, 820)), 5: list(range(820, 840))}
C_G = 200_000
SEG_LEN = 10_000
M_AUTHORS = 0.01
Z_FLOOR = {2: 0.24, 5: 0.20}
C_FROM = 5_000
C_WINDOW = 1_000
C_TERMINAL = 100
C_LAST = 5_000
C_BAR = 18
HARD_G = 100_000
HARD_FAILS = 3
MAX_CRASHES = 3                              # crashed runs are recorded and count against a pass; at 3, stop
BENCH_G = 2_000
BENCH_SEED = 1
BUDGET_H = 200.0
FIRST_LOOK = 0.10
FIRST_LOOK_C_G = 20_000
REFILL_NOTE = 0.01
BOOT = 10_000
BOOT_BATCH = 200
ALPHA = 0.05
CHUNK = 100
STAGE0_CHUNK = 20


def settings():
    keys = ("TOTAL", "K_OFF", "CELLS", "PRIMARY", "BURN_SEEDS", "G_BURN", "Z_H", "ARMS", "G_MAX", "T_GROWTH",
            "T_REPORT", "STAGE0_SEED0", "STAGE0_FIX", "STAGE0_CPU_H", "CENS_MAX", "MIN_FIX", "E_FIX", "K_STEP",
            "PARTA_SEED0", "ORDER_SEED", "B_SEEDS", "B_G", "C_SEEDS", "C_G", "SEG_LEN", "M_AUTHORS", "Z_FLOOR",
            "C_FROM", "C_WINDOW", "C_TERMINAL", "C_LAST", "C_BAR", "HARD_G", "HARD_FAILS", "MAX_CRASHES", "BENCH_G", "BENCH_SEED",
            "BUDGET_H", "FIRST_LOOK", "FIRST_LOOK_C_G", "REFILL_NOTE", "BOOT", "ALPHA", "CHUNK", "STAGE0_CHUNK")
    g = globals()
    return {k: (str(g[k]) if isinstance(g[k], dict) else g[k]) for k in keys}


def code_sha():
    h = hashlib.sha256()
    for name in ("kg_level1.py", "kg_lasts.py", "kg_lineage.py", "kg_model.py"):
        h.update((HERE / name).read_bytes())
    h.update((HERE / "run_level1_test.py").read_bytes())          # scheduler, stop rules and verdicts included
    h.update(json.dumps(settings(), sort_keys=True).encode())
    for fn in (cp_interval, p_fewer, p_more, power_half):           # imported from run_lasts_test
        h.update(inspect.getsource(fn).encode())
    return h.hexdigest()[:16]


def git_commit():
    root = HERE.parents[1]
    return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def _save(path, meta, **arrays):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, meta=json.dumps(meta), **arrays)
    os.replace(tmp, path)


def _load(path, **expect):
    d = np.load(path)
    meta = json.loads(str(d["meta"]))
    if meta["code_sha"] != code_sha():
        raise RuntimeError(f"{path.name}: made with other code or settings")
    for k, v in expect.items():
        if meta[k] != v:
            raise RuntimeError(f"{path.name}: {k} = {meta[k]}, expected {v}")
    return d, meta


def _write(name, obj):
    DATA.mkdir(parents=True, exist_ok=True)
    tmp = DATA / (name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1))
    os.replace(tmp, DATA / name)


def _read(name):
    p = DATA / name
    if not p.exists():
        raise RuntimeError(f"{name} missing: run the previous stage first")
    obj = json.loads(p.read_text())
    if obj.get("code_sha") != code_sha():
        raise RuntimeError(f"{name}: made with other code or settings")
    return obj


def ckey(n, c):
    return f"n{n}_c{c}"


# ---------------------------------------------------------------- jobs (worker processes)

def burn_path(n, seed):
    return RAW / "burnin" / f"n{n}_seed{seed}.npz"


def _burn_job(n, c, seed):
    from ecological_models.density_dependent_dispersal import kg_lineage as KL
    t0 = time.process_time()
    B, trace = KL.burn_in(n, c, G_BURN, seed, k=K_OFF, total_breeders=TOTAL)
    _save(burn_path(n, seed), dict(code_sha=code_sha(), n=n, c=c, seed=seed, G_burn=G_BURN, total=TOTAL,
                                   cpu_s=time.process_time() - t0), B=B, trace=trace)
    return dict(cpu_s=time.process_time() - t0)


_RES = {}


def resident(n, i):
    """Run or trial i uses burn-in i mod 5 of its cell (cached per worker process)."""
    seed = BURN_SEEDS[n][i % len(BURN_SEEDS[n])]
    if (n, seed) not in _RES:
        d, _ = _load(burn_path(n, seed), n=n, seed=seed, total=TOTAL)
        _RES[(n, seed)] = d["B"]
    return _RES[(n, seed)]


def b_path(n, seed):
    return RAW / "partB" / f"n{n}_seed{seed}.npz"


def crash_path(path):
    return path.with_suffix(".crashed.json")


def _b_job(n, c, i, seed):
    from ecological_models.density_dependent_dispersal import kg_level1 as K1
    t0 = time.process_time()
    try:
        share, refills = K1.run_common_closed(resident(n, i), n, c, B_G, seed, Z_H[n], k=K_OFF)
    except Exception as e:                  # registered: a crashed Part B run counts as helper share 1
        _crash(b_path(n, seed), e)
        return dict(cpu_s=time.process_time() - t0, crashed=True)
    _save(b_path(n, seed), dict(code_sha=code_sha(), n=n, c=c, seed=seed, burn=BURN_SEEDS[n][i % 5],
                                refills=refills, cpu_s=time.process_time() - t0), share=share)
    return dict(cpu_s=time.process_time() - t0, crashed=False)


def _crash(path, e):
    import traceback
    path.parent.mkdir(parents=True, exist_ok=True)
    crash_path(path).write_text(json.dumps(dict(code_sha=code_sha(), error=repr(e), trace=traceback.format_exc())))


def _bench_job(n, c, arm):
    """Part C speed only: BENCH_G generations of the Part C kernel from burn-in 0; no trait value is kept."""
    from ecological_models.density_dependent_dispersal import kg_level1 as K1
    st = K1.start_state(resident(n, 0), C_G)
    K1.run_segment(st, n, c, ARMS[arm], BENCH_SEED, 0, 2, C_G, m=M_AUTHORS, k=K_OFF)    # warm-up (compilation)
    t0 = time.process_time()
    K1.run_segment(st, n, c, ARMS[arm], BENCH_SEED, 0, BENCH_G, C_G, m=M_AUTHORS, k=K_OFF)
    return dict(n=n, c=c, arm=arm, cpu_s_per_gen=(time.process_time() - t0) / BENCH_G)


def _run_trials(n, c, arm, kind, seed0, start, count):
    from ecological_models.density_dependent_dispersal import kg_level1 as K1
    rows = []
    for i in range(start, start + count):
        t0 = time.process_time()
        r = K1.trial(resident(n, i), n, c, ARMS[arm], kind, seed0 + i, z_h=Z_H[n], g_max=G_MAX, k=K_OFF)
        r["cpu_s"] = time.process_time() - t0
        r["idx"] = i
        rows.append(r)
    return rows


def chunk_size(stage):
    return STAGE0_CHUNK if stage == "stage0" else CHUNK


def chunk_path(stage, n, c, arm, kind, j):
    return RAW / stage / f"{ckey(n, c)}_{arm}_{kind}" / f"chunk{j:05d}.npz"


def _chunk_job(stage, n, c, arm, kind, j):
    """Chunk j = trials j*size .. (j+1)*size - 1; stage0 uses kind "M" (two markers), part A kind "H"."""
    seed0 = STAGE0_SEED0 if stage == "stage0" else PARTA_SEED0
    size = chunk_size(stage)
    rows = _run_trials(n, c, arm, kind, seed0, j * size, size)
    arrays = dict(idx=np.array([r["idx"] for r in rows], np.int64),
                  outcome=np.array([r["outcome"] for r in rows], np.int8),
                  end=np.array([r["end"] for r in rows], np.int64),
                  I=np.stack([r["I"] for r in rows]).astype(np.int32),
                  M=np.stack([r["M"] for r in rows]).astype(np.int32),
                  refills=np.array([r["refills"] for r in rows], np.int64),
                  cpu_s=np.array([r["cpu_s"] for r in rows]))
    _save(chunk_path(stage, n, c, arm, kind, j),
          dict(code_sha=code_sha(), stage=stage, n=n, c=c, arm=arm, kind=kind, chunk=j, chunk_size=size,
               seed0=seed0, G_max=G_MAX), **arrays)
    return chunk_stats(arrays) | dict(job="chunk", key=(stage, n, c, arm, kind), chunk=j)


def chunk_stats(a):
    o = a["outcome"]
    return dict(trials=int(len(o)), fI=int((o == 1).sum()), fM=int((o == 2).sum()), u=int((o == 3).sum()),
                lost=int((o == 0).sum()), I50=int(a["I"][:, T_GROWTH].sum()), M50=int(a["M"][:, T_GROWTH].sum()),
                refill_trials=int((a["refills"] > 0).sum()), cpu_s=float(a["cpu_s"].sum()))


def seg_path(n, c, arm, seed, seg):
    return RAW / "partC" / f"{ckey(n, c)}_{arm}" / f"seed{seed}" / f"seg{seg:03d}.npz"


def _seg_job(n, c, arm, r, seg):
    """Part C run r (seed C_SEEDS[n][r], burn-in r mod 5), segment seg, from the previous segment's saved state."""
    from ecological_models.density_dependent_dispersal import kg_level1 as K1
    seed = C_SEEDS[n][r]
    t0 = time.process_time()
    if seg == 0:
        st = K1.start_state(resident(n, r), C_G)
    else:
        d, _ = _load(seg_path(n, c, arm, seed, seg - 1), n=n, c=c, arm=arm, seed=seed, seg=seg - 1)
        st = dict(B=d["B"], last_seen=d["last_seen"], g=int(d["g"]))
    try:
        st, rec = K1.run_segment(st, n, c, ARMS[arm], seed, seg, SEG_LEN, C_G, m=M_AUTHORS, k=K_OFF)
    except Exception as e:                  # registered: a crashed run counts against L1 / L2 / L3
        _crash(seg_path(n, c, arm, seed, seg), e)
        return dict(job="seg", key=(n, c, arm, r), seg=seg, cpu_s=time.process_time() - t0, crashed=True)
    cpu = time.process_time() - t0
    _save(seg_path(n, c, arm, seed, seg), dict(code_sha=code_sha(), n=n, c=c, arm=arm, seed=seed, seg=seg,
                                               burn=BURN_SEEDS[n][r % 5], cpu_s=cpu),
          B=st["B"], last_seen=st["last_seen"], g=np.array(st["g"]), **rec)
    return dict(job="seg", key=(n, c, arm, r), seg=seg, cpu_s=cpu, crashed=False)


# ---------------------------------------------------------------- scheduling

def _adaptive(next_job, on_done):
    """Keep at most WORKERS jobs in flight. next_job() gives (fn, args) or None. Every finished result is checked (a
    failure raises, so launching stops) and passed to on_done before new launches."""
    with ProcessPoolExecutor(WORKERS, mp_context=multiprocessing.get_context("fork")) as ex:
        live = set()

        def fill():
            while len(live) < WORKERS:
                nj = next_job()
                if nj is None:
                    return
                live.add(ex.submit(nj[0], *nj[1]))

        fill()
        while live:
            done, rest = wait(live, return_when=FIRST_COMPLETED)
            live.clear()
            live.update(rest)
            results = [f.result() for f in done]
            for r in results:
                on_done(r)
            fill()


def _simple(jobs, fn):
    out = []
    it = iter(jobs)
    _adaptive(lambda: (lambda a: None if a is None else (fn, a))(next(it, None)), out.append)
    return out


def ledger_path(stage):
    return RAW / stage / "launched.jsonl"


def ledger_add(stage, item):
    p = ledger_path(stage)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a") as f:
        f.write(json.dumps(item) + "\n")
        f.flush()
        os.fsync(f.fileno())


def ledger_items(stage):
    p = ledger_path(stage)
    if not p.exists():
        return []
    out = []
    for line in p.read_text().splitlines():
        if line.strip():
            it = json.loads(line)
            if it not in out:
                out.append(it)
    return out


def item_done(item):
    if item[0] == "chunk":
        _, stage, n, c, arm, kind, j = item
        return chunk_path(stage, n, c, arm, kind, j).exists()
    _, n, c, arm, r, seg = item
    p = seg_path(n, c, arm, C_SEEDS[n][r], seg)
    return p.exists() or crash_path(p).exists()


def run_crashed(n, c, arm, r):
    d = seg_path(n, c, arm, C_SEEDS[n][r], 0).parent
    return d.exists() and any(d.glob("*.crashed.json"))


# ---------------------------------------------------------------- stage: prep

def prep():
    _simple([(n, c, s) for (n, c) in CELLS for s in BURN_SEEDS[n] if not burn_path(n, s).exists()], _burn_job)
    cells = {}
    cpu = 0.0
    for (n, c) in CELLS:
        runs = []
        for s in BURN_SEEDS[n]:
            d, meta = _load(burn_path(n, s), n=n, seed=s, G_burn=G_BURN, total=TOTAL)
            cpu += meta["cpu_s"]
            B, tr = d["B"], d["trace"]
            last = tr[-1000:]
            runs.append(dict(seed=s, b1_mean_last1000=float(np.nanmean(last[:, 0])),
                             b2_mean_last1000=float(np.nanmean(last[:, 1])),
                             b2_minus_b1_last1000=float(np.nanmean(last[:, 1] - last[:, 0])),
                             dispersal_attempt_rate_last1000=float(np.nanmean(last[:, 2])),
                             refills_total=float(np.nansum(tr[1:, 3])),
                             b1_final_quantiles=np.quantile(B[:, :, 0], [0.05, 0.5, 0.95]).tolist(),
                             b2_final_quantiles=np.quantile(B[:, :, 1], [0.05, 0.5, 0.95]).tolist()))
        cells[ckey(n, c)] = dict(runs=runs, z_h=Z_H[n])
    # Part B: dilemma at 1,000 breeders
    def b_crashes():
        return sum(crash_path(b_path(n, s)).exists() for (n, _c) in CELLS for s in B_SEEDS)

    def b_done(r):
        if b_crashes() >= MAX_CRASHES:
            raise RuntimeError("part B: repeated crashes; stopping (fix before going on)")

    b_done(None)                                     # also on restart, before anything is launched
    jobs = iter([(n, c, i, s) for (n, c) in CELLS for i, s in enumerate(B_SEEDS)
                 if not b_path(n, s).exists() and not crash_path(b_path(n, s)).exists()])
    _adaptive(lambda: (lambda a: None if a is None else (_b_job, a))(next(jobs, None)), b_done)
    for (n, c) in CELLS:
        shares, crashed, refills = [], 0, 0
        for s in B_SEEDS:
            if crash_path(b_path(n, s)).exists():
                shares.append(1.0)
                crashed += 1
                continue
            d, meta = _load(b_path(n, s), n=n, seed=s)
            cpu += meta["cpu_s"]
            refills += meta["refills"]
            shares.append(float(d["share"][B_G]))
        cells[ckey(n, c)]["partB"] = partB_verdict(shares, Z_H[n]) | dict(crashed_runs=crashed, refills=refills)
    if sum(v["partB"]["crashed_runs"] for v in cells.values()) >= MAX_CRASHES:
        raise RuntimeError("part B: repeated crashes; stopping (fix before going on)")
    # Part C speed benchmark (speed only)
    bench = _simple([(n, c, arm) for (n, c) in CELLS for arm in ARMS], _bench_job)
    per_gen = {f"{ckey(b['n'], b['c'])}_{b['arm']}": b["cpu_s_per_gen"] for b in bench}
    cpu += sum(v * BENCH_G for v in per_gen.values())
    c_proj = sum(v * C_G * len(C_SEEDS[int(k.split("_")[0][1:])]) for k, v in per_gen.items())
    out = dict(code_sha=code_sha(), commit=git_commit(), cells=cells, bench_cpu_s_per_gen=per_gen,
               partC_projected_cpu_h=c_proj / 3600, cpu_h=cpu / 3600, decision="CONTINUE to stage0")
    _write("prep.json", out)
    print(json.dumps(out, indent=1))


def boot_mean_upper(x, seed=0):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    m = x[rng.integers(0, len(x), (BOOT, len(x)))].mean(1)
    return float(np.percentile(m, 97.5))


def partB_verdict(shares, z_h):
    hi = boot_mean_upper(shares)
    benefit = 0.5 + 0.5 * (1 - z_h) * z_h
    within = hi < 0.5
    return dict(shares_g100=shares, mean=float(np.mean(shares)), upper95=hi, within_group_disadvantage=bool(within),
                helper_patch_survival=benefit, group_benefit=bool(benefit > 0.5),
                dilemma="yes" if within and benefit > 0.5 else "not shown")


# ---------------------------------------------------------------- stage: stage0

def _existing(stage, n, c, arm, kind):
    d = chunk_path(stage, n, c, arm, kind, 0).parent
    found = {}
    for p in sorted(d.glob("chunk*.npz")) if d.exists() else []:
        if p.name.endswith(".tmp.npz"):
            continue
        a, meta = _load(p, stage=stage, n=n, c=c, arm=arm, kind=kind, chunk_size=chunk_size(stage), G_max=G_MAX)
        found[meta["chunk"]] = chunk_stats(a)
    return found


def _sum(stats):
    keys = ("trials", "fI", "fM", "u", "lost", "I50", "M50", "refill_trials", "cpu_s")
    return {k: sum(s[k] for s in stats) for k in keys}


def stage0():
    p = _read("prep.json")
    combos = [(n, c, arm) for (n, c) in CELLS for arm in ARMS]
    st = {key: dict(stats=dict(_existing("stage0", *key, "M")), next=0, live=0) for key in combos}
    per_combo = max(1, WORKERS // len(combos))
    pending = [it for it in ledger_items("stage0") if not item_done(it)]

    def stopped(s):
        t = _sum([v for v in s["stats"].values() if v is not None])
        return t["fI"] + t["fM"] >= STAGE0_FIX or t["cpu_s"] >= STAGE0_CPU_H * 3600

    rr = [0]

    def next_job():
        if pending:
            it = pending.pop(0)
            key = tuple(it[2:5])
            st[key]["stats"][it[6]] = None
            st[key]["live"] += 1
            return _chunk_job, tuple(it[1:])
        for _ in range(len(combos)):
            key = combos[rr[0] % len(combos)]
            rr[0] += 1
            s = st[key]
            if stopped(s) or s["live"] >= per_combo:
                continue
            while s["next"] in s["stats"]:
                s["next"] += 1
            j = s["next"]
            s["next"] += 1
            s["stats"][j] = None
            s["live"] += 1
            ledger_add("stage0", ["chunk", "stage0", *key, "M", j])
            return _chunk_job, ("stage0", *key, "M", j)
        return None

    def on_done(r):
        key = r["key"][1:4]
        st[key]["stats"][r["chunk"]] = r
        st[key]["live"] -= 1

    _adaptive(next_job, on_done)
    if any(not item_done(it) for it in ledger_items("stage0")):
        raise RuntimeError("stage 0: launched chunks without output")
    stage0_analyse(p)


def stage0_analyse(p=None):
    p = p or _read("prep.json")
    cells = {}
    cpu_total = p["cpu_h"] * 3600
    for (n, c) in CELLS:
        for arm in ARMS:
            found = _existing("stage0", n, c, arm, "M")
            ends = []
            for j in sorted(found):
                a, _ = _load(chunk_path("stage0", n, c, arm, "M", j))
                ends.append(a["end"])
            t = _sum(found.values())
            ends = np.concatenate(ends) if ends else np.array([0])
            fix = t["fI"] + t["fM"]
            plo, phi = cp_interval(fix, t["trials"]) if t["trials"] else (0.0, 1.0)
            lo, hi = plo / 2, phi / 2          # per founder; approximate coverage (stops on a fixation count)
            cens = t["u"] / t["trials"] if t["trials"] else 1.0
            resolved = cens <= CENS_MAX and fix >= MIN_FIX
            cpu_total += t["cpu_s"]
            cells[f"{ckey(n, c)}_{arm}"] = dict(
                n=n, c=c, arm=arm, trials=t["trials"], fixations=fix, censored=t["u"], censored_share=cens,
                rho_M=fix / (2 * t["trials"]) if t["trials"] else None, rho_M_lo=lo, rho_M_hi=hi,
                cpu_h=t["cpu_s"] / 3600, cpu_s_per_trial=t["cpu_s"] / t["trials"] if t["trials"] else None,
                trial_length_quantiles=np.quantile(ends, [0.5, 0.9, 0.99, 0.999, 1.0]).tolist(),
                refill_trials=t["refill_trials"], resolved=bool(resolved),
                K=(int(math.ceil(E_FIX / lo / K_STEP)) * K_STEP if resolved and lo > 0 else None))
    projA = sum(v["K"] * v["cpu_s_per_trial"] for v in cells.values() if v["resolved"])
    projC = p["partC_projected_cpu_h"] * 3600
    remaining = BUDGET_H * 3600 - cpu_total - projC
    factor = 1.0
    if projA > remaining:
        factor = max(0.0, remaining / projA)
        for v in cells.values():
            if v["resolved"]:
                v["K_unreduced"] = v["K"]
                v["K"] = int(v["K"] * factor // CHUNK) * CHUNK
    for v in cells.values():
        if v["resolved"] and v["K"]:
            v["expected_marker_fix_at_lo"] = v["K"] * v["rho_M_lo"]
            v["power_half_rate_at_lo"] = power_half(v["K"] * v["rho_M_lo"])
    out = dict(code_sha=code_sha(), commit=git_commit(), cells=cells, cpu_h_so_far=cpu_total / 3600,
               partA_projected_cpu_h_neutral_rate=projA / 3600, partC_projected_cpu_h=projC / 3600,
               K_reduction_factor=factor)
    _write("stage0.json", out)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- stage: main (Part A + Part C)

def partA_combos(s0):
    return [(n, c, arm, s0["cells"][f"{ckey(n, c)}_{arm}"]["K"]) for (n, c) in CELLS for arm in ARMS
            if s0["cells"][f"{ckey(n, c)}_{arm}"]["resolved"] and s0["cells"][f"{ckey(n, c)}_{arm}"]["K"]]


def partA_order(combos):
    chunks = [(n, c, arm, j) for (n, c, arm, K) in combos for j in range(K // CHUNK)]
    order = np.random.default_rng(ORDER_SEED).permutation(len(chunks))
    return [chunks[i] for i in order]


def seg_done(n, c, arm, r):
    """Number of consecutive finished segments of a Part C run."""
    s = 0
    while s < C_G // SEG_LEN and seg_path(n, c, arm, C_SEEDS[n][r], s).exists():
        s += 1
    return s


def c_trace(n, c, arm, r, upto=None):
    """Mean z per generation 0.. of a Part C run, from its finished segments (generation 0 = 0: start without
    helping)."""
    segs = seg_done(n, c, arm, r) if upto is None else upto
    zs = [np.zeros(1)]
    for s in range(segs):
        d, _ = _load(seg_path(n, c, arm, C_SEEDS[n][r], s), n=n, c=c, arm=arm, seed=C_SEEDS[n][r], seg=s)
        zs.append(d["z"])
    return np.concatenate(zs)


def main_stage():
    _read("prep.json")
    s0 = _read("stage0.json")
    from ecological_models.density_dependent_dispersal import kg_level1 as K1
    combos = partA_combos(s0)
    chunks = partA_order(combos)
    Kof = {(n, c, arm): K for (n, c, arm, K) in combos}
    half_set = {}
    for (n, c, arm, j) in chunks:
        k = (n, c, arm)
        if arm == "T" and len(half_set.setdefault(k, [])) < math.ceil(Kof[k] // CHUNK / 2):
            half_set[k].append(j)
    look_set = chunks[:math.ceil(FIRST_LOOK * len(chunks))]
    ipath = DATA / "interim.json"
    interim = (json.loads(ipath.read_text()) if ipath.exists()
               else dict(code_sha=code_sha(), checks={}, budget_stop=False, partC={}))
    if interim["code_sha"] != code_sha():
        raise RuntimeError("interim.json: other code")
    done = {k: _existing("partA", *k, "H") for k in Kof}
    launched = {k: set(done[k]) for k in Kof}
    pending = [it for it in ledger_items("partA") if not item_done(it)]
    it_chunks = iter(chunks)
    n_seg = C_G // SEG_LEN
    c_runs = [(n, c, arm, r) for (n, c) in CELLS for arm in ARMS for r in range(len(C_SEEDS[n]))]
    c_next = {k: seg_done(*k) for k in c_runs}            # next segment to launch
    c_live = set()
    c_cap = max(1, WORKERS // 4)
    c_cpu = {}                                           # finished segment CPU seconds per cell-arm (all sessions)
    for key in c_runs:
        n_, c_, arm_, r_ = key
        for s_ in range(seg_done(*key)):
            _, meta_ = _load(seg_path(n_, c_, arm_, C_SEEDS[n_][r_], s_))
            c_cpu.setdefault(f"{ckey(n_, c_)}_{arm_}", []).append(meta_["cpu_s"])
    cpu_before = s0["cpu_h_so_far"] * 3600

    def cell_stopped(n, c):
        return interim["partC"].get(ckey(n, c), {}).get("decision") == "STOP (hard failure)"

    def a_stopped(k):
        return interim["budget_stop"] or interim["checks"].get(f"{ckey(k[0], k[1])}_{k[2]}", {}).get(
            "decision") == "STOP (futility)"

    def next_job():
        if pending:
            item = pending.pop(0)
            if item[0] == "chunk":
                launched[tuple(item[2:5])].add(item[6])
                return _chunk_job, tuple(item[1:])
            key = tuple(item[1:5])
            c_live.add(key)
            c_next[key] = item[5] + 1
            return _seg_job, tuple(item[1:])
        if len(c_live) < c_cap:                          # Part C first, up to its share of the workers
            nj = next_seg()
            if nj:
                return nj
        for (n, c, arm, j) in it_chunks:
            k = (n, c, arm)
            if j in launched[k] or a_stopped(k):
                continue
            launched[k].add(j)
            ledger_add("partA", ["chunk", "partA", n, c, arm, "H", j])
            return _chunk_job, ("partA", n, c, arm, "H", j)
        return next_seg()                                # Part A has nothing left to launch: idle workers go to C

    def next_seg():
        """The eligible run with the fewest launched segments (ties: registered run order), so runs advance evenly
        and the first look and the hard-failure check come at their registered points."""
        ok = [key for key in c_runs if key not in c_live and c_next[key] < n_seg
              and not cell_stopped(key[0], key[1]) and not run_crashed(*key)]
        if ok:
            key = min(ok, key=lambda kk: (c_next[kk], c_runs.index(kk)))
            seg = c_next[key]
            c_next[key] += 1
            c_live.add(key)
            ledger_add("partA", ["seg", *key, seg])
            return _seg_job, (*key, seg)
        return None

    by_combo = {}
    for (n, c, arm, j) in chunks:
        by_combo.setdefault((n, c, arm), []).append(j)

    def cpu_per_trial(k):
        pre = []
        for j in by_combo[k]:
            if j not in done[k]:
                break
            pre.append(done[k][j])
        t = _sum(pre)
        return t["cpu_s"] / t["trials"] if t["trials"] else s0["cells"][f"{ckey(*k[:2])}_{k[2]}"]["cpu_s_per_trial"]

    def c_used_and_left():
        used = 0.0
        left = 0.0
        p = _read("prep.json")
        for key in c_runs:
            n, c, arm, r = key
            segs = seg_done(*key)
            for s in range(segs):
                _, meta = _load(seg_path(n, c, arm, C_SEEDS[n][r], s))
                used += meta["cpu_s"]
            if not cell_stopped(n, c) and not run_crashed(*key):
                ca = f"{ckey(n, c)}_{arm}"
                per = (np.mean(c_cpu[ca]) if c_cpu.get(ca) else p["bench_cpu_s_per_gen"][ca] * SEG_LEN)
                left += (n_seg - segs) * per
        return used, left

    def check_a(k):
        nm = f"{ckey(k[0], k[1])}_{k[2]}"
        if k in half_set and nm not in interim["checks"] and all(j in done[k] for j in half_set[k]):
            t = _sum([done[k][j] for j in half_set[k]])
            R = t["I50"] / t["M50"] if t["M50"] else float("inf")
            stop = t["fI"] <= t["fM"] and R <= 1.0
            used_a = sum(_sum(v.values())["cpu_s"] for v in done.values())
            used_c, left_c = c_used_and_left()
            proj = cpu_before + used_a + used_c + left_c
            for kk in Kof:
                if not a_stopped(kk):
                    proj += (Kof[kk] - _sum(done[kk].values())["trials"]) * cpu_per_trial(kk)
            interim["checks"][nm] = dict(trials=t["trials"], fH=t["fI"], fM=t["fM"], u=t["u"], R_T50=R,
                                         decision="STOP (futility)" if stop else "CONTINUE",
                                         cpu_h_used=(cpu_before + used_a + used_c) / 3600, cpu_h_projected=proj / 3600)
            if proj > BUDGET_H * 3600:
                interim["budget_stop"] = True
            _write("interim.json", interim)
            print("interim", nm, interim["checks"][nm], "budget_stop", interim["budget_stop"], flush=True)
        if not (DATA / "first_look.json").exists() and all(x[3] in done[x[:3]] for x in look_set):
            per = {}
            for (n, c, arm, j) in look_set:
                per.setdefault(f"{ckey(n, c)}_{arm}", []).append(done[(n, c, arm)][j])
            _write("first_look.json", dict(code_sha=code_sha(), chunks=len(look_set),
                                           combos={kk: _summ(_sum(v)) for kk, v in per.items()},
                                           note="informs the user only; no test, bar or setting changes"))
            print("first look (Part A) written", flush=True)

    def check_c():
        for (n, c) in CELLS:
            ck = ckey(n, c)
            if ck in interim["partC"]:
                continue
            Truns = [(n, c, "T", r) for r in range(len(C_SEEDS[n]))]
            if all(seg_done(*key) * SEG_LEN >= HARD_G or run_crashed(*key) for key in Truns):
                fails = [C_SEEDS[n][key[3]] for key in Truns
                         if run_crashed(*key) and seg_done(*key) * SEG_LEN < HARD_G
                         or K1.breached_by(c_trace(*key, upto=HARD_G // SEG_LEN), Z_FLOOR[n], HARD_G, C_FROM,
                                           C_WINDOW)]
                interim["partC"][ck] = dict(T_runs_breached_by_100k=len(fails), seeds=fails,
                                            decision="STOP (hard failure)" if len(fails) >= HARD_FAILS else "CONTINUE")
                _write("interim.json", interim)
                print("partC check", ck, interim["partC"][ck], flush=True)
        g20 = FIRST_LOOK_C_G // SEG_LEN
        if not (DATA / "first_look_c.json").exists() and all(seg_done(*key) >= g20 or cell_stopped(key[0], key[1])
                                                               or run_crashed(*key) for key in c_runs):
            look = {}
            for key in c_runs:
                if seg_done(*key) < g20:
                    continue
                gs, w = K1.smoothed(c_trace(*key, upto=g20), C_WINDOW)
                look.setdefault(f"{ckey(key[0], key[1])}_{key[2]}", []).append(round(float(w[-1]), 4))
            _write("first_look_c.json", dict(code_sha=code_sha(), generation=FIRST_LOOK_C_G, w_per_run=look,
                                             note="informs the user only; no test, bar or setting changes"))
            print("first look (Part C) written", flush=True)

    def on_done(r):
        if r["job"] == "chunk":
            k = r["key"][1:4]
            done[k][r["chunk"]] = r
            check_a(k)
        else:
            key = tuple(r["key"])
            c_live.discard(key)
            if r["crashed"]:
                crashes = sum(run_crashed(*kk) for kk in c_runs)
                print("partC crash", key, "segment", r["seg"], flush=True)
                if crashes >= MAX_CRASHES:
                    raise RuntimeError("part C: repeated crashes; stopping launches (fix before going on)")
            else:
                c_cpu.setdefault(f"{ckey(key[0], key[1])}_{key[2]}", []).append(r["cpu_s"])
            check_c()

    if sum(run_crashed(*kk) for kk in c_runs) >= MAX_CRASHES:      # also on restart, before anything is launched
        raise RuntimeError("part C: repeated crashes; stopping launches (fix before going on)")
    for k in Kof:
        check_a(k)
    check_c()
    _adaptive(next_job, on_done)
    if any(not item_done(it) for it in ledger_items("partA")):
        raise RuntimeError("main: launched jobs without output")
    print("main finished launching; budget_stop", interim["budget_stop"], flush=True)


def _summ(t):
    return dict(trials=t["trials"], fH=t["fI"], fM=t["fM"], u=t["u"], lost=t["lost"],
                R50=t["I50"] / t["M50"] if t["M50"] else None)


# ---------------------------------------------------------------- stage: analyse

def _ratios(H, M):
    """Per-resample ratio sum(H)/sum(M) with nan for 0/0 and inf for x/0."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return H / M


def strat_resamples(H, M, strata, seed):
    """BOOT stratified bootstrap resamples (trials resampled within each stratum) of sum(H) and sum(M)."""
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    hs = np.zeros(BOOT)
    ms = np.zeros(BOOT)
    for gidx in groups:
        Hg, Mg = H[gidx].astype(float), M[gidx].astype(float)
        left, pos = BOOT, 0
        while left > 0:
            b = min(BOOT_BATCH, left)
            idx = rng.integers(0, len(gidx), (b, len(gidx)))
            hs[pos:pos + b] += Hg[idx].sum(1)
            ms[pos:pos + b] += Mg[idx].sum(1)
            pos += b
            left -= b
    return hs, ms


BIG = np.finfo(float).max


def lower_a(r):
    """Lower 95% bound for criterion (a) (needs > 1): 0/0 counts as 0, x/0 as +inf."""
    return float(np.percentile(np.where(np.isnan(r), 0.0, np.minimum(r, BIG)), 2.5))


def lower_c1(r):
    """Lower 95% bound for criterion (c1) (needs <= 1): 0/0 and x/0 count as +inf."""
    return float(np.percentile(np.where(np.isnan(r), BIG, np.minimum(r, BIG)), 2.5))


def lower_c2(rT, rX):
    """Lower 95% bound of R_T / R_X (needs > 1): any undefined R_T, R_X or ratio counts as 0."""
    with np.errstate(divide="ignore", invalid="ignore"):
        q = rT / rX
    bad = np.isnan(rT) | np.isnan(rX) | np.isnan(q)
    return float(np.percentile(np.where(bad, 0.0, np.minimum(q, BIG)), 2.5))


def armA_data(n, c, arm):
    found = _existing("partA", n, c, arm, "H")
    idx, H50, M50, H100, M100, out = [], [], [], [], [], []
    for j in sorted(found):
        a, _ = _load(chunk_path("partA", n, c, arm, "H", j))
        idx.append(a["idx"])
        H50.append(a["I"][:, T_GROWTH])
        M50.append(a["M"][:, T_GROWTH])
        H100.append(a["I"][:, T_REPORT])
        M100.append(a["M"][:, T_REPORT])
        out.append(a["outcome"])
    if not idx:
        return None
    cat = np.concatenate
    return dict(t=_sum(found.values()), idx=cat(idx), H50=cat(H50), M50=cat(M50), H100=cat(H100), M100=cat(M100),
                outcome=cat(out))


def r2_upper_rates(n):
    """R2's T-arm fixation rate per named invader in cell n: Clopper-Pearson upper 95% bound of (fI + u) / trials."""
    v = json.loads(R2_VERDICT.read_text())
    out = {}
    for inv in ("D0", "Dhalf"):
        T = v["cells"][f"{ckey(n, 0.8)}_{inv}"]["T"]
        out[inv] = dict(fI=T["fI"], u=T["u"], trials=T["trials"], upper=cp_interval(T["fI"] + T["u"], T["trials"])[1])
    return out


def partA_verdict(T, X, t_status, x_status, s0_resolved, r2):
    """Registered criteria (a), (b), (b2), (c1), (c2) of one cell. T, X: dicts with fH, fM, u, K (trials), lo_a
    (lower bound of R_T), lo_c1 (lower bound of R_X), lo_c2 (lower bound of R_T / R_X, in T). Returns (verdict,
    criteria)."""
    cr = {}
    if t_status == "stopped: futility":
        cr["a"] = cr["b"] = cr["b2"] = "failed (stopped for futility)"
    elif t_status == "stopped: budget":
        cr["a"] = cr["b"] = cr["b2"] = "inconclusive (stopped at the budget check)"
    elif T is None:
        cr["a"] = "not tested"
        cr["b"] = cr["b2"] = ("inconclusive (neutral trials do not finish)" if not s0_resolved["T"] else "not tested")
    else:
        cr["a"] = "passed" if T["lo_a"] > 1.0 else "failed"
        if not s0_resolved["T"]:
            cr["b"] = cr["b2"] = "inconclusive (neutral trials do not finish)"
        else:
            if p_more(T["fH"], T["fM"]) >= ALPHA:
                cr["b"] = "failed"
            elif p_more(T["fH"], T["fM"] + T["u"]) >= ALPHA:
                cr["b"] = "inconclusive (censoring bound)"
            else:
                cr["b"] = "passed"
            lo_h = cp_interval(T["fH"], T["K"])[0]
            cr["b2"] = "passed" if all(lo_h > r2[inv]["upper"] for inv in r2) else "failed"
    if x_status == "stopped: budget":
        cr["c1"] = "inconclusive (stopped at the budget check)"
    elif X is None:
        cr["c1"] = "not tested"
    else:
        cr["c1"] = "passed" if X["lo_c1"] <= 1.0 else "failed"
    if T is None or X is None or t_status or x_status:
        cr["c2"] = ("failed (stopped for futility)" if t_status == "stopped: futility" else
                    "inconclusive (stopped at the budget check)" if "stopped: budget" in (t_status, x_status) else
                    "not tested")
    else:
        cr["c2"] = "passed" if T["lo_c2"] > 1.0 else "failed"
    names = ("a", "b", "b2", "c1", "c2")
    vals = [cr[k] for k in names]
    if any(v.startswith("failed") for v in vals):
        v = "failed: " + ", ".join(k for k in names if cr[k].startswith("failed"))
    elif all(v == "passed" for v in vals):
        v = "passed"
    elif any(v.startswith("inconclusive") for v in vals):
        v = "inconclusive"
    else:
        v = "not tested"
    return v, cr


def partC_verdict(T_holds, X_below, pairs_T_above, hard_failed):
    """(L1), (L2), (L3) of one cell. T_holds, X_below, pairs_T_above: lists of booleans per seed (a crashed or
    unfinished run already entered as the adverse value). hard_failed: the registered hard-failure check fired."""
    if hard_failed:
        cr = dict(L1="failed (hard failure at generation 100,000)", L2="not completed (cell stopped)",
                  L3="not completed (cell stopped)")
        return "failed: L1", cr
    cr = dict(L1="passed" if sum(T_holds) >= C_BAR else "failed",
              L2="passed" if sum(X_below) >= C_BAR else "failed",
              L3="passed" if sum(pairs_T_above) >= C_BAR else "failed")
    bad = [k for k, v in cr.items() if v != "passed"]
    return ("passed" if not bad else "failed: " + ", ".join(bad)), cr


def label_for(a_verdict, b_dilemma, c_verdict):
    if a_verdict == "passed" and c_verdict == "passed":
        lab = ("level 1 at 1,000 breeders (n = 2, c = 0.8), against D0 and Dhalf, over 200,000 generations on the "
               "registered smoothed floor; lasts passed at the second attempt")
    else:
        lab = "level 2 at 1,000 breeders (lasts, R2); level 1 not reached (parts reported with their values)"
    dil = "dilemma" if b_dilemma == "yes" else "dilemma not shown at 1,000 breeders"
    return f"{lab}; {dil}"


def analyse():
    p = _read("prep.json")
    s0 = _read("stage0.json")
    from ecological_models.density_dependent_dispersal import kg_level1 as K1
    interim = _read("interim.json") if (DATA / "interim.json").exists() else dict(checks={}, budget_stop=False,
                                                                                    partC={})
    Kof = {(n, c, arm): K for (n, c, arm, K) in partA_combos(s0)}
    cells = {}
    for (n, c) in CELLS:
        ck = ckey(n, c)
        r2 = r2_upper_rates(n)
        res = {}
        status = {}
        rs = {}
        resolved = {arm: s0["cells"][f"{ck}_{arm}"]["resolved"] for arm in ARMS}
        for arm in ARMS:
            k = (n, c, arm)
            d = armA_data(n, c, arm) if k in Kof else None
            if k not in Kof:
                status[arm] = "not run"
                res[arm] = None
                continue
            if interim["checks"].get(f"{ck}_{arm}", {}).get("decision") == "STOP (futility)":
                status[arm] = "stopped: futility"
            elif d is None or d["t"]["trials"] < Kof[k]:
                if not interim["budget_stop"]:
                    raise RuntimeError(f"{ck}_{arm}: part A not finished and no registered stop")
                status[arm] = "stopped: budget"
            else:
                status[arm] = None
            if d is None:
                res[arm] = None
                continue
            strata = d["idx"] % len(BURN_SEEDS[n])
            hs, ms = strat_resamples(d["H50"], d["M50"], strata, seed=0 if arm == "T" else 1)
            rs[arm] = _ratios(hs, ms)
            t = d["t"]
            by_burn = {}
            for b in range(len(BURN_SEEDS[n])):
                sel = strata == b
                by_burn[BURN_SEEDS[n][b]] = dict(trials=int(sel.sum()), fH=int((d["outcome"][sel] == 1).sum()),
                                                 fM=int((d["outcome"][sel] == 2).sum()),
                                                 R50=(float(d["H50"][sel].sum() / d["M50"][sel].sum())
                                                      if d["M50"][sel].sum() else None))
            res[arm] = dict(K=t["trials"], K_registered=Kof[k], fH=t["fI"], fM=t["fM"], u=t["u"], lost=t["lost"],
                            R50=t["I50"] / t["M50"] if t["M50"] else None,
                            R100=(float(d["H100"].sum() / d["M100"].sum()) if d["M100"].sum() else None),
                            lo_a=lower_a(rs[arm]), lo_c1=lower_c1(rs[arm]),
                            undefined_resamples=int(np.isnan(rs[arm]).sum()),
                            p_more=p_more(t["fI"], t["fM"]), p_more_censored_as_marker=p_more(t["fI"], t["fM"] + t["u"]),
                            helper_rate_cp=cp_interval(t["fI"], t["trials"]), by_burnin=by_burn,
                            refill_trials=t["refill_trials"],
                            refill_note=bool(t["refill_trials"] > REFILL_NOTE * t["trials"]), cpu_h=t["cpu_s"] / 3600)
        if res.get("T") and res.get("X"):
            res["T"]["lo_c2"] = lower_c2(rs["T"], rs["X"])
        a_v, a_cr = partA_verdict(res.get("T"), res.get("X"), status.get("T") if status.get("T") != "not run" else None,
                                  status.get("X") if status.get("X") != "not run" else None, resolved, r2)
        # Part C
        hard = interim["partC"].get(ck, {}).get("decision") == "STOP (hard failure)"
        runs = {}
        T_holds, X_below, pairs = [], [], []
        for r, seed in enumerate(C_SEEDS[n]):
            per = {}
            for arm in ARMS:
                full = seg_done(n, c, arm, r) == C_G // SEG_LEN
                if not full and not hard and not run_crashed(n, c, arm, r):
                    raise RuntimeError(f"{ck}_{arm} seed {seed}: part C not finished and no registered stop")
                if not full:
                    per[arm] = None
                    continue
                z = c_trace(n, c, arm, r)
                ok, wmin, term = K1.holds(z, Z_FLOOR[n], C_FROM, C_WINDOW, C_TERMINAL)
                last = float(z[-C_LAST:].mean())
                imm = _exposure(n, c, arm, seed)
                per[arm] = dict(holds=ok, w_min_from_5000=wmin, terminal_mean=term, mean_last5000=last,
                                dips=K1.dips(z, Z_FLOOR[n], C_FROM, C_WINDOW), exposure=imm)
            runs[seed] = per
            T_holds.append(bool(per["T"] and per["T"]["holds"]))
            X_below.append(bool(per["X"] is not None and per["X"]["mean_last5000"] < Z_FLOOR[n]))
            pairs.append(bool(per["T"] and per["X"] and per["T"]["mean_last5000"] > per["X"]["mean_last5000"]))
        c_v, c_cr = partC_verdict(T_holds, X_below, pairs, hard)
        b = p["cells"][ck]["partB"]
        cells[ck] = dict(n=n, c=c, primary=((n, c) == PRIMARY), partA=dict(verdict=a_v, criteria=a_cr, T=res.get("T"),
                                                                            X=res.get("X"), status=status,
                                                                            r2_invader_rates=r2),
                         partB=b, partC=dict(verdict=c_v, criteria=c_cr, floor=Z_FLOOR[n], T_holds=sum(T_holds),
                                             X_below=sum(X_below), pairs_T_above=sum(pairs), runs=runs,
                                             hard_failure=hard),
                         label=(label_for(a_v, b["dilemma"], c_v) if (n, c) == PRIMARY else
                                "secondary cell: reported only, no label (lasts failed against Dhalf at n = 5)"))
    prim = cells[ckey(*PRIMARY)]
    out = dict(code_sha=code_sha(), commit=git_commit(), label=prim["label"], cells=cells,
               budget_stop=interim["budget_stop"])
    _write("verdict.json", out)
    print(json.dumps(dict(label=out["label"], **{k: dict(A=v["partA"]["verdict"], B=v["partB"]["dilemma"],
                                                         C=v["partC"]["verdict"]) for k, v in cells.items()}),
                     indent=1))


def _exposure(n, c, arm, seed):
    """Immigrant exposure of a finished Part C run (from its last segment's state)."""
    d, _ = _load(seg_path(n, c, arm, seed, C_G // SEG_LEN - 1))
    return exposure_from(d["last_seen"])


def exposure_from(last_seen):
    """Per class (odd ids D0, even ids Dhalf): the number of immigrants and the number of generations their lineages
    held breeders, arrival included (last generation seen - arrival + 1; 0 if never seen)."""
    from ecological_models.density_dependent_dispersal import kg_level1 as K1
    last = np.asarray(last_seen)
    q = np.arange(1, len(last))
    arrive = q * K1.IMM_EVERY
    held = np.where(last[1:] >= arrive, last[1:] - arrive + 1, 0)
    out = {}
    for name, sel in (("D0", q % 2 == 1), ("Dhalf", q % 2 == 0)):
        h = held[sel]
        out[name] = dict(immigrants=int(sel.sum()), median_generations=float(np.median(h)),
                         share_10_or_more=float((h >= 10).mean()), max_generations=int(h.max()))
    return out


def main(stage=None):
    """One runner at a time: an exclusive lock on RAW/run.lock (a second instance fails at once)."""
    import fcntl
    global STAGE
    if stage is not None:
        STAGE = stage
    RAW.mkdir(parents=True, exist_ok=True)
    with open(RAW / "run.lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("another run_level1_test instance holds the lock") from None
        {"prep": prep, "stage0": stage0, "main": main_stage, "analyse": analyse}[STAGE]()


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else None)
