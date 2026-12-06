"""Tests for rung 11b (local births). Unregistered seeds only."""

from __future__ import annotations

import copy
import itertools
import json

import numpy as np
import pytest

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    DEFECT,
    STRATEGY_IDS,
)

from ...rung11a_grid import model as m11a
from ...rung11a_grid import run as r11a
from .. import model as m11b
from .. import run as r11b
from ..model import GridShuffled, GridTest, LocalShuffled, LocalTest, family_q, near_pairs

SHORT = 1_100
STREAMS = ("rng", "space_rng", "food_rng", "shuffle_rng")


def small(arm="local_test", n=40, seed=15901, steps=20, cls=None, **overrides):
    cfg = {**r11b.model_config(arm, seed, steps=steps, n_sites=n), **overrides}
    return (cls or r11b.ARM_CLASS[arm])(cfg)


def same_state(a, b):
    assert np.array_equal(a.strategy, b.strategy) and np.array_equal(a.store, b.store)
    assert np.array_equal(a.x, b.x) and np.array_equal(a.y, b.y) and np.array_equal(a.uid, b.uid)
    assert a.records == b.records and a.current_pairs == b.current_pairs and a.n_after == b.n_after
    assert [h["mean_cooperation_rate"] for h in a.history] == [h["mean_cooperation_rate"] for h in b.history]
    for s in STREAMS:
        if hasattr(a, s):
            assert getattr(a, s).bit_generator.state == getattr(b, s).bit_generator.state


# --- the random-birth arms are rung 11a; the diagnostics consume no draws -----------------------------------------


@pytest.mark.parametrize("arm,old", [("grid_test", m11a.GridTest), ("grid_shuffled", m11a.GridShuffled)])
def test_random_birth_arms_reproduce_rung11a_in_every_stream(arm, old):
    steps = 400
    new = small(arm, n=200, seed=15902, steps=steps)
    ref = old(r11a.model_config(r11b.RUNG11A_ARM[arm], 15902, steps=steps, n_sites=200))
    for _ in range(steps):
        new.step()
        ref.step()
    same_state(new, ref)
    assert new.births_total > 0 and new.deaths_total > 0


@pytest.mark.parametrize("arm", ["local_test", "local_shuffled"])
def test_family_diagnostics_consume_no_draws(arm):
    steps = 400
    cls = r11b.ARM_CLASS[arm]

    class Bare(cls):
        def _family_diagnostics(self, pairs, n_kept):
            pass

    a = small(arm, n=200, seed=15903, steps=steps)
    b = small(arm, n=200, seed=15903, steps=steps, cls=Bare)
    for _ in range(steps):
        a.step()
        b.step()
    same_state(a, b)
    assert a.fam["pair_steps"] > 0 and b.fam["pair_steps"] == 0


def test_class_and_configured_placement_must_agree():
    with pytest.raises(ValueError):
        small("local_test", cls=GridTest)
    with pytest.raises(ValueError):
        small("grid_shuffled", cls=LocalShuffled)


# --- parent-cell placement and families ------------------------------------------------------------------------------


def _forced_births(m, dead, parents, mutate_call):
    m.step()
    m.store[:] = 60.0
    m.store[dead] = 10.0
    m.store[parents] = 400.0
    calls = [0]

    def mutate(strategy):
        calls[0] += 1
        if calls[0] == mutate_call:
            return (strategy + 1) % 5, True
        return strategy, False

    m._mutate = mutate
    return calls


