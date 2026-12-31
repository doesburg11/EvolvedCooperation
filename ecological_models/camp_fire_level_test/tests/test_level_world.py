"""The level test's world against the screen's, and what was added: tags, saved populations, trials, immigrants."""

import numpy as np
import pytest

from ecological_models.camp_fire_level_test import level
from ecological_models.camp_fire_level_test import world as w
from ecological_models.camp_fire_screen import world as screen

NO_MARKS, NO_SIZES = np.zeros(0, np.int64), np.zeros((0, 2), np.int64)


def run(seed=3, fire=0, birth=0, start=0.5, mixed=False, mut_fuel=False, mut_move=False, steps=3000, every=500, tags=None,
        stop=False, marks=NO_MARKS, imm=0, places=screen.PLACES):
    state = w.empty()
    camp, energy, fuel, move, tag, prey = state
    n = w.fresh(seed, start, mixed, *state)
    if tags is not None:
        tag[:n] = tags(n)
    rows = np.full((steps // every if every else 0, w.COLUMNS), np.nan)
    sizes = np.zeros((len(marks), 2), np.int64)
    n, last, ended = w.advance(-1, level.K, 3, places, fire, birth, mut_fuel, mut_move, camp, energy, fuel, move, tag, n, prey,
                               steps, every, rows, stop, marks, sizes, imm)
    return n, last, ended, rows, sizes, state


@pytest.mark.parametrize("fire, birth, start, mixed, evolve, follow",
                         [(0, 0, 0.0, False, True, True), (1, 0, 1.0, False, True, True), (0, 1, 1.0, False, True, True),
                          (0, 1, 0.5, True, False, False), (0, 0, 0.5, False, True, False)])
def test_rows_equal_the_screens(fire, birth, start, mixed, evolve, follow):
    theirs = screen.simulate(7, level.K, 3, screen.PLACES, fire, birth, start, mixed, evolve, follow, 4000, 1000)
    _, _, _, ours, _, _ = run(7, fire, birth, start, mixed, evolve, evolve and follow, 4000, 1000)
    assert np.array_equal(theirs, ours[:, :len(screen.FIELDS)], equal_nan=True)


def test_tags_do_not_change_the_run():
    plain = run()[3]
    tagged = run(tags=lambda n: np.arange(n) % 3)[3]
    assert np.array_equal(plain[:, :len(screen.FIELDS)], tagged[:, :len(screen.FIELDS)], equal_nan=True)


def test_lineage_sizes_add_up_to_the_predators():
    n, _, _, rows, _, state = run(tags=lambda n: 1 + np.arange(n) % 2, mut_fuel=True, mut_move=True)
    assert np.array_equal(rows[:, 14] + rows[:, 15], rows[:, 0])
    assert (state[4][:n] > 0).all()                               # children carry their parent's tag


def test_a_trial_without_tagged_founders_ends_at_once():
    _, last, ended, _, _, _ = run(stop=True, every=0)
    assert (last, ended) == (1, w.LOST)


def test_a_lineage_that_holds_everybody_is_fixed():
    for lineage, code in ((1, w.FIXED_1), (2, w.FIXED_2)):
        _, last, ended, _, _, _ = run(tags=lambda n: np.full(n, lineage), stop=True, every=0)
        assert (last, ended) == (1, code)


def test_two_lineages_run_until_one_is_left_and_later_marks_get_the_end():
    marks = np.array([200, 10_000_000])
    n, last, ended, _, sizes, state = run(tags=lambda n: 1 + (np.arange(n) % screen.CAMPS < 1), stop=True, every=0, marks=marks,
                                         steps=400_000)
    assert ended in (w.FIXED_1, w.FIXED_2) and 200 < last < 400_000
    winner = 0 if ended == w.FIXED_1 else 1
    assert sizes[1, winner] == n and sizes[1, 1 - winner] == 0     # the mark after the end
    assert sizes[0].min() > 0 and (state[4][:n] == winner + 1).all()


def test_marks_are_read_at_their_step():
    marks = np.array([500, 1000])
    _, _, _, rows, sizes, _ = run(tags=lambda n: 1 + np.arange(n) % 2, marks=marks, steps=1000)
    assert sizes[0].tolist() == rows[0, 14:16].tolist() and sizes[1].tolist() == rows[1, 14:16].tolist()


def test_immigrants_arrive_in_turn_and_not_at_the_last_step():
    n, _, _, _, _, state = run(start=0.8, steps=100, every=0, imm=100)
    assert (state[4][:n] == 0).all()                              # none at the last step
    first, second = 0, 0
    for seed in range(6):
        n, _, _, _, _, state = run(seed, start=0.8, steps=101, every=0, imm=100)    # one never-helper, one step ago
        fuel, tag = state[2][:n], state[4][:n]
        assert (tag == 2).sum() == 0 and (tag == 1).sum() <= 2 and (fuel[tag == 1] == 0).all() and (fuel[tag == 0] == 0.8).all()
        first += (tag == 1).sum()
        n, _, _, _, _, state = run(seed, start=0.8, steps=201, every=0, imm=100)    # then a half-helper
        fuel, tag = state[2][:n], state[4][:n]
        assert (tag == 2).sum() <= 2 and set(np.round(fuel[tag == 2], 6)) <= {0.4, 0.0} and (fuel[tag == 1] == 0).all()
        second += (tag == 2).sum()
    assert first >= 5 and second >= 5


def test_mutation_can_be_switched_off_per_trait():
    n, _, _, _, _, state = run(start=0.0, mut_fuel=False, mut_move=True, steps=6000)
    assert (state[2][:n] == 0).all() and state[3][:n].std() > 0


def test_saved_population_comes_back_and_founders_are_placed(tmp_path):
    n, _, _, _, _, state = run(start=0.6, mut_fuel=True, mut_move=True, steps=2000)
    level.save(tmp_path / "p.npz", n, state)
    m, back = level.load(tmp_path / "p.npz")
    assert m == n and all(np.array_equal(a[:n], b[:n]) for a, b in zip(state[:4], back[:4]))
    assert np.array_equal(state[5], back[5]) and (back[4] == 0).all()
    for kind, expect in ((level.NEVER, lambda f: 0.0), (level.HALF, lambda f: f / 2), (level.HELPER, lambda f: level.HELPER_FUEL),
                         (level.MARKER, lambda f: f)):
        copy = tuple(a.copy() for a in back)
        first, second = level.place_founders(11, kind, n, copy)
        assert first != second and copy[4][first] == 1 and copy[4][second] == 2 and copy[4][:n].sum() == 3
        assert copy[2][first] == pytest.approx(expect(back[2][first])) and copy[2][second] == back[2][second]
        changed = np.flatnonzero(copy[2][:n] != back[2][:n])
        assert set(changed) <= {first} and all(np.array_equal(a[:n], b[:n]) for a, b in zip(copy[:2] + copy[3:4], back[:2] + back[3:4]))


def test_even_out_gives_everybody_the_mean():
    n, _, _, _, _, state = run(start=0.6, mut_fuel=True, steps=3000)
    before, others = state[2][:n].copy(), [a.copy() for a in state[:2] + state[3:]]
    mean = level.even_out(n, state)
    assert before.std() > 0 and mean == pytest.approx(before.mean()) and (state[2][:n] == mean).all()
    assert all(np.array_equal(a, b) for a, b in zip(others, state[:2] + state[3:]))


def test_founders_are_drawn_evenly():
    n, state = 50, w.empty()
    draws = np.array([level.place_founders(s, level.MARKER, n, tuple(a.copy() for a in state)) for s in range(4000)])
    assert (draws[:, 0] != draws[:, 1]).all()
    for column in (0, 1):
        counts = np.bincount(draws[:, column], minlength=n)
        assert counts.min() > 40 and counts.max() < 125          # 80 expected per resident


def test_a_trial_repeats_with_its_seed_and_leaves_the_saved_population(tmp_path):
    n, _, _, _, _, state = run(start=0.5, steps=1000)
    before = tuple(a.copy() for a in state)
    a, b = (level.trial(5, "own", level.NEVER, n, state, g_max=3000) for _ in range(2))
    assert a[:2] == b[:2] and np.array_equal(a[2], b[2])
    assert all(np.array_equal(x, y) for x, y in zip(before, state))


def test_trials_have_no_mutation():
    n, _, _, _, _, state = run(start=0.5, steps=1000)
    copy = tuple(a.copy() for a in state)
    level.place_founders(5, level.MARKER, n, copy)
    camp, energy, fuel, move, tag, prey = copy
    m, _, _ = w.advance(5, level.K, 3, screen.PLACES, 0, 0, False, False, camp, energy, fuel, move, tag, n, prey, 3000, 0,
                        level.NO_ROWS, False, NO_MARKS, NO_SIZES, 0)
    assert (fuel[:m] == 0.5).all() and (move[:m] == 0).all()


def test_the_cost_is_the_screens_fourth():
    from ecological_models.camp_fire_screen.screen import COSTS
    assert level.COST == COSTS[3] and level.K == COSTS[3] * screen.G0 and 1.89 < level.COST < 1.90
