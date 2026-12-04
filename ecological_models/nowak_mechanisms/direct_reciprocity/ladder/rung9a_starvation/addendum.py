#!/usr/bin/env python3
"""Rung 9a addendum: what changed the unconditional arm.

Pre-registration: ../README.md, section "Rung 9a addendum" (agreed 2026-12-04). Exploratory, written after rung 9a's
result; rung 9a's verdict does not depend on it.

Two new arms on rung 9a's seeds 1200-1299, both rung 9a's class `StarvationLumpyFoodFailedHelpAsyncModel` with rung
9a's frozen unconditional configuration (start 100% ALLC) and:

- baseline_unconditional:    starvation_line None, eligibility_margin 0  (rung 8b's model);
- margin_only_unconditional: starvation_line None, eligibility_margin 25 (the bar only).

The third cell (starvation and bar) is rung 9a's `unconditional` arm, read from its committed files (data commit
a92f6b0, run commit 7695196), not rerun. Before the run the script checks that every repository module it imports
is unchanged since 7695196; during the run it reruns rung 9a's unconditional seed 1200 and requires its row and log
entry to equal the committed ones.

Outputs (only after all checks pass): `data/rung9a_addendum_replicates.csv`, `data/rung9a_addendum_row_log.jsonl`
and `data/rung9a_addendum_analysis.json`; `data/rung9a_addendum_partial.jsonl` is provisional.

Run from the repository root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9a_starvation.addendum
"""

from __future__ import annotations

import copy
import csv
import io
import json
import math
import platform
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from statistics import median
from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_IDS,
    STRATEGY_NAMES,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.utils.proof_stability_vs_invasion import (
    _time_average,
)

from ..rung6b_bounded_memory import run as rung6b
from ..rung7a_energy_store import run as rung7a
from ..rung7b_birth_cost import run as rung7b
from ..rung8a_food import run as rung8a
from ..rung8b_lumpy_food import run as rung8b
from . import run as rung9a
from .model import StarvationLumpyFoodFailedHelpAsyncModel

ARMS = ("baseline_unconditional", "margin_only_unconditional")
ARM_MARGIN = {"baseline_unconditional": 0.0, "margin_only_unconditional": 25.0}  # registered values, literal
SEEDS = list(range(1200, 1300))
STEPS = rung9a.STEPS
N_SITES = rung9a.N_SITES
PROCESSES = 16
OUT_DIR = Path(__file__).resolve().parent / "data"
REPO = Path(__file__).resolve().parents[5]

RUN_COMMIT_9A = "76951966a9341b77ecd8dd50c62d74b14b74ec66"  # rung 9a's run commit (7695196)
DATA_COMMIT_9A = "a92f6b0"  # the commit that holds rung 9a's output files
REUSED_CSV = "ecological_models/nowak_mechanisms/direct_reciprocity/ladder/rung9a_starvation/data/rung9a_replicates.csv"
REUSED_LOG = "ecological_models/nowak_mechanisms/direct_reciprocity/ladder/rung9a_starvation/data/rung9a_row_log.jsonl"
REUSED_ARM = "unconditional"
REUSED_CLASS = "StarvationLumpyFoodFailedHelpAsyncModel"
REUSED_FINGERPRINT = "a289aae053a8026b"
REPRO_SEED = 1200
RUNG8B_UNCONDITIONAL_MET = 2  # rung 8b, seeds 1100-1199 (RESULTS.md); seed-set comparison only, no test
REGISTERED_CLASS = "StarvationLumpyFoodFailedHelpAsyncModel"
CELLS = ("baseline_unconditional", "margin_only_unconditional", "unconditional")  # neither, bar only, both
COMPARISONS = (("bar", "baseline_unconditional", "margin_only_unconditional"),
               ("starvation_given_bar", "margin_only_unconditional", "unconditional"))
VERSION_FIELDS = ("python_version", "numpy_version")
IGNORED_IN_REPRODUCTION = ("commit", "wall_seconds", *VERSION_FIELDS)

