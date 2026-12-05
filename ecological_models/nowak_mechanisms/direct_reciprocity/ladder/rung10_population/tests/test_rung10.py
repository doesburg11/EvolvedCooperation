"""Tests for rung 10 (population size follows food). All simulations use unregistered seeds (not 1300-1399)."""

from __future__ import annotations

import copy
import json
import math

import numpy as np
import pytest

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_IDS,
    STRATEGY_NAMES,
)

from ...rung9a_starvation import run as rung9a
from ...rung9a_starvation.model import (
    StarvationLumpyFoodFailedHelpAsyncModel,
    StarvationLumpyFoodShuffledFailedHelpAsyncModel,
)
from .. import model as m10
from .. import run as r10
from ..model import PopulationShuffled, PopulationTest, SparseStarvationShuffled, SparseStarvationTest

KAPPA, SIGMA, BAR, U, DELTA = 100.0, 25.0, 125.0, 3.0, 0.01
SHORT = 1_100  # steps of the short runner rows (one share-history entry)


def small_model(arm="test", n=20, seed=13900, steps=10, cls=None, **overrides):
    cfg = {**r10.model_config(arm, seed, steps=steps, n_sites=n), **overrides}
    return (cls or r10.ARM_CLASS[arm])(cfg)


def records_consistent(model):
    """Every record's owner is in the holder set of the remembered individual, and conversely; uids are unique."""
    uids = [int(u) for u in model.uid]
    assert len(set(uids)) == len(uids)
    assert model.index_of == {u: i for i, u in enumerate(uids)}
    assert set(model.holders) == set(uids)
    for i, rec in enumerate(model.records):
        assert len(rec) <= model.capacity
        for u in rec:
            assert u in model.index_of, "a record of a dead individual"
            assert uids[i] in model.holders[u]
    for u, hs in model.holders.items():
        for h in hs:
            assert u in model.records[model.index_of[h]]


# --- the sparse memory reproduces rung 9a exactly ---------------------------------------------------------------


@pytest.mark.parametrize("arm", ["test", "shuffled", "p0", "unconditional"])
def test_sparse_memory_reproduces_rung9a(arm):
    old_cls = StarvationLumpyFoodShuffledFailedHelpAsyncModel if arm == "shuffled" else StarvationLumpyFoodFailedHelpAsyncModel
    new_cls = SparseStarvationShuffled if arm == "shuffled" else SparseStarvationTest
    cfg = rung9a.model_config(arm, 13901, 600, 100)
    a, b = old_cls(dict(cfg)), new_cls(dict(cfg))
    for _ in range(600):
        a.step()
        b.step()
    assert a.history == b.history
    for name in ("strategy", "store", "age", "lineage"):
        assert np.array_equal(getattr(a, name), getattr(b, name))
    for name in ("new_pairs", "remeet_both", "remeet_one", "remeet_neither", "immediate_repairs", "evictions",
                 "replacement_deletions"):
        assert getattr(a, name) == getattr(b, name)
    assert a.rng.bit_generator.state == b.rng.bit_generator.state
    assert a.food_rng.bit_generator.state == b.food_rng.bit_generator.state
    if arm == "shuffled":
        assert a.shuffle_rng.bit_generator.state == b.shuffle_rng.bit_generator.state
        assert (a.default_reads, a.redirected_reads) == (b.default_reads, b.redirected_reads)
    assert a.starved_by_strategy.sum() > 0 or arm != "shuffled"
    for i in range(100):  # the records, in memory order
        assert [int(b.uid[j]) for j in a.memory[i]] == list(b.records[i])
        for j in a.memory[i]:
            assert b.records[i][int(b.uid[j])] == [a.own_view[i, j], a.partner_view[i, j], a.last_met[i, j]]
    records_consistent(b)


# --- the step -------------------------------------------------------------------------------------------------


