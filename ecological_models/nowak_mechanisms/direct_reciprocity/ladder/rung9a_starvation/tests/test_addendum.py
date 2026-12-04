"""Tests for the rung 9a addendum. Simulations use unregistered seeds (not 1200-1299) and short runs."""

from __future__ import annotations

import copy
import json
import math
from pathlib import Path

import numpy as np
import pytest

from ...rung8b_lumpy_food import run as rung8b
from ...rung8b_lumpy_food.model import LumpyFoodBirthCostStoreFailedHelpAsyncModel
from .. import addendum as add
from .. import run as rung9a
from ..model import StarvationLumpyFoodFailedHelpAsyncModel

SEED = 12960


# --- configuration -------------------------------------------------------------------------------------------------


def test_new_configs_differ_from_rung9a_unconditional_only_in_the_two_keys():
    base = rung9a.FROZEN["unconditional"]
    for arm, margin in (("baseline_unconditional", 0.0), ("margin_only_unconditional", 25.0)):
        frozen = add.FROZEN[arm]
        assert {k for k in base.keys() | frozen.keys() if base.get(k) != frozen.get(k)} \
            == {"starvation_line", "eligibility_margin"} - ({"eligibility_margin"} if margin == 25.0 else set())
        assert frozen["starvation_line"] is None and frozen["eligibility_margin"] == margin
        assert frozen["initial_strategy_frequencies"] == {"ALLC": 1.0, "ALLD": 0.0, "GTFT": 0.0, "TFT": 0.0,
                                                          "WSLS": 0.0}
        assert add.REGISTERED[arm]["eligibility_margin"] == margin and add.REGISTERED[arm]["starvation_line"] is None


def test_effective_configs_pass_the_pre_run_check():
    add.check_setup()


def test_pre_run_check_stops_on_a_changed_margin(monkeypatch):
    monkeypatch.setitem(add.ARM_MARGIN, "baseline_unconditional", 25.0)
    with pytest.raises(RuntimeError, match="baseline_unconditional"):
        add.check_setup()


def test_unknown_arm_is_refused():
    with pytest.raises(KeyError):
        add.model_config("unconditional", SEED)


def test_constants():
    assert add.SEEDS == list(range(1200, 1300)) == rung9a.SEEDS
    assert add.registered_tasks()[0] == ("unconditional", 1200)
    assert len(add.registered_tasks()) == 201 and len(set(add.registered_tasks())) == 201
    assert add.CELLS[-1] == add.REUSED_ARM == "unconditional"


# --- the model in the two arms -------------------------------------------------------------------------------------


def _run_models(new_cfg, old_cfg, steps):
    new, old = StarvationLumpyFoodFailedHelpAsyncModel(new_cfg), LumpyFoodBirthCostStoreFailedHelpAsyncModel(old_cfg)
    for _ in range(steps):
        new.step()
        old.step()
    return new, old


def test_baseline_reproduces_rung8b_unconditional_exactly():
    steps, n = 300, 40
    new, old = _run_models(add.model_config("baseline_unconditional", SEED, steps, n),
                           rung8b.model_config("unconditional", SEED, steps, n), steps)
    assert new.history == old.history
    for attr in ("strategy", "store", "age", "lineage"):
        assert np.array_equal(getattr(new, attr), getattr(old, attr))
    assert new.rng.random() == old.rng.random()
    assert new.bar == 100.0


def test_bar_only_arm_has_the_bar_and_no_starvation():
    steps, n = 300, 40
    model = StarvationLumpyFoodFailedHelpAsyncModel(add.model_config("margin_only_unconditional", SEED, steps, n))
    for _ in range(steps):
        model.step()
    assert model.sigma is None and model.bar == 125.0
    assert int(model.starved_by_strategy.sum()) == 0 and model.refill_births == 0


def test_short_rows_have_valid_fields_and_versions():
    row = add.run_arm("margin_only_unconditional", SEED, steps=50, n_sites=40)
    assert row["python_version"] and row["numpy_version"] == np.__version__
    assert row["starvation_line"] is None and row["eligibility_margin"] == 25.0
    assert row["model_class"] == "StarvationLumpyFoodFailedHelpAsyncModel"
    assert row["starved_total"] == 0 and len(row["share_history"]) == 0  # thinned every 1,000 steps


# --- pinning -------------------------------------------------------------------------------------------------------