# Rung 9a's unconditional configuration, written out as a literal (not taken from run.py), with the two keys.
_FROZEN_UNCONDITIONAL_COMMON: dict[str, Any] = {
    "action_error_probability": 0.0,
    "base_fitness": 1.0,
    "baseline_income": 1.0,
    "birth_cost": 100.0,
    "catch_size": 20,
    "failed_help_probability": 0.05,
    "food_distribution": "random",
    "food_per_step": 2000,
    "foothold_strategy_frequencies": {"GTFT": 0.33, "TFT": 0.34, "WSLS": 0.33},
    "gtft_forgiveness_probability": 0.25,
    "initial_lineage_count": 18,
    "initial_strategy_frequencies": {"ALLC": 1.0, "ALLD": 0.0, "GTFT": 0.0, "TFT": 0.0, "WSLS": 0.0},
    "initial_strategy_layout": "random",
    "memory_capacity": 5,
    "memory_enabled": True,
    "mutation_rate": 0.01,
    "n_sites": 2000,
    "normalize_payoff_by_interactions": False,
    "partner_persistence_probability": 0.9,
    "punishment_payoff": 0.0,
    "reset_memory_on_replacement": True,
    "reward_payoff": 1.0,
    "rounds_per_pair_per_step": 3,
    "selection_temperature": 1.0,
    "simulation_steps": 50_000,
    "small_reciprocal_foothold_frequency": 0.05,
    "starvation_line": None,
    "store_leak": 0.01,
    "sucker_payoff": -0.5,
    "temptation_payoff": 1.5,
    "wsls_aspiration_payoff": 1.0,
}
FROZEN = {
    "baseline_unconditional": copy.deepcopy({**_FROZEN_UNCONDITIONAL_COMMON, "eligibility_margin": 0.0}),
    "margin_only_unconditional": copy.deepcopy({**_FROZEN_UNCONDITIONAL_COMMON, "eligibility_margin": 25.0}),
}

REGISTERED = {
    arm: {
        "mutation_rate": 0.01,
        "failed_help_probability": 0.05,
        "partner_persistence_probability": 0.9,
        "simulation_steps": STEPS,
        "n_sites": N_SITES,
        "memory_capacity": 5,
        "baseline_income": 1.0,
        "store_leak": 0.01,
        "birth_cost": 100.0,
        "food_per_step": 2000,
        "food_distribution": "random",
        "catch_size": 20,
        "starvation_line": None,
        "eligibility_margin": ARM_MARGIN[arm],
        "model_class": REGISTERED_CLASS,
        "config_fingerprint": rung9a.fingerprint(FROZEN[arm]),
    }
    for arm in ARMS
}


def versions() -> dict[str, str]:
    return {"python_version": platform.python_version(), "numpy_version": np.__version__}


