"""Tests for rung 9a (starvation). All simulations use unregistered seeds (not 1200-1299)."""

from __future__ import annotations

import io
import json
import math
import subprocess
import sys
import tarfile
from pathlib import Path

import numpy as np
import pytest

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    DEFECT,
    STRATEGY_IDS,
    STRATEGY_NAMES,
)

from ...rung6b_bounded_memory import run as rung6b
from ...rung8b_lumpy_food import run as rung8b
from ...rung8b_lumpy_food.model import (
    LumpyFoodBirthCostStoreFailedHelpAsyncModel,
    LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel,
)
from ...rung8b_lumpy_food.tests import test_rung8b as t8b
from .. import run as rung9a
from ..model import StarvationLumpyFoodFailedHelpAsyncModel, StarvationLumpyFoodShuffledFailedHelpAsyncModel

REPO = Path(__file__).resolve().parents[6]
RUNG8B_RUN_COMMIT = "f6492db"
OLD_CLASS = {"test": LumpyFoodBirthCostStoreFailedHelpAsyncModel,
             "shuffled": LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel,
             "p0": LumpyFoodBirthCostStoreFailedHelpAsyncModel,
             "unconditional": LumpyFoodBirthCostStoreFailedHelpAsyncModel}
NEW_CLASS = {"test": StarvationLumpyFoodFailedHelpAsyncModel, "shuffled": StarvationLumpyFoodShuffledFailedHelpAsyncModel,
             "p0": StarvationLumpyFoodFailedHelpAsyncModel, "unconditional": StarvationLumpyFoodFailedHelpAsyncModel}
KAPPA, SIGMA = 100.0, 25.0


def small_model(arm="test", n=20, seed=12900, **overrides):
    cfg = {**rung9a.model_config(arm, seed, steps=10, n_sites=n), **overrides}
    return rung9a.ARM_CLASS[arm](cfg)


# --- frozen configuration ----------------------------------------------------------------------------------


