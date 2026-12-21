"""Runner and analysis for the Kanwal & Gardner lasts test (ecological_models/level2_lasts_kg/README.md).

From the repo root, per stage:
    ./.conda/bin/python -m ecological_models.density_dependent_dispersal.run_lasts_test <stage>

Stages, in this order (each refuses to start without the previous one's summary in data/lasts/):
  "burnin"   five burn-ins per cell (authors' model, all genes mutating, 1,000 breeders); size gate; if it passes,
             one stationarity reference per burn-in (T, mutation off, no tags, G_REF generations). -> burnin.json
  "stage0"   neutral calibration: two-marker trials per cell and arm, in chunks, until STAGE0_FIX fixations or
             STAGE0_CPU_H CPU-hours per cell-arm; then K per cell-arm (power rule, budget). -> stage0.json
  "part2"    K trials per cell x arm x invader (D0, Dhalf) where Stage 0 resolved, chunks in random order; futility
             and budget check at half K of each T combination (interim.json); first look at 10% (first_look.json).
  "analyse"  registered criteria and verdicts. -> verdict.json
Raw output goes to ~/simulation_results/kg_lasts/, outside the repository. Finished chunks are validated and kept on
restart; any crashed job stops all launching.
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
from scipy.stats import binomtest, poisson
from scipy.stats import beta as beta_dist

STAGE = "burnin"
WORKERS = 30

HERE = Path(__file__).resolve().parent
RAW = Path.home() / "simulation_results" / "kg_lasts"
DATA = HERE / "data" / "lasts"

# ---- registered settings (README "Resident populations" ... "Compute and hard stop")
TOTAL = 1000
K_OFF = 100                                  # offspring per breeder
CELLS = [(2, 0.8), (5, 0.8)]
PRIMARY = (2, 0.8)
BURN_SEEDS = {2: [610, 611, 612, 613, 614], 5: [620, 621, 622, 623, 624]}
G_BURN = 20_000
Z_STAGE_M = {2: 0.384, 5: 0.306}             # Stage M T-arm means at 50,000 breeders
GATE = 0.05
GATE_LAST = 5_000
G_REF = 200_000
WINDOW = 1_000
FLOOR_DROP = 0.05
ARMS = {"T": False, "X": True}               # value: shuffle
INVADERS = ("D0", "Dhalf")
G_MAX = 200_000
T_GROWTH = 50
STAGE0_SEED0 = 1_000_000
STAGE0_FIX = 40
STAGE0_CPU_H = 8.0
CENS_MAX = 0.01
MIN_FIX = 10
E_FIX = 40
K_STEP = 1_000
PART2_SEED0 = 2_000_000
ORDER_SEED = 0
BUDGET_H = 150.0
FIRST_LOOK = 0.10
REFILL_NOTE = 0.01
BOOT = 10_000
BOOT_BATCH = 200
ALPHA = 0.05
CHUNK = 100                                  # trials per job in part2 (bookkeeping only)
STAGE0_CHUNK = 20                            # smaller jobs in stage 0 limit overshoot past its stop rule


def settings():
    keys = ("TOTAL", "K_OFF", "CELLS", "PRIMARY", "BURN_SEEDS", "G_BURN", "Z_STAGE_M", "GATE", "GATE_LAST", "G_REF",
            "WINDOW", "FLOOR_DROP", "ARMS", "INVADERS", "G_MAX", "T_GROWTH", "STAGE0_SEED0", "STAGE0_FIX",
            "STAGE0_CPU_H", "CENS_MAX", "MIN_FIX", "E_FIX", "K_STEP", "PART2_SEED0", "ORDER_SEED", "BUDGET_H",
            "FIRST_LOOK", "REFILL_NOTE", "BOOT", "ALPHA", "CHUNK", "STAGE0_CHUNK")
    g = globals()
    return {k: (str(g[k]) if isinstance(g[k], dict) else g[k]) for k in keys}


def code_sha():
    h = hashlib.sha256()
    for name in ("kg_lasts.py", "kg_lineage.py", "kg_model.py"):
        h.update((HERE / name).read_bytes())
    h.update(json.dumps(settings(), sort_keys=True).encode())
    for fn in (_burn_job, _ref_job, _chunk_job, _run_trials):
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
    (DATA / name).write_text(json.dumps(obj, indent=1))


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


# ---------------------------------------------------------------- jobs (run in worker processes)

def burn_path(n, seed):
    return RAW / "burnin" / f"n{n}_seed{seed}.npz"


def ref_path(n, seed):
    return RAW / "reference" / f"n{n}_seed{seed}.npz"


def _burn_job(n, c, seed):
    from ecological_models.density_dependent_dispersal import kg_lasts as L
    t0 = time.process_time()
    B, zt = L.burn_in(n, c, G_BURN, seed, total=TOTAL)
    _save(burn_path(n, seed), dict(code_sha=code_sha(), n=n, c=c, seed=seed, G_burn=G_BURN, total=TOTAL,
                                   cpu_s=time.process_time() - t0), B=B, z=zt)
    return dict(cpu_s=time.process_time() - t0)


def _ref_job(n, c, seed):
    from ecological_models.density_dependent_dispersal import kg_lasts as L
    t0 = time.process_time()
    d, _ = _load(burn_path(n, seed), n=n, seed=seed)
    zt = L.reference(d["B"], n, c, G_REF, seed + 5_000_011, k=K_OFF)
    _save(ref_path(n, seed), dict(code_sha=code_sha(), n=n, c=c, seed=seed, G_ref=G_REF,
                                  cpu_s=time.process_time() - t0), z=zt)
    return dict(cpu_s=time.process_time() - t0)


_RES = {}


def resident(n, i):
    """Trial i uses burn-in i mod 5 of its cell (cached per worker process)."""
    seed = BURN_SEEDS[n][i % len(BURN_SEEDS[n])]
    if (n, seed) not in _RES:
        d, _ = _load(burn_path(n, seed), n=n, seed=seed, total=TOTAL)
        _RES[(n, seed)] = d["B"]
    return _RES[(n, seed)]


def _run_trials(n, c, arm, invader, seed0, start, count):
    from ecological_models.density_dependent_dispersal import kg_lasts as L
    rows = []
    for i in range(start, start + count):
        t0 = time.process_time()
        r = L.trial(resident(n, i), n, c, ARMS[arm], invader, seed0 + i, g_max=G_MAX, k=K_OFF)
        r["cpu_s"] = time.process_time() - t0
        rows.append(r)
    return rows


def chunk_size(stage):
    return STAGE0_CHUNK if stage == "stage0" else CHUNK


def ledger_path(stage):
    return RAW / stage / "launched.jsonl"


def ledger_add(stage, key, j):
    """Record a chunk before it is submitted, so a restart can finish every launched chunk."""
    p = ledger_path(stage)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a") as f:
        f.write(json.dumps([list(key), j]) + "\n")
        f.flush()
        os.fsync(f.fileno())


def ledger_unfinished(stage):
    """Launched chunks (from the ledger) whose output is missing: [(key, j)], key = (n, c, arm, invader)."""
    p = ledger_path(stage)
    if not p.exists():
        return []
    out = []
    for line in p.read_text().splitlines():
        if not line.strip():
            continue
        key, j = json.loads(line)
        key = tuple(key)
        if not chunk_path(stage, *key, j).exists() and (key, j) not in out:
            out.append((key, j))
    return out


def chunk_path(stage, n, c, arm, invader, j):
    return RAW / stage / f"{ckey(n, c)}_{arm}_{invader}" / f"chunk{j:05d}.npz"


def _chunk_job(stage, n, c, arm, invader, j):
    """Chunk j = trials j*CHUNK .. (j+1)*CHUNK - 1 of a combination; stage0 uses invader "M" (two markers)."""
    seed0 = STAGE0_SEED0 if stage == "stage0" else PART2_SEED0
    size = chunk_size(stage)
    rows = _run_trials(n, c, arm, invader, seed0, j * size, size)
    zoff = np.cumsum([0] + [len(r["zres"]) for r in rows])
    arrays = dict(outcome=np.array([r["outcome"] for r in rows], np.int8),
                  end=np.array([r["end"] for r in rows], np.int64),
                  I=np.stack([r["I"] for r in rows]).astype(np.int32), M=np.stack([r["M"] for r in rows]).astype(np.int32),
                  I_end=np.array([r["I_end"] for r in rows], np.int32), M_end=np.array([r["M_end"] for r in rows], np.int32),
                  refills=np.array([r["refills"] for r in rows], np.int64),
                  zres=np.concatenate([r["zres"] for r in rows]).astype(np.float32), zres_off=zoff,
                  cpu_s=np.array([r["cpu_s"] for r in rows]))
    _save(chunk_path(stage, n, c, arm, invader, j),
          dict(code_sha=code_sha(), stage=stage, n=n, c=c, arm=arm, invader=invader, chunk=j, chunk_size=size,
               seed0=seed0, G_max=G_MAX), **arrays)
    return chunk_stats(arrays) | dict(key=(stage, n, c, arm, invader), chunk=j)


def chunk_stats(a):
    o = a["outcome"]
    return dict(trials=int(len(o)), fI=int((o == 1).sum()), fM=int((o == 2).sum()), u=int((o == 3).sum()),
                lost=int((o == 0).sum()), I50=int(a["I"][:, T_GROWTH].sum()), M50=int(a["M"][:, T_GROWTH].sum()),
                refill_trials=int((a["refills"] > 0).sum()), cpu_s=float(a["cpu_s"].sum()))


# ---------------------------------------------------------------- scheduling

def _adaptive(next_job, on_done):
    """Keep at most WORKERS jobs in flight. next_job() gives (fn, args) or None (nothing to launch now). Every
    finished result is checked (a failure raises, so launching stops) and passed to on_done before new launches."""
    with ProcessPoolExecutor(WORKERS, mp_context=multiprocessing.get_context("fork")) as ex:   # workers inherit settings
        live = set()

        def fill():
            while len(live) < WORKERS:
                nj = next_job()
                if nj is None:
                    return
                live.add(ex.submit(nj[0], *nj[1]))

        fill()
        while live:
            done, live_rest = wait(live, return_when=FIRST_COMPLETED)
            live.clear()
            live.update(live_rest)
            results = [f.result() for f in done]          # raises on the first failure, before any new launch
            for r in results:
                on_done(r)
            fill()


def _simple(jobs, fn):
    it = iter(jobs)
    _adaptive(lambda: (lambda a: None if a is None else (fn, a))(next(it, None)), lambda r: None)


# ---------------------------------------------------------------- stage: burnin

def burnin():
    _simple([(n, c, s) for (n, c) in CELLS for s in BURN_SEEDS[n] if not burn_path(n, s).exists()], _burn_job)
    cells = {}
    gate_ok = True
    cpu = 0.0
    for (n, c) in CELLS:
        runs = []
        for s in BURN_SEEDS[n]:
            d, meta = _load(burn_path(n, s), n=n, seed=s, G_burn=G_BURN, total=TOTAL)
            cpu += meta["cpu_s"]
            B, zt = d["B"], d["z"]
            from ecological_models.density_dependent_dispersal import kg_lasts as L
            zlast = float(zt[1:][-GATE_LAST:].mean())
            ok = abs(zlast - Z_STAGE_M[n]) <= GATE
            gate_ok &= ok
            q = [0.05, 0.25, 0.5, 0.75, 0.95]
            runs.append(dict(seed=s, z_mean_last=zlast, gate_ok=bool(ok), z_final=float(B[:, :, 2].mean()),
                             z_quantiles=np.quantile(B[:, :, 2], q).tolist(),
                             b1_quantiles=np.quantile(B[:, :, 0], q).tolist(),
                             b2_quantiles=np.quantile(B[:, :, 1], q).tolist(),
                             distinct_z=int(len(np.unique(B[:, :, 2]))),
                             patchmate_same_z=L.patchmate_identity(B)))
        cells[ckey(n, c)] = dict(stage_m_mean=Z_STAGE_M[n], runs=runs)
    out = dict(code_sha=code_sha(), commit=git_commit(), size_gate=bool(gate_ok), cells=cells)
    if not gate_ok:
        out["decision"] = "STOP: size gate failed (README, Resident populations); nothing further is run"
        _write("burnin.json", out)
        print(json.dumps(out, indent=1))
        return
    _simple([(n, c, s) for (n, c) in CELLS for s in BURN_SEEDS[n] if not ref_path(n, s).exists()], _ref_job)
    from ecological_models.density_dependent_dispersal import kg_lasts as L
    for (n, c) in CELLS:
        refs = []
        for s in BURN_SEEDS[n]:
            d, meta = _load(ref_path(n, s), n=n, seed=s, G_ref=G_REF)
            cpu += meta["cpu_s"]
            ok, wmin = L.window_floor_ok(d["z"], WINDOW, FLOOR_DROP)
            refs.append(dict(seed=s, z_start=float(d["z"][0]), min_window_mean=wmin, floor_ok=ok,
                             z_end=float(d["z"][-1])))
        cells[ckey(n, c)]["references"] = refs
        cells[ckey(n, c)]["stationary"] = bool(all(r["floor_ok"] for r in refs))
    out.update(cpu_h=cpu / 3600, decision="CONTINUE to stage0")
    _write("burnin.json", out)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- stage: stage0

def _existing(stage, n, c, arm, invader):
    d = chunk_path(stage, n, c, arm, invader, 0).parent
    found = {}
    for p in sorted(d.glob("chunk*.npz")) if d.exists() else []:
        if p.name.endswith(".tmp.npz"):
            continue
        a, meta = _load(p, stage=stage, n=n, c=c, arm=arm, invader=invader, chunk_size=chunk_size(stage), G_max=G_MAX)
        found[meta["chunk"]] = chunk_stats(a)
    return found


def _sum(stats):
    keys = ("trials", "fI", "fM", "u", "lost", "I50", "M50", "refill_trials", "cpu_s")
    return {k: sum(s[k] for s in stats) for k in keys}


def cp_interval(x, nn, a=ALPHA):
    lo = 0.0 if x == 0 else float(beta_dist.ppf(a / 2, x, nn - x + 1))
    hi = 1.0 if x == nn else float(beta_dist.ppf(1 - a / 2, x + 1, nn - x))
    return lo, hi


def power_half(lam, alpha=ALPHA, min_fix=MIN_FIX):
    """Power of the registered paired test when invaders fix at half the marker rate: f_M ~ Poisson(lam),
    f_I ~ Poisson(lam / 2), reject if f_M >= min_fix and P(Binom(f_I + f_M, 1/2) <= f_I) < alpha."""
    from scipy.stats import binom
    mmax = int(lam + 12 * math.sqrt(lam) + 30)
    imax = int(lam / 2 + 12 * math.sqrt(lam / 2) + 30)
    pw = 0.0
    for fm in range(min_fix, mmax + 1):
        pm = poisson.pmf(fm, lam)
        if pm < 1e-14:
            continue
        for fi in range(0, imax + 1):
            if binom.cdf(fi, fi + fm, 0.5) < alpha:
                pw += pm * poisson.pmf(fi, lam / 2)
            else:
                break
    return float(pw)


def stage0():
    b = _read("burnin.json")
    if not b["size_gate"]:
        raise RuntimeError("size gate failed: nothing further is run")
    combos = [(n, c, arm) for (n, c) in CELLS for arm in ARMS]
    st = {key: dict(stats=dict(_existing("stage0", *key, "M")), next=0, live=0) for key in combos}
    per_combo = max(1, WORKERS // len(combos))       # in-flight cap per cell-arm: bounds overshoot past the stop
    pending = list(ledger_unfinished("stage0"))      # launched before a restart: finished first, whatever the stop

    def stopped(s):
        """Stage 0 stop rule, on finished chunks only (reserved, unfinished chunks hold None)."""
        t = _sum([v for v in s["stats"].values() if v is not None])
        return t["fI"] + t["fM"] >= STAGE0_FIX or t["cpu_s"] >= STAGE0_CPU_H * 3600

    rr = [0]

    def next_job():
        if pending:
            key, j = pending.pop(0)
            st[key[:3]]["stats"][j] = None
            st[key[:3]]["live"] += 1
            return _chunk_job, ("stage0", *key, j)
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
            s["stats"][j] = None                       # reserved
            s["live"] += 1
            ledger_add("stage0", (*key, "M"), j)
            return _chunk_job, ("stage0", *key, "M", j)
        return None

    def on_done(r):
        key = r["key"][1:4]
        st[key]["stats"][r["chunk"]] = r
        st[key]["live"] -= 1
        t = _sum([v for v in st[key]["stats"].values() if v is not None])
        print("stage0", key, "chunk", r["chunk"], "trials", t["trials"], "fixations", t["fI"] + t["fM"], flush=True)

    _adaptive(next_job, on_done)
    if ledger_unfinished("stage0"):
        raise RuntimeError("stage 0: launched chunks without output")
    stage0_analyse(b)


def stage0_analyse(b=None):
    b = b or _read("burnin.json")
    cells = {}
    cpu_total = b["cpu_h"] * 3600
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
            founders = 2 * t["trials"]
            # the two markers' fixations exclude each other: the binomial unit is the trial (either marker fixed);
            # per-founder rate = half of it. Exact (Clopper-Pearson) for a fixed number of trials; Stage 0 stops on
            # a fixation count, so the coverage is approximate (README implementation notes).
            plo, phi = cp_interval(fix, t["trials"]) if t["trials"] else (0.0, 1.0)
            lo, hi = plo / 2, phi / 2
            cens_share = t["u"] / t["trials"] if t["trials"] else 1.0
            resolved = cens_share <= CENS_MAX and fix >= MIN_FIX
            cpu_total += t["cpu_s"]
            cells[f"{ckey(n, c)}_{arm}"] = dict(
                n=n, c=c, arm=arm, trials=t["trials"], fixations=fix, fix_first=t["fI"], fix_second=t["fM"],
                lost=t["lost"], censored=t["u"], censored_share=cens_share, rho_M=fix / founders if founders else None,
                rho_M_lo=lo, rho_M_hi=hi, cpu_h=t["cpu_s"] / 3600,
                cpu_s_per_trial=t["cpu_s"] / t["trials"] if t["trials"] else None,
                trial_length_quantiles=np.quantile(ends, [0.5, 0.9, 0.99, 0.999, 1.0]).tolist(),
                refill_trials=t["refill_trials"], resolved=bool(resolved),
                K=(int(math.ceil(E_FIX / lo / K_STEP)) * K_STEP if resolved and lo > 0 else None))
    proj = sum(v["K"] * v["cpu_s_per_trial"] * len(INVADERS) for v in cells.values() if v["resolved"])
    remaining = BUDGET_H * 3600 - cpu_total
    factor = 1.0
    if proj > remaining:
        factor = max(0.0, remaining / proj)
        for v in cells.values():
            if v["resolved"]:
                v["K_unreduced"] = v["K"]
                v["K"] = int(v["K"] * factor // CHUNK) * CHUNK      # 0: not run (budget)
    proj_actual = 0.0
    for v in cells.values():
        if v["resolved"] and v["K"]:
            v["expected_marker_fix_at_lo"] = v["K"] * v["rho_M_lo"]
            v["power_half_rate_at_lo"] = power_half(v["K"] * v["rho_M_lo"])
            v["power_half_rate_at_estimate"] = power_half(v["K"] * v["rho_M"])
            proj_actual += v["K"] * v["cpu_s_per_trial"] * len(INVADERS)
    out = dict(code_sha=code_sha(), commit=git_commit(), cells=cells, cpu_h_so_far=cpu_total / 3600,
               part2_projected_cpu_h=proj_actual / 3600, K_reduction_factor=factor,
               budget_left_cpu_h=remaining / 3600)
    _write("stage0.json", out)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- stage: part2

def part2_combos(s0):
    out = []
    for (n, c) in CELLS:
        for arm in ARMS:
            v = s0["cells"][f"{ckey(n, c)}_{arm}"]
            if v["resolved"] and v["K"]:
                for inv in INVADERS:
                    out.append((n, c, arm, inv, v["K"]))
    return out


def part2_order(combos):
    """Registered launch order: all chunks of all combinations in one random permutation (generator ORDER_SEED)."""
    chunks = [(n, c, arm, inv, j) for (n, c, arm, inv, K) in combos for j in range(K // CHUNK)]
    order = np.random.default_rng(ORDER_SEED).permutation(len(chunks))
    return [chunks[i] for i in order]


def part2():
    _read("burnin.json")
    s0 = _read("stage0.json")
    combos = part2_combos(s0)
    chunks = part2_order(combos)
    Kof = {(n, c, arm, inv): K for (n, c, arm, inv, K) in combos}
    total_planned = sum(Kof.values())
    # interim sets fixed before any outcome: the first half (in launch order) of each T combination's chunks, and
    # the first FIRST_LOOK share of all chunks; checks fire when every chunk of the set has finished
    half_set = {}
    for (n, c, arm, inv, j) in chunks:
        k = (n, c, arm, inv)
        if arm == "T" and len(half_set.setdefault(k, [])) < math.ceil(Kof[k] // CHUNK / 2):
            half_set[k].append(j)
    look_set = chunks[:math.ceil(FIRST_LOOK * len(chunks))]
    ipath = DATA / "interim.json"
    interim = json.loads(ipath.read_text()) if ipath.exists() else dict(code_sha=code_sha(), checks={},
                                                                       budget_stop=False)
    if interim["code_sha"] != code_sha():
        raise RuntimeError("interim.json: other code")
    done = {k: _existing("part2", *k) for k in Kof}
    cpu_before = s0["cpu_h_so_far"] * 3600
    pending = [(key, j) for key, j in ledger_unfinished("part2")]
    it = iter(chunks)
    launched = {k: set(done[k]) for k in Kof}

    def name(k):
        return f"{ckey(k[0], k[1])}_{k[2]}_{k[3]}"

    def stopped(k):
        return interim["budget_stop"] or interim["checks"].get(name(k), {}).get("decision") == "STOP (futility)"

    def next_job():
        if pending:
            key, j = pending.pop(0)
            launched[key].add(j)
            return _chunk_job, ("part2", *key, j)
        for (n, c, arm, inv, j) in it:
            k = (n, c, arm, inv)
            if j in launched[k] or stopped(k):
                continue
            launched[k].add(j)
            ledger_add("part2", k, j)
            return _chunk_job, ("part2", n, c, arm, inv, j)
        return None

    by_combo = {}
    for (n, c, arm, inv, j) in chunks:
        by_combo.setdefault((n, c, arm, inv), []).append(j)

    def cpu_per_trial(k):
        """CPU per trial of a combination from its finished prefix in launch order (selected before outcomes, not by
        completion time); Stage 0's neutral rate of the cell-arm while that prefix is empty."""
        pre = []
        for j in by_combo[k]:
            if j not in done[k]:
                break
            pre.append(done[k][j])
        t = _sum(pre)
        if t["trials"]:
            return t["cpu_s"] / t["trials"]
        return s0["cells"][f"{ckey(k[0], k[1])}_{k[2]}"]["cpu_s_per_trial"]

    def check(k):
        nm = name(k)
        if k in half_set and nm not in interim["checks"] and all(j in done[k] for j in half_set[k]):
            t = _sum([done[k][j] for j in half_set[k]])
            R = t["I50"] / t["M50"] if t["M50"] else float("inf")
            stop = t["fI"] >= t["fM"] and R >= 1.0
            interim["checks"][nm] = dict(trials=t["trials"], fI=t["fI"], fM=t["fM"], u=t["u"], R_T50=R,
                                         decision="STOP (futility)" if stop else "CONTINUE")
            used = cpu_before + sum(_sum(v.values())["cpu_s"] for v in done.values())
            proj = used
            for kk in Kof:
                if stopped(kk):
                    continue
                left = Kof[kk] - _sum(done[kk].values())["trials"]
                proj += left * cpu_per_trial(kk)
            interim["checks"][nm].update(cpu_h_used=used / 3600, cpu_h_projected=proj / 3600)
            if proj > BUDGET_H * 3600:
                interim["budget_stop"] = True
            _write("interim.json", interim)
            print("interim", nm, interim["checks"][nm], "budget_stop", interim["budget_stop"], flush=True)
        if not (DATA / "first_look.json").exists() and all(j in done[kk[:4]] for kk in look_set for j in [kk[4]]):
            per = {}
            for (n, c, arm, inv, j) in look_set:
                per.setdefault((n, c, arm, inv), []).append(done[(n, c, arm, inv)][j])
            _write("first_look.json", dict(code_sha=code_sha(), chunks=len(look_set), trials_planned=total_planned,
                                           combos={name(kk): _summ(_sum(v)) for kk, v in per.items()},
                                           note="informs the user only; no test, bar or setting changes"))
            print("first look written", flush=True)

    def on_done(r):
        k = r["key"][1:]
        done[k][r["chunk"]] = r
        check(k)

    for k in Kof:
        check(k)
    _adaptive(next_job, on_done)
    if ledger_unfinished("part2"):
        raise RuntimeError("part2: launched chunks without output")
    print("part2 finished launching; budget_stop", interim["budget_stop"], flush=True)