@pytest.mark.parametrize("arm", ["local_test", "local_shuffled"])
def test_parent_cell_placement_with_deaths_several_parents_and_a_mutation(arm):
    m = small(arm, n=40, seed=15904, steps=5)
    dead, parents = [2, 7, 11], [5, 20, 30]
    _forced_births(m, dead, parents, mutate_call=2)
    n = m.n_sites
    pos = {int(m.uid[i]): (int(m.x[i]), int(m.y[i])) for i in range(n)}
    fam = {int(m.uid[i]): int(m.family[i]) for i in range(n)}
    par_uid = [int(m.uid[i]) for i in parents]
    par_strategy = [int(m.strategy[i]) for i in parents]
    next_family = m.next_family
    space_state = copy.deepcopy(m.space_rng.bit_generator.state)
    m._demography()
    assert m.space_rng.bit_generator.state == space_state  # no newborn-position draw
    m_surv = n - len(dead)
    assert m.n_sites == m_surv + 3
    for i in range(m_surv):  # survivors keep their positions and families through the index shift
        u = int(m.uid[i])
        assert (int(m.x[i]), int(m.y[i])) == pos[u] and int(m.family[i]) == fam[u]
    for k, u in enumerate(par_uid):
        child = m_surv + k
        assert (int(m.x[child]), int(m.y[child])) == pos[u]
        assert int(m.parent_uid[child]) == u
    assert int(m.family[m_surv]) == fam[par_uid[0]] and int(m.family[m_surv + 2]) == fam[par_uid[2]]
    assert int(m.family[m_surv + 1]) == next_family and m.next_family == next_family + 1
    assert int(m.strategy[m_surv + 1]) == (par_strategy[1] + 1) % 5
    assert m.families_founded_at_birth == 1 == m.birth_mutations
    assert m.newborn_position_checks == 3


def test_random_placement_draws_newborn_positions_and_keeps_families():
    m = small("grid_test", n=40, seed=15905, steps=5)
    _forced_births(m, [2, 7], [5, 20], mutate_call=1)
    uids = [int(m.uid[5]), int(m.uid[20])]
    fams = [int(m.family[5]), int(m.family[20])]
    clone = np.random.default_rng(0)
    clone.bit_generator.state = copy.deepcopy(m.space_rng.bit_generator.state)
    m._demography()
    assert np.array_equal(m.x[-2:], clone.integers(0, 30, size=2))
    assert np.array_equal(m.y[-2:], clone.integers(0, 30, size=2))
    assert list(m.parent_uid[-2:]) == uids
    assert int(m.family[-1]) == fams[1] and int(m.family[-2]) not in fams  # the first newborn mutated
    assert m.newborn_position_checks == 0


def test_a_misplaced_newborn_or_family_is_rejected():
    m = small("local_test", n=40, seed=15906, steps=5)
    _forced_births(m, [3], [8, 9], mutate_call=0)
    m._demography()
    mm = m.n_sites - 2
    par = m.parent_uid[mm:].copy()
    parents = np.array([m.index_of[int(u)] for u in par])
    args = (mm, parents, par, m.family[parents].copy(), m.strategy[parents].copy(), m.x[parents].copy(),
            m.y[parents].copy())
    m._check_families(*args)
    m.x[mm] = (m.x[mm] + 1) % 30
    with pytest.raises(RuntimeError):
        m._check_families(*args)
    m.x[mm] = (m.x[mm] - 1) % 30
    m.family[mm] += 1000
    with pytest.raises(RuntimeError):
        m._check_families(*args)


def test_families_stay_aligned_over_a_long_run():
    m = small("local_shuffled", n=200, seed=15907, steps=1_200)
    for _ in range(1_200):
        m.step()
        assert len(m.family) == len(m.parent_uid) == len(m.x) == m.n_sites
    assert m.families_founded_at_birth == m.birth_mutations
    assert [e["step"] for e in m.family_log] == [1000]
    assert m.src["reads"] == m.redirected_reads > 0


# --- estimators on hand-built populations ----------------------------------------------------------------------------


def test_family_q_and_near_pairs_match_brute_force():
    rng = np.random.default_rng(15908)
    for side in (3, 5, 30):
        for _ in range(20):
            n = int(rng.integers(2, 40))
            x = rng.integers(0, side, n)
            y = rng.integers(0, side, n)
            fam = rng.integers(0, 4, n)
            pairs = list(itertools.combinations(range(n), 2))
            q = sum(fam[i] == fam[j] for i, j in pairs) / len(pairs)
            assert family_q(fam) == pytest.approx(q)
            near = [(i, j) for i, j in pairs if m11a.torus_distance(side, x[i], y[i], x[j], y[j]) <= 1]
            assert near_pairs(x, y, fam, side) == (len(near), sum(fam[i] == fam[j] for i, j in near))
    assert family_q(np.array([1])) is None


