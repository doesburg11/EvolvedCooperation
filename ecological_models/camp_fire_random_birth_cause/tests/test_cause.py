"""The new setting of the world (how often fuel mutates, and from when), the windows, the slopes, the registered
tests, the verdict rule, the checks on the runs on file, the seeds, the one-run rule, a dry run, and that a run here
at the usual rate of fuel mutations is a run of the test before."""

import json
import math

import numpy as np
import pytest
from numba import njit

from ecological_models.camp_fire_fixed_following import run_fixed as fixed
from ecological_models.camp_fire_fixed_following import world as fixed_world
from ecological_models.camp_fire_random_birth_cause import run_cause as rc
from ecological_models.camp_fire_random_birth_cause import world as w
from ecological_models.camp_fire_random_birth_cause.world import (CAMP_SUMS, CLASSES, COLUMNS, HERE, MEASURES, SELF,
                                                                   STATES, SUMS)
from ecological_models.camp_fire_random_birth_length import run_length as before
from ecological_models.camp_fire_screen import world as screen
from ecological_models.camp_fire_screen.world import CAMPS, G0, MUTATION, OWN, PLACES, RANDOM_CAMP, UPKEEP

NAN = float("nan")
ROWS = rc.STEPS // rc.EVERY
HALF, FIFTH = ROWS // 2, ROWS // 5
USUAL = (rc.TESTED, rc.FIRE, rc.BIRTH)                           # the arms at the usual rate, with moves
FEWER = (rc.BIRTH_FEWER, rc.TESTED_FEWER, rc.FIRE_FEWER)
STILL = (rc.STILL_BIRTH, rc.STILL)
FUEL = {rc.TESTED: 0.5, rc.FIRE: 0.06, rc.BIRTH: 0.27, rc.BIRTH_FEWER: 0.05, rc.TESTED_FEWER: 0.5,
        rc.FIRE_FEWER: 0.02, rc.STILL_BIRTH: 0.04, rc.STILL: 0.5, rc.BIRTH_START: 0.05}    # over the second half
EARLY = {rc.BIRTH_FEWER: 0.27, rc.FIRE_FEWER: 0.06}              # rows 21 to 40, before the switch: as at the usual
#                                                                  rate
RATE = {**{arm: 0.004 for arm in rc.ARMS}, rc.TESTED: 0.002, rc.TESTED_FEWER: 0.002, rc.STILL: 0.0,
        rc.STILL_BIRTH: 0.0}
SPARED = dict(food=-0.002, warmth=0.013, arrivals=0.002, hunters=0.5, guests=0.3, trait=1.0)   # newcomers hunt at
#                                                                home: food and warmth just below the fuel's cost
NO_MOVES = dict(moves=0.0, guests=0.0, trait=0.0)               # what the sums of an arm without moves must have
MEANS = {"food": 0.14, "hunt": 0.14, "saved": 0.001, "members": 8.0, "births": 0.007, "deaths": 0.007,
         "arrivals": 0.0}
S_THREE = "with a tenth of the fuel mutations the three checks of the test before hold"
S_FALL = "with random birth and a tenth of the fuel mutations a fall of fuel is shown"
S_TESTED_FALL = "in the tested setting with a tenth of the fuel mutations a fall of fuel is shown"
S_START = "with random birth and a tenth of the fuel mutations from the start helping is lost"
S_NET = "with random birth more own fuel goes with a lower balance of energy"
S_GROWTH = "with random birth more own fuel goes with fewer births less deaths"
A_PARTS = (rc.A_LOST, rc.A_LOWER, rc.A_CONTRAST, rc.A_ABOVE, rc.A_NEAR, rc.A_SETTLED)
B_PARTS = (rc.B_LOST, rc.B_LOWER, rc.B_CONTRAST, rc.B_ABOVE, rc.B_NEAR)
R_PARTS = (rc.STAYS, rc.FIRE_LOST, rc.BIRTH_ABOVE, rc.HIGHER)


def sums_for(food=-0.03, warmth=0.013, arrivals=0.002, members=2.0, hunters=None, steps=5e6, mean=0.01, spread=0.004,
             moves=100.0, caught=None, births=-0.001, deaths=0.001, guests=0.0, heirs=0.0, guest=0.0, outsiders=0.0,
             missed=0.0, trait=0.0, following=0.0):
    """Sums of one state, in the order of SUMS, that give these slopes on own fuel (`caught`: the slope of the food
    as caught, by default that of the hunt; `hunters`: the slope of the hunters on the ground, by default that of the
    members, with the same mean; `guest`: the slope of being one; `following`: the slope of the trait for following).
    `guests`, `heirs`, `outsiders`: their shares of the predator-steps. `missed`: what the fires would give above the
    warmth, per predator-step. `trait`: the mean of the trait for following."""
    slopes = {"food": food if caught is None else caught, "hunt": food, "saved": warmth, "members": members,
              "births": births, "deaths": deaths, "arrivals": arrivals,
              "hunters": members if hunters is None else hunters, "guest": guest, "heir": 0.0,
              "fire": warmth, "outsider": 0.0, "born_outsider": 0.0, "move": following}
    means = {**MEANS, "hunters": MEANS["members"] if hunters is None else 7.5, "guest": guests, "heir": heirs,
             "fire": MEANS["saved"] + missed, "outsider": outsiders, "born_outsider": 0.0, "move": trait}
    s = {"steps": steps, "fuel": steps * mean, "fuel2": steps * (spread + mean ** 2), "spread": steps * spread,
         "moves": moves}
    for name, level in means.items():                          # the whole numbers are whole, as in a run
        s[name] = float(round(steps * level)) if name in rc.COUNTS else steps * level
        s["with_" + name] = steps * spread * slopes[name]
    return [s[name] for name in SUMS]


def tallies(rare):
    """The two tallies of a made-up run: everything in the state where helping is rare, in the colder camps."""
    s = dict(zip(SUMS, rare))
    colder = {**{name: s[name] for name in (*rc.FLOATS, *rc.COUNTS)}, "left": s["moves"], "came": s["moves"],
              "camps": float(CAMPS * rc.STEPS), "camp_members": s["steps"], "camp_prey": 20.0 * CAMPS * rc.STEPS}
    none, no_camp = [0.0] * len(SUMS), [0.0] * len(CAMP_SUMS)
    return {"sums": {"rare": rare, "between": none, "common": none},
            "camp sums": {"rare": {"colder": [colder[name] for name in CAMP_SUMS], "warmer": no_camp},
                          "between": {kind: no_camp for kind in CLASSES},
                          "common": {kind: no_camp for kind in CLASSES}}}


def mutated_for(arm, births):
    """The births and fuel mutations per phase of a made-up run with this many births: a fifth of the births up to
    the switch (none where the chance changes from the start), and the fuel mutations to expect."""
    switch, factor = rc.settings_of(arm)[5:]
    first = float(round(births / 5)) if switch else 0.0
    counts = (first, float(round(MUTATION * first)), births - first,
              float(round(MUTATION * factor * (births - first))))
    return dict(zip(rc.MUTATED, counts))


def series_of(fuel, early, late):
    """Fuel row by row: `early` over the first half of the run, `late` over the last fifth, and in between what
    makes the mean over the second half `fuel`. The third fifth is then half `early`, half what is in between."""
    between = (HALF * fuel - FIFTH * late) / (HALF - FIFTH)
    return [early] * HALF + [between] * (HALF - FIFTH) + [late] * FIFTH


def one(arm, start, fuel, died=False, early=None, late=None, rate=None, **slopes):
    """A made-up run with this fuel over the second half, over rows 21 to 40 (`early`) and over the last fifth
    (`late`); both are `fuel` unless given. An arm without moves has none, no guests and the trait at 0."""
    start_move = rc.settings_of(arm)[4]
    rate = RATE[arm] if rate is None else rate
    early, late = fuel if early is None else early, fuel if late is None else late
    series = series_of(fuel, early, late)
    made = tallies(sums_for(**{**SPARED, **({} if start_move else NO_MOVES), **slopes}))
    return {"arm": arm, "start": start, "died out": died, "rows": ROWS, "values after the last row": 0, "faults": 0,
            "highest move": start_move, "lowest move": start_move, "most moves": rate,
            "moves over time": [rate] * ROWS, "fuel over time": np.round(series, 3).tolist(),
            "move over time": [start_move] * ROWS, "most turned away": 0.0001 if start_move else 0.0,
            "largest camp ever": 14.0, **{k: 1.0 for k in rc.ARM_FIELDS}, "moves": rate, "move": start_move,
            **rc.fuel_over(series), "fuel": fuel, "fuel early": early, "fuel last fifth": late,
            **mutated_for(arm, made["sums"]["rare"][SUMS.index("births")]), **made}


def pick(table, arm, st, s, default):
    """What a table of made-up settings says for a run: by (arm, start) or by arm; one value or one per run."""
    found = table.get((arm, st), table.get(arm, default))
    return found[s] if isinstance(found, (list, tuple)) else found


def runs(fuel=None, low=None, high=None, died=None, values=None, early=None, late=None, slopes=None, rates=None,
         step=0.001):
    """Rows of every arm. `fuel`: fuel over the second half per arm (default FUEL). `low`: {(arm, start): n} runs of
    that arm fall to 0.1; `high`: the same, n runs at 0.3; `died`: n runs die out; `values`: {(arm, start): the fuel
    of each run}; `early` and `late`: the fuel over rows 21 to 40 and over the last fifth, by arm or by (arm,
    start), one value or one per run (default: EARLY for rows 21 to 40, else the fuel of the run); `slopes`: {(arm,
    start): (n, slopes)} the first n runs of that arm and start get these slopes; `rates`: {(arm, start): the moves
    per predator-step of every run}. Within an arm the runs differ by `step`, so that a comparison has no ties."""
    level = {**FUEL, **(fuel or {})}
    early = {**EARLY, **(early or {})}
    low, high, died, values, late, slopes, rates = (x or {} for x in (low, high, died, values, late, slopes, rates))
    ev = []
    for arm in rc.ARMS:
        for st in rc.STARTS:
            for s in range(rc.SEEDS):
                value = level[arm] + step * s if 0.2 < level[arm] < 0.6 else level[arm]
                if s < low.get((arm, st), 0):
                    value = 0.1
                if s < high.get((arm, st), 0):
                    value = 0.3
                if (arm, st) in values:
                    value = values[arm, st][s]
                n, other = slopes.get((arm, st), (0, {}))
                ev.append({**one(arm, st, value, died=s < died.get((arm, st), 0), rate=rates.get((arm, st)),
                                 early=pick(early, arm, st, s, None), late=pick(late, arm, st, s, None),
                                 **(other if s < n else {})), "s": s})
    return ev


def verdict(**settings):
    tests = rc.tests_of(rc.table_of(runs(**settings)))
    return rc.verdict_of(tests), tests


def failing(tests, name, parts):
    return [part for part in parts if not tests[name][part]]


# ---------------------------------------------------------------------------------------------- the new setting


_MUTATE, _MUTATE_AT = screen._mutate, w._mutate_at


@njit
def mutated(seed, values, chance, as_before):
    """The values after a mutation each, whether one was drawn, and the next number of the generator: all drawn
    inside compiled code, which has its own generator."""
    np.random.seed(seed)
    out, drawn = np.empty(len(values)), np.zeros(len(values), np.bool_)
    for i in range(len(values)):
        if as_before:
            out[i] = _MUTATE(values[i])
        else:
            out[i], drawn[i] = _MUTATE_AT(values[i], chance)
    return out, drawn, np.random.random()


def test_a_fuel_mutation_is_drawn_as_before():
    """_mutate_at with the chance of _mutate draws the same numbers in the same order and returns the same value."""
    values = np.tile(np.linspace(0.0, 1.0, 41), 500)
    old, _, after_old = mutated(11, values, MUTATION, True)
    new, drawn, after_new = mutated(11, values, MUTATION, False)
    assert after_old == after_new                                  # as many numbers drawn
    assert np.array_equal(old, new) and 140 < drawn.sum() < 270    # about 205 of 20,500
    assert (new[~drawn] == values[~drawn]).all() and (new[drawn] != values[drawn]).sum() > 100
    never, drawn, _ = mutated(12, values, 0.0, False)
    assert np.array_equal(never, values) and not drawn.any()
    same = np.full(4000, 0.3)
    always, drawn, _ = mutated(12, same, 1.0, False)
    assert drawn.all() and ((always >= 0) & (always <= 1)).all()
    steps = (np.abs(always - 0.2) < 1e-12) | (np.abs(always - 0.4) < 1e-12)
    assert 1850 < steps.sum() < 2150                               # half a step of 0.1, half a new value
    assert abs((np.abs(always[steps] - 0.2) < 1e-12).mean() - 0.5) < 0.05 and abs(always[~steps].mean() - 0.5) < 0.03
    low, drawn, _ = mutated(13, np.zeros(2000), 1.0, False)        # a step down from 0 leaves the value at 0 and is
    assert drawn.all() and 350 < (low == 0).sum() < 650            # counted as a mutation drawn


WORLD = ((SELF, OWN, OWN, False, 1.0, 0.0), (SELF, RANDOM_CAMP, OWN, False, 1.0, 1.0),
         (SELF, OWN, RANDOM_CAMP, False, 1.0, 1.0), (SELF, OWN, RANDOM_CAMP, False, 0.0, 0.0),
         (HERE, OWN, OWN, True, 0.5, 1.0))                         # home, fire, birth, follow, start_move, start_fuel


def world_run(module, settings, seed, *more, steps=4000, evolve=True):
    home, fire, birth, follow, start_move, start_fuel = settings
    return module.simulate(seed, rc.PRICE, 0, 3, PLACES, PLACES, 0.0, False, fire, birth, start_fuel, False, evolve,
                           follow, home, HERE, start_move, steps, 1000, *more)


@pytest.mark.parametrize("settings", WORLD)
def test_at_the_usual_rate_the_world_is_the_world_of_the_test_before(settings):
    """With factor 1 a run has the rows, the sums, the sums per class of camp and the faults of
    camp_fire_fixed_following for the same settings and seed, whatever the switch."""
    old = world_run(fixed_world, settings, 31)
    births = old[1][:, SUMS.index("births")].sum()
    for switch in (0, 2000, 4000, 10 ** 9):
        new = world_run(w, settings, 31, switch, 1.0)
        assert len(new) == 5 and new[3] == old[3] == 0
        for a, b in zip(old[:3], new[:3]):
            assert np.array_equal(a, b, equal_nan=True)
        mutated = new[4]
        assert mutated.shape == (2, 2) and mutated[:, 0].sum() == births > 20_000
        assert (mutated[0] == 0).all() == (switch == 0) and (mutated[1] == 0).all() == (switch >= 4000)
        assert 0.007 < mutated[:, 1].sum() / births < 0.013