def _summ(t):
    return dict(trials=t["trials"], fI=t["fI"], fM=t["fM"], u=t["u"], lost=t["lost"],
                R50=t["I50"] / t["M50"] if t["M50"] else None)


# ---------------------------------------------------------------- stage: analyse

def ratio_bootstrap(I, M, seed=0):
    """95% bootstrap interval over trials of sum(I) / sum(M) (BOOT resamples, generator seed 0). sum(M) = 0 with
    sum(I) > 0 gives inf (capped at the float maximum for percentiles). A 0 / 0 resample has no defined ratio and is
    kept, counted against a pass: as +inf for the upper bound (criterion a needs upper < 1) and as 0 for the lower
    bound (criterion c1 needs lower > 1). Returns (lower, upper, number of 0 / 0 resamples)."""
    rng = np.random.default_rng(seed)
    K = len(I)
    hs, ms = [], []
    left = BOOT
    while left > 0:
        b = min(BOOT_BATCH, left)
        idx = rng.integers(0, K, (b, K))
        hs.append(I[idx].sum(1).astype(float))
        ms.append(M[idx].sum(1).astype(float))
        left -= b
    hs, ms = np.concatenate(hs), np.concatenate(ms)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = hs / ms
    nan = np.isnan(r)
    big = np.finfo(float).max
    r = np.minimum(r, big)
    lo = float(np.percentile(np.where(nan, 0.0, r), 2.5))
    hi = float(np.percentile(np.where(nan, big, r), 97.5))
    return lo, hi, int(nan.sum())


