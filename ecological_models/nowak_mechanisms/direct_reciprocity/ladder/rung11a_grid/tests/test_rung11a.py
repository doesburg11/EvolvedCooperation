"""Tests for rung 11a (grid with random movement). Unregistered seeds only."""

from __future__ import annotations

import copy
import json

import numpy as np
import pytest

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_IDS,
)

from ...rung10_population import run as r10
from ...rung10_population.model import PopulationShuffled, PopulationTest
from .. import model as m11
from .. import run as r11
from ..model import GridRematch, GridShuffled, GridTest, torus_distance

SHORT = 1_100


def small(arm="test", n=40, seed=14900, steps=20, cls=None, **overrides):
    cfg = {**r11.model_config(arm, seed, steps=steps, n_sites=n), **overrides}
    return (cls or r11.ARM_CLASS[arm])(cfg)


def place(model, coords):
    """Put the first individuals at `coords`; every other one alone on rows y = 13 and 22, two cells apart."""
    k_extra = model.n_sites - len(coords)
    assert k_extra <= 30
    extra = [(2 * (k % 15), 13 if k < 15 else 22) for k in range(k_extra)]
    allc = list(coords) + extra
    model.x = np.array([c[0] for c in allc], dtype=np.int64)
    model.y = np.array([c[1] for c in allc], dtype=np.int64)


# --- the spatial layer changes only the pairing ----------------------------------------------------------------


class _Replay(PopulationTest):
    """Rung 10's test class, but the pairs of each step are replayed from a grid run."""

    script: list = []

    def _sample_interaction_pairs(self):
        kept, new = self.script[self.step_index]
        n = self.n_sites
        self.current_pairs = kept + new
        self._update_memory(kept, new)
        self.unpaired_steps += n - 2 * len(self.current_pairs)
        self.last_step_paired = 2 * len(self.current_pairs)
        occupancy = float(self.memory_sizes().mean()) if n else 0.0
        self.memory_occupancy_sum += occupancy
        if self.step_index >= self.late_start:
            self.memory_occupancy_sum_late += occupancy
        return self.current_pairs


class _ReplayShuffled(_Replay, PopulationShuffled):
    pass


@pytest.mark.parametrize("cls", [GridTest, GridRematch, GridShuffled])
def test_grid_changes_only_the_pairing(cls):
    steps = 300
    script = []

    class Recording(cls):
        def _update_memory(self, kept, new):
            script.append((list(kept), list(new)))
            super()._update_memory(kept, new)

    g = small(n=200, seed=14901, steps=steps, cls=Recording)
    for _ in range(steps):
        g.step()
    replay = _ReplayShuffled if cls is GridShuffled else _Replay
    replay.script = script
    cfg = r10.model_config("shuffled" if cls is GridShuffled else "test", 14901, steps=steps, n_sites=200)
    p = replay(cfg)
    for _ in range(steps):
        p.step()
    assert np.array_equal(g.strategy, p.strategy) and np.array_equal(g.store, p.store)
    assert np.array_equal(g.uid, p.uid) and g.records == p.records
    assert [h["mean_cooperation_rate"] for h in g.history] == [h["mean_cooperation_rate"] for h in p.history]
    assert g.rng.random() == p.rng.random() and g.food_rng.random() == p.food_rng.random()
    assert g.n_after == p.n_after


# --- geometry, movement and the draw schedule ------------------------------------------------------------------


def test_torus_distance_wraps():
    assert torus_distance(30, 0, 0, 29, 29) == 1
    assert torus_distance(30, 0, 5, 2, 5) == 2
    m = small(n=20)
    place(m, [(0, 0), (29, 1)])
    assert m._near(0, 1)
    place(m, [(0, 0), (28, 0)])
    assert not m._near(0, 1)


def test_initial_positions_and_first_movement_follow_the_frozen_schedule():
    m = small(n=60, seed=14902)
    rng = np.random.default_rng([14902, m11.SPACE_STREAM_KEY])
    x0 = rng.integers(0, 30, size=60)
    y0 = rng.integers(0, 30, size=60)
    assert np.array_equal(m.x, x0) and np.array_equal(m.y, y0)
    u = rng.random(60)
    movers = np.flatnonzero(u < 0.2)
    d = m11.DIRECTIONS[rng.integers(0, 4, size=len(movers))]
    x1, y1 = x0.copy(), y0.copy()
    x1[movers] = (x1[movers] + d[:, 0]) % 30
    y1[movers] = (y1[movers] + d[:, 1]) % 30
    m._move()
    assert np.array_equal(m.x, x1) and np.array_equal(m.y, y1)