def model_config(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    """Rung 8b's unconditional configuration with the two rung 9a keys set for the arm."""
    if arm not in ARMS:
        raise KeyError(arm)
    cfg = rung8b.model_config("unconditional", seed, steps, n_sites)
    cfg["starvation_line"] = None
    cfg["eligibility_margin"] = ARM_MARGIN[arm]
    return cfg


def check_setup() -> None:
    """Rung 9a's own pre-run check, then the two new arms: class, effective configuration, adjustment age and bar."""
    rung9a.check_setup()
    if rung9a.ARM_CLASS[REUSED_ARM] is not StarvationLumpyFoodFailedHelpAsyncModel:
        raise RuntimeError("rung 9a's unconditional class is not the registered one: no run")
    for arm in ARMS:
        effective = rung9a.scientific(model_config(arm, SEEDS[0]))
        if effective != FROZEN[arm]:
            diff = sorted(k for k in effective.keys() | FROZEN[arm].keys() if effective.get(k) != FROZEN[arm].get(k))
            raise RuntimeError(f"{arm}: effective configuration differs from the frozen one in {diff}: no run")
        model = StarvationLumpyFoodFailedHelpAsyncModel(model_config(arm, SEEDS[0], steps=1,
                                                                     n_sites=rung9a.SETUP_CHECK_N))
        if model.young_age != rung9a.YOUNG_AGE:
            raise RuntimeError(f"{arm}: adjustment age {model.young_age} is not the registered one: no run")
        if model.sigma is not None or model.bar != model.kappa + ARM_MARGIN[arm]:
            raise RuntimeError(f"{arm}: starvation line {model.sigma} or bar {model.bar} is not the registered one: "
                               f"no run")


# --- code and data pinning -----------------------------------------------------------------------------------------


def _git(*args: str, binary: bool = False):
    out = subprocess.run(["git", *args], cwd=REPO, capture_output=True, check=True)
    return out.stdout if binary else out.stdout.decode()


def imported_repo_files(modules=None) -> list[str]:
    """Repository source files of every imported module (the transitive closure of what this process imported),
    except this script and test modules."""
    modules = sys.modules if modules is None else modules
    files = set()
    for module in list(modules.values()):
        path = getattr(module, "__file__", None)
        if not path:
            continue
        path = Path(path).resolve()
        try:
            rel = path.relative_to(REPO)
        except ValueError:
            continue
        if rel.parts[0] == ".conda" or "tests" in rel.parts or path == Path(__file__).resolve():
            continue
        files.add(rel.as_posix())
    return sorted(files)


def check_code_pinned(files: list[str]) -> None:
    """Every file must exist at 7695196 and be unchanged since then (committed and in the working tree)."""
    if not files:
        raise RuntimeError("no imported repository files found: no run")
    for f in files:
        try:
            old = _git("show", f"{RUN_COMMIT_9A}:{f}", binary=True)
        except subprocess.CalledProcessError as exc:
            raise RuntimeError(f"{f} does not exist at {RUN_COMMIT_9A[:7]}: no run") from exc
        if (REPO / f).read_bytes() != old:
            raise RuntimeError(f"{f} differs from {RUN_COMMIT_9A[:7]}: no run")


def load_reused() -> tuple[list[dict[str, str]], dict[int, dict[str, Any]]]:
    """Rung 9a's unconditional rows (CSV, as strings) and log entries, after checking the files against a92f6b0."""
    texts = {}
    for path in (REUSED_CSV, REUSED_LOG):
        current = (REPO / path).read_bytes()
        if current != _git("show", f"{DATA_COMMIT_9A}:{path}", binary=True):
            raise RuntimeError(f"{path} differs from {DATA_COMMIT_9A}: no verdict")
        texts[path] = current.decode("utf-8")
    return parse_reused(texts[REUSED_CSV], texts[REUSED_LOG])


def parse_reused(csv_text: str, log_text: str) -> tuple[list[dict[str, str]], dict[int, dict[str, Any]]]:
    rows = [r for r in csv.DictReader(io.StringIO(csv_text)) if r["arm"] == REUSED_ARM]
    seeds = [int(r["seed"]) for r in rows]
    if sorted(seeds) != SEEDS:
        raise RuntimeError("reused rows: missing or duplicated seeds: no verdict")
    for r in rows:
        if r["commit"] != RUN_COMMIT_9A or r["model_class"] != REUSED_CLASS \
                or r["config_fingerprint"] != REUSED_FINGERPRINT:
            raise RuntimeError(f"reused row seed {r['seed']}: commit, class or fingerprint is not the registered one: "
                               f"no verdict")
    logs: dict[int, dict[str, Any]] = {}
    for line in log_text.splitlines():
        entry = json.loads(line)
        if entry["arm"] != REUSED_ARM:
            continue
        if entry["commit"] != RUN_COMMIT_9A or type(entry["seed"]) is not int or entry["seed"] in logs:
            raise RuntimeError(f"reused log entry seed {entry['seed']}: wrong commit or duplicate: no verdict")
        logs[entry["seed"]] = entry
    if sorted(logs) != SEEDS:
        raise RuntimeError("reused log: missing or unmatched seeds: no verdict")
    return sorted(rows, key=lambda r: int(r["seed"])), logs


def csv_row(row: dict[str, Any], commit: str) -> dict[str, str]:
    """A row as rung 9a's CSV writer writes it, read back as strings."""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=["commit", *row.keys()], lineterminator="\n")
    writer.writeheader()
    writer.writerow({"commit": commit, **row})
    return next(csv.DictReader(io.StringIO(buffer.getvalue())))