def p_fewer(fI, fM):
    return float(binomtest(fI, fI + fM, 0.5, alternative="less").pvalue) if fI + fM else 1.0


def p_more(fI, fM):
    return float(binomtest(fI, fI + fM, 0.5, alternative="greater").pvalue) if fI + fM else 1.0


def combo_measures(n, c, arm, inv):
    found = _existing("part2", n, c, arm, inv)
    I50, M50 = [], []
    for j in sorted(found):
        a, _ = _load(chunk_path("part2", n, c, arm, inv, j))
        I50.append(a["I"][:, T_GROWTH])
        M50.append(a["M"][:, T_GROWTH])
    t = _sum(found.values())
    if not t["trials"]:
        return None
    I50, M50 = np.concatenate(I50), np.concatenate(M50)
    lo, hi, dropped = ratio_bootstrap(I50, M50)
    return dict(trials=t["trials"], fI=t["fI"], fM=t["fM"], u=t["u"], lost=t["lost"],
                R50=t["I50"] / t["M50"] if t["M50"] else None, R50_lo=lo, R50_hi=hi, resamples_dropped=dropped,
                refill_trials=t["refill_trials"], refill_note=bool(t["refill_trials"] > REFILL_NOTE * t["trials"]),
                cpu_h=t["cpu_s"] / 3600)