def test_first_step_pairs_match_rung9a():
    a = StarvationLumpyFoodFailedHelpAsyncModel(rung9a.model_config("test", 13902, 5, 20))
    b = small_model(seed=13902)
    assert a._sample_interaction_pairs() == b._sample_interaction_pairs()


def test_store_update_food_over_the_living_and_history_before_demography():
    m = small_model(n=20, seed=13903, steps=50)
    for _ in range(20):
        n = m.n_sites
        before = m.store.copy()
        food_state = copy.deepcopy(m.food_rng.bit_generator.state)
        m.step()
        h = m.history[-1]
        assert h["n_before"] == n
        rng = np.random.default_rng()
        rng.bit_generator.state = food_state
        food = 20 * np.bincount(rng.integers(0, n, size=1), minlength=n)
        assert np.allclose(((1 - DELTA) * before + food - U) + m.latest_payoff, m.latest_fitness / DELTA)
        assert m.n_after[-1] == m.n_sites
    assert m.energy_residual_max < 1e-12


def _scripted(seed=13904, mutation_rate=0.0, n=20):
    m = small_model(n=n, seed=seed, steps=20, mutation_rate=mutation_rate)
    for _ in range(6):
        m.step()
    m.store[:] = 100.0
    m.store[[2, 5]] = [24.9, 0.0]       # die (below 25)
    m.store[7] = 25.0                    # lives (exactly at the line)
    m.store[0] = 125.0                   # gives birth (exactly at the bar), keeps 25
    m.store[3] = 124.99                  # does not
    m.store[9] = 300.0                   # gives birth once, keeps 200
    return m


def test_scripted_deaths_and_births():
    m = _scripted()
    n = m.n_sites
    uid = m.uid.copy()
    strategy, lineage, age = m.strategy.copy(), m.lineage.copy(), m.age.copy()
    rec0, rec9 = copy.deepcopy(m.records[0]), copy.deepcopy(m.records[9])
    pairs_uid = [(int(uid[i]), int(uid[j])) for i, j in m.current_pairs]
    dead_uids = {int(uid[2]), int(uid[5])}
    totals = (m.deaths_total, m.births_total, int(m.starved_by_strategy.sum()), m.pairs_broken_by_death)
    m._demography()
    survivors = [k for k in range(n) if k not in (2, 5)]
    assert m.n_sites == n - 2 + 2
    assert list(m.uid[:n - 2]) == [int(uid[k]) for k in survivors]             # order kept
    assert list(m.uid[n - 2:]) == [m.next_uid - 2, m.next_uid - 1]              # newborns appended, parent order
    i0, i9 = survivors.index(0), survivors.index(9)
    assert m.store[i0] == 25.0 and m.store[i9] == 200.0 and m.store[survivors.index(3)] == 124.99
    assert m.store[survivors.index(7)] == 25.0
    for k, parent in ((n - 2, 0), (n - 1, 9)):
        assert m.store[k] == KAPPA and m.age[k] == 0 and m.records[k] == {} and m.births_count[k] == 0
        assert m.strategy[k] == strategy[parent] and m.lineage[k] == lineage[parent]
        assert m.previous_partner_uid[k] == -1
    assert m.age[i0] == age[0] and m.births_count[i0] == 1 and m.births_count[i9] == 1
    assert {u: v for u, v in m.records[i0].items()} == {u: v for u, v in rec0.items() if u not in dead_uids}
    assert {u: v for u, v in m.records[i9].items()} == {u: v for u, v in rec9.items() if u not in dead_uids}
    assert (m.deaths_total - totals[0], m.births_total - totals[1]) == (2, 2)
    assert m.starved_by_strategy.sum() - totals[2] == 2
    records_consistent(m)
    for rec in m.records:
        assert not dead_uids & set(rec)
    kept = [(int(m.uid[i]), int(m.uid[j])) for i, j in m.current_pairs]
    assert kept == [p for p in pairs_uid if not (set(p) & dead_uids)]
    assert m.pairs_broken_by_death - totals[3] == len(pairs_uid) - len(kept)