def check_reproduction(row: dict[str, Any], reused_rows: list[dict[str, str]],
                       reused_logs: dict[int, dict[str, Any]]) -> None:
    """The rerun of rung 9a's unconditional seed must equal the committed row and log entry (scientific fields)."""
    seed = row["seed"]
    if row["arm"] != REUSED_ARM or seed != REPRO_SEED:
        raise RuntimeError(f"reproduction row is {row['arm']} seed {seed}, not {REUSED_ARM} {REPRO_SEED}: no verdict")
    committed = next(r for r in reused_rows if int(r["seed"]) == seed)
    fresh = csv_row({k: v for k, v in row.items() if k not in rung9a.LOG_KEYS and k not in VERSION_FIELDS}, "")
    keys = (fresh.keys() | committed.keys()) - set(IGNORED_IN_REPRODUCTION)
    diff = sorted(k for k in keys if fresh.get(k) != committed.get(k))
    if diff:
        raise RuntimeError(f"rerun of rung 9a's unconditional seed {seed} differs in {diff[:10]}: no verdict")
    log = json.loads(json.dumps({k: row[k] for k in rung9a.LOG_KEYS}))
    if any(log[k] != reused_logs[seed][k] for k in rung9a.LOG_KEYS):
        raise RuntimeError(f"rerun of rung 9a's unconditional seed {seed} differs in the log payload: no verdict")


# --- the runs ------------------------------------------------------------------------------------------------------


def run_arm(arm: str, seed: int, steps: int = STEPS, n_sites: int = N_SITES) -> dict[str, Any]:
    """Rung 9a's `run_arm` for the two new arms (same row construction, the arm's own configuration)."""
    cfg = model_config(arm, seed, steps, n_sites)
    model = StarvationLumpyFoodFailedHelpAsyncModel(cfg)
    for _ in range(int(cfg["simulation_steps"])):
        model.step()

    final = model.history[-1]
    coop = float(final["mean_cooperation_rate"])
    recip = float(final["reciprocal_strategy_frequency"])
    alld = float(final["ALLD_frequency"])
    strategy = np.asarray(model.strategy)
    allc_series = [float(h["ALLC_frequency"]) for h in model.history]
    allc_series.append(float(np.mean(strategy == STRATEGY_IDS["ALLC"])))
    alld_series = [float(h["ALLD_frequency"]) for h in model.history]
    alld_series.append(float(np.mean(strategy == STRATEGY_IDS["ALLD"])))

    row = {
        "arm": arm,
        "seed": seed,
        "mutation_rate": float(cfg["mutation_rate"]),
        "failed_help_probability": float(cfg["failed_help_probability"]),
        "partner_persistence_probability": float(cfg["partner_persistence_probability"]),
        "simulation_steps": int(cfg["simulation_steps"]),
        "n_sites": int(cfg["n_sites"]),
        "memory_capacity": int(cfg["memory_capacity"]),
        "baseline_income": float(cfg["baseline_income"]),
        "store_leak": float(cfg["store_leak"]),
        "birth_cost": float(cfg["birth_cost"]),
        "food_per_step": int(cfg["food_per_step"]),
        "food_distribution": str(cfg["food_distribution"]),
        "catch_size": int(cfg["catch_size"]),
        "starvation_line": None if cfg["starvation_line"] is None else float(cfg["starvation_line"]),
        "eligibility_margin": float(cfg["eligibility_margin"]),
        "model_class": type(model).__name__,
        "config_fingerprint": rung9a.fingerprint(cfg),
        "history_length": len(model.history),
        "mean_cooperation_after_burn_in": _time_average(model.history, "mean_cooperation_rate"),
        "mean_ALLD_after_burn_in": _time_average(model.history, "ALLD_frequency"),
        "mean_reciprocal_after_burn_in": _time_average(model.history, "reciprocal_strategy_frequency"),
        "final_mean_cooperation_rate": coop,
        "final_ALLD_frequency": alld,
        "final_reciprocal_strategy_frequency": recip,
        "final_ALLC_frequency": float(final["ALLC_frequency"]),
        "final_TFT_frequency": float(final["TFT_frequency"]),
        "final_GTFT_frequency": float(final["GTFT_frequency"]),
        "final_WSLS_frequency": float(final["WSLS_frequency"]),
        "final_threshold_success": int(rung9a.meets_endpoints(coop, recip, alld)),
        **rung6b.crossing_diagnostics(allc_series, alld_series),
        "realized_failure_rate": model.failed_gives / model.intended_gives if model.intended_gives else float("nan"),
        "default_read_fraction": "",
        **rung6b.memory_diagnostics(model, steps),
        **rung7a.store_diagnostics(model),
        **rung7b.birth_diagnostics(model),
        **rung8a.food_diagnostics(model, steps),
        **rung8b.gift_store_diagnostics(model),
        **rung9a.starvation_diagnostics(model, steps),
        **versions(),
    }
    row["gift_store_histogram"] = model.gift_histogram.tolist()
    row["share_history"] = [[step, shares] for step, shares in model.share_history]
    return row