def verdict_for(T, X, t_status, x_status, stationary):
    """Registered criteria for one cell and invader. T, X: combo_measures or None; *_status: None (ran to K),
    'not run: stage 0', 'not run: budget', 'stopped: futility', 'stopped: budget'. An arm stopped at the budget check
    has fewer than K trials: its criteria are inconclusive, never failed. Returns (verdict, criteria)."""
    cr = {}
    # (a), (b): T arm
    if t_status == "not run: stage 0":
        cr["a"] = "not tested"
        cr["b"] = "inconclusive (neutral trials do not finish)"
    elif t_status == "not run: budget" or T is None:
        cr["a"] = cr["b"] = "not tested"
    elif t_status == "stopped: futility":
        cr["a"] = cr["b"] = "failed (stopped for futility)"
    elif t_status == "stopped: budget":
        cr["a"] = cr["b"] = "inconclusive (stopped at the budget check)"
    else:
        cr["a"] = "passed" if T["R50_hi"] < 1.0 else "failed"
        if T["fM"] < MIN_FIX:
            cr["b"] = "inconclusive (fewer than 10 marker fixations)"
        elif p_fewer(T["fI"], T["fM"]) >= ALPHA:
            cr["b"] = "failed"
        elif p_fewer(T["fI"] + T["u"], T["fM"]) >= ALPHA:
            cr["b"] = "inconclusive (censoring bound)"
        else:
            cr["b"] = "passed"
        if not stationary:
            cr["a"] = cr["a"] if cr["a"].startswith("inconclusive") else "inconclusive (resident not stationary)"
            cr["b"] = cr["b"] if cr["b"].startswith("inconclusive") else "inconclusive (resident not stationary)"
    # (c1), (c2): X arm
    if x_status == "not run: stage 0":
        cr["c1"] = "not tested"
        cr["c2"] = "inconclusive (neutral trials do not finish)"
    elif x_status == "not run: budget" or X is None:
        cr["c1"] = cr["c2"] = "not tested"
    elif x_status == "stopped: budget":
        cr["c1"] = cr["c2"] = "inconclusive (stopped at the budget check)"
    else:
        cr["c1"] = "passed" if X["R50_lo"] > 1.0 else "failed: the control did not separate"
        if p_more(X["fI"], X["fM"]) >= ALPHA:
            cr["c2"] = "failed: the control did not separate"
        elif p_more(X["fI"], X["fM"] + X["u"]) >= ALPHA:
            cr["c2"] = "inconclusive (censoring bound)"
        else:
            cr["c2"] = "passed"
    names = ("a", "b", "c1", "c2")
    vals = [cr[k] for k in names]
    if t_status == "stopped: futility":
        v = "failed (stopped for futility)"
    elif any(x.startswith("failed") for x in vals):
        v = "failed: " + ", ".join(k for k in names if cr[k].startswith("failed"))
    elif all(x == "passed" for x in vals):
        v = "passed"
    elif any(x.startswith("inconclusive") for x in vals):
        v = "inconclusive"
    else:
        v = "not tested"
    return v, cr