def test_imported_files_are_pinned_and_include_the_ancestors():
    files = add.imported_repo_files()
    for needed in ("rung9a_starvation/model.py", "rung9a_starvation/run.py", "rung8b_lumpy_food/model.py",
                   "rung6b_bounded_memory/run.py", "direct_reciprocity_well_mixed_model.py",
                   "proof_stability_vs_invasion.py"):
        assert any(f.endswith(needed) for f in files), needed
    assert not any(f.endswith("addendum.py") or "/tests/" in f for f in files)
    add.check_code_pinned(files)


def test_a_changed_or_new_source_file_is_refused(tmp_path, monkeypatch):
    with pytest.raises(RuntimeError, match="does not exist"):
        add.check_code_pinned(["ecological_models/nowak_mechanisms/direct_reciprocity/ladder/rung9a_starvation/"
                               "addendum.py"])
    target = "ecological_models/nowak_mechanisms/direct_reciprocity/ladder/rung9a_starvation/model.py"
    real = Path.read_bytes
    monkeypatch.setattr(Path, "read_bytes", lambda self: real(self) + b"\n" if self == add.REPO / target
                        else real(self))
    with pytest.raises(RuntimeError, match="differs"):
        add.check_code_pinned([target])
    with pytest.raises(RuntimeError, match="no imported"):
        add.check_code_pinned([])


# --- reused cell ---------------------------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def reused():
    return add.load_reused()


def test_reused_cell_loads_and_matches_rung9a(reused):
    rows, logs = reused
    assert [int(r["seed"]) for r in rows] == add.SEEDS and sorted(logs) == add.SEEDS
    assert sum(int(r["final_threshold_success"]) for r in rows) == 42
    assert all(r["commit"] == add.RUN_COMMIT_9A for r in rows)


def _texts():
    return ((add.REPO / add.REUSED_CSV).read_text(encoding="utf-8"),
            (add.REPO / add.REUSED_LOG).read_text(encoding="utf-8"))


def _drop_csv_line(csv_text, seed):
    lines = csv_text.splitlines(keepends=True)
    return "".join(l for l in lines if f",unconditional,{seed}," not in l)


def test_reused_parse_rejects_missing_duplicate_and_changed_records():
    csv_text, log_text = _texts()
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        add.parse_reused(_drop_csv_line(csv_text, 1234), log_text)
    dup = next(l for l in csv_text.splitlines(keepends=True) if ",unconditional,1234," in l)
    with pytest.raises(RuntimeError, match="missing or duplicated"):
        add.parse_reused(_drop_csv_line(csv_text, 1235) + dup, log_text)
    with pytest.raises(RuntimeError, match="fingerprint"):
        add.parse_reused(csv_text.replace(add.REUSED_FINGERPRINT, "0" * 16), log_text)
    log_lines = log_text.splitlines()
    kept = [l for l in log_lines if not (json.loads(l)["arm"] == "unconditional" and json.loads(l)["seed"] == 1250)]
    with pytest.raises(RuntimeError, match="missing or unmatched"):
        add.parse_reused(csv_text, "\n".join(kept))
    one = next(l for l in log_lines if json.loads(l)["arm"] == "unconditional")
    with pytest.raises(RuntimeError, match="duplicate"):
        add.parse_reused(csv_text, "\n".join(log_lines + [one]))


def test_a_changed_reused_file_is_refused(monkeypatch):
    real = Path.read_bytes

    def fake(self):
        data = real(self)
        return data + b"x" if self == add.REPO / add.REUSED_CSV else data

    monkeypatch.setattr(Path, "read_bytes", fake)
    with pytest.raises(RuntimeError, match="differs from"):
        add.load_reused()


def test_reproduction_check_compares_scientific_fields_and_log(reused):
    rows, logs = reused
    committed = next(r for r in rows if r["seed"] == "1200")
    fake = {k: v for k, v in committed.items() if k != "commit"}
    # Rebuild a typed row from the committed strings through the CSV writer round trip.
    row = dict(fake)
    row["seed"] = 1200
    row.update({k: logs[1200][k] for k in rung9a.LOG_KEYS})
    row.update(add.versions())
    row["wall_seconds"] = 1.0
    add.check_reproduction(row, rows, logs)
    changed = dict(row, final_mean_cooperation_rate="0.5")
    with pytest.raises(RuntimeError, match="final_mean_cooperation_rate"):
        add.check_reproduction(changed, rows, logs)
    history = copy.deepcopy(row["share_history"])
    history[-1][1][0] += 1e-9
    with pytest.raises(RuntimeError, match="log payload"):
        add.check_reproduction(dict(row, share_history=history), rows, logs)


# --- analysis ------------------------------------------------------------------------------------------------------