@pytest.mark.parametrize("settings", WORLD[:4])
def test_a_tenth_of_the_fuel_mutations_after_the_switch(settings):
    """Up to the switch the run is the run at the usual rate; after it fuel mutates a tenth as often."""
    usual, fewer = world_run(w, settings, 32, 2000, 1.0), world_run(w, settings, 32, 2000, rc.TENTH)
    assert np.array_equal(usual[0][:2], fewer[0][:2], equal_nan=True)              # rows at steps 1,000 and 2,000
    assert not np.array_equal(usual[0][2:], fewer[0][2:], equal_nan=True)
    assert (usual[4][0] == fewer[4][0]).all()                      # the same births and mutations up to the switch
    births, drawn = fewer[4][1]
    assert births > 10_000 and fewer[3] == 0
    assert drawn < 0.4 * usual[4][1, 1] and 0.0003 < drawn / births < 0.0025
    assert fewer[4][:, 0].sum() == fewer[1][:, SUMS.index("births")].sum()
    start = world_run(w, settings, 32, 0, rc.TENTH)                # from the start: no phase before
    assert (start[4][0] == 0).all() and 0.0004 < start[4][1, 1] / start[4][1, 0] < 0.0018
    assert not np.array_equal(usual[0][:2], start[0][:2], equal_nan=True)


def test_the_changed_chance_applies_from_the_step_after_the_switch():
    """A run of 2,000 steps with the switch at step 2,000 has every birth in the first phase; one step more, and the
    births of step 2,001 are in the second phase; with the switch at step 2,001 they are in the first."""
    settings = (SELF, OWN, RANDOM_CAMP, False, 1.0, 1.0)
    upto = world_run(w, settings, 35, 2000, rc.TENTH, steps=2000)[4]
    more = world_run(w, settings, 35, 2000, rc.TENTH, steps=2001)[4]
    later = world_run(w, settings, 35, 2001, rc.TENTH, steps=2001)[4]
    assert (upto[1] == 0).all() and upto[0, 0] > 10_000
    assert (more[0] == upto[0]).all() and 0 < more[1, 0] < 40      # the births of one step
    assert (later[1] == 0).all() and later[0, 0] == more[:, 0].sum()
    first = world_run(w, settings, 35, 0, rc.TENTH, steps=300)[4]  # a switch at 0: step 1 is in the second phase
    assert (first[0] == 0).all() and first[1, 0] > 100


def test_the_chance_itself_changes_at_that_step():
    """Not only the counting: with a factor of 100 every birth after the switch draws a fuel mutation, those of the
    first step after it included, and up to the switch the mutations drawn are those of the run at the usual rate
    (a chance that changed a step early would add the births of step 2,000, a step late would leave out those of
    step 2,001). With factor 0 no birth after the switch draws one."""
    settings = (SELF, OWN, RANDOM_CAMP, False, 1.0, 1.0)
    assert MUTATION * 100 == 1.0
    usual = world_run(w, settings, 35, 2000, 1.0, steps=2001)[4]
    all_of_them = world_run(w, settings, 35, 2000, 100.0, steps=2001)[4]
    none = world_run(w, settings, 35, 2000, 0.0, steps=2001)[4]
    assert 0 < usual[0, 1] < 0.03 * usual[0, 0] and usual[1, 0] > 3
    for changed in (all_of_them, none):                            # (the births of step 2,001 may differ: other
        assert (changed[0] == usual[0]).all() and changed[1, 0] > 3    # draws from its first birth on)
    assert all_of_them[1, 1] == all_of_them[1, 0] and none[1, 1] == 0 and usual[1, 1] < usual[1, 0]


def test_without_fuel_mutations_fuel_stays_what_it_was():
    """Factor 0 from the start: nobody's fuel ever changes, whatever is selected. And fuel that cannot evolve is not
    counted as births at which it could mutate."""
    settings = (SELF, OWN, RANDOM_CAMP, False, 1.0, 1.0)
    rows, sums, _, faults, mutated = world_run(w, settings, 33, 0, 0.0)
    assert faults == 0 and (rows[:, COLUMNS.index("fuel")] == 1.0).all()
    assert mutated[1, 1] == 0 and mutated[1, 0] == sums[:, SUMS.index("births")].sum() > 20_000
    half = world_run(w, (SELF, OWN, RANDOM_CAMP, False, 1.0, 0.0), 33, 2000, 0.0)
    assert half[4][0, 1] > 0 and half[4][1, 1] == 0                # mutations up to the switch, none after
    fixed_fuel = world_run(w, settings, 33, 2000, 1.0, evolve=False)
    assert (fixed_fuel[4] == 0).all() and (fixed_fuel[0][:, COLUMNS.index("fuel")] == 1.0).all()


def test_with_no_moves_the_rule_for_a_movers_ground_changes_nothing():
    """Following held fixed at 0: nobody moves, so a run with newcomers that hunt at home is the run with newcomers
    whose hunt goes along, and the arm without moves of camp_fire_fixed_following."""
    for birth in (OWN, RANDOM_CAMP):
        at_home = world_run(w, (SELF, OWN, birth, False, 0.0, 1.0), 34, rc.SWITCH, 1.0)
        along = world_run(w, (HERE, OWN, birth, False, 0.0, 1.0), 34, rc.SWITCH, 1.0)
        for a, b in zip(at_home[:3], along[:3]):
            assert np.array_equal(a, b, equal_nan=True)
        assert at_home[1][:, SUMS.index("moves")].sum() == 0 and at_home[1][:, SUMS.index("guest")].sum() == 0
        assert (at_home[0][:, COLUMNS.index("moves")] == 0).all()
        assert (at_home[0][:, COLUMNS.index("turned_away")] == 0).all()
    assert fixed.settings_of("no moves") == (HERE, OWN, OWN, False, 0.0)
    assert rc.settings_of(rc.STILL)[:5] == (SELF, OWN, OWN, False, 0.0)


# ---------------------------------------------------------------------------------------------- arms and sizes


def test_the_arms_and_their_settings():
    assert list(rc.ARMS) == [
        "following held fixed at 1, newcomers hunt at home",
        "following held fixed at 1, newcomers hunt at home, random fire",
        "following held fixed at 1, newcomers hunt at home, random birth",
        "following held fixed at 1, newcomers hunt at home, random birth, a tenth of the fuel mutations from step "
        "200,001",
        "following held fixed at 1, newcomers hunt at home, a tenth of the fuel mutations from step 200,001",
        "following held fixed at 1, newcomers hunt at home, random fire, a tenth of the fuel mutations from step "
        "200,001",
        "no moves (following held fixed at 0), random birth",
        "no moves (following held fixed at 0)",
        "following held fixed at 1, newcomers hunt at home, random birth, a tenth of the fuel mutations from the "
        "start"]
    # home, fire, birth, following can evolve, the trait for following at the start, the switch, the factor after it
    assert rc.settings_of(rc.TESTED) == (SELF, OWN, OWN, False, 1.0, 200_000, 1.0)
    assert rc.settings_of(rc.FIRE) == (SELF, RANDOM_CAMP, OWN, False, 1.0, 200_000, 1.0)
    assert rc.settings_of(rc.BIRTH) == (SELF, OWN, RANDOM_CAMP, False, 1.0, 200_000, 1.0)
    for arm in USUAL:                                              # the arms of the test before, by name and setting
        assert rc.settings_of(arm)[:5] == before.settings_of(arm) and rc.settings_of(arm)[6] == 1.0
    for usual, fewer in ((rc.BIRTH, rc.BIRTH_FEWER), (rc.TESTED, rc.TESTED_FEWER), (rc.FIRE, rc.FIRE_FEWER)):
        assert rc.settings_of(fewer) == (*rc.settings_of(usual)[:6], 0.1)          # one thing differs
    assert rc.settings_of(rc.STILL_BIRTH) == (SELF, OWN, RANDOM_CAMP, False, 0.0, 200_000, 1.0)    # one thing again:
    assert rc.settings_of(rc.STILL) == (SELF, OWN, OWN, False, 0.0, 200_000, 1.0)  # the trait for following
    assert rc.settings_of(rc.BIRTH_START) == (SELF, OWN, RANDOM_CAMP, False, 1.0, 0, 0.1)
    assert (rc.SWITCH, rc.TENTH) == (200_000, 0.1) and rc.SWITCH == fixed.STEPS and MUTATION == 0.01
    assert rc.SWITCH // rc.EVERY == rc.windows_of(ROWS)[0]["early"][1]             # the early window ends with it
    assert (rc.COST, rc.PRICE, rc.LOOK_RANGE) == (before.COST, before.PRICE, before.LOOK_RANGE)
    assert (rc.KEPT, rc.LOST, rc.NEED, rc.P_BAR, rc.GAP, rc.STEP, rc.SEEDS, rc.EVERY, rc.STEPS, rc.STARTS) == (
        before.KEPT, before.LOST, before.NEED, before.P_BAR, before.GAP, before.STEP, before.SEEDS, before.EVERY,
        before.STEPS, before.STARTS)


def test_every_registered_run_has_its_own_seed():
    seeds = [rc.seed_of(*job) for job in rc.jobs_of()]
    assert len(seeds) == 9 * 2 * 20 == 360 and len(set(seeds)) == 360
    assert 7_200_000 <= min(seeds) and max(seeds) < 7_300_000
    earlier = {before.seed_of(*job) for job in before.jobs_of()} | {fixed.seed_of(*job) for job in fixed.jobs_of()}
    assert not earlier & set(seeds)                                # no run of the two tests before is run again


def test_cost_bars_and_sizes_are_the_registered_ones():
    assert rc.COST == pytest.approx(1.8976, abs=1e-4) and rc.PRICE == pytest.approx(1.8976 * G0, rel=1e-4)
    assert rc.LOOK_RANGE == 3 and PLACES == 14
    assert (rc.SEEDS, rc.NEED, rc.KEPT, rc.LOST, rc.P_BAR, rc.GAP, rc.STEP) == (20, 18, 0.25, 0.15, 0.01, 0.10, 0.05)
    assert (rc.STEPS, rc.EVERY, rc.FIFTHS, rc.MIN_STEPS, rc.MIN_SPREAD) == (1_000_000, 5_000, 5, 1_000_000, 1e-6)
    assert ROWS == 200 and rc.SIGMAS == 6
    assert list(rc.SLOPES) == ["food", "food as caught", "warmth", "members", "hunters", "guest", "births", "deaths",
                               "arrivals", "following"]
    assert set(rc.SLOPES.values()) == set(MEASURES) - {"heir", "fire", "outsider", "born_outsider"}
    assert set(rc.FLOATS) | set(rc.COUNTS) == (set(SUMS) & set(CAMP_SUMS)) and not set(rc.FLOATS) & set(rc.COUNTS)
    assert rc.WINDOWS == {"early": "fuel early", "second half": "fuel", "third fifth": "fuel third fifth",
                          "last fifth": "fuel last fifth"}
    assert rc.VERDICTS == {("LOST", "LOST"): "BOTH", ("LOST", "HOLDS"): "SUPPLY", ("HOLDS", "LOST"): "MOVES",
                           ("HOLDS", "HOLDS"): "NEITHER"}


def test_the_code_is_the_registered_code():
    assert rc.REGISTERED.read_text().strip() == rc.experiment_hash()


def test_the_margins_are_above_what_rounding_can_do():
    n, u = CAMPS * PLACES * rc.STEPS, 2.0 ** -53               # the most predator-steps a run can have
    one_tally = n * u / (1 - n * u)
    assert n == 2_016_000_000 and 4.4e-7 < 2 * one_tally / (1 - one_tally) < 4.5e-7 < rc.MARGIN == 1e-6
    assert rc.close(1.34e8, 1.34e8 * (1 + 9e-7)) and not rc.close(1.34e8, 1.34e8 * (1 + 2e-6))
    assert rc.close(0.0, 9e-7) and not rc.close(0.0, 2e-6)     # a sum below 1: against 1
    assert not rc.close(NAN, NAN) and not rc.close(1.0, float("inf"))
    assert 1e-10 < (3 * PLACES * CAMPS + rc.STEPS) * u < 2e-10 < rc.MARGIN
    camp = PLACES * CAMPS
    assert camp == 2016 and (camp + 1) * u < 3e-13 < rc.HELD == 1e-9
    assert (3 * camp + 4) * u < 7e-13 < rc.HELD
    assert (rc.MARGIN, rc.HELD, rc.ROUNDING) == (before.MARGIN, before.HELD, before.ROUNDING)
    assert 2.0 ** 53 > 100 * n                                 # predator-steps are counted exactly, as whole numbers


def test_the_windows_of_a_run():
    named, fifths = rc.windows_of(200)
    assert named == {"early": (20, 40), "second half": (100, 200), "third fifth": (80, 120),
                     "last fifth": (160, 200)}                     # counted from 0
    assert fifths == [(0, 40), (40, 80), (80, 120), (120, 160), (160, 200)]
    assert {k: v for k, v in named.items() if k != "third fifth"} == before.windows_of(200)[0]
    assert rc.windows_of(10) == ({"early": (1, 2), "second half": (5, 10), "third fifth": (4, 6),
                                  "last fifth": (8, 10)}, [(0, 2), (2, 4), (4, 6), (6, 8), (8, 10)])
    for total in (0, 5, 205):
        with pytest.raises(RuntimeError, match="do not divide into tenths"):
            rc.windows_of(total)
    fuel = np.arange(200) / 1000                                   # row i has fuel i / 1000
    found = rc.fuel_over(fuel)
    assert found["fuel early"] == pytest.approx(0.0295) and found["fuel"] == pytest.approx(0.1495)
    assert found["fuel last fifth"] == pytest.approx(0.1795) and found["fuel third fifth"] == pytest.approx(0.0995)
    assert found["fuel per fifth"] == [pytest.approx(v) for v in (0.0195, 0.0595, 0.0995, 0.1395, 0.1795)]
    assert set(found) == {"fuel early", "fuel", "fuel third fifth", "fuel last fifth", "fuel per fifth"}
    died = fuel.copy()
    died[130:] = NAN                                               # died out after row 130
    found = rc.fuel_over(died)
    assert found["fuel early"] == pytest.approx(0.0295) and found["fuel"] == pytest.approx(0.1145)
    assert math.isnan(found["fuel last fifth"]) and math.isnan(found["fuel per fifth"][4])
    assert found["fuel per fifth"][3] == pytest.approx(0.1245)     # rows 121 to 130 only
    made = rc.fuel_over(series_of(0.2, 0.3, 0.05))                 # the made-up runs of these tests
    assert made["fuel"] == pytest.approx(0.2) and made["fuel early"] == pytest.approx(0.3)
    assert made["fuel last fifth"] == pytest.approx(0.05) and made["fuel third fifth"] == pytest.approx(0.3)


# ---------------------------------------------------------------------------------------------- slopes


