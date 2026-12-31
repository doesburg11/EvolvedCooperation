"""Resident populations, trials with tagged founders, and the long run with invaders arising (PREREG.md)."""

from pathlib import Path

import numpy as np

from ecological_models.camp_fire_level_test.world import COLUMNS, advance, empty, fresh
from ecological_models.camp_fire_screen.world import G0, OWN, PLACES, RANDOM_CAMP

COST = 1.4 * 1.5 ** 0.75                       # the screen's fourth cost (1.90 times the warmth a helper gives itself)
K, HUNT = COST * G0, 3
ARMS = {"own": (OWN, OWN), "random fire": (RANDOM_CAMP, OWN), "random birth": (OWN, RANDOM_CAMP)}
RESIDENTS = ("helping", "following", "staying")
BURN_INS = 10                                  # resident populations per kind; trial i starts from number i mod BURN_INS
BURN_STEPS = {"helping": 200_000, "following": 200_000, "staying": 20_000}
EVERY = 5_000
MARKS = np.array([750, 3_000, 7_500, 15_000, 30_000])   # lineage sizes are read at these steps; the fourth is judged
JUDGED = 3
G_MAX = 3_000_000                              # a trial still running then is censored
MARKER, NEVER, HALF, HELPER = "marker", "never-helper", "half-helper", "helper"
HELPER_FUEL = 0.5
FOUNDER_SEED = 2_000_003
RAW = Path.home() / "simulation_results" / "camp_fire_level_test"
NO_MARKS, NO_SIZES, NO_ROWS = np.zeros(0, np.int64), np.zeros((0, 2), np.int64), np.zeros((0, COLUMNS))


def burn_in(kind, number):
    """One resident population: (predators, state arrays, rows of the burn-in).

    helping: the screen's own-camp arm, fuel and following evolve; numbers 0-4 start with nobody helping, 5-9 with all.
             (The trials start from these populations after `even_out`.)
    following: nobody helps and fuel cannot mutate; following mutates, so it drifts as it would without any fire.
    staying: nobody helps, nobody follows, no mutation (the screen's start, after the numbers have settled).
    """
    state = empty()
    seed = 300_000 + 1000 * RESIDENTS.index(kind) + number
    n = fresh(seed, 1.0 if kind == "helping" and number >= BURN_INS // 2 else 0.0, False, *state)
    rows = np.full((BURN_STEPS[kind] // EVERY, COLUMNS), np.nan)
    camp, energy, fuel, move, tag, prey = state
    n, _, _ = advance(-1, K, HUNT, PLACES, OWN, OWN, kind == "helping", kind != "staying", camp, energy, fuel, move, tag, n, prey,
                      BURN_STEPS[kind], EVERY, rows, False, NO_MARKS, NO_SIZES, 0)
    return n, state, rows


def even_out(n, state):
    """Gives every predator the mean fuel of its population, so that no resident brings less than another. Returns that mean."""
    mean = float(state[2][:n].mean())
    state[2][:n] = mean
    return mean


def save(path, n, state):
    camp, energy, fuel, move, _, prey = state
    np.savez(path, camp=camp[:n], energy=energy[:n], fuel=fuel[:n], move=move[:n], prey=prey)


def load(path):
    """(predators, state arrays) with every tag 0."""
    saved, state = np.load(path), empty()
    n = len(saved["camp"])
    for name, array in zip(("camp", "energy", "fuel", "move"), state):
        array[:n] = saved[name]
    state[5][:] = saved["prey"]
    return n, state


def place_founders(seed, kind, n, state):
    """Two different residents, drawn uniformly, found lineage 1 (of `kind`) and lineage 2 (always a neutral marker).

    Both keep their camp, energy and following. A marker keeps its fuel too; only its tag changes.
    """
    fuel, tag = state[2], state[4]
    rng = np.random.default_rng(seed + FOUNDER_SEED)
    first = int(rng.integers(n))
    second = int(rng.integers(n - 1))
    second += second >= first
    if kind == NEVER:
        fuel[first] = 0.0
    elif kind == HALF:
        fuel[first] *= 0.5
    elif kind == HELPER:
        fuel[first] = HELPER_FUEL
    else:
        assert kind == MARKER, kind
    tag[first], tag[second] = 1, 2
    return first, second


def trial(seed, arm, kind, n, saved, g_max=G_MAX):
    """One trial from a copy of a saved population, without mutation: how it ended, its last step, the sizes at MARKS."""
    state = tuple(a.copy() for a in saved)
    place_founders(seed, kind, n, state)
    camp, energy, fuel, move, tag, prey = state
    sizes = np.zeros((len(MARKS), 2), np.int64)
    _, last, ended = advance(seed, K, HUNT, PLACES, *ARMS[arm], False, False, camp, energy, fuel, move, tag, n, prey,
                             g_max, 0, NO_ROWS, True, MARKS, sizes, 0)
    return ended, last, sizes


def long_run(seed, arm, n, saved, steps, imm_every):
    """The run with invaders arising: both traits mutate and immigrants arrive. Returns the rows and how it ended."""
    camp, energy, fuel, move, tag, prey = tuple(a.copy() for a in saved)
    rows = np.full((steps // EVERY, COLUMNS), np.nan)
    _, _, ended = advance(seed, K, HUNT, PLACES, *ARMS[arm], True, True, camp, energy, fuel, move, tag, n, prey,
                          steps, EVERY, rows, False, NO_MARKS, NO_SIZES, imm_every)
    return rows, ended