def test_pair_and_partner_diagnostics_on_a_hand_built_population():
    m = small("local_test", n=20, move_probability=0.0)
    s = STRATEGY_IDS
    m.strategy[:] = [s["TFT"], s["ALLD"], s["ALLC"], s["GTFT"], s["WSLS"], s["ALLD"], s["ALLC"], s["TFT"],
                     s["TFT"], s["TFT"]] + [s["ALLC"]] * 10
    m.family[:] = [0, 0, 1, 1, 2, 3, 4, 5, 6, 7] + list(range(8, 18))
    m.parent_uid[:] = -1
    m.parent_uid[1] = m.uid[0]  # 0 and 1: parent and offspring
    pairs = [(0, 1), (2, 3), (4, 5)]  # the first kept, two new
    m._family_diagnostics(pairs, n_kept=1)
    f = m.fam
    assert (f["pair_steps"], f["same_pair_steps"], f["po_pair_steps"]) == (3, 2, 1)
    assert (f["new_pairs"], f["same_new_pairs"]) == (2, 1)
    q = family_q(m.family)  # families 0 and 1 have two members each: 2 of 190 pairs
    assert q == pytest.approx(2 / 190)
    assert m.fam_q["pair_steps"] == pytest.approx(3 * q) and m.fam_q["new_pairs"] == pytest.approx(2 * q)
    tft = s["TFT"]
    assert list(m.partner_counts[tft]) == [0, 0, 1]  # TFT 0 met ALLD 1
    assert list(m.partner_counts[s["ALLD"]]) == [2, 0, 0]  # ALLD 1 met TFT 0, ALLD 5 met WSLS 4
    # Population of the others seen by TFT 0: 5 reciprocators besides it (GTFT, WSLS, 3 TFT), 12 ALLC, 2 ALLD.
    assert list(m.partner_baseline[tft]) == pytest.approx([5 / 19, 12 / 19, 2 / 19])
    assert m.partner_own_family[tft] == 1 and m.partner_own_family[s["ALLD"]] == 1
    assert m.partner_own_family[s["ALLC"]] == 1 and m.partner_own_family[s["WSLS"]] == 0


def test_shuffled_source_diagnostics_on_hand_built_records():
    m = small("local_shuffled", n=20, move_probability=0.0)
    u = [int(v) for v in m.uid]
    m.family[:] = [0, 1, 1] + list(range(2, 19))
    m.records[0] = {u[1]: [COOPERATE, DEFECT, 5], u[2]: [COOPERATE, COOPERATE, 3]}
    assert m._record_source(0, 1) == 2  # the only other record
    assert m.src == {"reads": 1, "same_family": 1, "comparable": 1, "equal_record": 0, "equal_partner_act": 0}
    m.records[0] = {u[1]: [COOPERATE, DEFECT, 5], u[3]: [COOPERATE, DEFECT, 3]}
    assert m._record_source(0, 1) == 3
    assert m.src == {"reads": 2, "same_family": 1, "comparable": 2, "equal_record": 1, "equal_partner_act": 1}
    m.records[0] = {u[1]: [COOPERATE, DEFECT, 5]}
    assert m._record_source(0, 1) == -1 and m.src["reads"] == 2  # no other record: a default read
    m.records[0] = {u[4]: [DEFECT, DEFECT, 2]}  # no record of the current partner: a read, not comparable
    assert m._record_source(0, 1) == 4
    assert m.src == {"reads": 3, "same_family": 1, "comparable": 2, "equal_record": 1, "equal_partner_act": 1}


def test_shuffled_source_diagnostics_during_real_turns():
    """Over real steps the source counters follow rung 10's redirected reads, read by read."""
    m = small("local_shuffled", n=160, seed=15931, steps=400)
    seen = []
    orig = m._record_source

    def spy(actor, partner):
        before = dict(m.src)
        source = orig(actor, partner)
        if source != m11b.NO_RECORD:
            has_partner = int(m.uid[partner]) in m.records[actor]
            assert m.src["reads"] == before["reads"] + 1
            assert m.src["comparable"] == before["comparable"] + int(has_partner)
            seen.append(has_partner)
        return source

    m._record_source = spy
    for _ in range(400):
        m.step()
    assert m.src["reads"] == m.redirected_reads == len(seen) > 0
    # In this run every redirected read had a record of the current partner (comparable); the branch without one
    # is covered by the hand-built test above.
    assert any(seen) and m.src["comparable"] == sum(seen)


def test_family_identity_assortment_edge_cases():
    assert r11b._r(0, 0, 0.0) == ""  # no pairs
    assert r11b._r(3, 3, 3.0) == ""  # Q = 1
    assert r11b._r(0, 10, 2.0) == pytest.approx(-0.25)  # negative: fewer same-family partners than random
    assert r11b._r(5, 10, 0.0) == pytest.approx(0.5)
    assert family_q(np.array([4, 4, 4])) == 1.0
    assert family_q(np.array([0, 1, 2])) == 0.0