def test_slopes_match_a_hand_count(monkeypatch):
    """Two steps of three predators each by hand, against a least-squares line with a level per step."""
    for module in (rc, before):
        monkeypatch.setattr(module, "MIN_STEPS", 6)
    fuel = [np.array([0.0, 0.5, 1.0]), np.array([0.2, 0.0, 0.0])]
    y = {"food": [np.array([5.0, 0.0, 0.0]), np.array([5.0, 0.0, 5.0])],
         "hunt": [np.array([0.16, 0.12, 0.08]), np.array([0.20, 0.25, 0.24])],
         "saved": [np.array([0.0, 0.006, 0.013]), np.array([0.003, 0.0, 0.001])],
         "members": [np.array([7.0, 11, 14]), np.array([9.0, 6, 8])],
         "births": [np.array([1.0, 0, 0]), np.array([0.0, 1, 0])],
         "deaths": [np.array([0.0, 0, 1]), np.array([0.0, 0, 0])],
         "arrivals": [np.array([-1.0, 1, 2]), np.array([1.0, 0, -1])],
         "hunters": [np.array([7.0, 8, 6]), np.array([9.0, 6, 7])],
         "guest": [np.array([0.0, 1, 1]), np.array([0.0, 0, 1])],
         "heir": [np.array([0.0, 0, 0]), np.array([0.0, 0, 0])],
         "fire": [np.array([0.0, 0.006, 0.013]), np.array([0.003, 0.0, 0.001])],
         "outsider": [np.array([0.0, 0, 0]), np.array([0.0, 0, 0])],
         "born_outsider": [np.array([0.0, 0, 0]), np.array([0.0, 0, 0])],
         "move": [np.array([1.0, 0.5, 0.1]), np.array([0.3, 0.9, 0.8])]}
    tally = np.zeros(len(SUMS))
    for step in range(2):
        now = [3.0, fuel[step].sum(), (fuel[step] ** 2).sum()]
        for name in MEASURES:
            now += [y[name][step].sum(), (fuel[step] * y[name][step]).sum()]
        fixed_world._add_step(tally, np.array(now))
    out = rc.slopes_of(tally.tolist())
    centred = np.concatenate([f - f.mean() for f in fuel])
    line = {name: np.polyfit(centred, np.concatenate([v - v.mean() for v in values]), 1)[0]
            for name, values in y.items()}
    assert out["food"] == pytest.approx(line["hunt"]) and out["food as caught"] == pytest.approx(line["food"])
    assert out["warmth"] == pytest.approx(line["saved"]) and out["members"] == pytest.approx(line["members"])
    assert out["births"] == pytest.approx(line["births"]) and out["deaths"] == pytest.approx(line["deaths"])
    assert out["births less deaths"] == pytest.approx(line["births"] - line["deaths"])
    assert out["births less deaths"] < 0 < out["deaths"]
    assert out["arrivals"] == pytest.approx(line["arrivals"]) and out["arrivals"] > 0
    assert out["hunters"] == pytest.approx(line["hunters"]) and out["hunters"] < out["members"]
    assert out["guest"] == pytest.approx(line["guest"])
    assert out["following"] == pytest.approx(line["move"]) and out["following"] < 0
    assert out["food and warmth"] == pytest.approx(line["hunt"] + line["saved"])
    assert out["net"] == pytest.approx(line["hunt"] + line["saved"] - rc.PRICE)
    assert out["net / cost"] == pytest.approx(out["net"] / rc.PRICE) and out["food / cost"] == out["food"] / rc.PRICE
    assert out["steps"] == 6 and out["fuel"] == pytest.approx(np.concatenate(fuel).mean())
    assert out["spread"] == pytest.approx((centred ** 2).mean())
    assert out["members around a predator"] == pytest.approx(55 / 6)
    assert out["hunters on its ground"] == pytest.approx(43 / 6)
    assert out["share of guests"] == pytest.approx(3 / 6) and out["warmth per step"] == pytest.approx(0.023 / 6)
    assert out["trait for following"] == pytest.approx(3.6 / 6)
    same = before.slopes_of(tally.tolist())                        # every slope of the test before, unchanged
    assert all(out[key] == value for key, value in same.items())


def test_made_up_sums_give_the_slopes_asked_for():
    out = rc.slopes_of(sums_for(food=-0.03, warmth=0.013, arrivals=0.002, caught=-0.02, hunters=0.5, guests=0.3,
                                guest=0.2, trait=0.7, following=-0.4, births=-0.002, deaths=0.003))
    assert out["food"] == pytest.approx(-0.03) and out["warmth"] == pytest.approx(0.013)
    assert out["arrivals"] == pytest.approx(0.002) and out["food as caught"] == pytest.approx(-0.02)
    assert out["members"] == pytest.approx(2.0) and out["food and warmth"] == pytest.approx(-0.017)
    assert out["hunters"] == pytest.approx(0.5) and out["guest"] == pytest.approx(0.2)
    assert out["following"] == pytest.approx(-0.4) and out["trait for following"] == pytest.approx(0.7)
    assert out["births less deaths"] == pytest.approx(-0.005)
    assert out["share of guests"] == pytest.approx(0.3)
    assert out["hunters on its ground"] == pytest.approx(7.5) and out["members around a predator"] == pytest.approx(8)
    assert out["warmth per step"] == pytest.approx(0.001)
    spared = rc.slopes_of(sums_for(**SPARED))                      # the made-up runs: just below the fuel's cost
    assert spared["net"] == pytest.approx(0.011 - rc.PRICE) and -0.11 < spared["net / cost"] < -0.09
    assert spared["births less deaths"] == pytest.approx(-0.002)


def test_no_slope_with_too_few_steps_or_with_hardly_any_spread_of_fuel():
    few = rc.slopes_of(sums_for(steps=rc.MIN_STEPS - 1, trait=0.8, following=-0.2))
    assert few["steps"] == rc.MIN_STEPS - 1 and few["fuel"] == pytest.approx(0.01)
    assert few["spread"] == pytest.approx(0.004) and few["share of guests"] == 0
    assert few["trait for following"] == pytest.approx(0.8)    # an average, not a slope: it has a value
    assert all(math.isnan(few[k]) for k in (*rc.SLOPES, "food and warmth", "net", "net / cost", "food / cost",
                                            "births less deaths"))
    assert math.isfinite(rc.slopes_of(sums_for(steps=rc.MIN_STEPS))["net"])
    flat = rc.slopes_of(sums_for(spread=rc.MIN_SPREAD / 2))
    assert flat["spread"] == pytest.approx(rc.MIN_SPREAD / 2) and all(math.isnan(flat[k]) for k in rc.SLOPES)
    assert math.isfinite(rc.slopes_of(sums_for(spread=rc.MIN_SPREAD * 1.01))["following"])
    nothing = rc.slopes_of([0.0] * len(SUMS))
    assert nothing["steps"] == 0 and math.isnan(nothing["fuel"]) and math.isnan(nothing["net"])
    assert math.isnan(nothing["spread"]) and math.isnan(nothing["trait for following"])


def test_pooled_slopes_add_the_sums_of_the_runs_that_did_not_die_out():
    other = dict(food=-0.1, warmth=0.0, steps=1.5e7)
    ev = runs(slopes={(rc.TESTED, 0.0): (5, other)})
    pooled = rc.table_of(ev)["slopes, runs pooled"][rc.TESTED]
    weight = 5 * 1.5e7 / (5 * 1.5e7 + 15 * 5e6)                # same mean and spread of fuel: weighted by the steps
    assert pooled["from 0"]["rare"]["food"] == pytest.approx(weight * -0.1 + (1 - weight) * -0.002)
    assert pooled["from 0"]["rare"]["steps"] == 5 * 1.5e7 + 15 * 5e6
    assert pooled["from 1"]["rare"]["food"] == pytest.approx(-0.002)
    assert math.isnan(pooled["from 0"]["common"]["food"]) and pooled["from 0"]["common"]["steps"] == 0
    assert pooled["both starts"]["rare"]["steps"] == 5 * 1.5e7 + 35 * 5e6
    assert set(pooled) == {"both starts", "from 0", "from 1"}
    gone = rc.table_of(runs(slopes={(rc.TESTED, 0.0): (5, other)}, died={(rc.TESTED, 0.0): 5}))
    assert gone["slopes, runs pooled"][rc.TESTED]["from 0"]["rare"]["food"] == pytest.approx(-0.002)
    assert rc.pooled([one(rc.TESTED, 0.0, 0.5, died=True)], "rare") == [0.0] * len(SUMS)


# ---------------------------------------------------------------------------------------------- tests and verdict


def test_the_registered_tests_and_the_verdict():
    result, tests = verdict()                  # lost with a tenth of the fuel mutations, and lost with no moves
    assert result == "BOTH" and list(tests) == ["reference", rc.TEST_A, rc.TEST_B]
    assert tests["reference"] == {
        rc.STAYS: True, rc.FIRE_LOST: True, rc.BIRTH_ABOVE: True, rc.HIGHER: True, "holds": True,
        "kept runs in the tested setting, from 0 and 1": [20, 20],
        "lost runs with a random fire, from 0 and 1": [20, 20],
        "runs above the bar for lost with random birth, from 0 and 1": [20, 20]}
    assert tests[rc.TEST_A] == {
        rc.A_LOST: True, rc.A_LOWER: True, rc.A_CONTRAST: True, rc.A_ABOVE: False, rc.A_NEAR: False,
        rc.A_SETTLED: False, "outcome": "LOST", "lost runs, from 0 and 1": [20, 20],
        "runs above the bar for lost, from 0 and 1": [0, 0],
        "kept runs in the tested setting with a tenth of the fuel mutations, from 0 and 1": [20, 20],
        "mean fuel less that at the usual rate, from 0 and 1": [pytest.approx(0.05 - 0.2795)] * 2,
        "change of fuel from the third fifth to the last fifth, from 0 and 1": [pytest.approx(-0.11)] * 2}
    assert tests[rc.TEST_B] == {
        rc.B_LOST: True, rc.B_LOWER: True, rc.B_CONTRAST: True, rc.B_ABOVE: False, rc.B_NEAR: False,
        "outcome": "LOST", "lost runs, from 0 and 1": [20, 20], "runs above the bar for lost, from 0 and 1": [0, 0],
        "kept runs with no moves and newborns near their mother, from 0 and 1": [20, 20],
        "mean fuel less that with moves, from 0 and 1": [pytest.approx(0.04 - 0.2795)] * 2}


HOLDS_A, HOLDS_B = {rc.BIRTH_FEWER: 0.27}, {rc.STILL_BIRTH: 0.27}


@pytest.mark.parametrize("fuel, a, b, result", (
    ({}, "LOST", "LOST", "BOTH"),
    (HOLDS_B, "LOST", "HOLDS", "SUPPLY"),
    (HOLDS_A, "HOLDS", "LOST", "MOVES"),
    ({**HOLDS_A, **HOLDS_B}, "HOLDS", "HOLDS", "NEITHER")))
def test_the_four_verdicts(fuel, a, b, result):
    found, tests = verdict(fuel=fuel)
    assert found == result and tests["reference"]["holds"]
    assert (tests[rc.TEST_A]["outcome"], tests[rc.TEST_B]["outcome"]) == (a, b)
    if a == "HOLDS":
        assert failing(tests, rc.TEST_A, A_PARTS) == [rc.A_LOST, rc.A_LOWER]
        assert tests[rc.TEST_A]["mean fuel less that at the usual rate, from 0 and 1"] == [pytest.approx(0.0)] * 2
    if b == "HOLDS":
        assert failing(tests, rc.TEST_B, B_PARTS) == [rc.B_LOST, rc.B_LOWER]


STILL_FALLING = {"fuel": {rc.BIRTH_FEWER: 0.26}, "late": {rc.BIRTH_FEWER: 0.18}, "step": 0}
NO_GAP_A = {"fuel": {rc.BIRTH_FEWER: 0.15, rc.BIRTH: 0.24}, "step": 0}
NO_GAP_B = {"fuel": {rc.STILL_BIRTH: 0.15, rc.BIRTH: 0.24}, "step": 0}


@pytest.mark.parametrize("settings, missing", (
    ({"high": {(rc.BIRTH_FEWER, 0.0): 3}}, [rc.A_LOST, rc.A_ABOVE, rc.A_NEAR, rc.A_SETTLED]),  # lost in 17 from one
    ({"high": {(rc.BIRTH_FEWER, 1.0): 3}}, [rc.A_LOST, rc.A_ABOVE, rc.A_NEAR, rc.A_SETTLED]),  # start
    (NO_GAP_A, [rc.A_LOWER, rc.A_ABOVE, rc.A_NEAR, rc.A_SETTLED]),     # lost at the bar, but 0.09 below the usual
    ({"low": {(rc.TESTED_FEWER, 0.0): 3}}, [rc.A_CONTRAST, rc.A_ABOVE, rc.A_NEAR, rc.A_SETTLED]),  # the tested
    ({"low": {(rc.TESTED_FEWER, 1.0): 3}}, [rc.A_CONTRAST, rc.A_ABOVE, rc.A_NEAR, rc.A_SETTLED]),  # setting loses it
    ({"fuel": HOLDS_A, "low": {(rc.BIRTH_FEWER, 0.0): 3}}, [rc.A_LOST, rc.A_LOWER, rc.A_ABOVE]),   # above in 17
    ({"fuel": {rc.BIRTH_FEWER: 0.2}, "step": 0}, [rc.A_LOST, rc.A_LOWER, rc.A_NEAR]),  # not lost, but 0.07 lower
    (STILL_FALLING, [rc.A_LOST, rc.A_LOWER, rc.A_SETTLED]),        # as high as at the usual rate, but still falling
    ({"values": {(rc.BIRTH_FEWER, 0.0): [0.27] * 20}}, [rc.A_LOST, rc.A_LOWER, rc.A_ABOVE, rc.A_NEAR,
                                                        rc.A_SETTLED])))       # lost from one start, held from one
def test_what_leaves_test_a_undecided(settings, missing):
    found, tests = verdict(**settings)
    assert found == "UNDECIDED" and tests["reference"]["holds"]
    assert tests[rc.TEST_A]["outcome"] == "UNDECIDED" and failing(tests, rc.TEST_A, A_PARTS) == missing
    assert tests[rc.TEST_B]["outcome"] == "LOST"                   # the other test still has its outcome


@pytest.mark.parametrize("settings, missing", (
    ({"high": {(rc.STILL_BIRTH, 0.0): 3}}, [rc.B_LOST, rc.B_ABOVE, rc.B_NEAR]),
    ({"high": {(rc.STILL_BIRTH, 1.0): 3}}, [rc.B_LOST, rc.B_ABOVE, rc.B_NEAR]),
    (NO_GAP_B, [rc.B_LOWER, rc.B_ABOVE, rc.B_NEAR]),
    ({"low": {(rc.STILL, 0.0): 3}}, [rc.B_CONTRAST, rc.B_ABOVE, rc.B_NEAR]),   # no moves loses helping also where
    ({"low": {(rc.STILL, 1.0): 3}}, [rc.B_CONTRAST, rc.B_ABOVE, rc.B_NEAR]),   # newborns start near their mother
    ({"fuel": HOLDS_B, "low": {(rc.STILL_BIRTH, 1.0): 3}}, [rc.B_LOST, rc.B_LOWER, rc.B_ABOVE]),
    ({"fuel": {rc.STILL_BIRTH: 0.2}, "step": 0}, [rc.B_LOST, rc.B_LOWER, rc.B_NEAR])))
def test_what_leaves_test_b_undecided(settings, missing):
    found, tests = verdict(**settings)
    assert found == "UNDECIDED" and tests["reference"]["holds"]
    assert tests[rc.TEST_B]["outcome"] == "UNDECIDED" and failing(tests, rc.TEST_B, B_PARTS) == missing
    assert tests[rc.TEST_A]["outcome"] == "LOST"


def test_an_undecided_test_leaves_the_verdict_undecided_whatever_the_other_says():
    for fuel in ({}, HOLDS_B):
        found, tests = verdict(fuel=fuel, high={(rc.BIRTH_FEWER, 0.0): 3})
        assert found == "UNDECIDED" and tests[rc.TEST_B]["outcome"] == ("HOLDS" if fuel else "LOST")
    for fuel in ({}, HOLDS_A):
        found, tests = verdict(fuel=fuel, high={(rc.STILL_BIRTH, 0.0): 3})
        assert found == "UNDECIDED" and tests[rc.TEST_A]["outcome"] == ("HOLDS" if fuel else "LOST")
    assert rc.outcome_of((True, True), (False,)) == "LOST" and rc.outcome_of((True, False), (True, True)) == "HOLDS"
    assert rc.outcome_of((True, False), (True, False)) == "UNDECIDED"