def test_everyone_moves_one_von_neumann_step_at_m_1():
    m = small(n=60, move_probability=1.0)
    x0, y0 = m.x.copy(), m.y.copy()
    m._move()
    for a, b, c, d in zip(x0, y0, m.x, m.y):
        dx, dy = (int(c) - int(a)) % 30, (int(d) - int(b)) % 30
        assert (dx, dy) in ((1, 0), (29, 0), (0, 1), (0, 29))


# --- pairing --------------------------------------------------------------------------------------------------------


def test_kept_pairs_keep_order_and_orientation_and_far_pairs_break():
    m = small(n=20, move_probability=0.0)
    place(m, [(0, 0), (1, 1), (10, 10), (20, 20), (5, 5), (5, 6)])
    m.current_pairs = [(1, 0), (2, 3), (5, 4)]
    pairs = m._sample_interaction_pairs()
    assert pairs[:2] == [(1, 0), (5, 4)]
    assert m.kept_pairs == 2 and m.eligible_pairs == 3
    assert all(m._near(i, j) for i, j in pairs)


def test_matching_is_maximal_and_handles_co_location_and_isolation():
    m = small(n=20, move_probability=0.0)
    place(m, [(3, 3), (3, 3), (3, 3), (4, 4), (15, 15), (25, 25), (25, 26)])
    pairs = m._sample_interaction_pairs()
    paired = {i for p in pairs for i in p}
    assert 4 not in paired  # isolated
    assert {5, 6} <= paired  # the far pair finds each other
    assert len([i for i in (0, 1, 2, 3) if i in paired]) == 4  # four close individuals: two pairs


def test_a_non_maximal_matching_is_rejected(monkeypatch):
    m = small(n=20, move_probability=0.0)
    place(m, [(3, 3), (3, 3), (10, 10), (10, 11)])
    partner = np.array([-1, -1, 3, 2] + [-1] * 16)
    with pytest.raises(RuntimeError, match="maximal"):
        m._check_pairing([], [], [(2, 3)], partner)


def test_a_far_pair_and_wrong_kept_pairs_are_rejected():
    m = small(n=20, move_probability=0.0)
    place(m, [(3, 3), (9, 9), (10, 10), (10, 11)])
    rest = [-1] * 16
    with pytest.raises(RuntimeError):
        m._check_pairing([], [], [(0, 1), (2, 3)], np.array([1, 0, 3, 2] + rest))
    with pytest.raises(RuntimeError, match="kept pairs"):
        m._check_pairing([(2, 3)], [], [(2, 3)], np.array([-1, -1, 3, 2] + rest))


def test_rematch_keeps_no_pair_but_allows_immediate_re_pairing_and_spells_continue():
    m = small(n=20, move_probability=0.0, cls=GridRematch)
    place(m, [(4, 4), (4, 4)])
    for _ in range(5):
        m._sample_interaction_pairs()
    key = tuple(sorted(int(u) for u in m.uid[:2]))
    assert m.kept_pairs == 0 and m.eligible_pairs == 4
    assert m.spells[key] == 5 and m.spell_count["matching"] == 0
    assert m.immediate_repairs == 4 and m.step_repairs == 4 and m.new_pairs == 5


def test_spell_ends_by_move_in_the_keep_arm():
    m = small(n=20, move_probability=0.0)
    place(m, [(4, 4), (4, 5)])
    m._sample_interaction_pairs()
    m._sample_interaction_pairs()
    key = tuple(sorted(int(u) for u in m.uid[:2]))
    assert m.spells[key] == 2
    m.x[1] = 10
    m._sample_interaction_pairs()
    assert m.spell_count["move"] == 1 and m.spell_length_sum["move"] == 2 and key not in m.spells


def test_unpaired_individuals_make_no_gifts():
    m = small(n=20, move_probability=0.0)
    place(m, [(0, 0), (15, 15)])
    m.step()
    assert m.history[-1]["mean_cooperation_rate"] == 0.0 and m.acts_total == 0
    assert m.unpaired_steps == 20