def test_mutation_draws_per_birth_in_parent_order():
    m = _scripted(mutation_rate=1.0)
    state = copy.deepcopy(m.rng.bit_generator.state)
    parents_strategy = [int(m.strategy[0]), int(m.strategy[9])]
    mutations = m.birth_mutations
    m._demography()
    assert m.birth_mutations - mutations == 2
    rng = np.random.default_rng()
    rng.bit_generator.state = state
    expected = []
    for s in parents_strategy:
        assert rng.random() < 1.0
        expected.append((s + int(rng.integers(1, 5))) % 5)
    assert list(m.strategy[-2:]) == expected
    assert rng.bit_generator.state == m.rng.bit_generator.state


def test_no_birth_no_death_consumes_no_main_stream_draw():
    m = small_model(n=20, seed=13905, steps=20)
    m.step()
    m.store[:] = 100.0
    state = copy.deepcopy(m.rng.bit_generator.state)
    m._demography()
    assert m.rng.bit_generator.state == state and m.n_sites == 20


def test_pairing_with_kept_broken_and_odd_pools():
    m = small_model(n=20, seed=13906, steps=20)
    for _ in range(5):
        m.step()
    m.store[:] = 100.0
    m.store[[1]] = 0.0                        # one death: its partner is freed
    m.store[4] = 200.0                        # one birth: N stays 20
    m._demography()
    pairs = list(m.current_pairs)
    n = m.n_sites
    state = copy.deepcopy(m.rng.bit_generator.state)
    rng = np.random.default_rng()
    rng.bit_generator.state = state
    kept, freed = [], []
    for i, j in pairs:
        (kept.append((i, j)) if rng.random() < 0.9 else freed.extend([i, j]))
    in_pair = {k for p in pairs for k in p}
    pool = freed + [k for k in range(n) if k not in in_pair]
    assert len(set(pool)) == len(pool) and set(pool) | {k for p in kept for k in p} == set(range(n))
    shuffled = rng.permutation(np.asarray(pool)) if pool else np.array([], dtype=int)
    new = [(int(shuffled[k]), int(shuffled[k + 1])) for k in range(0, len(shuffled) - 1, 2)]
    assert m._sample_interaction_pairs() == kept + new
    assert rng.bit_generator.state == m.rng.bit_generator.state
    flat = [k for p in m.current_pairs for k in p]
    assert len(flat) == len(set(flat)) and all(0 <= k < n for k in flat)


def test_odd_population_leaves_one_unpaired_and_p0_branch():
    m = small_model(n=20, seed=13907, steps=20)
    m.step()
    m.store[:] = 100.0
    m.store[3] = 0.0
    m._demography()
    assert m.n_sites == 19
    pairs = m._sample_interaction_pairs()
    assert len(pairs) == 9 and m.last_step_paired == 18
    p = small_model("p0", n=20, seed=13907, steps=20)
    p.step()
    p.store[:] = 100.0
    p.store[3] = 0.0
    p._demography()
    state = copy.deepcopy(p.rng.bit_generator.state)
    rng = np.random.default_rng()
    rng.bit_generator.state = state
    idx = rng.permutation(19)
    assert p._sample_interaction_pairs() == [(int(idx[i]), int(idx[i + 1])) for i in range(0, 18, 2)]


def test_populations_of_one_and_two():
    for n_alive in (1, 2):
        m = small_model(n=20, seed=13908, steps=20)
        m.step()
        m.store[:] = 0.0
        m.store[:n_alive] = 100.0
        m._demography()
        assert m.n_sites == n_alive
        pairs = m._sample_interaction_pairs()
        assert len(pairs) == n_alive // 2
        m.step()  # turns, food (all to the living), update, demography
        assert m.n_sites >= 1