def test_the_bars_of_the_tests():
    for arm, key in ((rc.TESTED, "low"), (rc.FIRE, "high"), (rc.BIRTH, "low"), (rc.TESTED_FEWER, "low"),
                     (rc.STILL, "low"), (rc.BIRTH_FEWER, "high"), (rc.STILL_BIRTH, "high")):
        assert verdict(**{key: {(arm, st): 2 for st in rc.STARTS}})[0] == "BOTH"   # 18 of 20 from each start
    mostly = {(rc.BIRTH_FEWER, st): [0.05] * 18 + [0.3] * 2 for st in rc.STARTS}
    found, tests = verdict(values=mostly)
    assert found == "BOTH" and tests[rc.TEST_A]["lost runs, from 0 and 1"] == [18, 18]
    held = verdict(fuel=HOLDS_A, low={(rc.BIRTH_FEWER, st): 2 for st in rc.STARTS})     # above the bar in 18 of 20
    assert held[0] == "MOVES" and held[1][rc.TEST_A]["runs above the bar for lost, from 0 and 1"] == [18, 18]
    at = verdict(fuel={rc.BIRTH_FEWER: rc.LOST, rc.STILL_BIRTH: rc.LOST}, step=0)  # exactly at the bar: lost
    assert at[0] == "BOTH" and at[1][rc.TEST_A]["runs above the bar for lost, from 0 and 1"] == [0, 0]
    over_bar = verdict(fuel={rc.BIRTH_FEWER: rc.LOST + 1e-9}, step=0)              # just above it: not lost, and not
    assert over_bar[0] == "UNDECIDED" and over_bar[1][rc.TEST_A][rc.A_ABOVE]       # near the usual rate either
    gone = verdict(died={(rc.BIRTH_FEWER, 0.0): 3})                # a run that died out is not a run without helping
    assert gone[0] == "UNDECIDED" and gone[1][rc.TEST_A]["lost runs, from 0 and 1"] == [17, 20]
    assert not gone[1][rc.TEST_A][rc.A_LOWER]                      # too few runs to compare
    assert verdict(died={(rc.BIRTH_FEWER, 0.0): 2, (rc.STILL_BIRTH, 1.0): 2, (rc.TESTED_FEWER, 0.0): 2,
                         (rc.STILL, 1.0): 2, (rc.BIRTH, 0.0): 2})[0] == "BOTH"
    few = verdict(fuel={**HOLDS_A, **HOLDS_B}, died={(rc.BIRTH, 1.0): 2})          # 18 runs to compare with: enough
    assert few[0] == "NEITHER"
    assert verdict(died={(rc.STILL, 1.0): 3})[0] == "UNDECIDED"    # nor is it a run with helping


def test_a_difference_of_less_than_the_step_does_not_count(monkeypatch):
    monkeypatch.setattr(rc, "STEP", 0.125)                         # a step that is exact in binary
    usual = {rc.BIRTH: 0.5}
    for arm, name, key in ((rc.BIRTH_FEWER, rc.TEST_A, "mean fuel less that at the usual rate, from 0 and 1"),
                           (rc.STILL_BIRTH, rc.TEST_B, "mean fuel less that with moves, from 0 and 1")):
        held = verdict(fuel={**usual, arm: 0.4375}, step=0)
        assert held[1][name]["outcome"] == "HOLDS" and held[1][name][key] == [-0.0625] * 2
        lower = verdict(fuel={**usual, arm: 0.375}, step=0)        # lower by exactly the step
        assert lower[1][name]["outcome"] == "UNDECIDED" and lower[1][name][key] == [-0.125] * 2
        one_start = verdict(fuel={**usual, arm: 0.4375}, values={(arm, 1.0): [0.3] * 20}, step=0)
        assert one_start[1][name]["outcome"] == "UNDECIDED"        # lower from one start
        higher = verdict(fuel={**usual, arm: 0.5625}, step=0)      # higher is not lower
        assert higher[1][name]["outcome"] == "HOLDS"
    settled = {"fuel": {rc.BIRTH_FEWER: 0.5, rc.BIRTH: 0.5}, "early": {rc.BIRTH_FEWER: 0.5}, "step": 0}
    held = verdict(**{**settled, "late": {rc.BIRTH_FEWER: 0.4375}})
    change = "change of fuel from the third fifth to the last fifth, from 0 and 1"
    assert held[1][rc.TEST_A]["outcome"] == "HOLDS" and held[1][rc.TEST_A][change] == [pytest.approx(-0.0833333333)] * 2
    fell = verdict(**{**settled, "late": {rc.BIRTH_FEWER: 0.40625}})           # third fifth 0.53125: a fall of 0.125
    assert fell[1][rc.TEST_A]["outcome"] == "UNDECIDED" and fell[1][rc.TEST_A][change] == [pytest.approx(-0.125)] * 2
    assert failing(fell[1], rc.TEST_A, A_PARTS) == [rc.A_LOST, rc.A_LOWER, rc.A_SETTLED]
    rose = verdict(**{**settled, "late": {rc.BIRTH_FEWER: 0.75}})
    assert rose[1][rc.TEST_A]["outcome"] == "HOLDS"                # a rise is not a fall


@pytest.mark.parametrize("settings, missing", (
    ({"low": {(rc.TESTED, 0.0): 3}}, [rc.STAYS]),                  # the tested setting loses helping
    ({"low": {(rc.TESTED, 1.0): 3}}, [rc.STAYS]),
    ({"high": {(rc.FIRE, 0.0): 3}}, [rc.FIRE_LOST]),               # the random fire keeps some
    ({"high": {(rc.FIRE, 1.0): 3}}, [rc.FIRE_LOST]),
    ({"low": {(rc.BIRTH, 0.0): 3}}, [rc.BIRTH_ABOVE]),             # with random birth lost in 3 runs: above in 17
    ({"low": {(rc.BIRTH, 1.0): 3}}, [rc.BIRTH_ABOVE]),
    ({"fuel": {rc.BIRTH: 0.155}}, [rc.HIGHER]),                    # above the bar, but 0.095 above the random fire
    ({"fuel": {rc.BIRTH: 0.05}}, [rc.BIRTH_ABOVE, rc.HIGHER]),     # lost at the usual rate: nothing to explain
    ({"died": {(rc.BIRTH, 0.0): 3}}, [rc.BIRTH_ABOVE, rc.HIGHER])))
def test_what_fails_the_reference(settings, missing):
    result, tests = verdict(**settings)
    assert result == "INVALID: the reference does not hold" and not tests["reference"]["holds"]
    assert failing(tests, "reference", R_PARTS) == missing


def test_the_reference_comes_before_the_tests():
    result, tests = verdict(low={(rc.TESTED, 0.0): 3})
    assert result.startswith("INVALID") and tests[rc.TEST_A]["outcome"] == tests[rc.TEST_B]["outcome"] == "LOST"
    result, tests = verdict(fuel={**HOLDS_A, **HOLDS_B}, high={(rc.FIRE, 0.0): 3})
    assert result.startswith("INVALID") and tests[rc.TEST_A]["outcome"] == tests[rc.TEST_B]["outcome"] == "HOLDS"


def test_the_verdict_reads_the_second_half():
    """Rows 21 to 40 and the last fifth of the arms are outside the verdict, but for the part of test A on a fall
    still under way."""
    early = {arm: 0.1 if FUEL[arm] > 0.2 else 0.3 for arm in rc.ARMS}
    assert verdict(early=early)[0] == "BOTH"
    late = {arm: 0.1 if FUEL[arm] > 0.2 else 0.3 for arm in rc.ARMS if arm != rc.BIRTH_FEWER}
    assert verdict(late=late)[0] == "BOTH"
    table = rc.table_of(runs(early=early))
    assert table[rc.KEPT_RUNS]["early"][rc.TESTED] == [0, 0] and table[rc.KEPT_RUNS]["second half"][rc.TESTED] == [
        20, 20]
    assert table[rc.LOST_RUNS]["early"][rc.FIRE] == [0, 0] and table[rc.LOST_RUNS]["last fifth"][rc.FIRE] == [20, 20]
    for arm in (rc.FIRE_FEWER, rc.BIRTH_START):                    # two arms that no test of the verdict reads
        assert verdict(fuel={arm: 0.5})[0] == "BOTH"


def test_fuel_exactly_at_a_bar_counts_and_a_run_that_died_out_does_not():
    table = rc.table_of(runs(fuel={rc.TESTED: rc.KEPT, rc.FIRE: rc.LOST}, step=0))
    for window in rc.WINDOWS:
        assert table[rc.KEPT_RUNS][window][rc.TESTED] == [20, 20] and table[rc.LOST_RUNS][window][rc.FIRE] == [20, 20]
        assert table[rc.ABOVE_RUNS][window][rc.FIRE] == [0, 0] and table[rc.ABOVE_RUNS][window][rc.TESTED] == [20, 20]
    table = rc.table_of(runs(fuel={rc.TESTED: rc.KEPT - 1e-9, rc.FIRE: rc.LOST + 1e-9}, step=0))
    assert table[rc.KEPT_RUNS]["second half"][rc.TESTED] == [0, 0]
    assert table[rc.LOST_RUNS]["second half"][rc.FIRE] == [0, 0]
    assert table[rc.ABOVE_RUNS]["second half"][rc.FIRE] == [20, 20]
    table = rc.table_of(runs(died={(rc.TESTED, 0.0): 3, (rc.FIRE, 1.0): 4, (rc.BIRTH, 1.0): 1}))
    assert table[rc.KEPT_RUNS]["second half"][rc.TESTED] == [17, 20]
    assert table[rc.LOST_RUNS]["early"][rc.FIRE] == [20, 16] == table[rc.LOST_RUNS]["second half"][rc.FIRE]
    assert table[rc.ABOVE_RUNS]["second half"][rc.BIRTH] == [20, 19]
    assert table["died out"][rc.TESTED + ", from 0"] == 3 and table["died out"][rc.FIRE + ", from 1"] == 4
    assert table["mean fuel"]["second half"][rc.FIRE + ", from 0"] == pytest.approx(0.06)
    assert set(table["mean fuel"]) == set(rc.WINDOWS) and len(table["mean fuel"]["early"]) == 18


def test_missing_runs_are_refused():
    with pytest.raises(RuntimeError, match="runs are missing"):
        rc.table_of(runs()[1:])


def test_the_order_of_the_runs_on_file_does_not_matter():
    """The workers write the runs in the order in which they finish; every mean and every pooled sum is taken over
    the runs in the order of their number."""
    ev = runs(late={rc.BIRTH: [0.2 + 0.003 * s for s in range(20)]},
              slopes={(rc.BIRTH, 1.0): (7, dict(food=-0.1, steps=1.5e7))})
    mixed = [ev[i] for i in np.random.default_rng(1).permutation(len(ev))]
    assert mixed != ev and json.dumps(rc.strict(rc.table_of(mixed))) == json.dumps(rc.strict(rc.table_of(ev)))
    assert [r["s"] for r in rc.arms_of(mixed)[rc.BIRTH, 1.0]] == list(range(20))