# --- demography -----------------------------------------------------------------------------------------------------


def test_positions_follow_individuals_through_deaths_and_newborns_are_drawn_in_append_order():
    m = small(n=40, seed=14903, steps=5)
    m.step()
    n = m.n_sites
    m.store[:] = 60.0
    dead = [2, 7, 11]
    parents = [5, 20]
    m.store[dead] = 10.0
    m.store[parents] = 400.0
    survivors = [i for i in range(n) if i not in dead]
    pos = {int(m.uid[i]): (int(m.x[i]), int(m.y[i])) for i in survivors}
    clone = np.random.default_rng(0)
    clone.bit_generator.state = copy.deepcopy(m.space_rng.bit_generator.state)
    m._demography()
    assert m.n_sites == n - 3 + 2
    for i, u in enumerate(m.uid[: n - 3]):
        assert pos[int(u)] == (int(m.x[i]), int(m.y[i]))
    assert np.array_equal(m.x[-2:], clone.integers(0, 30, size=2))
    assert np.array_equal(m.y[-2:], clone.integers(0, 30, size=2))
    assert len(m.x) == len(m.y) == m.n_sites


# --- repeatability and streams --------------------------------------------------------------------------------------


@pytest.mark.parametrize("cls", [GridTest, GridShuffled, GridRematch])
def test_repeatability(cls):
    a = small(n=120, seed=14906, steps=80, cls=cls)
    b = small(n=120, seed=14906, steps=80, cls=cls)
    for _ in range(80):
        a.step()
        b.step()
    assert np.array_equal(a.x, b.x) and np.array_equal(a.store, b.store) and a.current_pairs == b.current_pairs


def test_space_stream_is_separate_from_the_food_stream():
    a = small(n=120, seed=14907, steps=3)
    b = small(n=120, seed=14907, steps=3, move_probability=0.7)
    fa = a._draw_food()
    fb = b._draw_food()
    assert np.array_equal(fa, fb)


# --- assortment -----------------------------------------------------------------------------------------------------


def test_assortment_on_a_hand_built_configuration():
    m = small(n=20, move_probability=0.0)
    place(m, [(0, 0), (0, 1), (10, 10), (20, 20)])
    m.strategy[:] = STRATEGY_IDS["ALLC"]
    m.strategy[:4] = [STRATEGY_IDS["TFT"], STRATEGY_IDS["ALLD"], STRATEGY_IDS["GTFT"], STRATEGY_IDS["ALLD"]]
    m._measure_assortment()
    e = m.assortment[-1]
    assert e["reciprocal_focals"] == 2 and e["reciprocal_isolated"] == 1
    assert e["reciprocal_neighbour_reciprocal_share"] == 0.0  # the TFT's only neighbour is ALLD
    assert e["ALLD_focals"] == 2 and e["ALLD_isolated"] == 1
    assert e["ALLD_neighbour_reciprocal_share"] == 1.0
    assert e["reciprocal_population_reciprocal_share"] == pytest.approx(1 / 19)


# --- runner ---------------------------------------------------------------------------------------------------------


def test_frozen_literal_is_rung10_plus_grid_keys():
    assert r11.FROZEN["test"] == {**r10.FROZEN["test"], "grid_side": 30, "move_probability": 0.2}
    assert r11.FROZEN["rematch"] == r11.FROZEN["test"]
    assert r11.SEEDS == list(range(1400, 1500))


def test_check_setup_stops_on_changes(monkeypatch):
    r11.check_setup()
    monkeypatch.setattr(r11, "MOVE_PROBABILITY", 0.25)
    with pytest.raises(RuntimeError):
        r11.check_setup()


def relax(monkeypatch, row):
    reg = {**r11.REGISTERED[row["arm"]]}
    for key in reg:
        reg[key] = row[key]
    monkeypatch.setitem(r11.REGISTERED, row["arm"], reg)


@pytest.fixture(scope="module")
def short_rows():
    return {arm: r11.run_arm(arm, 14918, SHORT, 160) for arm in r11.ARMS}


def test_short_rows_validate(monkeypatch, short_rows):
    for row in short_rows.values():
        relax(monkeypatch, row)
        r11.validate_row(row, SHORT)
        json.dumps({k: row[k] for k in r11.LOG_KEYS})
    assert short_rows["rematch"]["kept_pairs"] == 0 and short_rows["test"]["retention"] > 0.8


