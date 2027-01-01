import numpy as np
import pytest
from ecological_models.social_learning_screen.run import ARMS, COLS, INTROS, decide, judge_cell, part_a_ok

N, CC, LAB = COLS.index("n"), COLS.index("C"), COLS.index("labelled")
SPREAD = np.linspace(-1, 1, 20)


def cell(pop=None, held_G=20, held_S=20, lab_marker=0.02, lab_shuffled=0.02):
    """A setting that passes all three tests, with the given changes."""
    n = dict(alone_I=900, alone_G=910, all_from_G=950, all_from_S=950)
    n.update(pop or {})
    r = {}
    for arm in ARMS:
        x = np.zeros((20, len(COLS)))
        x[:, N] = n.get(arm, 900) + SPREAD
        x[:, CC] = 0.1 + SPREAD / 100
        r[arm] = x
    for arm, held in (("all_from_G", held_G), ("all_from_S", held_S)):
        r[arm][:, CC] = np.where(np.arange(20) < held, 0.5, 0.49)
    for arm, v in zip(INTROS, (lab_marker, 0.2, lab_shuffled)):
        x = np.zeros((200, len(COLS)))
        x[:, LAB] = v + np.linspace(-0.001, 0.001, 200)
        r[arm] = x
    return judge_cell(r)


def test_all_met():
    assert cell()["passed"]


@pytest.mark.parametrize("kw", [dict(lab_marker=0.11), dict(lab_shuffled=0.11)])
def test_rise_needs_twice_both_comparisons(kw):
    x = cell(**kw)
    assert x["p_rise"] < 0.01 and not x["rises"] and not x["passed"]


@pytest.mark.parametrize("pop", [dict(alone_I=945), dict(alone_G=945), dict(all_from_S=915), dict(all_from_G=915)])
def test_gain_needs_one_percent_over_the_better_and_from_both_starts(pop):
    x = cell(pop)
    assert x["p_gain"] < 0.01 and not x["population_gains"] and not x["passed"]


def test_holds_needs_18_runs_from_each_start():
    assert cell(held_G=18, held_S=18)["holds"]
    assert not cell(held_G=17)["holds"] and not cell(held_S=17)["holds"]


def test_decide():
    assert decide(True, 0, 0, True, 12) == "PASSED, BROAD"
    assert decide(True, 0, 0, True, 11) == "PASSED, NARROW"
    assert decide(True, 0, 0, False, 17) == "NOT PASSED"
    for bad in ((False, 0, 0), (True, 1, 0), (True, 0, 1)):
        assert decide(*bad, True, 18) == "INVALID"


def test_part_a_bars():
    ok = dict(share=0.77, theory=0.75, fitness_gap_over_b=0.04)
    assert part_a_ok([ok]) and not part_a_ok([ok, {**ok, "share": 0.79}])
    assert not part_a_ok([ok, {**ok, "fitness_gap_over_b": -0.06}])