def test_a_comparison_needs_a_small_p_and_a_gap(monkeypatch):
    table = rc.table_of(runs())                                    # random fire 0.06, random birth from 0.27 on
    higher = table[rc.HIGHER]
    assert higher["shown"] and higher["from 0"]["gap"] == pytest.approx(0.2195) and higher["from 0"]["p"] < 1e-6
    assert higher["from 0"]["runs"] == [rc.SEEDS, rc.SEEDS] and higher["from 0"]["mean low"] == pytest.approx(0.06)
    assert table[rc.A_LOWER]["shown"] and table[rc.A_LOWER]["from 1"]["gap"] == pytest.approx(0.2295)
    assert table[rc.A_LOWER]["from 1"]["mean low"] == pytest.approx(0.05)
    assert table[rc.A_LOWER]["from 1"]["mean high"] == pytest.approx(0.2795)
    assert table[rc.B_LOWER]["shown"] and table[rc.B_LOWER]["from 0"]["gap"] == pytest.approx(0.2395)
    assert not table[rc.TESTED_LOWER]["shown"] and table[rc.TESTED_LOWER]["from 0"]["gap"] == pytest.approx(0.0)
    assert not table[rc.FEWER_HIGHER]["shown"] and table[rc.FEWER_HIGHER]["from 0"]["gap"] == pytest.approx(0.03)
    near = rc.table_of(runs(**NO_GAP_A))
    assert not near[rc.A_LOWER]["shown"] and near[rc.A_LOWER]["from 0"]["p"] < 0.01        # apart by 0.09
    split = {(rc.BIRTH_FEWER, 0.0): [0.0] * 10 + [0.5] * 10}       # a gap, with half the runs above the usual rate's
    compared = rc.table_of(runs(values=split))[rc.A_LOWER]
    assert compared["from 0"]["p"] > 0.4 and not compared["from 0"]["shown"] and compared["from 1"]["shown"]
    assert not compared["shown"] and compared["from 0"]["gap"] == pytest.approx(0.0295)
    for module in (rc, before):
        monkeypatch.setattr(module, "NEED", 5)                     # five against five without overlap, by hand:
    a, b = [0.10, 0.11, 0.12, 0.13, 0.14], [0.30, 0.31, 0.32, 0.33, 0.34]      # U = 0, mean 12.5, correction 0.5
    z = (0 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)
    out = rc.lower([one(rc.FIRE, 0.0, v) for v in a], [one(rc.BIRTH, 0.0, v) for v in b])
    assert out["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9) and out["shown"]
    few = rc.lower([one(rc.FIRE, 0.0, v, died=v < 0.11) for v in a], [one(rc.BIRTH, 0.0, v) for v in b])
    assert few["runs"] == [4, 5] and not few["shown"] and math.isnan(few["p"])
    same = before.lower([one(rc.FIRE, 0.0, v) for v in a], [one(rc.BIRTH, 0.0, v) for v in b])
    assert {k: v for k, v in same.items() if k != "shown"} == {k: v for k, v in out.items() if k != "shown"}


def test_near_compares_the_means_of_two_arms():
    table = rc.table_of(runs())
    assert set(table[rc.NEAR]) == {rc.BIRTH_FEWER, rc.STILL_BIRTH, rc.BIRTH_START}
    found = table[rc.NEAR][rc.BIRTH_FEWER]
    assert not found["holds"] and set(found) == {"from 0", "from 1", "holds"}
    assert found["from 0"] == {"runs": [20, 20], "mean": pytest.approx(0.05),
                               "mean of the reference": pytest.approx(0.2795),
                               "difference": pytest.approx(-0.2295), "holds": False}
    close = rc.table_of(runs(fuel={rc.BIRTH_FEWER: 0.24}, step=0))[rc.NEAR][rc.BIRTH_FEWER]
    assert close["holds"] and close["from 1"]["difference"] == pytest.approx(-0.03)
    few = rc.near([one(rc.BIRTH_FEWER, 0.0, 0.27, died=s < 3) for s in range(20)],
                  [one(rc.BIRTH, 0.0, 0.27) for _ in range(20)])
    assert few["runs"] == [17, 20] and not few["holds"] and math.isnan(few["difference"])
    assert few["mean"] == pytest.approx(0.27)


def phi(z):
    """The share of a normal distribution below z."""
    return 0.5 * math.erfc(-z / math.sqrt(2))


def change(made, first="fuel early", second="fuel last fifth"):
    return rc.change_of(made, first, second)


def test_a_change_needs_a_small_p_and_a_step(monkeypatch):
    """The paired test by hand. With n differences that all fall and no ties, the sum of the ranks of the rises is
    0, against a mean of n (n + 1) / 4 and a variance of n (n + 1) (2 n + 1) / 24, with a correction of 0.5."""
    early = [0.40 + 0.001 * s for s in range(20)]
    fallen = [v - 0.06 - 0.002 * s for s, v in enumerate(early)]   # every run falls, each by another amount
    found = change([one(rc.BIRTH, 0.0, 0.3, early=a, late=b) for a, b in zip(early, fallen)])
    z = (0 + 0.5 - 105) / math.sqrt(20 * 21 * 41 / 24)
    assert found["runs"] == 20 and found["change"] == pytest.approx(-0.079)
    assert found["mean before"] == pytest.approx(0.4095) and found["mean after"] == pytest.approx(0.3305)
    assert found["p of a fall"] == pytest.approx(phi(z), rel=1e-9) and found["p of a fall"] < 1e-4
    assert found["p of a rise"] > 0.9999 and found["fall shown"] and not found["rise shown"] and not found["holds"]
    old = before.change_of([one(rc.BIRTH, 0.0, 0.3, early=a, late=b) for a, b in zip(early, fallen)])
    assert (old["change"], old["p of a fall"], old["fall shown"]) == (found["change"], found["p of a fall"], True)
    risen = change([one(rc.BIRTH, 0.0, 0.3, early=b, late=a) for a, b in zip(early, fallen)])    # the mirror
    assert risen["p of a rise"] == pytest.approx(phi(z), rel=1e-9) and risen["rise shown"] and risen["holds"]
    assert not risen["fall shown"] and risen["change"] == pytest.approx(0.079)
    small = [v - 0.03 - 0.001 * s for s, v in enumerate(early)]    # every run falls, by 0.0395 on average
    found = change([one(rc.BIRTH, 0.0, 0.3, early=a, late=b) for a, b in zip(early, small)])
    assert found["p of a fall"] < 1e-4 and not found["fall shown"] and found["holds"]      # below the step
    mixed = [v + (0.3 if s % 2 else -0.5) + 0.001 * s for s, v in enumerate(early)]        # half rise, half fall more
    found = change([one(rc.BIRTH, 0.0, 0.3, early=a, late=b) for a, b in zip(early, mixed)])
    assert found["change"] < -rc.STEP and found["p of a fall"] > rc.P_BAR and not found["fall shown"]
    assert not found["holds"]                                      # a mean fall beyond the step, not shown as a fall
    same = change([one(rc.BIRTH, 0.0, 0.3) for _ in range(20)])    # no run changed at all
    assert same["change"] == 0 and same["holds"] and math.isnan(same["p of a fall"]) and not same["fall shown"]
    half = change([one(rc.BIRTH, 0.0, 0.3, early=0.5, late=0.5 if s < 10 else 0.25) for s in range(20)])
    assert half["runs"] == 20 and half["change"] == -0.125 and not half["holds"]
    assert math.isnan(half["p of a fall"]) and not half["fall shown"] and not half["rise shown"]
    most = change([one(rc.BIRTH, 0.0, 0.3, early=0.5, late=0.5 if s < 2 else 0.25) for s in range(20)])
    ties = (0 + 0.5 - 18 * 19 / 4) / math.sqrt(18 * 19 * 37 / 24 - (18 ** 3 - 18) / 48)    # 18 equal falls: one tie
    assert most["p of a fall"] == pytest.approx(phi(ties), rel=1e-9) and most["fall shown"]
    assert most["change"] == -0.225
    died = change([one(rc.BIRTH, 0.0, 0.3, early=a, late=b, died=s < 3)
                   for s, (a, b) in enumerate(zip(early, fallen))])
    assert died["runs"] == 17 and not died["holds"] and not died["fall shown"] and math.isnan(died["p of a fall"])
    assert died["change"] == pytest.approx(np.mean([b - a for a, b in zip(early, fallen)][3:]))
    monkeypatch.setattr(rc, "NEED", 5)                             # five runs, all falling: p = 0.0295, not shown
    five = change([one(rc.BIRTH, 0.0, 0.3, early=0.6, late=0.6 - d) for d in (0.1, 0.2, 0.3, 0.4, 0.5)])
    assert five["p of a fall"] == pytest.approx(phi((0 + 0.5 - 7.5) / math.sqrt(5 * 6 * 11 / 24)), rel=1e-9)
    assert 0.029 < five["p of a fall"] < 0.030 and not five["fall shown"] and five["change"] == pytest.approx(-0.3)


def test_the_two_changes_are_in_the_table_for_every_arm_and_start():
    table = rc.table_of(runs(late={rc.BIRTH: 0.2, (rc.TESTED, 1.0): 0.3}))
    fall, settle = table[rc.FALL], table[rc.SETTLE]
    assert set(fall) == set(settle) == set(rc.ARMS) and set(fall[rc.BIRTH]) == {"from 0", "from 1"}
    found = fall[rc.BIRTH_FEWER]["from 0"]                         # from rows 21 to 40 to the second half
    assert found["change"] == pytest.approx(0.05 - 0.27) and found["fall shown"] and not found["holds"]
    assert found["mean before"] == pytest.approx(0.27) and found["mean after"] == pytest.approx(0.05)
    assert fall[rc.BIRTH]["from 0"]["change"] == pytest.approx(0.0, abs=1e-12)     # the last fifth is not read here
    assert fall[rc.TESTED]["from 1"]["change"] == pytest.approx(0.0, abs=1e-12)
    found = settle[rc.BIRTH]["from 0"]                             # from the third fifth to the last fifth
    third = [(v + (100 * v - 40 * 0.2) / 60) / 2 for v in (0.27 + 0.001 * s for s in range(20))]
    assert found["mean before"] == pytest.approx(np.mean(third)) and found["mean after"] == pytest.approx(0.2)
    assert found["change"] == pytest.approx(0.2 - np.mean(third)) and not found["holds"]
    assert settle[rc.TESTED]["from 1"]["fall shown"] and not settle[rc.TESTED]["from 0"]["fall shown"]
    assert settle[rc.BIRTH_FEWER]["from 1"]["change"] == pytest.approx(0.05 - (0.27 + 0.05) / 2)


def test_the_tests_outside_the_verdict():
    seconds = rc.seconds_of(rc.table_of(runs()))
    assert list(seconds) == [S_THREE, S_FALL, S_TESTED_FALL, S_START, S_NET, S_GROWTH]
    assert seconds[S_THREE] == {"holds": True, "kept runs in the tested setting, from 0 and 1": [20, 20],
                                "lost runs with a random fire, from 0 and 1": [20, 20],
                                "lost runs with random birth, from 0 and 1": [20, 20]}
    assert seconds[S_FALL]["holds"] and seconds[S_FALL]["change from 0 and 1"] == [pytest.approx(-0.22)] * 2
    assert all(p < 1e-4 for p in seconds[S_FALL]["p of a fall from 0 and 1"])
    assert set(seconds[S_FALL]) == {"holds", "change from 0 and 1", "p of a fall from 0 and 1"}
    assert not seconds[S_TESTED_FALL]["holds"]
    assert seconds[S_START] == {"holds": True, rc.LOST_RUNS: [20, 20], rc.KEPT_RUNS: [0, 0]}
    assert seconds[S_NET]["holds"] and -0.11 < seconds[S_NET]["slope per state"]["rare"] < -0.09
    assert math.isnan(seconds[S_NET]["slope per state"]["common"])
    assert seconds[S_GROWTH]["holds"] and seconds[S_GROWTH]["slope per state"]["rare"] == pytest.approx(-0.002)
    other = rc.seconds_of(rc.table_of(runs(
        fuel={rc.BIRTH_FEWER: 0.26, rc.TESTED_FEWER: 0.28, rc.BIRTH_START: 0.2}, early={rc.TESTED_FEWER: 0.5},
        high={(rc.FIRE_FEWER, 1.0): 3}, low={(rc.BIRTH_START, 0.0): 19},
        slopes={(rc.BIRTH, st): (20, dict(warmth=0.02, births=0.001, deaths=-0.001)) for st in rc.STARTS})))
    assert other[S_THREE] == {"holds": False, "kept runs in the tested setting, from 0 and 1": [20, 20],
                              "lost runs with a random fire, from 0 and 1": [20, 17],
                              "lost runs with random birth, from 0 and 1": [0, 0]}
    assert not other[S_FALL]["holds"] and other[S_FALL]["change from 0 and 1"] == [pytest.approx(-0.0005)] * 2
    assert other[S_TESTED_FALL]["holds"]                           # from 0.5 to 0.28 on, in every run
    assert other[S_TESTED_FALL]["change from 0 and 1"] == [pytest.approx(0.2895 - 0.5)] * 2
    assert other[S_START] == {"holds": False, rc.LOST_RUNS: [19, 0], rc.KEPT_RUNS: [0, 0]}
    assert not other[S_NET]["holds"] and other[S_NET]["slope per state"]["rare"] > 0
    assert not other[S_GROWTH]["holds"] and other[S_GROWTH]["slope per state"]["rare"] == pytest.approx(0.002)
    none = rc.seconds_of(rc.table_of(runs(slopes={(rc.BIRTH, st): (20, dict(steps=1000.0)) for st in rc.STARTS})))
    assert not none[S_NET]["holds"] and not none[S_GROWTH]["holds"]        # no state has a slope: not shown
    assert all(math.isnan(v) for v in none[S_NET]["slope per state"].values())


def test_a_sign_holds_in_every_state_that_has_a_slope():
    def table(rare, common):
        ev = runs()
        for r in ev:
            if r["arm"] == rc.BIRTH:
                kept = dict(zip(SUMS, sums_for(**{**SPARED, "warmth": common, "mean": 0.4})))
                r["sums"] = {**r["sums"], "rare": sums_for(**{**SPARED, "warmth": rare}),
                             "common": [kept[name] for name in SUMS]}
        return rc.table_of(ev)

    both = rc.sign_of(table(0.013, 0.012), rc.BIRTH, "net / cost")
    assert both["holds"] and both["slope per state"]["common"] == pytest.approx((0.01 - rc.PRICE) / rc.PRICE)
    assert math.isnan(both["slope per state"]["between"])
    assert not rc.sign_of(table(0.013, 0.02), rc.BIRTH, "net / cost")["holds"]
    assert not rc.sign_of(table(0.02, 0.013), rc.BIRTH, "net / cost")["holds"]
    assert not rc.sign_of(table(0.013, rc.PRICE + 0.002), rc.BIRTH, "net / cost")["holds"]     # 0 is not below 0
    assert rc.sign_of(table(0.02, 0.02), rc.BIRTH, "births less deaths")["holds"]  # another slope of the same runs


def test_fifth_by_fifth():
    table = rc.table_of(runs(died={(rc.BIRTH_FEWER, 1.0): 2}))
    fifths = table["fifth by fifth"]
    assert len(fifths) == 18 and set(fifths[rc.BIRTH + ", from 0"]) == {"mean fuel", "kept", "lost", "in between"}
    found = fifths[rc.BIRTH_FEWER + ", from 0"]                    # 0.27 over the first half, 0.05 over the second
    assert found["mean fuel"] == [pytest.approx(v) for v in (0.27, 0.27, 0.16, 0.05, 0.05)]
    assert found["kept"] == [20, 20, 0, 0, 0] and found["lost"] == [0, 0, 0, 20, 20]
    assert found["in between"] == [0, 0, 20, 0, 0]
    assert fifths[rc.BIRTH_FEWER + ", from 1"]["kept"] == [18, 18, 0, 0, 0]        # two died out
    assert fifths[rc.TESTED + ", from 1"]["kept"] == [20] * 5 and fifths[rc.FIRE + ", from 0"]["lost"] == [20] * 5
    assert fifths[rc.TESTED + ", from 0"]["mean fuel"] == [pytest.approx(0.5095)] * 5
    none = rc.fifths_of([one(rc.BIRTH, 0.0, 0.3, died=True)])
    assert none["kept"] == [0] * 5 and all(math.isnan(v) for v in none["mean fuel"])
    at = rc.fifths_of([one(rc.BIRTH, 0.0, rc.KEPT), one(rc.BIRTH, 0.0, rc.LOST), one(rc.BIRTH, 0.0, 0.2)])
    assert at["kept"] == [1] * 5 and at["lost"] == [1] * 5 and at["in between"] == [1] * 5     # the bars count


def test_warmer_against_colder_camps_by_hand():
    run = one(rc.TESTED, 0.0, 0.01)
    warmer = dict(zip(CAMP_SUMS, [0.0] * len(CAMP_SUMS)))
    warmer.update(steps=2000.0, fuel=400.0, food=250.0, hunt=240.0, saved=30.0, members=24000.0, births=10.0,
                  deaths=16.0, left=2.0, came=12.0, camps=200.0, camp_members=2000.0, camp_prey=3000.0,
                  hunters=15000.0, guest=800.0, heir=0.0, fire=30.0, outsider=0.0, born_outsider=0.0)
    run["camp sums"]["rare"]["warmer"] = [warmer[name] for name in CAMP_SUMS]
    out = rc.camps_of([run, one(rc.TESTED, 0.0, 0.01, died=True)], "rare")
    found = out["warmer"]
    assert found["share of the predator-steps"] == pytest.approx(2000 / (2000 + 5e6))
    assert found["members per camp"] == 10 and found["members around a predator"] == 12
    assert found["hunters on its ground"] == 7.5 and found["share of guests"] == 0.4
    assert found["prey on the ground"] == 15
    assert found["food caught"] == 0.125 and found["food from the hunt"] == 0.12 and found["warmth"] == 0.015
    assert found["fuel trait"] == 0.2 and found["fuel's cost"] == pytest.approx(0.2 * rc.PRICE)
    assert found["balance"] == pytest.approx(0.12 - UPKEEP + 0.015 - 0.2 * rc.PRICE)
    assert found["births per 1000"] == 5 and found["deaths per 1000"] == 8
    assert found["net arrivals per camp per 1000 steps"] == 50
    assert out["colder"]["members per camp"] == pytest.approx(5e6 / (CAMPS * rc.STEPS))
    assert out["colder"]["net arrivals per camp per 1000 steps"] == 0 and out["colder"]["prey on the ground"] == 20
    assert out["colder"]["share of guests"] == pytest.approx(0.3)
    empty = rc.camps_of([run], "common")
    assert all(math.isnan(v) for v in empty["warmer"].values())
    table = rc.table_of(runs())
    assert set(table["camps, runs pooled"]) == set(rc.ARMS)
    assert set(table["camps, runs pooled"][rc.BIRTH]) == set(STATES)
    assert math.isnan(rc.over(1.0, 0.0)) and math.isnan(rc.over(NAN, 2.0)) and rc.over(1.0, 2.0) == 0.5


def test_reported_measures():
    table = rc.table_of(runs(rates={(rc.BIRTH, 1.0): 0.006}, died={(rc.BIRTH_FEWER, 0.0): 5}))
    assert set(table["measures"]) == set(rc.ARMS)
    assert set(table["measures"][rc.BIRTH]) == {"both starts", "from 0", "from 1"}
    assert table["measures"][rc.TESTED]["both starts"]["fuel"] == pytest.approx(0.5 + 0.001 * 9.5)
    assert table["measures"][rc.TESTED]["from 1"]["fuel early"] == pytest.approx(0.5 + 0.001 * 9.5)
    assert table["measures"][rc.BIRTH_FEWER]["from 1"]["fuel third fifth"] == pytest.approx(0.16)
    assert table["measures"][rc.BIRTH]["from 0"]["moves"] == pytest.approx(0.004)
    assert table["measures"][rc.BIRTH]["from 1"]["moves"] == pytest.approx(0.006)
    assert table["measures"][rc.BIRTH]["both starts"]["moves"] == pytest.approx(0.005)
    assert table[rc.RATES][rc.BIRTH] == [pytest.approx(0.004), pytest.approx(0.006)]
    assert table[rc.RATES][rc.STILL] == [0.0, 0.0] == table[rc.RATES][rc.STILL_BIRTH]
    assert table["slopes, runs pooled"][rc.BIRTH]["both starts"]["rare"]["trait for following"] == pytest.approx(1.0)
    assert table["slopes, runs pooled"][rc.STILL]["both starts"]["rare"]["trait for following"] == 0
    assert table["slopes, runs pooled"][rc.STILL]["both starts"]["rare"]["share of guests"] == 0
    assert table["slopes, runs pooled"][rc.BIRTH]["both starts"]["rare"]["following"] == 0
    assert "r_c" not in rc.ARM_FIELDS                              # it takes a predator to hunt around its camp
    drawn = table["births and fuel mutations"]
    assert set(drawn) == set(rc.ARMS) and set(drawn[rc.BIRTH]) == {"both starts", "from 0", "from 1"}
    assert drawn[rc.BIRTH]["from 0"] == {
        "births up to the switch": 20 * 7000.0, "fuel mutations up to the switch": 20 * 70.0,
        "births after the switch": 20 * 28000.0, "fuel mutations after the switch": 20 * 280.0,
        "share up to the switch": pytest.approx(0.01), "share after the switch": pytest.approx(0.01)}
    assert drawn[rc.BIRTH_FEWER]["from 0"]["births after the switch"] == 15 * 28000.0      # five died out
    assert drawn[rc.BIRTH_FEWER]["both starts"]["share after the switch"] == pytest.approx(0.001)
    assert drawn[rc.BIRTH_FEWER]["both starts"]["share up to the switch"] == pytest.approx(0.01)
    assert drawn[rc.BIRTH_START]["from 1"]["births up to the switch"] == 0
    assert math.isnan(drawn[rc.BIRTH_START]["from 1"]["share up to the switch"])
    assert drawn[rc.BIRTH_START]["from 1"]["share after the switch"] == pytest.approx(0.001)


# ---------------------------------------------------------------------------------------------- the runs on file


def on_file(**settings):
    """Made-up rows for every registered run, with the registered seeds."""
    ev, count = runs(**settings), {}
    for r in ev:
        key = (r["arm"], r["start"])
        r["s"] = count[key] = count.get(key, -1) + 1
        r["seed"] = rc.seed_of(r["arm"], r["start"], r["s"])
    return ev


def changed(ev, arm, s, **new):
    return [{**r, **new} if (r["arm"], r["s"]) == (arm, s) else r for r in ev]


def with_sum(r, state, kind, name, value):
    """The camp sums of a run with one sum changed."""
    camps = {st: {k: list(v) for k, v in by_class.items()} for st, by_class in r["camp sums"].items()}
    camps[state][kind][CAMP_SUMS.index(name)] = value
    return camps


def with_state_sum(r, state, name, value):
    sums = {st: list(v) for st, v in r["sums"].items()}
    sums[state][SUMS.index(name)] = value
    return sums


def cut(ev, arm, s, rows):
    """The same runs, but one run of an arm (from each start) died out after `rows` rows: nothing after them, and
    fewer camps counted (it stopped in the last step before the next row would have been written). One that stopped
    before its switch has all its births before it."""
    out = []
    for r in ev:
        if (r["arm"], r["s"]) == (arm, s):
            switch = rc.settings_of(arm)[5]
            if rows < switch // rc.EVERY:
                births = r[rc.MUTATED[0]] + r[rc.MUTATED[2]]
                r = {**r, **dict(zip(rc.MUTATED, (births, float(round(MUTATION * births)), 0.0, 0.0)))}
            series = {k: r[k][:rows] + [NAN] * (ROWS - rows)
                      for k in ("moves over time", "fuel over time", "move over time")}
            late_moves = series["moves over time"][HALF:rows]
            r = {**r, **series, "rows": rows, "died out": True, **rc.fuel_over(series["fuel over time"]),
                 "moves": sum(late_moves) / len(late_moves) if late_moves else NAN,
                 "most moves": max(series["moves over time"][:rows], default=NAN),
                 "highest move": max(series["move over time"][:rows], default=NAN),
                 "lowest move": min(series["move over time"][:rows], default=NAN),
                 "camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * rc.EVERY * (rows + 1)))}
            if not rows:
                r = {**r, "most turned away": NAN, "largest camp ever": NAN}
        out.append(r)
    return out


def test_the_runs_on_file_must_be_the_registered_ones():
    ev = on_file()
    assert len(ev) == 360
    rc.check_runs(ev)
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rc.check_runs(ev[1:] + ev[-1:])                            # the right number of runs, one of them twice
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rc.check_runs([{**ev[0], "seed": ev[0]["seed"] + 1}] + ev[1:])
    with pytest.raises(RuntimeError, match="not the registered ones"):             # a run of the test before
        rc.check_runs([{**ev[0], "seed": before.seed_of(rc.TESTED, 0.0, 0)}] + ev[1:])
    rc.check_runs(on_file(fuel={**HOLDS_A, **HOLDS_B}, late={rc.TESTED: 0.4}))     # other outcomes, other windows


def test_a_run_that_lasted_must_have_every_row():
    ev = on_file()
    refused = "rows and dying out do not agree in a run"
    with pytest.raises(RuntimeError, match=refused):
        rc.check_runs(changed(ev, rc.BIRTH, 3, rows=ROWS - 1))
    with pytest.raises(RuntimeError, match=refused):
        rc.check_runs(changed(ev, rc.BIRTH, 3, **{"died out": True}))              # every row, yet marked as died out
    with pytest.raises(RuntimeError, match=refused):
        rc.check_runs(changed(cut(ev, rc.BIRTH, 3, 12), rc.BIRTH, 3, **{"died out": False}))
    rc.check_runs(cut(ev, rc.BIRTH, 3, 12))                        # died out before row 21: no fuel in any window
    rc.check_runs(cut(ev, rc.FIRE, 5, 30))                         # within rows 21 to 40
    rc.check_runs(cut(ev, rc.TESTED_FEWER, 5, 130))                # in the second half
    rc.check_runs(cut(ev, rc.STILL_BIRTH, 5, ROWS - 1))
    for arm in rc.ARMS:
        rc.check_runs(cut(ev, arm, 3, 0))                          # no row at all
    with pytest.raises(RuntimeError, match="a run has values after a row without them"):
        rc.check_runs(changed(cut(ev, rc.BIRTH, 3, 12), rc.BIRTH, 3, **{"values after the last row": 2}))


def test_a_run_without_its_fuel_is_refused(monkeypatch):
    ev = on_file()
    monkeypatch.setattr(rc, "series_agree", lambda r: True)        # so that the check after it is reached
    for key in rc.WINDOWS.values():
        with pytest.raises(RuntimeError, match="a run that did not die out has no fuel"):
            rc.check_runs(changed(ev, rc.BIRTH, 3, **{key: NAN}))
    with pytest.raises(RuntimeError, match="a run that did not die out has no fuel"):
        rc.check_runs(changed(ev, rc.BIRTH, 3, **{"fuel per fifth": [0.27, 0.27, NAN, 0.27, 0.27]}))
    rc.check_runs(ev)


def test_a_runs_summary_must_agree_with_its_rows_over_time():
    ev = on_file(fuel={rc.BIRTH: 0.2}, early={rc.BIRTH: 0.27}, late={rc.BIRTH: 0.14}, step=0)
    r = next(r for r in ev if (r["arm"], r["s"]) == (rc.BIRTH, 15))
    last = r["fuel over time"][:-1] + [r["fuel over time"][-1] + 0.2]      # the last row differs: the last fifth
    #                                                                moves by 0.005, the second half by 0.002
    first = [r["fuel over time"][0] + 0.1] + r["fuel over time"][1:]       # the first row: the first fifth only
    early = r["fuel over time"][:20] + [r["fuel over time"][20] + 0.02] + r["fuel over time"][21:]     # row 21
    third = r["fuel over time"][:90] + [r["fuel over time"][90] + 0.03] + r["fuel over time"][91:]     # row 91
    fifths = r["fuel per fifth"]
    for wrong in ({"fuel": NAN}, {"fuel": r["fuel"] + 0.0006}, {"fuel": r["fuel"] - 0.0006}, {"fuel over time": last},
                  {"fuel over time": first}, {"fuel over time": early}, {"fuel over time": third},
                  {"fuel early": r["fuel early"] + 0.0006}, {"fuel early": NAN}, {"fuel early": r["fuel"]},
                  {"fuel last fifth": r["fuel last fifth"] - 0.0006}, {"fuel last fifth": r["fuel"]},
                  {"fuel third fifth": r["fuel third fifth"] - 0.0006}, {"fuel third fifth": r["fuel"]},
                  {"fuel per fifth": fifths[:-1]}, {"fuel per fifth": fifths + [0.14]}, {"fuel per fifth": None},
                  {"fuel per fifth": fifths[:2] + [fifths[2] + 0.0006] + fifths[3:]},
                  {"fuel per fifth": fifths[::-1]},
                  {"highest move": r["highest move"] + 0.0006}, {"lowest move": r["lowest move"] - 0.0006},
                  {"most moves": r["most moves"] * 1.001}, {"highest move": 0.5},
                  {"moves": r["moves"] * 1.001}, {"moves": NAN},
                  {"moves over time": r["moves over time"] + [0.0004]},            # one row too many
                  {"moves over time": r["moves over time"][:-1]},
                  {"moves over time": r["moves over time"][:-1] + [0.1], "most moves": 0.1},
                  {"fuel over time": r["fuel over time"][:-1] + [NAN]},            # a row counted, without its fuel
                  {"move over time": [NAN] + r["move over time"][1:]}, {"rows": ROWS + 1}):
        with pytest.raises(RuntimeError, match="a run's summary does not agree with its rows over time"):
            rc.check_runs(changed(ev, rc.BIRTH, 15, **wrong))
    for key in rc.WINDOWS.values():                                # written rounded: within 0.0005
        rc.check_runs(changed(ev, rc.BIRTH, 15, **{key: r[key] + 0.0005}))
    rc.check_runs(changed(ev, rc.BIRTH, 15, **{"fuel per fifth": [v - 0.0005 for v in fifths]}))
    assert rc.ROUNDING == pytest.approx(0.0005, rel=0.01) and rc.ROUNDING > 0.0005
    assert r["fuel third fifth"] == pytest.approx(fifths[2])       # the third fifth, twice on file


def test_a_runs_tallies_must_agree():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rc.BIRTH, 5, 0.0))
    value = {name: r["sums"]["rare"][SUMS.index(name)] for name in SUMS}
    steps, moves = value["steps"], value["moves"]
    wrong = [{"sums": with_state_sum(r, "rare", name, value[name] * (1 + 3e-6))} for name in ("fuel", "hunt")]
    wrong += [{"sums": with_state_sum(r, "rare", name, value[name] + 1)}
              for name in ("steps", "members", "births", "deaths", "hunters", "guest")]
    wrong += [{"sums": with_state_sum(r, "rare", "food", value["food"] + 5)},     # one prey more in one tally
              {"sums": with_state_sum(r, "rare", "members", value["members"] * (1 + 1e-9))},   # a count: no margin
              {"sums": with_state_sum(r, "rare", "moves", moves + 1)},
              {"sums": with_state_sum(r, "rare", "spread", -1.0)},                 # a sum of squares below 0
              {"sums": with_state_sum(r, "rare", "spread", 2 * value["fuel2"])},
              {"sums": with_state_sum(r, "rare", "food", NAN)},
              {"sums": with_state_sum(r, "between", "steps", 1.0)},                # steps in one tally only
              {"sums": {**r["sums"], "rare": r["sums"]["rare"][:-1]}},             # a sum short
              {"sums": {k: v for k, v in r["sums"].items() if k != "common"}},     # a state missing
              {"camp sums": with_sum(r, "rare", "colder", "left", moves - 1)},
              {"camp sums": with_sum(r, "rare", "warmer", "came", 1.0)},
              {"camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * rc.STEPS - 1)},      # a camp-step missing
              {"camp sums": with_sum(r, "common", "warmer", "camps", 1.0)},                     # one too many
              {"camp sums": with_sum(r, "rare", "colder", "camp_members", steps - 1)},
              {"camp sums": with_sum(r, "rare", "warmer", "camp_prey", NAN)},
              {"camp sums": {**r["camp sums"], "rare": {"colder": r["camp sums"]["rare"]["colder"]}}}]
    for new in wrong:
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rc.check_runs([{**x, **new} if x is r else x for x in ev])
    for name in ("fuel", "hunt"):                                  # added in another order: within the margin
        fine = {"sums": with_state_sum(r, "rare", name, value[name] * (1 + 5e-7))}
        rc.check_runs([{**x, **fine} if x is r else x for x in ev])
    moved = with_sum(r, "rare", "colder", "camps", CAMPS * (rc.STEPS - 1))         # a step counted for another state:
    moved["common"]["warmer"][CAMP_SUMS.index("camps")] = float(CAMPS)             # the total is right, no state is
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rc.check_runs([{**x, "camp sums": moved} if x is r else x for x in ev])
    for camps in (steps / PLACES - CAMPS, CAMPS * 2 * rc.STEPS):   # more than 14 a camp; a run twice as long
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rc.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", camps)} if x is r else x
                           for x in ev])
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):        # a run that ends at the switch
        rc.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * rc.SWITCH))}
                       if x is r else x for x in ev])
    slack = rc.MARGIN * value["fuel2"]                             # the spread: a little below 0 by rounding is fine
    rc.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", -0.5 * slack)} if x is r else x for x in ev])
    rc.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", value["fuel2"])} if x is r else x for x in ev])
    for spread in (-2 * slack, value["fuel2"] + 2 * slack):
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rc.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", spread)} if x is r else x for x in ev])
    half = {"sums": with_state_sum(r, "rare", "births", value["births"] + 0.5),     # the same in both tallies, but
            "camp sums": with_sum(r, "rare", "colder", "births", value["births"] + 0.5)}       # not a whole number
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rc.check_runs([{**x, **half} if x is r else x for x in ev])
    fine = {"camp sums": with_sum(r, "rare", "colder", "camp_prey", 1.0)}          # prey is in one tally only
    rc.check_runs([{**x, **fine} if x is r else x for x in ev])
    nothing = tallies([0.0] * len(SUMS))                           # a run without a single predator-step
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rc.check_runs([{**x, **nothing} if x is r else x for x in ev])
    many = tallies(sums_for(**{**SPARED, "guests": 1.2}))          # more guests than predator-steps
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rc.check_runs([{**x, **many} if x is r else x for x in ev])
    few = tallies(sums_for(**{**SPARED, "steps": 1.9e6}))          # fewer than 2 predators per step
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rc.check_runs([{**x, **few} if x is r else x for x in ev])