def test_frozen_config_is_rung8b_at_its_run_commit_plus_the_two_keys(tmp_path):
    archive = subprocess.run(
        ["git", "archive", RUNG8B_RUN_COMMIT, "ecological_models/__init__.py", "ecological_models/nowak_mechanisms",
         "moran_models/__init__.py", "moran_models/nowak_mechanisms/__init__.py",
         "moran_models/nowak_mechanisms/direct_reciprocity", "moran_models/interaction_kernel"],
        cwd=REPO, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(archive)).extractall(tmp_path, filter="data")
    code = (f"import json, sys\nsys.path.insert(0, {str(tmp_path)!r})\n"
            "from ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8b_lumpy_food import run as r\n"
            "print(json.dumps({'file': r.__file__, **{a: r.FROZEN[a] for a in r.ARMS}}))\n")
    proc = subprocess.run([sys.executable, "-I", "-c", code], cwd=tmp_path, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    old = json.loads(proc.stdout)
    assert old["file"].startswith(str(tmp_path))
    for arm in rung9a.ARMS:
        sigma = None if arm.startswith("margin_only") else 25.0
        assert rung9a.FROZEN[arm] == {**old[rung9a.BASE_ARM[arm]], "starvation_line": sigma,
                                      "eligibility_margin": 25.0}


def test_effective_config_passes_the_pre_run_check():
    rung9a.check_setup()
    for arm in rung9a.ARMS:
        assert rung9a.scientific(rung9a.model_config(arm, 12901)) == rung9a.FROZEN[arm]


@pytest.mark.parametrize("key, value", [("STARVATION_LINE", 20.0), ("ELIGIBILITY_MARGIN", 0.0)])
def test_pre_run_check_stops_on_a_changed_setting(monkeypatch, key, value):
    monkeypatch.setattr(rung9a, key, value)
    with pytest.raises((RuntimeError, ValueError)):
        rung9a.check_setup()


def test_pre_run_check_stops_on_a_changed_base(monkeypatch):
    monkeypatch.setattr(rung8b, "CATCH_SIZE", 25)
    with pytest.raises((RuntimeError, ValueError)):
        rung9a.check_setup()


@pytest.mark.parametrize("arm, swap", [("unconditional", StarvationLumpyFoodShuffledFailedHelpAsyncModel),
                                       ("margin_only_shuffled", StarvationLumpyFoodFailedHelpAsyncModel),
                                       ("test", LumpyFoodBirthCostStoreFailedHelpAsyncModel)])
def test_pre_run_check_stops_on_a_swapped_class(monkeypatch, arm, swap):
    monkeypatch.setitem(rung9a.ARM_CLASS, arm, swap)
    with pytest.raises(RuntimeError, match="model class"):
        rung9a.check_setup()


def test_constants():
    assert rung9a.SEEDS == list(range(1200, 1300))
    assert (rung9a.N_SITES, rung9a.STEPS, rung9a.STARVATION_LINE, rung9a.ELIGIBILITY_MARGIN) == (2000, 50_000, 25.0, 25.0)
    assert (rung9a.COOP_MIN, rung9a.RECIP_MIN, rung9a.ALLD_MAX) == (0.60, 0.50, 0.25)
    assert rung9a.ARMS == ("test", "shuffled", "p0", "unconditional", "margin_only_test", "margin_only_shuffled")
    assert (rung9a.TEST_PASS_MIN, rung9a.CONTROL_PASS_MAX) == (80, 20)
    assert len({rung9a.REGISTERED[a]["config_fingerprint"] for a in rung9a.ARMS}) == 4
    assert set(rung9a.SEEDS).isdisjoint(rung8b.SEEDS)
    assert rung9a.REGISTERED["margin_only_test"]["starvation_line"] is None
    assert rung9a.REGISTERED["test"]["starvation_line"] == 25.0


# --- reduction to rung 8b ------------------------------------------------------------------------------------


@pytest.mark.parametrize("arm", ("test", "shuffled", "p0", "unconditional"))
def test_no_starvation_and_no_margin_reproduce_rung8b_exactly(arm):
    cfg = rung8b.model_config(arm, 12903, steps=600, n_sites=200)
    old = OLD_CLASS[arm](cfg)
    new = NEW_CLASS[arm]({**cfg, "starvation_line": None, "eligibility_margin": 0.0})
    for _ in range(600):
        old.step()
        new.step()
    assert new.history == old.history
    for field in ("strategy", "lineage", "store", "age", "latest_fitness", "latest_payoff", "latest_food",
                  "own_view", "partner_view", "remembered", "last_met", "previous_partner", "last_action",
                  "funded_by_strategy", "barred_draws", "present_draws", "barred_draws_late", "present_draws_late",
                  "gives_by_strategy", "received_by_strategy", "individual_steps", "food_by_strategy",
                  "gift_histogram"):
        assert np.array_equal(getattr(new, field), getattr(old, field)), field
    assert new.memory == old.memory and new.share_history == old.share_history
    for stream in ("rng", "food_rng"):
        assert getattr(new, stream).bit_generator.state == getattr(old, stream).bit_generator.state, stream
    if arm == "shuffled":
        assert new.shuffle_rng.bit_generator.state == old.shuffle_rng.bit_generator.state
        assert (new.redirected_reads, new.default_reads) == (old.redirected_reads, old.default_reads)
    for field in ("failed_gives", "intended_gives", "parent_draws", "young_parent_draws", "young_population_sum",
                  "funded_births", "unfunded_births", "self_replacements_eligible", "self_replacements_fallback",
                  "no_eligible_draws", "food_squared_sum", "gift_count", "gift_product_sum", *rung6b.COUNT_FIELDS):
        assert getattr(new, field) == getattr(old, field), field
    assert int(new.starved_by_strategy.sum()) == 0 and new.refill_births == 0


@pytest.mark.parametrize("arm", ("test", "shuffled"))
def test_margin_only_matches_rung8b_while_no_store_lies_in_the_margin(arm):
    cfg = rung8b.model_config(arm, 12904, steps=400, n_sites=200)
    old = OLD_CLASS[arm](cfg)
    new = NEW_CLASS[arm]({**cfg, "starvation_line": None, "eligibility_margin": 25.0})
    old.store[:] = new.store[:] = 400.0
    old.newborn_store = new.newborn_store = 400.0  # keeps newborns out of [kappa, kappa + m) in both models
    in_margin = []
    original = old._apply_moran_replacement

    def spy(fitness):
        in_margin.append(bool(np.any((old.store >= KAPPA) & (old.store < KAPPA + 25.0))))
        original(fitness)

    old._apply_moran_replacement = spy
    compared = 0
    for _ in range(400):
        old.step()
        new.step()
        if in_margin[-1]:
            break
        assert np.array_equal(new.store, old.store) and np.array_equal(new.strategy, old.strategy)
        assert new.rng.bit_generator.state == old.rng.bit_generator.state
        compared += 1
    assert compared >= 20


# --- scripted starvation ------------------------------------------------------------------------------------


def _prepared(arm="test", n=20):
    m = small_model(arm, n=n, seed=12910)
    m.step()  # memories and pairs exist
    m.store[:] = 60.0  # nobody starving, nobody eligible (bar 125)
    return m


@pytest.mark.parametrize("arm", ("test", "shuffled"))
def test_refills_follow_index_order_recompute_eligibility_and_fall_back_to_survivors(arm):
    m = _prepared(arm)
    partner_of_3 = int(m.previous_partner[3])
    m.store[[3, 7, 12]] = [10.0, 20.0, 5.0]  # starving
    m.store[15] = 230.0  # the only eligible parent: pays twice (230 -> 130 -> 30)
    m.strategy[[3, 7, 12]] = [STRATEGY_IDS["ALLD"], STRATEGY_IDS["TFT"], STRATEGY_IDS["GTFT"]]
    m.strategy[15] = STRATEGY_IDS["WSLS"]
    m.latest_payoff[:] = 0.0
    m.latest_payoff[7] = -0.5
    m.gave_this_step[:] = False
    m.gave_this_step[[7, 12]] = True
    m.age[[3, 7, 12]] = [10, 500, 229]
    m.lineage[15] = 99
    m.cfg["mutation_rate"] = 0.0
    order, softmax_inputs = [], []
    reset = m._reset_death_site_memory
    m._reset_death_site_memory = lambda site: (order.append(site), reset(site))
    soft = m._global_softmax_probabilities
    m._global_softmax_probabilities = lambda w: (softmax_inputs.append(np.array(w)), soft(w))[1]
    usual = []
    m._usual_replacement = lambda fitness: usual.append((fitness.copy(), m.store.copy()))
    m._apply_moran_replacement(m.leak * m.store)
    assert order == [3, 7, 12]
    assert m.refills_funded == 2 and m.refills_unfunded == 1 and m.refill_births == 3
    # First two refills: only site 15 eligible; its weight is recomputed after paying (2.3 then 1.3).
    assert [len(x) for x in softmax_inputs[:2]] == [1, 1]
    assert softmax_inputs[0][0] == pytest.approx(2.3) and softmax_inputs[1][0] == pytest.approx(1.3)
    # Third refill: nobody eligible; fallback over everyone with S >= 25: 16 at 60, site 15 at 30, two newborns.
    assert len(softmax_inputs[2]) == 19
    assert m.store[15] == pytest.approx(30.0)
    assert m.refills_by_parent_strategy[STRATEGY_IDS["WSLS"]] >= 2
    assert np.all(m.age[[3, 7, 12]] == 0) and m.store[3] == m.store[7] == KAPPA
    assert m.lineage[3] == m.lineage[7] == 99
    assert m.strategy[3] == m.strategy[7] == STRATEGY_IDS["WSLS"]
    for site in (3, 7, 12):
        assert not m.remembered[site].any() and not m.remembered[:, site].any() and m.memory[site] == []
        assert m.previous_partner[site] == -1 and not np.any(m.previous_partner == site)
        assert np.all(m.own_view[site] == COOPERATE) and np.all(m.own_view[:, site] == COOPERATE)
        assert np.all(m.partner_view[site] == COOPERATE) and np.all(m.partner_view[:, site] == COOPERATE)
        assert np.all(m.last_met[site] == -1) and np.all(m.last_met[:, site] == -1)
        assert all(site not in mem for mem in m.memory)
    assert partner_of_3 == -1 or m.previous_partner[partner_of_3] != 3
    assert m.starved_by_strategy.tolist() == [0, 1, 1, 1, 0]
    assert (m.starved_negative_balance, m.starved_gave, m.starved_age_sum, m.starved_young) == (1, 2, 739, 2)
    assert m.starvation_steps == 1 and m.last_step_starvations == 3
    # The usual draw follows, with weights from the stores after the refills.
    assert len(usual) == 1 and np.allclose(usual[0][0], m.leak * usual[0][1])


def test_starvation_is_decided_after_the_store_update_and_the_history_entry():
    m = _prepared()
    m.store[:] = 300.0
    m.store[4] = 25.2  # after the update (0.99 x 25.2 + food + gifts) it may fall below 25 only without food
    seen = []
    original = m._starve
    m._starve = lambda: (seen.append((m.store[4], len(m.history))), original())
    n_history = len(m.history)
    m.step()
    assert seen and seen[0][1] == n_history + 1  # the history entry is appended before starvation
    assert seen[0][0] != 25.2  # the store was updated first


def test_the_death_set_uses_the_updated_store_and_keeps_s_equal_to_sigma():
    m = _prepared()
    m.strategy[:] = STRATEGY_IDS["ALLD"]  # no gifts: the update is 0.99 S + food
    m.store[:] = 300.0
    m.store[[2, 4, 6, 8]] = [30.0, 25.25, 20.0, 0.0]
    food = np.zeros(m.n_sites)
    food[6], food[8] = 20.0, 25.0  # 6 crosses upwards (39.8); 8 lands exactly on the line (25.0)
    m._draw_food = lambda: food.copy()
    died = []
    original = m._starve
    m._starve = lambda: (died.append(np.flatnonzero(m.store < SIGMA).tolist()), original())
    m.step()
    assert died == [[4]]  # 2: 29.7 survives; 4: 24.9975 starves; 6 and 8 survive
    assert m.starved_by_strategy.sum() == 1


def test_young_population_share_is_sampled_after_the_refills():
    m = _prepared()
    m.age[:] = 1000
    m.store[:] = 300.0
    m.store[5] = 5.0
    m.strategy[:] = STRATEGY_IDS["ALLD"]
    m._draw_food = lambda: np.zeros(m.n_sites)
    m.cfg["mutation_rate"] = 0.0
    before = m.young_population_sum
    m.step()
    assert m.refill_births == 1
    assert m.young_population_sum - before == pytest.approx(1 / m.n_sites)


class _ScriptedRng:
    """Records the main-stream calls and answers from a script."""

    def __init__(self, script):
        self.script, self.calls = list(script), []

    def choice(self, n, p):
        self.calls.append("choice")
        return self.script.pop(0)

    def random(self):
        self.calls.append("random")
        return self.script.pop(0)

    def integers(self, low, high=None):
        self.calls.append(f"integers({low},{high})")
        return self.script.pop(0)


def test_main_stream_order_refill_then_usual_and_a_usual_death_on_a_refilled_newborn():
    m = _prepared()
    m.store[:] = 60.0
    m.store[4] = 5.0
    m.store[10] = 400.0
    m.strategy[10] = STRATEGY_IDS["TFT"]
    # refill: choice -> 10, random 0.0 (mutates), offset 1; usual: choice -> 10, death -> 4, random 0.99 (no mutation)
    m.rng = _ScriptedRng([10, 0.0, 1, 10, 4, 0.99])
    m._apply_moran_replacement(m.leak * m.store)
    assert m.rng.calls == ["choice", "random", "integers(1,5)", "choice", "integers(0,20)", "random"]
    assert (m.refill_mutations, m.usual_mutations) == (1, 0)
    assert m.strategy[4] == STRATEGY_IDS["TFT"] and m.store[4] == KAPPA and m.funded_births == 1
    assert m.store[10] == pytest.approx(200.0)  # paid for both births


def test_the_frozen_values_are_literals():
    import inspect
    source = inspect.getsource(rung9a)
    assert '"starvation_line": 25.0,' in source and '"eligibility_margin": 25.0,' in source
    assert rung9a.FROZEN["test"]["starvation_line"] == 25.0 and rung9a.REGISTERED["test"]["eligibility_margin"] == 25.0


def test_the_run_stops_when_nobody_can_refill():
    m = _prepared()
    m.store[:] = 10.0
    with pytest.raises(RuntimeError, match="no verdict"):
        m._apply_moran_replacement(m.leak * m.store)


def test_a_newborn_from_a_refill_can_be_a_fallback_parent():
    m = _prepared(n=20)
    m.store[:] = 10.0  # everyone below the line except site 19
    m.store[19] = 26.0
    m.cfg["mutation_rate"] = 0.0
    m._usual_replacement = lambda fitness: None
    m._apply_moran_replacement(m.leak * m.store)
    assert m.refills_unfunded == 19 and m.refills_funded == 0


def test_margin_bars_parents_below_kappa_plus_m_in_the_usual_draw():
    m = _prepared()
    m.store[:] = 60.0
    m.store[5] = 124.9
    m.store[6] = 125.0
    m.cfg["mutation_rate"] = 0.0
    before = m.barred_draws.sum()
    counts = (m.funded_births, m.self_replacements_eligible, m.no_eligible_draws)
    m._apply_moran_replacement(m.leak * m.store)
    assert m.barred_draws.sum() - before == 19 and m.last_parent == 6
    assert m.no_eligible_draws == counts[2]
    assert (m.funded_births - counts[0]) + (m.self_replacements_eligible - counts[1]) == 1


def test_mutations_are_counted_in_both_draws():
    m = _prepared()
    m.store[2] = 5.0
    m.store[9] = 400.0
    m.cfg["mutation_rate"] = 1.0
    m._apply_moran_replacement(m.leak * m.store)
    assert (m.refill_mutations, m.usual_mutations) == (1, 1)


def test_gave_this_step_marks_executed_gives_only_and_resets_each_step():
    m = small_model()
    m._after_turn([(1, 2, COOPERATE), (3, 4, DEFECT)])
    assert m.gave_this_step[1] and not m.gave_this_step[3] and not m.gave_this_step[2]
    m.strategy[:] = STRATEGY_IDS["ALLD"]  # nobody gives in the next step's turns
    m.gave_this_step[:] = True
    m._play_pair_games()
    assert not m.gave_this_step.any()


@pytest.mark.parametrize("overrides", [
    {"starvation_line": 0.0}, {"starvation_line": 100.0}, {"starvation_line": -5.0}, {"starvation_line": math.nan},
    {"starvation_line": True}, {"starvation_line": 25.0, "eligibility_margin": 0.0},
    {"starvation_line": None, "eligibility_margin": -1.0}, {"starvation_line": None, "eligibility_margin": math.inf},
    {"starvation_line": None, "eligibility_margin": True},
])
def test_invalid_settings_are_refused(overrides):
    with pytest.raises(ValueError):
        small_model(**overrides)


def test_birth_cost_zero_is_refused():
    with pytest.raises(ValueError):
        small_model(birth_cost=0.0, starvation_line=None, eligibility_margin=0.0)


# --- runs ----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("arm", rung9a.ARMS)
def test_short_runs_produce_valid_starvation_fields(arm):
    row = rung9a.run_arm(arm, 12920, steps=1000, n_sites=200)
    rung9a.validate_starvation(row, arm, 1000)
    rung8b.validate_gift_stores(row, arm)
    if arm.startswith("margin_only"):
        assert row["starved_total"] == 0 and row["starvation_line"] is None
    assert row["realized_turnovers"] == pytest.approx((1000 + row["starved_total"]) / 200)


def test_short_run_at_n2000_is_deterministic():
    a = rung9a.run_arm("shuffled", 12921, steps=60)
    b = rung9a.run_arm("shuffled", 12921, steps=60)
    assert {k: v for k, v in a.items()} == {k: v for k, v in b.items()}


# --- production path ---------------------------------------------------------------------------------------------


def _instrumented(name, calls):
    base = t8b._instrumented(name, calls)

    def __init__(self, cfg):
        base.__init__(self, cfg)
        self.starved_by_strategy = np.zeros(5, dtype=np.int64)
        self.refills_by_parent_strategy = np.zeros(5, dtype=np.int64)
        self.starved_negative_balance = self.starved_gave = self.starved_age_sum = self.starved_young = 0
        self.starvation_steps = self.last_step_starvations = 0
        self.refills_funded = self.refills_unfunded = self.refill_births = self.refill_mutations = 0
        self.usual_mutations = 0

    def step(self):
        base.step(self)
        self.usual_mutations += int(self.steps % 100 == 0)
        if self.cfg["starvation_line"] is not None and self.steps % 1000 == 0:
            self.starved_by_strategy[STRATEGY_IDS["ALLD"]] += 1
            self.refills_by_parent_strategy[STRATEGY_IDS["GTFT"]] += 1
            self.starvation_steps += 1
            self.refills_funded += 1
            self.refill_births += 1
            self.starved_age_sum += 300
        self.last_step_starvations = 0
        if self.steps == int(self.cfg["simulation_steps"]):
            calls[-1] = calls[-1] + (self.cfg["starvation_line"], self.cfg["eligibility_margin"])

    return type(name, (base,), {"__init__": __init__, "step": step})


def test_production_path_dispatches_arms_keys_and_metadata(monkeypatch, tmp_path):
    calls, checks = [], []
    stubs = {arm: _instrumented(rung9a.REGISTERED_CLASS[arm], calls) for arm in rung9a.ARMS}
    monkeypatch.setattr(rung9a, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung9a, "check_setup", lambda: checks.append(len(calls)))
    met, counts, rows = rung9a.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert checks == [0]
    assert met is False and counts == {a: 100 for a in rung9a.ARMS}
    assert len(calls) == 600
    assert sorted((c[-2], c[-1]) for c in calls if c[-2] is None) == [(None, 25.0)] * 200
    assert sum(c[-2] == 25.0 for c in calls) == 400
    for r in rows:
        assert r["config_fingerprint"] == rung9a.REGISTERED[r["arm"]]["config_fingerprint"]
        assert r["starved_total"] == (0 if r["arm"].startswith("margin_only") else 50)
    csv_lines = (tmp_path / "rung9a_replicates.csv").read_text().splitlines()
    assert len(csv_lines) == 601 and csv_lines[1].startswith("abc123,test,1200")
    header = csv_lines[0].split(",")
    assert "starvation_line" in header and "refills_unfunded" in header and "gift_store_histogram" not in header
    assert len((tmp_path / "rung9a_row_log.jsonl").read_text().splitlines()) == 600


def test_an_invalid_set_writes_no_output(monkeypatch, tmp_path):
    calls = []
    stubs = {arm: _instrumented(rung9a.REGISTERED_CLASS[arm], calls) for arm in rung9a.ARMS}
    monkeypatch.setattr(rung9a, "ARM_CLASS", stubs)
    monkeypatch.setattr(rung9a, "check_setup", lambda: None)
    monkeypatch.setattr(rung9a, "registered_tasks", lambda: [("test", 1200)])
    with pytest.raises(RuntimeError, match="missing"):
        rung9a.run_all(lambda f, tasks: map(f, tasks), "abc123", tmp_path)
    assert not (tmp_path / "rung9a_replicates.csv").exists()
    assert not (tmp_path / "rung9a_row_log.jsonl").exists()


# --- validation ---------------------------------------------------------------------------------------------------


def _starvation_fields(r):
    margin = r["starvation_line"] is None
    per = 0 if margin else 100
    out = {f"starved_{n}": per for n in STRATEGY_NAMES}
    total = 5 * per
    out.update({
        "starved_total": total, "starved_negative_balance": 0 if margin else 200, "starved_gave": 0 if margin else 300,
        "starvation_steps": 0 if margin else 400, "final_step_starvations": 0 if margin else 1,
        "starved_mean_age": "" if margin else 300.0, "starved_young_share": "" if margin else 0.4,
        "starvation_death_share": total / (50_000 + total), "realized_turnovers": (50_000 + total) / 2000,
        "refills_funded": 0 if margin else 450, "refills_unfunded": 0 if margin else 50, "refill_births": total,
        "refill_mutations": 0 if margin else 5, "usual_mutations": 500,
        **{f"refills_parent_{n}": per for n in STRATEGY_NAMES},
    })
    for n in STRATEGY_NAMES:
        k = r[f"individual_steps_{n}"]
        out[f"starved_per_individual_step_{n}"] = out[f"starved_{n}"] / k * 2000 if k else ""
    return out


def _rows(test_ok, shuffled_ok):
    base = t8b._rows(test_ok, shuffled_ok)
    rows = []
    for r in base:
        r = {**r, "seed": r["seed"] + 100}
        rows.append(r)
        if r["arm"] in ("test", "shuffled"):
            rows.append({**r, "arm": f"margin_only_{r['arm']}", "final_threshold_success": r["final_threshold_success"]})
    for r in rows:
        if r["arm"] == "margin_only_shuffled":
            r["model_class"] = "x"  # replaced below
        r.update(rung9a.REGISTERED[r["arm"]])
        r.update(_starvation_fields(r))
    rows.sort(key=lambda r: (rung9a.ARMS.index(r["arm"]), r["seed"]))
    return rows


def _index(rows, arm, k=3):
    return [i for i, r in enumerate(rows) if r["arm"] == arm][k]


def test_verdict_boundaries_ignore_the_reported_arms():
    met, counts = rung9a.verdict(_rows(80, 20))
    assert met is True and (counts["test"], counts["shuffled"]) == (80, 20)
    assert rung9a.verdict(_rows(79, 20))[0] is False
    assert rung9a.verdict(_rows(80, 21))[0] is False


def _set(arm, **kw):
    def mutate(rows):
        rows[_index(rows, arm)].update(kw)
    return mutate


def _shift(arm, field, delta):
    def mutate(rows):
        r = rows[_index(rows, arm)]
        r[field] = r[field] + delta
    return mutate


@pytest.mark.parametrize("mutate", [
    _set("test", starvation_line=None),
    _set("test", starvation_line=25),
    _set("margin_only_test", starvation_line=25.0),
    _set("test", eligibility_margin=0.0),
    _set("margin_only_shuffled", model_class="StarvationLumpyFoodFailedHelpAsyncModel"),
    _set("test", config_fingerprint=rung8b.REGISTERED["test"]["config_fingerprint"]),
    lambda rows: rows[_index(rows, "test")].pop("refills_unfunded"),
    _shift("test", "starved_ALLC", 1),
    _shift("test", "refills_funded", 1),
    _shift("test", "refill_births", -1),
    _shift("test", "refills_parent_TFT", 1),
    _set("test", starvation_steps=50_001),
    _set("test", starvation_steps=0),
    _set("test", final_step_starvations=501),
    _set("test", starved_gave=501),
    _set("test", refill_mutations=501),
    _set("test", usual_mutations=50_001),
    _set("test", starved_mean_age=""),
    _set("test", starved_young_share=1.5),
    _set("test", starvation_death_share=0.5),
    _set("test", realized_turnovers=25.0),
    _set("test", starved_per_individual_step_ALLC=0.0),
    _set("test", starved_total=500.0),
    _set("margin_only_test", starved_mean_age=300.0),
    _set("margin_only_test", **{"starved_ALLD": 1, "starved_total": 1, "refills_funded": 1, "refill_births": 1,
                                "refills_parent_ALLD": 1, "starvation_steps": 1}),
    _set("test", final_step_starvations=-1),
])
def test_invalid_rows_give_no_verdict(mutate):
    rows = _rows(80, 20)
    mutate(rows)
    with pytest.raises((RuntimeError, KeyError)):
        rung9a.verdict(rows)


def test_the_two_relaxed_checks():
    rows = _rows(80, 20)
    r = rows[_index(rows, "test")]
    # Present draws per strategy may now differ from individual-steps (totals still equal).
    r["present_draws_ALLC"] += 2000
    r["present_draws_ALLD"] -= 2000
    for name in ("ALLC", "ALLD"):
        r[f"barred_share_{name}"] = r[f"barred_draws_{name}"] / r[f"present_draws_{name}"]
    # End counts may differ by up to 2 x (1 + final-step starvations) = 4.
    names = [n for n in STRATEGY_NAMES if r[f"end_store_{n}_count"] >= 2]
    r[f"end_store_{names[0]}_count"] -= 2
    r[f"end_store_{names[1]}_count"] += 2
    assert rung9a.verdict(rows)[0] is True
    r[f"end_store_{names[0]}_count"] -= 1
    r[f"end_store_{names[1]}_count"] += 1
    with pytest.raises(RuntimeError, match="final step"):
        rung9a.verdict(rows)