def analyse():
    b = _read("burnin.json")
    s0 = _read("stage0.json")
    interim = _read("interim.json") if (DATA / "interim.json").exists() else dict(checks={}, budget_stop=False)
    Kof = {(n, c, arm, inv): K for (n, c, arm, inv, K) in part2_combos(s0)}
    out = {}
    for (n, c) in CELLS:
        stationary = b["cells"][ckey(n, c)]["stationary"]
        for inv in INVADERS:
            meas, status = {}, {}
            for arm in ARMS:
                k = (n, c, arm, inv)
                nm = f"{ckey(n, c)}_{arm}_{inv}"
                if k not in Kof:
                    v0 = s0["cells"][f"{ckey(n, c)}_{arm}"]
                    status[arm] = "not run: stage 0" if not v0["resolved"] else "not run: budget"
                    meas[arm] = None
                    continue
                meas[arm] = combo_measures(*k)
                if interim["checks"].get(nm, {}).get("decision") == "STOP (futility)":
                    status[arm] = "stopped: futility"
                elif meas[arm] is None or meas[arm]["trials"] < Kof[k]:
                    if not interim["budget_stop"]:
                        raise RuntimeError(f"{nm}: {0 if meas[arm] is None else meas[arm]['trials']} of {Kof[k]} "
                                           "trials and no registered stop: part2 is not finished")
                    status[arm] = "stopped: budget"
                else:
                    status[arm] = None
            v, cr = verdict_for(meas["T"], meas["X"], status["T"], status["X"], stationary)
            for arm in ARMS:
                if meas[arm]:
                    meas[arm]["p_fewer"] = p_fewer(meas[arm]["fI"], meas[arm]["fM"])
                    meas[arm]["p_more"] = p_more(meas[arm]["fI"], meas[arm]["fM"])
                    meas[arm]["K_registered"] = Kof.get((n, c, arm, inv))
            out[f"{ckey(n, c)}_{inv}"] = dict(n=n, c=c, invader=inv, primary=((n, c) == PRIMARY), verdict=v,
                                              criteria=cr, T=meas["T"], X=meas["X"], status=status,
                                              resident_stationary=stationary)
    prim = [v for v in out.values() if v["primary"]]
    label = ("level 2 at 1,000 breeders (lasts passed against D0 and Dhalf, n = 2, c = 0.8)"
             if all(v["verdict"] == "passed" for v in prim) else "no level-2 label (parts reported with their values)")
    res = dict(code_sha=code_sha(), commit=git_commit(), label=label, cells=out, budget_stop=interim["budget_stop"])
    _write("verdict.json", res)
    print(json.dumps(res, indent=1))