def test_a_run_that_died_out_has_the_steps_that_go_with_its_rows():
    """The world counts the camps of the step in which it stops and writes no row in that step: a run with 12 rows
    stopped at a step from 60,001 to 65,000."""
    ev = cut(on_file(), rc.BIRTH, 3, 12)
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rc.BIRTH, 3, 0.0))

    def check(steps):
        new = {"camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * steps))}
        rc.check_runs([{**x, **new} if x is r else x for x in ev])

    for steps in (12 * rc.EVERY + 1, 13 * rc.EVERY):
        check(steps)
    for steps in (12 * rc.EVERY, 13 * rc.EVERY + 1, 0, rc.STEPS):
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            check(steps)
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):       # not a whole number of steps
        rc.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * 60_001 + 1.0)} if x is r
                       else x for x in ev])
    last = cut(on_file(), rc.BIRTH, 3, ROWS - 1)                   # died out in the last 5,000 steps
    r = next(r for r in last if (r["arm"], r["s"], r["start"]) == (rc.BIRTH, 3, 0.0))
    ended = {"camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * rc.STEPS))}
    rc.check_runs([{**x, **ended} if x is r else x for x in last])                 # also in the very last step


def test_the_tallies_of_a_real_run_that_died_out_agree():
    """Fuel that costs far more than a hunt brings: everybody starves within a few dozen steps."""
    rows, sums, camp_sums, faults, mutated = w.simulate(5, 1.0, 0, 3, PLACES, PLACES, 0.0, False, OWN, OWN, 1.0,
                                                        False, False, False, SELF, HERE, 1.0, 10_000, 5_000,
                                                        rc.SWITCH, 1.0)
    assert np.isnan(rows).all() and faults == 0
    run = {"arm": rc.TESTED, "died out": True, "rows": 0, "highest move": NAN, "lowest move": NAN,
           "sums": {state: sums[i].tolist() for i, state in enumerate(STATES)},
           "camp sums": {state: {kind: camp_sums[i, j].tolist() for j, kind in enumerate(CLASSES)}
                         for i, state in enumerate(STATES)}}
    ran = camp_sums[:, :, CAMP_SUMS.index("camps")].sum() / CAMPS
    assert ran == int(ran) and 5 < ran < 200 and rc.tallies_agree(run) and rc.statuses_agree(run)
    assert rc.following_agrees(run) and rc.still_agrees(run)
    assert not rc.tallies_agree({**run, "died out": False}) and not rc.tallies_agree({**run, "rows": 1})
    births = sums[:, SUMS.index("births")].sum()                   # fuel could not evolve here: no births counted
    assert (mutated == 0).all() and not rc.mutations_agree({**run, **dict(zip(rc.MUTATED, [0.0] * 4))}) == (births > 0)


def test_a_recount_that_found_a_fault_is_refused():
    ev = on_file()
    for arm in rc.ARMS:
        with pytest.raises(RuntimeError, match="a run's members, hunters or hearths do not add up"):
            rc.check_runs(changed(ev, arm, 7, faults=1))


def test_outsiders_and_born_guests_are_refused_in_every_arm():
    ev = on_file()
    refused = "a run has guests or outsiders that its arm does not allow"

    def check(arm, **other):
        r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (arm, 3, 1.0))
        still = {} if rc.settings_of(arm)[4] else NO_MOVES
        new = tallies(sums_for(**{**SPARED, **still, **other}))
        rc.check_runs([{**x, **new} if x is r else x for x in ev])

    for arm in rc.ARMS:                                            # no arm lets offspring keep the ground, and in
        with pytest.raises(RuntimeError, match=refused):           # every arm the fire warms whoever is there
            check(arm, heirs=1e-6, guests=0.5)
        for other in (dict(outsiders=0.001), dict(missed=1e-6), dict(missed=-1e-6)):
            with pytest.raises(RuntimeError, match=refused):
                check(arm, **other)
    for arm in (*USUAL, *FEWER, rc.BIRTH_START):
        check(arm, guests=0.9, hunters=-0.5)                       # newcomers hunt at home: any share of guests,
        check(arm, guests=0.0)                                     # none included