@pytest.mark.parametrize("change", [
    lambda r: r.update(kept_pairs=r["eligible_pairs"] + 1),
    lambda r: r.update(unpaired_ALLD=r["unpaired_ALLD"] + 1),
    lambda r: r.update(retention=1.5),
    lambda r: r.update(gives_total=r["donor_acts_total"] + 1),
    lambda r: r.update(spells_matching=1),
    lambda r: r.update(spell_histogram={**r["spell_histogram"], "move": [0] * len(m11.SPELL_BINS)}),
    lambda r: r.update(assortment=r["assortment"][1:]),
    lambda r: r.update(move_probability=0.25),
    lambda r: r.update(grid_side=31),
    lambda r: r.update(deaths_TFT=r["deaths_TFT"] + 1),
])
def test_validator_rejects(monkeypatch, short_rows, change):
    row = copy.deepcopy(short_rows["test"])
    relax(monkeypatch, row)
    change(row)
    with pytest.raises(RuntimeError):
        r11.validate_row(row, SHORT)


def test_rematch_row_with_kept_pairs_is_rejected(monkeypatch, short_rows):
    row = copy.deepcopy(short_rows["rematch"])
    relax(monkeypatch, row)
    row["kept_pairs"] = 1
    with pytest.raises(RuntimeError):
        r11.validate_row(row, SHORT)


def test_production_path(monkeypatch, tmp_path, short_rows):
    monkeypatch.setattr(r11, "SEEDS", [14918])
    for row in short_rows.values():
        relax(monkeypatch, row)
    monkeypatch.setattr(r11, "STEPS", SHORT)
    monkeypatch.setattr(r11, "_run", lambda task: {**short_rows[task[0]], "wall_seconds": 0.0})
    monkeypatch.setattr(r11, "check_setup", lambda: None)
    met, counts, rows = r11.run_all(lambda f, t: map(f, t), "abc", tmp_path)
    assert (tmp_path / "rung11a_replicates.csv").exists() and (tmp_path / "rung11a_row_log.jsonl").exists()
    assert set(counts) == set(r11.ARMS) and len(rows) == 4


def test_a_reunion_after_a_gap_is_not_a_same_step_re_pairing():
    m = small(n=20, move_probability=0.0, cls=GridRematch)
    place(m, [(4, 4), (4, 4)])
    m._sample_interaction_pairs()
    m.x[1] = 12  # apart for one step
    m._sample_interaction_pairs()
    m.x[1] = 4
    m._sample_interaction_pairs()
    assert m.step_repairs == 0 and m.immediate_repairs == 1  # the inherited counter counts the reunion
    assert m.spell_count["move"] == 1


def test_assortment_is_sampled_at_steps_1000_2000():
    m = small(n=40, steps=2_000)
    for _ in range(2_000):
        m.step()
    assert [e["step"] for e in m.assortment] == [1000, 2000]


def test_an_inconsistent_partner_array_is_rejected():
    m = small(n=20, move_probability=0.0)
    place(m, [(3, 3)] * 20)
    with pytest.raises(RuntimeError):
        m._check_pairing([], [], [], np.arange(20))


def test_memory_records_of_the_dead_are_deleted_on_the_grid():
    m = small(n=40, seed=14908, steps=200)
    for _ in range(200):
        m.step()
        alive = set(int(u) for u in m.uid)
        for rec in m.records:
            assert len(rec) <= m.capacity and set(rec) <= alive


@pytest.mark.parametrize("change", [
    lambda r: r.update(retention=0.0),
    lambda r: r.update(unpaired_share=1.0),
    lambda r: r.update(donor_acts_per_individual_step=0.0),
    lambda r: r.update(donor_acts_total=r["donor_acts_total"] + 3, gives_total=r["gives_total"]),
    lambda r: r.update(unpaired_share_TFT=0.0 if r["unpaired_share_TFT"] != 0.0 else 0.5),
    lambda r: r.update(step_repairs=1),
])
def test_validator_rejects_contradictory_rates(monkeypatch, short_rows, change):
    row = copy.deepcopy(short_rows["test"])
    relax(monkeypatch, row)
    change(row)
    with pytest.raises(RuntimeError):
        r11.validate_row(row, SHORT)