def test_mcnemar_cases():
    assert add.mcnemar([0, 1, 1, 0], [0, 1, 1, 0]) == {"both": 2, "neither": 2, "gained": 0, "lost": 0,
                                                       "difference": 0.0, "p": 1.0}
    balanced = add.mcnemar([0, 0, 1, 1], [1, 1, 0, 0])
    assert balanced["p"] == 1.0 and balanced["difference"] == 0.0
    one_way = add.mcnemar([0] * 10, [1] * 10)
    assert one_way["gained"] == 10 and math.isclose(one_way["p"], 2 / 2 ** 10) and one_way["difference"] == 1.0
    swapped = add.mcnemar([1] * 10, [0] * 10)
    assert swapped["lost"] == 10 and swapped["p"] == one_way["p"] and swapped["difference"] == -1.0
    # 7 gained, 1 lost: p = 2 * (1 + 8) / 256.
    a, b = [0] * 7 + [1] + [0] * 2, [1] * 7 + [0] + [0] * 2
    assert math.isclose(add.mcnemar(a, b)["p"], 18 / 256)
    with pytest.raises(ValueError):
        add.mcnemar([0, 2], [0, 1])


def test_holm():
    assert add.holm([0.01, 0.04]) == [0.02, 0.04]
    assert add.holm([0.04, 0.01]) == [0.04, 0.02]
    assert add.holm([0.03, 0.02]) == [0.04, 0.04]
    assert add.holm([0.6, 0.9]) == [1.0, 1.0]


def test_course():
    h = [[1000, [0.9, 0.05, 0.05, 0, 0]], [2000, [0.05, 0.9, 0.05, 0, 0]], [3000, [0.0, 0.95, 0.05, 0, 0]],
         [4000, [0.0, 0.95, 0.15, 0, 0]], [5000, [0.0, 0.4, 0.3, 0.3, 0.0]]]
    c = add.course(h)
    assert c == {"allc_below_0.10": 2000, "alld_peak": 3000, "reciprocal_above_0.1": 4000,
                 "reciprocal_above_0.2": 5000, "reciprocal_above_0.5": 5000}
    assert add.course([[1000, [0.5, 0.5, 0, 0, 0]]])["reciprocal_above_0.1"] is None


def _cell_rows(arm, met):
    rows = []
    for seed, flag in zip(add.SEEDS, met):
        r = {"arm": arm, "seed": seed, "n_sites": 2000, "final_threshold_success": flag, "gift_store_count": 10,
             "gift_store_donor_sum": 3000.0, "gift_store_recipient_sum": 3000.0}
        for k in ("final_mean_cooperation_rate", "final_ALLD_frequency", "final_ALLC_frequency", "final_TFT_frequency",
                  "final_GTFT_frequency", "final_WSLS_frequency", "final_reciprocal_strategy_frequency"):
            r[k] = 0.7 if flag else 0.1
        for n in (*add.STRATEGY_NAMES, "all"):
            for suffix in ("", "late_"):
                r[f"barred_draws_{suffix}{n}"], r[f"present_draws_{suffix}{n}"] = 1, 4
        for n in add.STRATEGY_NAMES:
            r[f"individual_steps_{n}"], r[f"funded_births_{n}"], r[f"refills_parent_{n}"] = 1000, 1, 0
        r["share_history"] = [[1000, [0.9, 0.1, 0, 0, 0]], [2000, [0.0, 1.0, 0, 0, 0]], [3000, [0.0, 0.3, 0.7, 0, 0]]]
        rows.append(r)
    return rows


def test_analyse_counts_decomposition_and_set_check():
    met = {"baseline_unconditional": [1] * 5 + [0] * 95, "margin_only_unconditional": [1] * 10 + [0] * 90,
           "unconditional": [1] * 42 + [0] * 58}
    cells = {c: _cell_rows(c, met[c]) for c in add.CELLS}
    logs = {c: {r["seed"]: r for r in cells[c]} for c in add.CELLS}
    out = add.analyse(cells, logs)
    assert out["met"] == {"baseline_unconditional": 5, "margin_only_unconditional": 10, "unconditional": 42}
    assert out["decomposition"] == {"seed_set": 3, "bar": 5, "starvation_given_bar": 32, "total": 40}
    bar = out["comparisons"]["bar"]
    assert (bar["gained"], bar["lost"], bar["difference"]) == (5, 0, 0.05)
    assert out["comparisons"]["starvation_given_bar"]["gained"] == 32
    assert out["cells"]["unconditional"]["course"]["reciprocal_above_0.5"] == {"observed": 100, "median_step": 3000}
    assert out["paired_differences"]["bar"]["final_mean_cooperation_rate"]["positive"] == 5
    cells["unconditional"] = cells["unconditional"][:-1]
    with pytest.raises(RuntimeError, match="300 unique"):
        add.analyse(cells, logs)