def test_following_must_stay_at_its_value_in_every_arm(monkeypatch):
    ev = on_file()
    refused = "a run has following that its arm does not allow"
    for arm in rc.ARMS:
        at = rc.settings_of(arm)[4]
        assert at in (0.0, 1.0) and not rc.settings_of(arm)[3] and (at == 0) == (arm in STILL)
        off, other = abs(at - 0.0004), 0.9                         # within the rounding of a row; another value held
        for wrong in ({"highest move": off, "lowest move": off, "move over time": [off] * ROWS},
                      {"move over time": [at] * (ROWS - 1) + [off]},               # one row off, within the rounding
                      {"lowest move": at - 0.0002},     # every row on file is right, but one was lower as computed
                      {"highest move": at + 2e-9}, {"lowest move": at - 2e-9},     # beyond what rounding can do
                      {"highest move": other, "lowest move": other, "move over time": [other] * ROWS},
                      {"highest move": 1 - at, "lowest move": 1 - at, "move over time": [1 - at] * ROWS}):
            with pytest.raises(RuntimeError, match=refused):
                rc.check_runs(changed(ev, arm, 3, **wrong))
        rc.check_runs(changed(ev, arm, 3, **{"highest move": at + 5e-10, "lowest move": at - 5e-10}))  # rounding
        with pytest.raises(RuntimeError, match="does not agree with its rows over time"):      # no row, yet a value
            rc.check_runs(changed(cut(ev, arm, 3, 0), arm, 3, **{"highest move": at}))
        r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (arm, 3, 1.0))
        value = dict(zip(SUMS, r["sums"]["rare"]))
        assert value["move"] == at * value["steps"] and value["with_move"] == 0
        for name, new in (("move", value["move"] - 0.1 * value["steps"]), ("move", NAN), ("with_move", float("inf")),
                          ("move", at * value["steps"] * (1 - 3e-6) - 3.0),
                          ("with_move", 2 * rc.HELD * value["fuel"]), ("with_move", -2 * rc.HELD * value["fuel"])):
            with pytest.raises(RuntimeError, match=f"{refused}|a run's tallies do not agree"):
                rc.check_runs([{**x, "sums": with_state_sum(r, "rare", name, new)} if x is r else x for x in ev])
    for arm in (*USUAL, *FEWER, rc.BIRTH_START):                   # where predators move
        rc.check_runs(changed(ev, arm, 3, **{"most turned away": 0.5}))            # moving and turned away: allowed
        r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (arm, 3, 1.0))
        value = dict(zip(SUMS, r["sums"]["rare"]))
        for name, new in (("move", value["move"] * (1 - 5e-7)), ("with_move", 0.5 * rc.HELD * value["fuel"])):
            rc.check_runs([{**x, "sums": with_state_sum(r, "rare", name, new)} if x is r else x for x in ev])
    assert rc.HELD * dict(zip(SUMS, ev[0]["sums"]["rare"]))["fuel"] < 1 and rc.HELD * 1e9 == 1  # a sum below 1: of 1
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rc.TESTED, 3, 1.0))           # going with fuel
    small = tallies(sums_for(**{**SPARED, "mean": 1e-9}))          # hardly any fuel: against 1
    rc.check_runs([{**x, **small} if x is r else x for x in ev])
    for with_move, fine in ((0.5 * rc.HELD, True), (2 * rc.HELD, False)):
        new = {**small, "sums": with_state_sum({**r, **small}, "rare", "with_move", with_move)}
        if fine:
            rc.check_runs([{**x, **new} if x is r else x for x in ev])
        else:
            with pytest.raises(RuntimeError, match=refused):
                rc.check_runs([{**x, **new} if x is r else x for x in ev])
    monkeypatch.setitem(rc.ARMS, rc.BIRTH, (SELF, OWN, RANDOM_CAMP, True, 1.0, rc.SWITCH, 1.0))    # an arm in which
    with pytest.raises(RuntimeError, match=refused):               # it could evolve is not an arm of this test
        rc.check_runs(ev)


def test_where_nobody_follows_nobody_moves():
    ev = on_file()
    refused = "a run without following has moves or guests"
    for arm in STILL:
        r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (arm, 6, 0.0))
        value = dict(zip(SUMS, r["sums"]["rare"]))
        assert value["moves"] == value["guest"] == value["move"] == 0 and r["most moves"] == r["most turned away"] == 0
        moving = {"most moves": 0.001, "moves": 0.001, "moves over time": [0.001] * ROWS}
        for wrong in (moving, {"most turned away": 0.0001},
                      tallies(sums_for(**{**SPARED, **NO_MOVES, "moves": 100.0})),         # moves in the sums
                      tallies(sums_for(**{**SPARED, **NO_MOVES, "guests": 0.01})),         # a guest without a move
                      tallies(sums_for(**{**SPARED, **NO_MOVES, "guest": 0.1})),           # guests that go with fuel
                      {"sums": with_state_sum(r, "rare", "move", 1e-9)},       # within rounding of 0, yet not 0
                      {"sums": with_state_sum(r, "rare", "with_move", 1e-12)}):
            with pytest.raises(RuntimeError, match=refused):
                rc.check_runs([{**x, **wrong} if x is r else x for x in ev])
        rc.check_runs(cut(ev, arm, 6, 0))                          # no row: nothing to read there
    for arm in (*USUAL, *FEWER, rc.BIRTH_START):                   # an arm with moves passes, whatever it has
        assert all(rc.still_agrees(r) for r in ev if r["arm"] == arm)
    none = tallies(sums_for(**{**SPARED, "moves": 0.0, "guests": 0.0}))            # and may have a run without a move
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rc.BIRTH, 6, 0.0))
    rc.check_runs([{**x, **none} if x is r else x for x in ev])


def test_the_fuel_mutations_drawn_must_be_what_the_births_allow():
    assert rc.drawn_agrees(100, 10_000, 0.01) and rc.drawn_agrees(0, 0, 0.01) and not rc.drawn_agrees(1, 0, 0.01)
    bound = 6 * math.sqrt(10_000 * 0.01 * 0.99) + 3                # 62.7
    assert 62 < bound < 63 and (rc.SIGMAS, rc.SLACK) == (6, 3)
    assert rc.drawn_agrees(162, 10_000, 0.01) and not rc.drawn_agrees(163, 10_000, 0.01)
    assert rc.drawn_agrees(38, 10_000, 0.01) and not rc.drawn_agrees(37, 10_000, 0.01)
    assert rc.drawn_agrees(4, 10, 0.01) and not rc.drawn_agrees(5, 10, 0.01)       # few births: the 3 gives room
    assert rc.drawn_agrees(3, 10, 0.001) and not rc.drawn_agrees(4, 10, 0.001)     # (4 of 10: 2 in 10 billion)
    assert not rc.drawn_agrees(-1, 10, 0.01) and not rc.drawn_agrees(11, 10, 1.0)
    assert rc.drawn_agrees(0, 10_000, 0.0) and rc.drawn_agrees(3, 10_000, 0.0) and not rc.drawn_agrees(4, 10_000, 0.0)
    # a tenth against the usual rate, at the births of a registered run (about 1.9 million up to the switch and 7.7
    # million after it): far apart
    assert rc.drawn_agrees(7_700, 7_700_000, 0.001) and not rc.drawn_agrees(77_000, 7_700_000, 0.001)
    assert not rc.drawn_agrees(7_700, 7_700_000, 0.01) and not rc.drawn_agrees(8_300, 7_700_000, 0.001)
    assert rc.drawn_agrees(7_931, 7_700_000, 0.001)                # a chance 3% off would pass: no measurement


def test_a_runs_births_and_fuel_mutations_must_be_what_its_arm_allows():
    ev = on_file()
    refused = "a run's births and fuel mutations are not what its arm allows"
    births, drawn, later, drawn_later = rc.MUTATED

    def check(arm, rows=ev, **new):
        r = next(r for r in rows if (r["arm"], r["s"], r["start"]) == (arm, 4, 0.0))
        rc.check_runs([{**x, **new} if x is r else x for x in rows])
        return r

    r = check(rc.BIRTH_FEWER)
    assert [r[key] for key in rc.MUTATED] == [7000.0, 70.0, 28000.0, 28.0]
    assert [check(rc.BIRTH)[key] for key in rc.MUTATED] == [7000.0, 70.0, 28000.0, 280.0]
    assert [check(rc.BIRTH_START)[key] for key in rc.MUTATED] == [0.0, 0.0, 35000.0, 35.0]
    for arm in rc.ARMS:
        r = check(arm)
        for wrong in ({births: r[births] + 1}, {later: r[later] - 1}, {births: r[births] + 7000}, {later: 0.0},
                      {drawn: 70.5}, {drawn_later: -1.0}, {drawn: NAN}, {later: None}, {drawn: "70"},  # not the births
                      {drawn: r[births] + 1}, {drawn_later: r[later] + 1}):    # on file; more mutations than births
            with pytest.raises(RuntimeError, match=refused):
                check(arm, **wrong)
    for arm in (*FEWER, rc.BIRTH_START):                           # a tenth: the usual rate after the switch is not
        with pytest.raises(RuntimeError, match=refused):           # what the arm allows
            check(arm, **{drawn_later: 0.01 * next(x for x in ev if x["arm"] == arm)[later]})
    for arm in (*USUAL, *STILL):                                   # the usual rate: a tenth is not
        with pytest.raises(RuntimeError, match=refused):
            check(arm, **{drawn_later: 28.0})
        check(arm, **{drawn_later: 280.0 + 102}), check(arm, **{drawn_later: 280.0 - 102})     # within six errors
        with pytest.raises(RuntimeError, match=refused):           # and 3
            check(arm, **{drawn_later: 280.0 + 103})
    check(rc.BIRTH_FEWER, **{drawn_later: 28.0 + 34}), check(rc.BIRTH_FEWER, **{drawn_later: 0.0})
    with pytest.raises(RuntimeError, match=refused):
        check(rc.BIRTH_FEWER, **{drawn_later: 28.0 + 35})
    with pytest.raises(RuntimeError, match=refused):               # a tenth up to the switch: the arm changes after
        check(rc.BIRTH_FEWER, **{drawn: 7.0})
    check(rc.BIRTH, **{births: 7001.0, later: 27999.0})            # a birth counted in the other phase: not seen
    with pytest.raises(RuntimeError, match=refused):               # births before a switch at the start
        check(rc.BIRTH_START, **{births: 7000.0, drawn: 7.0, later: 28000.0, drawn_later: 28.0})
    never = {births: 35000.0, drawn: 350.0, later: 0.0, drawn_later: 0.0}
    with pytest.raises(RuntimeError, match=refused):               # a run that lasted and never reached the switch
        check(rc.BIRTH_FEWER, **never)
    early = cut(ev, rc.BIRTH_FEWER, 4, 12)                         # one that died out before it has none after
    assert [check(rc.BIRTH_FEWER, rows=early)[key] for key in rc.MUTATED] == [35000.0, 350.0, 0.0, 0.0]
    with pytest.raises(RuntimeError, match=refused):               # births after a switch it never reached
        check(rc.BIRTH_FEWER, rows=early, **{births: 7000.0, drawn: 70.0, later: 28000.0, drawn_later: 28.0})
    last = cut(ev, rc.BIRTH_FEWER, 4, 39)                          # stopped in steps 195,001 to 200,000: the same
    with pytest.raises(RuntimeError, match=refused):
        check(rc.BIRTH_FEWER, rows=last, **{births: 34999.0, later: 1.0})
    past = cut(ev, rc.BIRTH_FEWER, 4, 40)                          # stopped after the switch: births in both phases,
    assert [check(rc.BIRTH_FEWER, rows=past)[key] for key in rc.MUTATED] == [7000.0, 70.0, 28000.0, 28.0]
    check(rc.BIRTH_FEWER, rows=past, **{births: 34990.0, drawn: 350.0, later: 10.0, drawn_later: 0.0})     # or few
    check(rc.BIRTH_START, rows=cut(ev, rc.BIRTH_START, 4, 12))     # a switch at the start: every birth is after it
    missing = [{k: v for k, v in x.items() if k != drawn} if (x["arm"], x["s"]) == (rc.FIRE, 4) else x for x in ev]
    with pytest.raises(RuntimeError, match=refused):
        rc.check_runs(missing)