def test_late_window_excludes_early_steps():
    """Late counters equal the whole-run counters accumulated after the window starts (dynamics unaffected)."""
    a = small("local_test", n=160, seed=15932, steps=300)
    b = small("local_test", n=160, seed=15932, steps=300)
    a.late_start, b.late_start = 150, 0
    for _ in range(150):
        a.step(); b.step()
    early = dict(b.fam)
    for _ in range(150):
        a.step(); b.step()
    same_state(a, b)
    assert a.fam["pair_steps"] == b.fam["pair_steps"] > a.fam["pair_steps_late"] > 0
    for k in ("pair_steps", "same_pair_steps", "po_pair_steps", "new_pairs", "same_new_pairs"):
        assert a.fam[k + "_late"] == b.fam[k] - early[k]


# --- verdict --------------------------------------------------------------------------------------------------------


def _counts(gt, gs, lt, ls, gs2=None, ls2=None):
    e1 = {"grid_test": gt, "grid_shuffled": gs, "local_test": lt, "local_shuffled": ls, "local_allc": 0}
    e2 = {**e1, "grid_shuffled": gs if gs2 is None else gs2, "local_shuffled": ls if ls2 is None else ls2}
    return e1, e2


@pytest.mark.parametrize("counts,met,phrase", [
    (_counts(100, 0, 100, 0), True, "met: consistent"),
    (_counts(80, 20, 80, 20), True, "met: consistent"),
    (_counts(100, 0, 100, 21), False, "enabled by parent-cell births"),
    (_counts(100, 50, 100, 0), False, "under random births"),
    (_counts(100, 50, 100, 50), False, "under both birth rules"),
    (_counts(79, 0, 100, 0), False, "failed under random births"),
    (_counts(100, 0, 10, 0), False, "failed under parent_cell births"),
    (_counts(0, 0, 0, 0), False, "failed under random and parent_cell"),
    (_counts(100, 0, 100, 0, ls2=60), False, "enabled by parent-cell births"),  # ALLC-rich cooperative control
    (_counts(100, 0, 100, 0, gs2=21), False, "under random births"),
])
def test_decide_covers_the_outcome_table(counts, met, phrase):
    got, reading = r11b.decide(*counts)
    assert got is met and phrase in reading


# --- runner ---------------------------------------------------------------------------------------------------------


def test_frozen_fingerprints_are_pinned(monkeypatch):
    for arm in r11b.ARMS:
        assert r11b.REGISTERED[arm]["config_fingerprint"] == r11b.PINNED_FINGERPRINT[arm]
        assert r11b.fingerprint(r11b.FROZEN[arm]) == r11b.PINNED_FINGERPRINT[arm]
    changed = {**r11b.FROZEN["local_test"], "upkeep": 3.5}  # as if rung 11a's literal had been edited
    monkeypatch.setitem(r11b.FROZEN, "local_test", changed)
    with pytest.raises(RuntimeError, match="pinned"):
        r11b.check_setup()


def test_frozen_literals_are_rung11a_plus_placement():
    for arm in r11b.ARMS:
        assert r11b.FROZEN[arm] == {**r11a.FROZEN[r11b.RUNG11A_ARM[arm]], "birth_placement": r11b.PLACEMENT[arm]}
    assert r11b.SEEDS == list(range(1500, 1600)) and not set(r11b.SEEDS) & set(r11a.SEEDS)
    assert r11b.FROZEN["local_allc"]["initial_strategy_frequencies"]["ALLC"] == 1.0


def test_check_setup_stops_on_changes(monkeypatch):
    r11b.check_setup()
    monkeypatch.setitem(r11b.ARM_CLASS, "local_test", GridTest)
    with pytest.raises(RuntimeError):
        r11b.check_setup()
    monkeypatch.setitem(r11b.ARM_CLASS, "local_test", LocalTest)
    monkeypatch.setitem(r11b.PLACEMENT, "local_shuffled", "random")
    with pytest.raises(RuntimeError):
        r11b.check_setup()


def relax(monkeypatch, row):
    reg = {**r11b.REGISTERED[row["arm"]]}
    for key in reg:
        reg[key] = row[key]
    monkeypatch.setitem(r11b.REGISTERED, row["arm"], reg)