# --- validation and production path --------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def short_row():
    return add.run_arm("baseline_unconditional", SEED, steps=40, n_sites=40)


def _valid_set(short_row, monkeypatch):
    monkeypatch.setattr(add, "STEPS", 40)
    import sys
    for module in list(sys.modules.values()):
        if getattr(module, "__name__", "").startswith("ecological_models.nowak_mechanisms.direct_reciprocity.ladder") \
                and not module.__name__.endswith("rung8a_food.run") and hasattr(module, "N_SITES"):
            # validators read N_SITES; rung 8a's config builder compares n_sites with it, so it keeps 2,000
            monkeypatch.setattr(module, "N_SITES", 40)
    for arm in add.ARMS:
        reg = dict(add.REGISTERED[arm], simulation_steps=40, n_sites=40, food_per_step=40,
                   config_fingerprint=rung9a.fingerprint(add.model_config(arm, SEED, 40, 40)))
        monkeypatch.setitem(add.REGISTERED, arm, reg)
    rows = []
    for arm in add.ARMS:
        r = add.run_arm(arm, SEED, steps=40, n_sites=40)
        rows += [dict(r, seed=s) for s in add.SEEDS]
    return rows


def test_a_valid_short_set_passes_and_corruptions_give_no_verdict(short_row, monkeypatch):
    rows = _valid_set(short_row, monkeypatch)
    add.validate(rows)
    for mutate in (lambda rs: rs.pop(),
                   lambda rs: rs.append(dict(rs[0])),
                   lambda rs: rs[0].update(eligibility_margin=25.0),
                   lambda rs: rs[150].update(eligibility_margin=0.0),
                   lambda rs: rs[0].update(starvation_line=25.0),
                   lambda rs: rs[0].update(model_class="X"),
                   lambda rs: rs[0].update(numpy_version="0.0"),
                   lambda rs: rs[0].update(starved_total=1),
                   lambda rs: rs[0].update(final_threshold_success=1 - rs[0]["final_threshold_success"])):
        bad = [dict(r) for r in rows]
        mutate(bad)
        with pytest.raises(RuntimeError, match="no verdict"):
            add.validate(bad)


def test_production_path_writes_outputs_only_after_checks(short_row, monkeypatch, tmp_path, reused):
    rows = _valid_set(short_row, monkeypatch)
    reused_rows, reused_logs = reused
    by_task = {(r["arm"], r["seed"]): r for r in rows}
    repro = {k: v for k, v in next(r for r in reused_rows if r["seed"] == "1200").items() if k != "commit"}
    repro.update(seed=1200, wall_seconds=1.0, **add.versions(), **{k: reused_logs[1200][k] for k in rung9a.LOG_KEYS})
    calls = []

    def fake_run(task):
        calls.append(task)
        return dict(repro) if task[0] == "unconditional" else dict(by_task[task], wall_seconds=1.0)

    monkeypatch.setattr(add, "_run", fake_run)
    imap = lambda f, tasks: (add._run(t) for t in tasks)  # noqa: E731
    monkeypatch.setattr(add, "check_setup", lambda: None)
    analysis, out_rows = add.run_all(imap, "c0ffee", tmp_path, ["a.py"], reused=(reused_rows, reused_logs))
    assert calls[0] == ("unconditional", 1200) and len(calls) == 201
    assert analysis["met"]["unconditional"] == 42 and analysis["commit"] == "c0ffee"
    saved = json.loads((tmp_path / "rung9a_addendum_analysis.json").read_text())
    assert saved["pinned_files"] == ["a.py"] and saved["pinned_against"] == add.RUN_COMMIT_9A
    for name in ("rung9a_addendum_replicates.csv", "rung9a_addendum_row_log.jsonl", "rung9a_addendum_analysis.json"):
        assert (tmp_path / name).exists()

    # A failed reproduction or an invalid set writes no final output.
    for broken in ("repro", "row", "repro_seed", "two_repros"):
        out = tmp_path / broken
        def bad_run(task, broken=broken):
            if task[0] == "unconditional":
                return dict(repro, final_mean_cooperation_rate=0.0) if broken == "repro" else \
                    dict(repro, seed=1201) if broken == "repro_seed" else dict(repro)
            row = dict(by_task[task], wall_seconds=1.0)
            if broken == "two_repros" and task == ("baseline_unconditional", 1200):
                return dict(repro)
            return dict(row, model_class="X") if broken == "row" and task == ("baseline_unconditional", 1200) else row
        monkeypatch.setattr(add, "_run", bad_run)
        with pytest.raises(RuntimeError, match="no verdict"):
            add.run_all(imap, "c0ffee", out, ["a.py"], reused=(reused_rows, reused_logs))
        assert not any((out / n).exists() for n in ("rung9a_addendum_replicates.csv", "rung9a_addendum_row_log.jsonl",
                                                     "rung9a_addendum_analysis.json"))


