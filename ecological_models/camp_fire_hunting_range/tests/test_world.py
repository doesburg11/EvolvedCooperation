"""The world here is the screen's when both ranges are equal, and the hunting range changes what it should."""

import numpy as np
import pytest

from ecological_models.camp_fire_hunting_range import world as w
from ecological_models.camp_fire_screen import world as screen
from ecological_models.camp_fire_screen.world import CAMPS, FIELDS, G0, OWN, PLACES, RANDOM_CAMP, _near

K = 1.9 * G0
SETTINGS = (                               # fire, birth, start fuel, mixed, evolve, follow
    (OWN, OWN, 0.0, False, True, True), (OWN, OWN, 1.0, False, True, True), (RANDOM_CAMP, OWN, 1.0, False, True, True),
    (OWN, RANDOM_CAMP, 1.0, False, True, True), (OWN, RANDOM_CAMP, 0.5, True, False, False),
    (OWN, OWN, 0.5, False, True, False))


def mean(rows):
    return dict(zip(FIELDS, np.nanmean(rows, axis=0)))


@pytest.mark.parametrize("hunt", (3, 2, 1, 0))
@pytest.mark.parametrize("setting", SETTINGS)
def test_rows_equal_the_screens_when_both_ranges_are_equal(hunt, setting):
    ours = w.simulate(11, K, hunt, hunt, PLACES, *setting, 3000, 1000)
    theirs = screen.simulate(11, K, hunt, PLACES, *setting, 3000, 1000)
    assert not np.isnan(ours[:, 0]).any() and np.array_equal(ours, theirs, equal_nan=True)


@pytest.mark.parametrize("hunt", (3, 0))
def test_looking_range_changes_nothing_when_nobody_follows(hunt):
    a, b = (w.simulate(12, K, hunt, look, PLACES, OWN, OWN, 0.5, False, True, False, 3000, 1000) for look in (0, 3))
    assert np.array_equal(a, b, equal_nan=True)


def test_looking_range_matters_when_predators_follow():
    a, b = (w.simulate(13, K, 0, look, PLACES, OWN, OWN, 1.0, False, True, True, 6000, 1000) for look in (0, 3))
    assert not np.array_equal(a, b, equal_nan=True)


def test_a_hunting_range_of_zero_is_the_own_ground():
    np.random.seed(1)
    assert all(_near(c, 0) == c for c in range(CAMPS) for _ in range(3))


@pytest.mark.filterwarnings("ignore:Mean of empty slice")      # sorting has no value where nobody helps
def test_hunting_at_home_makes_the_competitors_the_camp_mates():
    rows = w.simulate(14, K, 0, 3, PLACES, OWN, OWN, 0.0, False, False, False, 12000, 1000)
    assert np.allclose(rows[:, FIELDS.index("r")], rows[:, FIELDS.index("r_c")], rtol=0, atol=1e-12)
    assert mean(rows[5:])["r"] > 0.2


@pytest.mark.filterwarnings("ignore:Mean of empty slice")      # sorting has no value where nobody helps
def test_a_shorter_hunting_range_makes_competitors_more_related():
    r_c = [mean(w.simulate(15, K, hunt, 3, PLACES, OWN, OWN, 0.0, False, False, False, 12000, 1000)[5:])["r_c"]
           for hunt in (3, 2, 1, 0)]
    assert r_c[0] < r_c[1] < r_c[2] < r_c[3] and r_c[0] < 0.05