def _run(task: tuple[str, int]) -> dict[str, Any]:
    started = time.time()
    arm, seed = task
    row = rung9a.run_arm(arm, seed) if arm == REUSED_ARM else run_arm(arm, seed)
    if arm == REUSED_ARM:
        row.update(versions())
    row["wall_seconds"] = round(time.time() - started, 1)
    return row


def registered_tasks() -> list[tuple[str, int]]:
    """The reproduction run first, then every (arm, seed) of the two new arms once."""
    return [(REUSED_ARM, REPRO_SEED)] + [(arm, seed) for arm in ARMS for seed in SEEDS]


# --- validation ----------------------------------------------------------------------------------------------------


def validate(rows: list[dict[str, Any]]) -> None:
    """Rung 9a's per-row checks with the addendum's registered values, plus: no starvation or refills, one set of
    versions equal to this process's; else no verdict."""
    if any(type(r["seed"]) is not int for r in rows):
        raise RuntimeError("non-integer seed: no verdict")
    if sorted((r["arm"], r["seed"]) for r in rows) != sorted((a, s) for a in ARMS for s in SEEDS):
        raise RuntimeError("runs missing or duplicated: no verdict")
    current = versions()
    for r in rows:
        where = f"{r['arm']} seed {r['seed']}"
        missing = sorted({*REGISTERED[r["arm"]], *rung9a.LOG_KEYS, *rung8b.GIFT_SUM_FIELDS,
                          *rung8b.GIFT_EXTREME_FIELDS, "gift_store_count", "gift_store_outside_count",
                          *rung9a.STARVATION_FIELDS, *VERSION_FIELDS} - r.keys())
        if missing:
            raise RuntimeError(f"fields {missing} missing in {where}: no verdict")
        for key, value in REGISTERED[r["arm"]].items():
            if r[key] != value or type(r[key]) is not type(value):
                raise RuntimeError(f"{key}={r[key]!r} differs from the registered {value!r} in {where}: no verdict")
        if any(r[k] != current[k] for k in VERSION_FIELDS):
            raise RuntimeError(f"versions differ from this process's in {where}: no verdict")
        if r["history_length"] != STEPS or type(r["history_length"]) is not int:
            raise RuntimeError(f"history has {r['history_length']} entries in {where}: no verdict")
        for field in (*rung9a.ENDPOINT_FIELDS, "final_ALLC_frequency", *rung9a.SHARE_FIELDS,
                      "max_ALLC_frequency", "max_ALLD_frequency"):
            if not rung9a._unit(r[field]):
                raise RuntimeError(f"invalid {field}={r[field]!r} in {where}: no verdict")
        recip = float(r["final_reciprocal_strategy_frequency"])
        if not math.isclose(sum(float(r[f]) for f in rung9a.SHARE_FIELDS), recip, abs_tol=1e-9):
            raise RuntimeError(f"strategy shares do not add up to the reciprocal share in {where}: no verdict")
        if not math.isclose(float(r["final_ALLC_frequency"]) + float(r["final_ALLD_frequency"]) + recip, 1.0,
                            abs_tol=1e-9):
            raise RuntimeError(f"ALLC + ALLD + reciprocal != 1 in {where}: no verdict")
        if r["max_ALLC_frequency"] < r["final_ALLC_frequency"] or r["max_ALLD_frequency"] < r["final_ALLD_frequency"]:
            raise RuntimeError(f"a maximum is below the final share in {where}: no verdict")
        door = r["allc_reached_door"]
        if type(door) is not int or door != int(r["max_ALLC_frequency"] >= rung9a.ALLC_DOOR):
            raise RuntimeError(f"door flag contradicts the ALLC maximum in {where}: no verdict")
        if door:
            step, after = r["first_door_step"], r["max_ALLD_after_door"]
            if type(step) is not int or not 0 <= step <= STEPS or not rung9a._unit(after) \
                    or after > r["max_ALLD_frequency"]:
                raise RuntimeError(f"invalid door diagnostics in {where}: no verdict")
            if step < STEPS and after < r["final_ALLD_frequency"]:
                raise RuntimeError(f"ALLD maximum after the door is below the final share in {where}: no verdict")
        elif r["first_door_step"] != "" or r["max_ALLD_after_door"] != "":
            raise RuntimeError(f"door diagnostics present without a crossing in {where}: no verdict")
        rung6b.validate_memory({**r, "arm": "test"}, where, STEPS)
        rung9a.validate_store(r, where, STEPS)
        rung9a.validate_births(r, where, STEPS)
        rung8b.validate_lumpy_food(r, where, STEPS)
        rung8b.validate_gift_stores(r, where)
        rung8b.validate_share_history(r, where, STEPS)
        rung9a.validate_starvation(r, where, STEPS)
        if any(r[f] != 0 for f in rung9a.STARVATION_COUNT_FIELDS if f != "usual_mutations"):
            raise RuntimeError(f"starvation or refill counts in a new arm in {where}: no verdict")
        flag = r["final_threshold_success"]
        if type(flag) is not int or flag not in (0, 1):
            raise RuntimeError(f"invalid success flag in {where}: no verdict")
        if flag != int(rung9a.meets_endpoints(*(float(r[f]) for f in rung9a.ENDPOINT_FIELDS))):
            raise RuntimeError(f"success flag contradicts endpoints in {where}: no verdict")