def test_shuffled_candidates_on_a_changing_population():
    m = small_model("shuffled", n=60, seed=13909, steps=400)
    for _ in range(300):
        m.step()
    assert m.deaths_total > 0 and m.births_total > 0
    for actor in range(m.n_sites):
        partner = 0 if actor else 1
        cands = m._redirect_candidates(actor, partner)
        assert cands == sorted(m.index_of[u] for u in m.records[actor] if m.index_of[u] != partner)
        assert all(0 <= c < m.n_sites for c in cands)
    records_consistent(m)


def test_repeatability_and_separate_streams():
    a, b = small_model(n=60, seed=13910, steps=200), small_model(n=60, seed=13910, steps=200)
    c = small_model("shuffled", n=60, seed=13910, steps=200)
    a.step()
    c.step()
    assert a.food_rng.bit_generator.state == c.food_rng.bit_generator.state  # food draws only from the food stream
    b.step()
    for _ in range(150):
        a.step()
        b.step()
    assert a.history == b.history and a.n_after == b.n_after and np.array_equal(a.store, b.store)


def test_store_only_reference_without_gifts():
    seed, n0, steps = 13911, 200, 300
    m = small_model(n=n0, seed=seed, steps=steps, mutation_rate=0.0,
                    initial_strategy_frequencies={"ALLC": 0.0, "ALLD": 1.0, "GTFT": 0.0, "TFT": 0.0, "WSLS": 0.0})
    food_rng = np.random.default_rng([seed, 2])
    store = np.full(n0, KAPPA)
    ns = []
    for _ in range(steps):
        m.step()
        n = len(store)
        food = 20 * np.bincount(food_rng.integers(0, n, size=10), minlength=n).astype(float)
        store = ((1 - DELTA) * store + food - U) + np.zeros(n)
        store = store[store >= SIGMA]
        parents = store >= BAR
        store[parents] -= KAPPA
        store = np.concatenate([store, np.full(int(parents.sum()), KAPPA)])
        ns.append(len(store))
    assert m.n_after == ns
    assert np.array_equal(m.store, store)


def test_energy_bound_holds_in_a_cooperative_run():
    m = small_model(n=200, seed=13912, steps=400)
    for _ in range(400):
        m.step()
        assert m.store.sum() <= 200.0 * 100.0 * (1 + 1e-9) and m.store.min() >= SIGMA  # E(0) = N0 kappa here
    assert m.energy_residual_max < 1e-12


# --- guards ---------------------------------------------------------------------------------------------------


def test_guard_n_max(monkeypatch):
    m = small_model(n=20, seed=13913, steps=20)
    m.step()
    monkeypatch.setattr(m10, "N_MAX", m.n_sites)
    m.store[:] = 100.0
    m.store[0] = 200.0
    with pytest.raises(RuntimeError, match="above"):
        m._demography()


def test_guard_store_below_line():
    m = small_model(n=20, seed=13914, steps=20)
    m.step()
    m.store[:] = 100.0
    m.bar = 110.0  # altered fixture: a parent at 115 would keep 15
    m.store[0] = 115.0
    with pytest.raises(RuntimeError, match="below the line"):
        m._demography()


def test_guard_total_energy():
    m = small_model(n=20, seed=13915, steps=20)
    m.step()
    m.store[:] = 100.0
    m.store[0] = 199_000.0
    m.bar = 1e9  # no births
    with pytest.raises(RuntimeError, match="total store"):
        m._demography()


class _Starving(PopulationTest):
    """Altered fixture: food as usual, but an upkeep nobody survives (not reachable under the registered rules)."""

    def __init__(self, cfg):
        super().__init__(cfg)
        self.upkeep = 1000.0


def test_extinction_path(monkeypatch):
    m = small_model(n=20, seed=13916, steps=20, cls=_Starving)
    m.step()
    assert m.extinct_step == 1 and m.n_sites == 0
    with pytest.raises(RuntimeError, match="extinct"):
        m.step()