# Registered attempts (README): attempt 1 = registration D2 (run 2026-12-21, stopped at its budget check);
# attempt 2 = registration R2: the same design with new seeds, a budget planned from attempt 1's measured costs, and
# its own output directories. Attempt 1's settings are the module defaults above, so its code_sha is unchanged.
ATTEMPTS = {
    2: dict(BURN_SEEDS={2: [630, 631, 632, 633, 634], 5: [640, 641, 642, 643, 644]},
            STAGE0_SEED0=3_000_000, PART2_SEED0=4_000_000, ORDER_SEED=1, BUDGET_H=250.0,
            RAW=Path.home() / "simulation_results" / "kg_lasts_r2", DATA=HERE / "data" / "lasts_r2"),
}
ATTEMPTS[1] = {k: globals()[k] for k in ATTEMPTS[2]}      # attempt 1 = the module defaults, restorable


def use_attempt(a):
    """Set the module settings of a registered attempt (call once, before any stage; workers inherit them by fork)."""
    g = globals()
    for k, v in ATTEMPTS[a].items():
        g[k] = v


def main(stage=None, attempt=None):
    global STAGE
    if attempt is not None:
        use_attempt(attempt)
    if stage is not None:
        STAGE = stage
    {"burnin": burnin, "stage0": stage0, "part2": part2, "analyse": analyse}[STAGE]()


if __name__ == "__main__":
    import sys
    # usage: run_lasts_test <stage> [attempt]; attempt 1 (default) is registration D2, attempt 2 registration R2
    main(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else 1)