# --- analysis ------------------------------------------------------------------------------------------------------


def mcnemar(a: list[int], b: list[int]) -> dict[str, Any]:
    """Ordered paired contrast a -> b on 0/1 outcomes: the four counts, (g - l) / n, and the exact two-sided p."""
    if len(a) != len(b) or any(x not in (0, 1) for x in (*a, *b)):
        raise ValueError("paired 0/1 outcomes of equal length expected")
    g = sum(1 for x, y in zip(a, b) if x == 0 and y == 1)
    lost = sum(1 for x, y in zip(a, b) if x == 1 and y == 0)
    both = sum(1 for x, y in zip(a, b) if x == 1 and y == 1)
    neither = sum(1 for x, y in zip(a, b) if x == 0 and y == 0)
    n = g + lost
    p = 1.0 if n == 0 else min(1.0, 2.0 * sum(math.comb(n, k) for k in range(min(g, lost) + 1)) / 2.0 ** n)
    return {"both": both, "neither": neither, "gained": g, "lost": lost, "difference": (g - lost) / len(a), "p": p}


def holm(pvalues: list[float]) -> list[float]:
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adjusted = [0.0] * len(pvalues)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


RECIPROCAL = (2, 3, 4)  # TFT, GTFT, WSLS in the share history


def course(history: list[list[Any]]) -> dict[str, Any]:
    """Sampled post-replacement history: first ALLC < 0.10, the earliest ALLD maximum, and the first sample strictly
    after that peak with reciprocal share strictly above 0.1, 0.2 and 0.5 (None if not by the horizon)."""
    steps = [int(s) for s, _ in history]
    shares = [v for _, v in history]
    if not history:  # only in short test runs (the registered runs have 50 entries, checked in validation)
        return {"allc_below_0.10": None, "alld_peak": None,
                **{f"reciprocal_above_{t}": None for t in (0.1, 0.2, 0.5)}}
    allc_low = next((s for s, v in zip(steps, shares) if v[0] < 0.10), None)
    alld = [v[1] for v in shares]
    peak = int(np.argmax(alld))
    out: dict[str, Any] = {"allc_below_0.10": allc_low, "alld_peak": steps[peak]}
    for threshold in (0.1, 0.2, 0.5):
        out[f"reciprocal_above_{threshold}"] = next(
            (s for s, v in zip(steps[peak + 1:], shares[peak + 1:]) if sum(v[i] for i in RECIPROCAL) > threshold),
            None)
    return out


def _f(r: dict[str, Any], k: str) -> float:
    return float(r[k])


def _ratio(a: float, b: float) -> float | None:
    return a / b if b else None