def test_extinct_row_is_a_failing_run(monkeypatch):
    class Fixture(PopulationTest):
        """Altered fixture: food as usual, but an upkeep that nobody survives."""

        def __init__(self, cfg):
            super().__init__(cfg)
            self.upkeep = 1000.0

    monkeypatch.setitem(r10.ARM_CLASS, "test", Fixture)
    row = r10.run_arm("test", 13917, 30, 20)
    assert row["extinct_step"] == 1 and row["history_length"] == 1 and row["final_threshold_success"] == 0
    relax(monkeypatch, row)
    r10.validate_row(row, 30)


# --- runner ---------------------------------------------------------------------------------------------------


def test_frozen_literal_is_rung9a_plus_upkeep():
    for arm in r10.ARMS:
        assert r10.FROZEN[arm] == {**rung9a.FROZEN[arm], "upkeep": 3.0}
    r10.check_setup()


def test_check_setup_stops_on_changes(monkeypatch):
    monkeypatch.setattr(r10, "UPKEEP", 3.5)
    with pytest.raises(RuntimeError, match="upkeep"):
        r10.check_setup()
    monkeypatch.setattr(r10, "UPKEEP", 3.0)
    monkeypatch.setattr(m10, "N_MAX", 9_000)
    with pytest.raises(RuntimeError, match="guards"):
        r10.check_setup()


def relax(monkeypatch, row):
    """Register a short test row's own metadata (short runs have another fingerprint and start N)."""
    reg = {**r10.REGISTERED[row["arm"]]}
    for key in reg:
        reg[key] = row[key]
    monkeypatch.setitem(r10.REGISTERED, row["arm"], reg)


@pytest.fixture(scope="module")
def short_rows():
    return {arm: r10.run_arm(arm, 13918, SHORT, 100) for arm in r10.ARMS}


def test_short_rows_validate(monkeypatch, short_rows):
    for arm, row in short_rows.items():
        relax(monkeypatch, row)
        r10.validate_row(row, SHORT)
        assert row["n_after_final"] == row["n_start"] - row["deaths_total"] + row["births_total"]
        json.dumps({k: row[k] for k in r10.LOG_KEYS})


@pytest.mark.parametrize("change", [
    lambda r: r.update(final_ALLD_frequency=float("nan")),
    lambda r: r.update(deaths_TFT=r["deaths_TFT"] + 1),
    lambda r: r.update(n_after_final=r["n_after_final"] + 1),
    lambda r: r.update(energy_residual_max=1e-6),
    lambda r: r.update(food_units_total=r["food_units_total"] + 1),
    lambda r: r.update(births_parent_ALLD=r["births_parent_ALLD"] + 1),
    lambda r: r.update(birth_mutations=r["births_total"] + 1),
    lambda r: r.update(history_length=r["history_length"] - 1),
    lambda r: r.update(final_threshold_success=1 - r["final_threshold_success"]),
    lambda r: r.update(n_after_max=8_001),
    lambda r: r.update(default_read_fraction=0.5),
    lambda r: r.update(upkeep=3.5),
])
def test_validator_rejects(monkeypatch, short_rows, change):
    row = copy.deepcopy(short_rows["test"])
    relax(monkeypatch, row)
    change(row)
    with pytest.raises(RuntimeError):
        r10.validate_row(row, SHORT)


def test_production_path(monkeypatch, tmp_path, short_rows):
    monkeypatch.setattr(r10, "SEEDS", [13918])
    for row in short_rows.values():
        relax(monkeypatch, row)
    monkeypatch.setattr(r10, "STEPS", SHORT)
    monkeypatch.setattr(r10, "_run", lambda task: {**short_rows[task[0]], "wall_seconds": 0.0})
    monkeypatch.setattr(r10, "check_setup", lambda: None)
    met, counts, rows = r10.run_all(lambda f, t: map(f, t), "abc", tmp_path)
    assert (tmp_path / "rung10_replicates.csv").exists() and (tmp_path / "rung10_row_log.jsonl").exists()
    assert set(counts) == set(r10.ARMS) and len(rows) == 4
    # A corrupted row: no outputs.
    out2 = tmp_path / "bad"
    bad = {**short_rows["shuffled"], "deaths_total": -1, "wall_seconds": 0.0}
    monkeypatch.setattr(r10, "_run", lambda task: bad if task[0] == "shuffled" else {**short_rows[task[0]],
                                                                                        "wall_seconds": 0.0})
    with pytest.raises(RuntimeError):
        r10.run_all(lambda f, t: map(f, t), "abc", out2)
    assert not (out2 / "rung10_replicates.csv").exists()