def test_a_camp_beyond_its_places_is_refused_in_every_arm():
    ev = on_file()
    for arm in rc.ARMS:
        with pytest.raises(RuntimeError, match="a camp grew beyond its places"):
            rc.check_runs(changed(ev, arm, 2, **{"largest camp ever": 15.0}))


def test_rows_are_counted_from_the_first_while_they_are_whole():
    rows = np.ones((8, len(COLUMNS)))
    assert rc.filled_rows(rows) == (8, 0)
    for name in ("sorting", "gain", "mover_fuel"):                 # measures that may lack a value: still whole
        holed = rows.copy()
        holed[3, COLUMNS.index(name)] = NAN
        assert rc.filled_rows(holed) == (8, 0)
    died = rows.copy()
    died[5:] = NAN                                                 # the world stopped filling rows
    assert rc.filled_rows(died) == (5, 0)
    assert rc.filled_rows(np.full((8, len(COLUMNS)), NAN)) == (0, 0)
    for name in rc.NEEDED:
        holed = rows.copy()
        holed[5, COLUMNS.index(name)] = NAN                        # one needed value missing in row 6 of 8
        assert rc.filled_rows(holed) == (5, 3)                     # that row and the two after it still hold values


def test_numbers_without_a_value_are_written_as_null_and_read_back(tmp_path, monkeypatch):
    messy = {"a": [NAN, 1.0, float("inf")], "b": {"c": NAN}, "d": "x"}
    assert rc.strict(messy) == {"a": [None, 1.0, None], "b": {"c": None}, "d": "x"}
    monkeypatch.setattr(rc, "DATA", tmp_path)
    row = {"fuel": NAN, "s": 1, "moves over time": [0.001, NAN], "sums": {"rare": [1.0, NAN]},
           "camp sums": {"rare": {"colder": [NAN, 2.0]}}, "fuel per fifth": [0.1, NAN]}
    (tmp_path / "evolve.jsonl").write_text(json.dumps(rc.strict(row), allow_nan=False) + "\n")
    (back,) = rc.rows_of("evolve")
    assert math.isnan(back["fuel"]) and back["s"] == 1
    assert back["moves over time"][0] == 0.001 and math.isnan(back["moves over time"][1])
    assert back["sums"]["rare"][0] == 1.0 and math.isnan(back["sums"]["rare"][1])
    assert math.isnan(back["camp sums"]["rare"]["colder"][0]) and back["camp sums"]["rare"]["colder"][1] == 2.0
    assert back["fuel per fifth"][0] == 0.1 and math.isnan(back["fuel per fifth"][1])


# ---------------------------------------------------------------------------------------------- the stages


@pytest.mark.parametrize("settings, verdict, a, b", (
    ({}, "BOTH", "LOST", "LOST"),
    ({"fuel": HOLDS_B}, "SUPPLY", "LOST", "HOLDS"),
    ({"fuel": HOLDS_A}, "MOVES", "HOLDS", "LOST"),
    ({"fuel": {**HOLDS_A, **HOLDS_B}}, "NEITHER", "HOLDS", "HOLDS"),
    ({"high": {(rc.BIRTH_FEWER, 1.0): 3}}, "UNDECIDED", "UNDECIDED", "LOST"),
    (STILL_FALLING, "UNDECIDED", "UNDECIDED", "LOST"),
    ({"low": {(rc.STILL, 0.0): 3}}, "UNDECIDED", "LOST", "UNDECIDED"),
    ({"low": {(rc.BIRTH, 0.0): 3}}, "INVALID", "LOST", "LOST"),
    ({"early": {arm: 0.2 for arm in rc.ARMS}}, "BOTH", "LOST", "LOST")))           # rows 21 to 40 are not read
def test_the_verdict_stage_on_made_up_runs(tmp_path, monkeypatch, settings, verdict, a, b):
    """The whole verdict stage, from a file of made-up runs to the verdict on file."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rc.experiment_hash())
    monkeypatch.setattr(rc, "DATA", tmp_path)
    monkeypatch.setattr(rc, "REGISTERED", registered)
    ev = on_file(**settings)
    (tmp_path / "evolve.jsonl").write_text("".join(json.dumps(rc.strict(r), allow_nan=False) + "\n" for r in ev))
    (tmp_path / "evolve.json").write_text(json.dumps({"hash": rc.experiment_hash(), "cpu hours": 0.0}))
    rc.judge()
    result = json.loads((tmp_path / "judge.json").read_text())
    assert result["verdict"].startswith(verdict)
    assert result["fuel's cost in energy per step"] == pytest.approx(rc.PRICE)
    assert (result["tests"][rc.TEST_A]["outcome"], result["tests"][rc.TEST_B]["outcome"]) == (a, b)
    assert len(result["table"]["fifth by fifth"]) == 18 and len(result["tests outside the verdict"]) == 6
    assert set(result["table"][rc.KEPT_RUNS]) == set(rc.WINDOWS)
    assert set(result["table"]["births and fuel mutations"]) == set(rc.ARMS)


SHORT = (("STEPS", 10_000), ("EVERY", 1_000))
SHORT_SWITCH = 2_000                                               # a fifth of a short run, as in the registered runs


def shorten(monkeypatch):
    for name, value in SHORT:
        monkeypatch.setattr(rc, name, value)
    monkeypatch.setattr(rc, "ARMS", {arm: (*v[:5], SHORT_SWITCH if v[5] else 0, v[6]) for arm, v in rc.ARMS.items()})


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Every stage on a tiny scale, in its own folder, with its own seeds and the present code as registered."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rc.experiment_hash())
    shorten(monkeypatch)
    for name, value in (("DATA", tmp_path / "data"), ("REGISTERED", registered), ("SEEDS", 2), ("NEED", 2),
                        ("WORKERS", 2), ("BASE", 9_800_000), ("MIN_STEPS", 100_000)):
        monkeypatch.setattr(rc, name, value)
    return tmp_path / "data"


def test_dry_run_of_every_stage(tiny):
    """The numbers mean nothing. Checks the order of the stages, the files, the one-run rule and the runs on file."""
    with pytest.raises(RuntimeError, match="evolve must run before judge"):
        rc.judge()
    assert not tiny.exists() or not list(tiny.glob("*.started"))        # a stage refused for its order is not marked
    rc.evolve()
    with pytest.raises(RuntimeError, match="evolve was started before: one run only"):
        rc.evolve()
    ev = rc.rows_of("evolve")
    assert len(ev) == 9 * 2 * 2 and min(r["seed"] for r in ev) >= 9_800_000        # not the registered seeds
    assert all(not r["died out"] and r["rows"] == 10 and r["values after the last row"] == 0 for r in ev)
    assert all(len(r["fuel over time"]) == len(r["moves over time"]) == 10 and r["faults"] == 0 for r in ev)
    assert all(r["largest camp ever"] <= 14 for r in ev)
    for r in ev:                                                   # a run from nobody helping starts rare, one from
        first = "rare" if r["start"] == 0.0 else "common"          # everybody helping starts common
        still, (switch, factor) = r["arm"] in STILL, rc.settings_of(r["arm"])[5:]
        assert r["sums"][first][0] > 0 and sum(r["sums"][state][0] for state in STATES) > 7_500_000
        assert sum(r["camp sums"][state][kind][CAMP_SUMS.index("camps")] for state in STATES
                   for kind in CLASSES) == CAMPS * 10_000
        total = {name: sum(r["sums"][state][SUMS.index(name)] for state in STATES)
                 for name in ("steps", "guest", "outsider", "moves", "fire", "saved", "move", "births")}
        assert (total["guest"] > 0) == (total["moves"] > 0) == (r["most moves"] > 0) == (not still)
        assert r["move over time"] == [0.0 if still else 1.0] * 10
        assert abs(r["highest move"] - (not still)) <= 1e-12 >= abs(r["lowest move"] - (not still))
        assert total["outsider"] == 0 and total["fire"] == total["saved"]
        assert total["move"] == pytest.approx(0.0 if still else total["steps"], rel=1e-12)
        counts = [r[key] for key in rc.MUTATED]                    # births and fuel mutations, per phase
        assert counts[0] + counts[2] == total["births"] > 50_000 and (counts[0] == 0) == (switch == 0)
        assert 0.006 < counts[3] / counts[2] / factor < 0.014 and (switch == 0 or 0.005 < counts[1] / counts[0] < 0.015)
        fuel = r["fuel over time"]                                 # the windows of a run of 10 rows
        assert r["fuel early"] == pytest.approx(fuel[1], abs=0.0005)
        assert r["fuel"] == pytest.approx(np.mean(fuel[5:]), abs=0.0005)
        assert r["fuel last fifth"] == pytest.approx(np.mean(fuel[8:]), abs=0.0005)
        assert r["fuel third fifth"] == pytest.approx(np.mean(fuel[4:6]), abs=0.0005)
        assert r["fuel per fifth"] == [pytest.approx(np.mean(fuel[i:i + 2]), abs=0.0005) for i in range(0, 10, 2)]
    rc.check_runs(ev)
    rc.judge()
    result = json.loads((tiny / "judge.json").read_text())
    assert result["verdict"] in ("BOTH", "SUPPLY", "MOVES", "NEITHER", "UNDECIDED") or result["verdict"].startswith(
        "INVALID")
    assert result["hash"] == rc.experiment_hash() and set(result["table"]["measures"]) == set(rc.ARMS)
    assert len(result["tests outside the verdict"]) == 6 and len(result["table"]["fifth by fifth"]) == 18
    pooled = result["table"]["slopes, runs pooled"][rc.TESTED]["from 1"]["common"]
    assert pooled["steps"] > 1_500_000 and pooled["warmth"] is not None and pooled["warmth"] > 0
    assert pooled["trait for following"] == pytest.approx(1.0, rel=1e-12) and abs(pooled["following"]) < 1e-9
    drawn = result["table"]["births and fuel mutations"]
    assert 0.007 < drawn[rc.BIRTH]["both starts"]["share after the switch"] < 0.013
    assert 0.0005 < drawn[rc.BIRTH_FEWER]["both starts"]["share after the switch"] < 0.0016
    assert sorted(p.name for p in tiny.glob("*.started")) == ["evolve.started", "judge.started"]
    before_text = (tiny / "judge.json").read_text()
    with pytest.raises(RuntimeError, match="judge was started before: one run only"):
        rc.judge()                                                 # the verdict cannot be made or written twice
    assert (tiny / "judge.json").read_text() == before_text


def test_a_stage_that_was_interrupted_cannot_start_again(tiny):
    tiny.mkdir()
    (tiny / "evolve.started").write_text("an earlier start")
    with pytest.raises(RuntimeError, match="evolve was started before"):
        rc.evolve()
    assert not (tiny / "evolve.jsonl").exists()


def test_a_stage_refuses_code_that_changed_after_an_earlier_stage(tiny):
    tiny.mkdir()
    (tiny / "evolve.json").write_text(json.dumps({"hash": "something else"}))
    with pytest.raises(RuntimeError, match="the code changed after evolve"):
        rc.start("judge")


def test_a_stage_refuses_code_that_is_not_the_registered_code(tiny, monkeypatch):
    rc.REGISTERED.write_text("0123456789abcdef")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rc.evolve()
    monkeypatch.setattr(rc, "REGISTERED", tiny / "no such file")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rc.evolve()


def test_the_hash_covers_the_new_world_and_the_runner():
    import inspect
    source = inspect.getsource(rc.experiment_hash)
    for name in ("screen_world", "moves_world", "home_world", "warmth_world", "fixed_world", "cause_world",
                 "__file__", "run_all.sh"):
        assert name in source
    assert len(rc.experiment_hash()) == 16


def test_a_run_here_at_the_usual_rate_is_a_run_of_the_test_before(monkeypatch):
    """With the same seed, an arm at the usual rate of fuel mutations gives the run of the same arm in
    camp_fire_random_birth_length, sums included; an arm with a tenth of the fuel mutations gives that run up to the
    switch and another run after it."""
    for module in (rc, before):
        monkeypatch.setattr(module, "seed_of", lambda arm, start_fuel, s: 424_242 + s)
    shorten(monkeypatch)
    for name, value in SHORT:
        monkeypatch.setattr(before, name, value)
    for arm, start in ((rc.TESTED, 0.0), (rc.FIRE, 1.0), (rc.BIRTH, 1.0), (rc.BIRTH, 0.0)):
        here, there = rc.one_run((arm, start, 1)), before.one_run((arm, start, 1))
        assert here["seed"] == there["seed"] == 424_243 and here["rows"] == 10 == there["rows"]
        for key in ("fuel over time", "moves over time", "move over time", "sums", "camp sums", "fuel", "fuel early",
                    "fuel last fifth", "fuel per fifth", "moves", "r", "sorting", "predators", "most moves",
                    "largest camp ever"):
            assert here[key] == there[key]
        assert not here["died out"] and here["faults"] == 0
        assert here["fuel"] == pytest.approx(np.mean(here["fuel over time"][5:]), abs=0.0005)
    for usual, fewer in ((rc.BIRTH, rc.BIRTH_FEWER), (rc.TESTED, rc.TESTED_FEWER), (rc.FIRE, rc.FIRE_FEWER)):
        a, b = rc.one_run((usual, 1.0, 2)), rc.one_run((fewer, 1.0, 2))
        assert a["fuel over time"][:2] == b["fuel over time"][:2] and a["fuel over time"][2:] != b["fuel over time"][2:]
        assert a["moves over time"][:2] == b["moves over time"][:2]
        assert (a[rc.MUTATED[0]], a[rc.MUTATED[1]]) == (b[rc.MUTATED[0]], b[rc.MUTATED[1]])
        assert b[rc.MUTATED[3]] < 0.4 * a[rc.MUTATED[3]]
    start = rc.one_run((rc.BIRTH_START, 1.0, 2))                   # a tenth from the start: another run from row 1
    assert start["fuel over time"][:2] != a["fuel over time"][:2] and start[rc.MUTATED[0]] == 0