def analyse(cells: dict[str, list[dict[str, Any]]], logs: dict[str, dict[int, dict[str, Any]]]) -> dict[str, Any]:
    """The registered comparisons and the reported summaries; cells map to 100 rows each (seed-sorted)."""
    if set(cells) != set(CELLS) or any(sorted(int(r["seed"]) for r in cells[c]) != SEEDS for c in CELLS) \
            or any(sorted(logs[c]) != SEEDS for c in CELLS):
        raise RuntimeError("the merged analysis set is not 300 unique cell/seed records: no verdict")
    by_seed = {c: {int(r["seed"]): r for r in cells[c]} for c in CELLS}
    met = {c: [int(by_seed[c][s]["final_threshold_success"]) for s in SEEDS] for c in CELLS}
    out: dict[str, Any] = {"met": {c: sum(met[c]) for c in CELLS}}
    b, m, both = (out["met"][c] for c in CELLS)
    out["decomposition"] = {"seed_set": b - RUNG8B_UNCONDITIONAL_MET, "bar": m - b, "starvation_given_bar": both - m,
                            "total": both - RUNG8B_UNCONDITIONAL_MET}
    tests = {name: mcnemar(met[a], met[c]) for name, a, c in COMPARISONS}
    for name, adj in zip(tests, holm([tests[n]["p"] for n in tests])):
        tests[name]["p_holm"] = adj
    out["comparisons"] = tests

    shares = ("final_mean_cooperation_rate", "final_ALLD_frequency", "final_ALLC_frequency", "final_TFT_frequency",
              "final_GTFT_frequency", "final_WSLS_frequency", "final_reciprocal_strategy_frequency")
    summary = {}
    for c in CELLS:
        rows = [by_seed[c][s] for s in SEEDS]
        recip = [_f(r, "final_reciprocal_strategy_frequency") for r in rows]
        alld = [_f(r, "final_ALLD_frequency") for r in rows]
        s = {k: float(np.mean([_f(r, k) for r in rows])) for k in shares}
        s.update({f"reciprocal_above_{t}": sum(x > t for x in recip) for t in (0.1, 0.2, 0.5)})
        s.update({f"alld_above_{t}": sum(x > t for x in alld) for t in (0.5, 0.9)})
        for suffix in ("", "late_"):
            s[f"barred_share_{suffix}pooled"] = {
                n: _ratio(sum(int(r[f"barred_draws_{suffix}{n}"]) for r in rows),
                          sum(int(r[f"present_draws_{suffix}{n}"]) for r in rows)) for n in (*STRATEGY_NAMES, "all")}
        steps_by = {n: sum(int(r[f"individual_steps_{n}"]) for r in rows) for n in STRATEGY_NAMES}
        s["individual_steps"] = steps_by
        s["funded_births_per_individual_step_x_n"] = {
            n: sum(int(r[f"funded_births_{n}"]) for r in rows) / steps_by[n] * int(rows[0]["n_sites"])
            if steps_by[n] else None
            for n in STRATEGY_NAMES}
        s["refill_births_per_individual_step_x_n"] = {
            n: sum(int(r[f"refills_parent_{n}"]) for r in rows) / steps_by[n] * int(rows[0]["n_sites"])
            if steps_by[n] else None
            for n in STRATEGY_NAMES}
        count = sum(int(r["gift_store_count"]) for r in rows)
        s["gift_store_mean"] = {
            "donor": _ratio(sum(_f(r, "gift_store_donor_sum") for r in rows), count),
            "recipient": _ratio(sum(_f(r, "gift_store_recipient_sum") for r in rows), count)}
        courses = [course(logs[c][seed]["share_history"]) for seed in SEEDS]
        s["course"] = {}
        for key in courses[0]:
            seen = [x[key] for x in courses if x[key] is not None]
            s["course"][key] = {"observed": len(seen), "median_step": median(seen) if seen else None}
        summary[c] = s
    out["cells"] = summary

    paired = {}
    for name, a, c in COMPARISONS:
        paired[name] = {}
        for k in ("final_mean_cooperation_rate", "final_reciprocal_strategy_frequency"):
            d = [_f(by_seed[c][s], k) - _f(by_seed[a][s], k) for s in SEEDS]
            paired[name][k] = {"mean": float(np.mean(d)), "sd": float(np.std(d, ddof=1)),
                               "positive": sum(x > 0 for x in d), "negative": sum(x < 0 for x in d),
                               "zero": sum(x == 0 for x in d)}
    out["paired_differences"] = paired
    out["rung8b_unconditional_met_other_seeds"] = RUNG8B_UNCONDITIONAL_MET
    return out