@pytest.fixture(scope="module")
def short_rows():
    return {arm: r11b.run_arm(arm, 15918, SHORT, 160) for arm in r11b.ARMS}


def test_short_rows_validate(monkeypatch, short_rows):
    for row in short_rows.values():
        relax(monkeypatch, row)
        r11b.validate_row(row, SHORT)
        json.dumps({k: row[k] for k in r11b.LOG_KEYS})
    assert short_rows["local_test"]["fam_po_pair_steps"] > 0
    assert short_rows["local_test"]["newborn_position_checks"] == short_rows["local_test"]["births_total"] > 0


def test_repeatability():
    a = r11b.run_arm("local_shuffled", 15919, 300, 160)
    b = r11b.run_arm("local_shuffled", 15919, 300, 160)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


@pytest.mark.parametrize("change", [
    lambda r: r.update(fam_same_pair_steps=r["fam_pair_steps"] + 1),
    lambda r: r.update(fam_r_pair_steps=0.5),
    lambda r: r.update(fam_q_sum_new_pairs=r["fam_q_sum_new_pairs"] + 1.0),
    lambda r: r.update(fam_pair_steps=r["fam_pair_steps"] + 1),
    lambda r: r.update(fam_po_share=1.0),
    lambda r: r.update(partner_ALLD_TFT=r["partner_ALLD_TFT"] + 1),
    lambda r: r.update(population_ALLC_share_TFT=0.9),
    lambda r: r.update(newborn_position_checks=r["newborn_position_checks"] - 1),
    lambda r: r.update(families_founded_at_birth=r["families_founded_at_birth"] + 1),
    lambda r: r.update(family_log=r["family_log"][1:]),
    lambda r: r.update(final_e2_success=1 - r["final_e2_success"]),
    lambda r: r.update(birth_placement="random"),
    lambda r: r.update(source_reads=0),
    lambda r: r.update(retention=1.5),
    # a fabricated population baseline (Codex review 2026-12-06)
    lambda r: r.update({f"population_{c}_share_TFT": v for c, v in zip(m11b.PARTNER_CLASSES, (1.0, 0.0, 0.0))}),
    lambda r: r.update(population_ALLD_sum_TFT=r["population_ALLD_sum_TFT"] + 1.0),
    # impossible late counts with an empty late share (Codex review 2026-12-06)
    lambda r: r.update(fam_pair_steps_late=0, fam_same_pair_steps_late=0, fam_new_pairs_late=0,
                       fam_same_new_pairs_late=0, fam_q_sum_pair_steps_late=0.0, fam_q_sum_new_pairs_late=0.0,
                       fam_r_pair_steps_late="", fam_r_new_pairs_late="", fam_po_pair_steps_late=1,
                       fam_po_share_late=""),
    lambda r: r.update(fam_new_pairs_late=r["fam_new_pairs_late"] - 1),
])
def test_validator_rejects(monkeypatch, short_rows, change):
    row = copy.deepcopy(short_rows["local_shuffled"])
    relax(monkeypatch, row)
    change(row)
    with pytest.raises(RuntimeError):
        r11b.validate_row(row, SHORT)


def test_source_fields_in_a_test_arm_are_rejected(monkeypatch, short_rows):
    row = copy.deepcopy(short_rows["grid_test"])
    relax(monkeypatch, row)
    row["source_reads"] = 0
    with pytest.raises(RuntimeError):
        r11b.validate_row(row, SHORT)


def test_production_path(monkeypatch, tmp_path, short_rows):
    monkeypatch.setattr(r11b, "SEEDS", [15918])
    for row in short_rows.values():
        relax(monkeypatch, row)
    monkeypatch.setattr(r11b, "STEPS", SHORT)
    monkeypatch.setattr(r11b, "_run", lambda task: {**short_rows[task[0]], "wall_seconds": 0.0})
    monkeypatch.setattr(r11b, "check_setup", lambda: None)
    met, reading, e1, e2, rows = r11b.run_all(lambda f, t: map(f, t), "abc", tmp_path)
    assert (tmp_path / "rung11b_replicates.csv").exists() and (tmp_path / "rung11b_row_log.jsonl").exists()
    assert set(e1) == set(r11b.ARMS) and len(rows) == 5 and isinstance(reading, str)