def test_frozen_literals_equal_rung9a_unconditional_but_are_independent():
    base = rung9a.FROZEN["unconditional"]
    for arm, margin in (("baseline_unconditional", 0.0), ("margin_only_unconditional", 25.0)):
        assert add.FROZEN[arm] == {**base, "starvation_line": None, "eligibility_margin": margin}
        assert add.FROZEN[arm]["initial_strategy_frequencies"] is not base["initial_strategy_frequencies"]
    assert add.FROZEN["baseline_unconditional"]["foothold_strategy_frequencies"] \
        is not add.FROZEN["margin_only_unconditional"]["foothold_strategy_frequencies"]


def test_pre_run_check_stops_on_a_wrong_start(monkeypatch):
    from ...rung7b_birth_cost import run as rung7b  # the unconditional start is set along rung 7b's path
    monkeypatch.setitem(rung7b.UNCONDITIONAL_START, "ALLC", 0.9)
    monkeypatch.setitem(rung7b.UNCONDITIONAL_START, "ALLD", 0.1)
    with pytest.raises(RuntimeError, match="no run"):
        add.check_setup()


def test_run_dispatches_reproduction_to_rung9a_and_new_arms_to_the_addendum(monkeypatch):
    calls = []
    monkeypatch.setattr(rung9a, "run_arm", lambda arm, seed: calls.append(("9a", arm, seed)) or {"arm": arm, "seed": seed})
    monkeypatch.setattr(add, "run_arm", lambda arm, seed: calls.append(("add", arm, seed)) or {"arm": arm, "seed": seed})
    r = add._run(("unconditional", 1200))
    assert calls[-1] == ("9a", "unconditional", 1200) and r["numpy_version"] == np.__version__ and "wall_seconds" in r
    add._run(("margin_only_unconditional", 1201))
    assert calls[-1] == ("add", "margin_only_unconditional", 1201)


def test_reproduction_rejects_another_seed(reused):
    rows, logs = reused
    committed = next(r for r in rows if r["seed"] == "1201")
    row = {k: v for k, v in committed.items() if k != "commit"}
    row.update(seed=1201, wall_seconds=1.0, **add.versions(), **{k: logs[1201][k] for k in rung9a.LOG_KEYS})
    with pytest.raises(RuntimeError, match="not unconditional 1200"):
        add.check_reproduction(row, rows, logs)


def test_analyse_birth_rates_and_pairing_by_seed_not_order():
    import random
    met = {"baseline_unconditional": [1] * 5 + [0] * 95, "margin_only_unconditional": [0] * 3 + [1] * 9 + [0] * 88,
           "unconditional": [1] * 42 + [0] * 58}
    cells = {c: _cell_rows(c, met[c]) for c in add.CELLS}
    for r in cells["unconditional"]:
        r["funded_births_ALLD"], r["refills_parent_ALLD"], r["individual_steps_ALLC"], r["funded_births_ALLC"] = 3, 2, 0, 0
    logs = {c: {r["seed"]: r for r in cells[c]} for c in add.CELLS}
    ordered = add.analyse(cells, logs)
    shuffled = {c: random.Random(i).sample(rows, len(rows)) for i, (c, rows) in enumerate(cells.items())}
    assert add.analyse(shuffled, logs) == ordered
    bar = ordered["comparisons"]["bar"]
    assert (bar["gained"], bar["lost"], bar["both"], bar["neither"]) == (7, 3, 2, 88)
    u = ordered["cells"]["unconditional"]
    assert u["funded_births_per_individual_step_x_n"]["ALLD"] == 300 / 100_000 * 2000
    assert u["refill_births_per_individual_step_x_n"]["ALLD"] == 200 / 100_000 * 2000
    assert u["funded_births_per_individual_step_x_n"]["ALLC"] is None
    assert u["individual_steps"]["ALLD"] == 100_000