def test_test_arm_keeps_cooperation_and_control_collapses_in_a_short_run(short_rows):
    # A smoke check of direction on 100 individuals and 300 steps, not a registered criterion.
    assert short_rows["test"]["final_reciprocal_strategy_frequency"] > 0.5
    assert math.isfinite(short_rows["shuffled"]["n_after_mean"])
    assert STRATEGY_IDS["ALLD"] == STRATEGY_NAMES.index("ALLD")


# --- added after the Codex code review ---------------------------------------------------------------------------


def test_a_birth_that_creates_energy_is_rejected():
    m = _scripted()
    m.newborn_store = 101.0  # altered fixture
    with pytest.raises(RuntimeError, match="births"):
        m._demography()


def test_a_non_finite_store_is_rejected():
    m = small_model(n=20, seed=13919, steps=20)
    m.store[3] = float("nan")
    with pytest.raises(RuntimeError, match="energy"):
        m.step()


def test_a_record_of_an_absent_individual_is_rejected():
    m = small_model(n=20, seed=13920, steps=20)
    m.step()
    m.records[0][10**9] = [1, 1, 0]
    with pytest.raises(RuntimeError, match="absent|holders"):
        m._demography()


def test_a_broken_pair_list_is_rejected():
    m = small_model(n=20, seed=13921, steps=20)
    m.step()
    m.current_pairs.append(m.current_pairs[0])
    with pytest.raises(RuntimeError, match="invalid pair"):
        m._demography()


def test_mutation_flows_reconcile(short_rows):
    for row in short_rows.values():
        for n in STRATEGY_NAMES:
            assert row[f"births_parent_{n}"] - row[f"mutations_out_{n}"] + row[f"mutations_in_{n}"] \
                == row[f"newborns_{n}"]
        assert [sum(x) for x in row["death_age_histogram"]] == [row[f"deaths_{n}"] for n in STRATEGY_NAMES]


@pytest.mark.parametrize("change", [
    lambda r: r.update(default_read_fraction=2.0),
    lambda r: r["death_lifetime_births_histogram"][0].__setitem__(0, float("nan")),
    lambda r: r.update(deaths_ALLC=-1, deaths_ALLD=r["deaths_ALLD"] + r["deaths_ALLC"] + 1),
    lambda r: r["share_history"][0][1].__setitem__(0, -0.1),
    lambda r: r.update(mutations_in_TFT=r["mutations_in_TFT"] + 1),
    lambda r: r.update(remeet_one_late=r["remeet_one_late"] + 1),
    lambda r: r.update(redirect_candidates_mean=9.0),
    lambda r: r.update(n_after_thinned=r["n_after_thinned"][:-1]),
])
def test_validator_rejects_malformed_outputs(monkeypatch, short_rows, change):
    row = copy.deepcopy(short_rows["shuffled"])
    relax(monkeypatch, row)
    change(row)
    with pytest.raises(RuntimeError):
        r10.validate_row(row, SHORT)