# --- driver --------------------------------------------------------------------------------------------------------


def run_all(imap, commit: str, out_dir: Path, pinned_files: list[str], reused=None
            ) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    check_setup()
    reused_rows, reused_logs = load_reused() if reused is None else reused
    tasks = registered_tasks()
    out_dir.mkdir(parents=True, exist_ok=True)
    partial = out_dir / "rung9a_addendum_partial.jsonl"  # provisional evidence only
    rows: list[dict[str, Any]] = []
    reproduced = False
    started = time.time()
    with partial.open("w", encoding="utf-8") as log:
        for row in imap(_run, tasks):
            log.write(json.dumps({"commit": commit, **row}) + "\n")
            log.flush()
            if row["arm"] == REUSED_ARM:
                if reproduced:
                    raise RuntimeError("more than one reproduction row: no verdict")
                check_reproduction(row, reused_rows, reused_logs)  # raises: no verdict
                reproduced = True
                print(f"[addendum] reproduction of rung 9a unconditional seed {row['seed']}: identical "
                      f"({row['wall_seconds']:.0f} s)", flush=True)
                continue
            rows.append(row)
            print(f"[addendum] {len(rows):3d}/{len(tasks) - 1} {row['arm']:26s} seed {row['seed']} "
                  f"met {row['final_threshold_success']} ({row['wall_seconds']:.0f} s; "
                  f"elapsed {(time.time() - started) / 60:.1f} min)", flush=True)
    if not reproduced:
        raise RuntimeError("the reproduction run did not come back: no verdict")
    validate(rows)
    cells = {arm: [r for r in rows if r["arm"] == arm] for arm in ARMS}
    cells[REUSED_ARM] = reused_rows
    logs = {arm: {r["seed"]: r for r in cells[arm]} for arm in ARMS}
    logs[REUSED_ARM] = reused_logs
    analysis = analyse(cells, logs)
    analysis.update({"commit": commit, **versions(), "pinned_against": RUN_COMMIT_9A, "pinned_files": pinned_files,
                     "reused_data_commit": DATA_COMMIT_9A})
    rows.sort(key=lambda r: (ARMS.index(r["arm"]), r["seed"]))
    rung9a._write_row_log_atomically(rows, commit, out_dir / "rung9a_addendum_row_log.jsonl")
    rung6b._write_csv_atomically([{k: v for k, v in r.items() if k not in rung9a.LOG_KEYS} for r in rows], commit,
                                 out_dir / "rung9a_addendum_replicates.csv")
    (out_dir / "rung9a_addendum_analysis.json").write_text(json.dumps(analysis, indent=1) + "\n", encoding="utf-8")
    return analysis, rows


def main() -> None:
    commit = _git("rev-parse", "HEAD").strip()
    inputs = [str(Path(__file__).resolve().parent.parent), "moran_models/nowak_mechanisms/direct_reciprocity/well_mixed"]
    dirty = _git("status", "--porcelain", "--", *inputs).strip()
    if dirty:
        raise RuntimeError(f"uncommitted changes in the run's inputs: commit before the run\n{dirty}")
    files = imported_repo_files()
    check_code_pinned(files)
    print(f"[addendum] {len(files)} imported repository files unchanged since {RUN_COMMIT_9A[:7]}:", flush=True)
    for f in files:
        print(f"[addendum]   {f}", flush=True)
    check_setup()
    load_reused()

    with Pool(PROCESSES) as pool:
        analysis, rows = run_all(lambda f, t: pool.imap_unordered(f, t, chunksize=1), commit, OUT_DIR, files)

    print(f"[addendum] commit {commit}; {versions()}")
    print(f"[addendum] met: " + ", ".join(f"{c} {analysis['met'][c]}/100" for c in CELLS))
    print(f"[addendum] decomposition: {analysis['decomposition']}")
    for name, t in analysis["comparisons"].items():
        print(f"[addendum] {name}: gained {t['gained']}, lost {t['lost']}, difference {t['difference']:+.2f}, "
              f"p {t['p']:.4g}, Holm {t['p_holm']:.4g}")


if __name__ == "__main__":
    main()