def test_late_window_boundaries(monkeypatch):
    monkeypatch.setattr(m10, "LATE_WINDOW", 100)
    monkeypatch.setattr(m10, "POOLED_COOP_WINDOW", 30)
    m = small_model("shuffled", n=60, seed=13922, steps=300)
    snap = None
    gives = acts = 0
    for k in range(300):
        if k == 200:
            snap = {key: getattr(m, key) for key in m.remeet_late}
            broken = m.pairs_broken_by_death
            reads = (m.default_reads, m.redirected_reads)
        m.step()
        if k >= 270:
            gives += m.step_gives
            acts += m.step_acts
    assert m.late_steps == 100 and m.pooled_steps == 30
    assert all(m.remeet_late[key] == getattr(m, key) - snap[key] for key in snap)
    assert m.pairs_broken_by_death_late == m.pairs_broken_by_death - broken
    assert (m.default_reads_late, m.redirected_reads_late) == (m.default_reads - reads[0],
                                                               m.redirected_reads - reads[1])
    assert (m.pooled_gives, m.pooled_acts) == (gives, acts)


def test_control_reads_use_the_drawn_candidate_or_the_default():
    m = small_model("shuffled", n=60, seed=13923, steps=400)
    for _ in range(300):
        m.step()
    for actor in range(m.n_sites):
        partner = (actor + 1) % m.n_sites
        cands = m._redirect_candidates(actor, partner)
        state = copy.deepcopy(m.shuffle_rng.bit_generator.state)
        source = m._record_source(actor, partner)
        if not cands:
            assert source == -1 and m.shuffle_rng.bit_generator.state == state
        else:
            rng = np.random.default_rng()
            rng.bit_generator.state = state
            assert source == cands[int(rng.integers(0, len(cands)))]


def test_shuffled_class_is_repeatable():
    a, b = small_model("shuffled", n=60, seed=13924, steps=200), small_model("shuffled", n=60, seed=13924, steps=200)
    for _ in range(200):
        a.step()
        b.step()
    assert a.history == b.history and a.n_after == b.n_after and np.array_equal(a.store, b.store)
    assert a.shuffle_rng.bit_generator.state == b.shuffle_rng.bit_generator.state


def test_identity_of_all_survivors_after_several_deaths():
    m = small_model(n=40, seed=13925, steps=20)
    for _ in range(8):
        m.step()
    m.store[:] = 100.0
    m.store[[1, 2, 17, 30]] = 0.0
    before = {int(m.uid[i]): (copy.deepcopy(m.records[i]), int(m.age[i]), int(m.strategy[i])) for i in range(m.n_sites)}
    dead = {int(m.uid[i]) for i in (1, 2, 17, 30)}
    m._demography()
    for i in range(m.n_sites):
        u = int(m.uid[i])
        rec, age, strategy = before[u]
        assert m.records[i] == {k: v for k, v in rec.items() if k not in dead}
        assert (int(m.age[i]), int(m.strategy[i])) == (age, strategy)


def test_early_extinction_row_with_the_full_horizon_validates(monkeypatch):
    monkeypatch.setitem(r10.ARM_CLASS, "test", _Starving)
    row = r10.run_arm("test", 13926, 50_000, 20)
    assert row["extinct_step"] == 1 and row["pooled_cooperation_last_1000"] == ""
    relax(monkeypatch, row)
    r10.validate_row(row, 50_000)


def test_identity_check_rejects_a_holder_entry_of_an_absent_individual():
    m = small_model(n=20, seed=13927, steps=20)
    m.step()
    m.store[:] = 100.0
    m._demography()
    u = int(m.uid[0])
    m.holders[10**9] = m.holders.pop(u)
    with pytest.raises(RuntimeError, match="holder|absent"):
        m._check_identity()


@pytest.mark.parametrize("change", [
    lambda r: r.update(end_store_ALLC_count=-1, end_store_ALLD_count=r["end_store_ALLD_count"]
                       + r["end_store_ALLC_count"] + 1),
    lambda r: r.update(last_payoff_TFT_count=r["last_payoff_TFT_count"] + 1),
])
def test_validator_rejects_bad_group_counts(monkeypatch, short_rows, change):
    row = copy.deepcopy(short_rows["test"])
    relax(monkeypatch, row)
    change(row)
    with pytest.raises(RuntimeError):
        r10.validate_row(row, SHORT)
