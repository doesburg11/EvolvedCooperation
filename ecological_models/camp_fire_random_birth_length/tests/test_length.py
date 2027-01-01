"""The windows, the slopes, the registered tests, the verdict rule, the checks on the runs on file, the seeds, the
one-run rule, a dry run, and that a run here is a run of the test before, only longer."""

import json
import math

import numpy as np
import pytest

from ecological_models.camp_fire_fixed_following import run_fixed as before
from ecological_models.camp_fire_fixed_following import world as w
from ecological_models.camp_fire_fixed_following.world import (CAMP_SUMS, CLASSES, COLUMNS, HERE, MEASURES, SELF,
                                                                STATES, SUMS)
from ecological_models.camp_fire_random_birth_length import run_length as rl
from ecological_models.camp_fire_screen.world import CAMPS, G0, OWN, PLACES, RANDOM_CAMP, UPKEEP

NAN = float("nan")
ROWS = rl.STEPS // rl.EVERY
HALF, FIFTH = ROWS // 2, ROWS // 5
FUEL = {rl.TESTED: 0.5, rl.FIRE: 0.06, rl.BIRTH: 0.27}         # over the second half, and in every window
RATE = {rl.TESTED: 0.002, rl.FIRE: 0.004, rl.BIRTH: 0.004}
SPARED = dict(food=-0.002, warmth=0.013, arrivals=0.002, hunters=0.5, guests=0.3, trait=1.0)   # newcomers hunt at
#                                                                home: food and warmth just below the fuel's cost
MEANS = {"food": 0.14, "hunt": 0.14, "saved": 0.001, "members": 8.0, "births": 0.007, "deaths": 0.007,
         "arrivals": 0.0}
WAS = {rl.BIRTH: 0.27}                                         # rows 21 to 40 where the second half is another matter
S_EARLY = "rows 21 to 40: in the tested setting helping arises and stays"
S_EARLY_FIRE = "rows 21 to 40: with a random fire helping is lost"
S_FALL, S_RISE = "with random birth a fall of fuel is shown", "with random birth a rise of fuel is shown"
S_KEPT = "with random birth helping is kept at the bar over the second half"
S_TESTED_FALL = "in the tested setting a fall of fuel is shown"
S_NET = "with random birth more own fuel goes with a lower balance of energy"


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
        s[name] = float(round(steps * level)) if name in rl.COUNTS else steps * level
        s["with_" + name] = steps * spread * slopes[name]
    return [s[name] for name in SUMS]


def tallies(rare):
    """The two tallies of a made-up run: everything in the state where helping is rare, in the colder camps."""
    s = dict(zip(SUMS, rare))
    colder = {**{name: s[name] for name in (*rl.FLOATS, *rl.COUNTS)}, "left": s["moves"], "came": s["moves"],
              "camps": float(CAMPS * rl.STEPS), "camp_members": s["steps"], "camp_prey": 20.0 * CAMPS * rl.STEPS}
    none, no_camp = [0.0] * len(SUMS), [0.0] * len(CAMP_SUMS)
    return {"sums": {"rare": rare, "between": none, "common": none},
            "camp sums": {"rare": {"colder": [colder[name] for name in CAMP_SUMS], "warmer": no_camp},
                          "between": {kind: no_camp for kind in CLASSES},
                          "common": {kind: no_camp for kind in CLASSES}}}


def series_of(fuel, early, late):
    """Fuel row by row: `early` over the first half of the run, `late` over the last fifth, and in between what
    makes the mean over the second half `fuel`."""
    between = (HALF * fuel - FIFTH * late) / (HALF - FIFTH)
    return [early] * HALF + [between] * (HALF - FIFTH) + [late] * FIFTH


def one(arm, start, fuel, died=False, early=None, late=None, rate=None, **slopes):
    """A made-up run with this fuel over the second half, over rows 21 to 40 (`early`) and over the last fifth
    (`late`); both are `fuel` unless given."""
    start_move = rl.settings_of(arm)[4]
    rate = RATE[arm] if rate is None else rate
    early, late = fuel if early is None else early, fuel if late is None else late
    series = series_of(fuel, early, late)
    return {"arm": arm, "start": start, "died out": died, "rows": ROWS, "values after the last row": 0, "faults": 0,
            "highest move": start_move, "lowest move": start_move, "most moves": rate,
            "moves over time": [rate] * ROWS, "fuel over time": np.round(series, 3).tolist(),
            "move over time": [start_move] * ROWS, "most turned away": 0.0001, "largest camp ever": 14.0,
            **{k: 1.0 for k in rl.ARM_FIELDS}, "moves": rate, "move": start_move,
            **rl.fuel_over(series), "fuel": fuel, "fuel early": early, "fuel last fifth": late,
            **tallies(sums_for(**{**SPARED, **slopes}))}


def pick(table, arm, st, s, default):
    """What a table of made-up settings says for a run: by (arm, start) or by arm; one value or one per run."""
    found = table.get((arm, st), table.get(arm, default))
    return found[s] if isinstance(found, (list, tuple)) else found


def runs(fuel=None, low=None, high=None, died=None, values=None, early=None, late=None, slopes=None, rates=None,
         step=0.001):
    """Rows of every arm. `fuel`: fuel over the second half per arm (default FUEL). `low`: {(arm, start): n} runs of
    that arm fall to 0.1; `high`: the same, n runs at 0.3; `died`: n runs die out; `values`: {(arm, start): the fuel
    of each run}; `early` and `late`: the fuel over rows 21 to 40 and over the last fifth, by arm or by (arm,
    start), one value or one per run (default: the fuel of the run); `slopes`: {(arm, start): (n, slopes)} the first
    n runs of that arm and start get these slopes; `rates`: {(arm, start): the moves per predator-step of every
    run}. Within an arm the runs differ by `step`, so that a comparison has no ties."""
    level = {**FUEL, **(fuel or {})}
    low, high, died, values, early, late, slopes, rates = (x or {} for x in (low, high, died, values, early, late,
                                                                             slopes, rates))
    ev = []
    for arm in rl.ARMS:
        for st in rl.STARTS:
            for s in range(rl.SEEDS):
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
    tests = rl.tests_of(rl.table_of(runs(**settings)))
    return rl.verdict_of(tests), tests


def test_the_arms_and_their_settings():
    assert list(rl.ARMS) == ["following held fixed at 1, newcomers hunt at home",
                             "following held fixed at 1, newcomers hunt at home, random fire",
                             "following held fixed at 1, newcomers hunt at home, random birth"]
    # home, fire, birth, following can evolve, the trait for following at the start
    assert rl.settings_of(rl.TESTED) == (SELF, OWN, OWN, False, 1.0)
    assert rl.settings_of(rl.FIRE) == (SELF, RANDOM_CAMP, OWN, False, 1.0)         # one thing differs
    assert rl.settings_of(rl.BIRTH) == (SELF, OWN, RANDOM_CAMP, False, 1.0)
    for arm in rl.ARMS:                                            # the arms of the test before, by name and setting
        assert rl.settings_of(arm) == before.settings_of(arm)
    assert (rl.TESTED, rl.FIRE, rl.BIRTH) == (before.FIXED, before.FIXED + before.FIRE, before.FIXED + before.BIRTH)
    assert (rl.COST, rl.PRICE, rl.LOOK_RANGE) == (before.COST, before.PRICE, before.LOOK_RANGE)
    assert (rl.KEPT, rl.LOST, rl.NEED, rl.P_BAR, rl.GAP, rl.SEEDS, rl.EVERY) == (
        before.KEPT, before.LOST, before.NEED, before.P_BAR, before.GAP, before.SEEDS, before.EVERY)
    assert rl.STEPS == 5 * before.STEPS and rl.STARTS == before.STARTS


def test_every_registered_run_has_its_own_seed():
    seeds = [rl.seed_of(*job) for job in rl.jobs_of()]
    assert len(seeds) == 3 * 2 * 20 == 120 and len(set(seeds)) == 120
    assert 7_100_000 <= min(seeds) and max(seeds) < 7_200_000
    earlier = {before.seed_of(*job) for job in before.jobs_of()}
    assert not earlier & set(seeds)                                # no run of the test before is run again


def test_cost_bars_and_sizes_are_the_registered_ones():
    assert rl.COST == pytest.approx(1.8976, abs=1e-4) and rl.PRICE == pytest.approx(1.8976 * G0, rel=1e-4)
    assert rl.LOOK_RANGE == 3 and PLACES == 14
    assert (rl.SEEDS, rl.NEED, rl.KEPT, rl.LOST, rl.P_BAR, rl.GAP, rl.STEP) == (20, 18, 0.25, 0.15, 0.01, 0.10, 0.05)
    assert (rl.STEPS, rl.EVERY, rl.FIFTHS, rl.MIN_STEPS, rl.MIN_SPREAD) == (1_000_000, 5_000, 5, 1_000_000, 1e-6)
    assert ROWS == 200
    assert list(rl.SLOPES) == ["food", "food as caught", "warmth", "members", "hunters", "guest", "births", "deaths",
                               "arrivals", "following"]
    assert set(rl.SLOPES.values()) == set(MEASURES) - {"heir", "fire", "outsider", "born_outsider"}
    assert set(rl.FLOATS) | set(rl.COUNTS) == (set(SUMS) & set(CAMP_SUMS)) and not set(rl.FLOATS) & set(rl.COUNTS)
    assert rl.WINDOWS == {"early": "fuel early", "second half": "fuel", "last fifth": "fuel last fifth"}


def test_the_code_is_the_registered_code():
    assert rl.REGISTERED.read_text().strip() == rl.experiment_hash()


def test_the_margins_are_above_what_rounding_can_do():
    n, u = CAMPS * PLACES * rl.STEPS, 2.0 ** -53               # the most predator-steps a run can have
    one_tally = n * u / (1 - n * u)
    assert n == 2_016_000_000 and 4.4e-7 < 2 * one_tally / (1 - one_tally) < 4.5e-7 < rl.MARGIN == 1e-6
    assert not before.close(1.0, 1.0 + 4.4e-7) and before.MARGIN == 1e-7          # the margin of the shorter runs
    assert rl.close(1.34e8, 1.34e8 * (1 + 4.5e-7))             # would refuse what rounding can do here
    assert rl.close(1.34e8, 1.34e8 * (1 + 9e-7)) and not rl.close(1.34e8, 1.34e8 * (1 + 2e-6))
    assert rl.close(0.0, 9e-7) and not rl.close(0.0, 2e-6)     # a sum below 1: against 1
    assert not rl.close(NAN, NAN) and not rl.close(1.0, float("inf"))
    # the spread of a step is a difference of two sums over at most 14 x 144 predators, added up over the steps: off
    # by less than (3 x 2016 + 1,000,000) u of the sum of squares, far below the margin taken of that sum
    assert 1e-10 < (3 * PLACES * CAMPS + rl.STEPS) * u < 2e-10 < rl.MARGIN
    # following held fixed: the mean of at most 2,016 equal numbers, and a step's covariance of the trait with fuel;
    # neither grows with the length of the run (the sum over the steps of errors of at most 7 parts in 10^13 of the
    # fuel of each step is at most 7 parts in 10^13 of the sum of fuel)
    camp = PLACES * CAMPS
    assert camp == 2016 and (camp + 1) * u < 3e-13 < rl.HELD == 1e-9
    assert (3 * camp + 4) * u < 7e-13 < rl.HELD
    assert rl.HELD == before.HELD and rl.ROUNDING == before.ROUNDING
    assert 2.0 ** 53 > 100 * n                                 # predator-steps are counted exactly, as whole numbers


def test_the_windows_of_a_run():
    named, fifths = rl.windows_of(200)
    assert named == {"early": (20, 40), "second half": (100, 200), "last fifth": (160, 200)}       # counted from 0
    assert fifths == [(0, 40), (40, 80), (80, 120), (120, 160), (160, 200)]
    assert named["early"] == (before.STEPS // before.EVERY // 2, before.STEPS // before.EVERY)     # what the test
    #                                                                before read: the second half of its 40 rows
    assert rl.windows_of(10) == ({"early": (1, 2), "second half": (5, 10), "last fifth": (8, 10)},
                                 [(0, 2), (2, 4), (4, 6), (6, 8), (8, 10)])
    for total in (0, 5, 205):
        with pytest.raises(RuntimeError, match="do not divide into tenths"):
            rl.windows_of(total)
    fuel = np.arange(200) / 1000                                   # row i has fuel i / 1000
    found = rl.fuel_over(fuel)
    assert found["fuel early"] == pytest.approx(0.0295) and found["fuel"] == pytest.approx(0.1495)
    assert found["fuel last fifth"] == pytest.approx(0.1795)
    assert found["fuel per fifth"] == [pytest.approx(v) for v in (0.0195, 0.0595, 0.0995, 0.1395, 0.1795)]
    assert set(found) == {"fuel early", "fuel", "fuel last fifth", "fuel per fifth"}
    died = fuel.copy()
    died[130:] = NAN                                               # died out after row 130
    found = rl.fuel_over(died)
    assert found["fuel early"] == pytest.approx(0.0295) and found["fuel"] == pytest.approx(0.1145)
    assert math.isnan(found["fuel last fifth"]) and math.isnan(found["fuel per fifth"][4])
    assert found["fuel per fifth"][3] == pytest.approx(0.1245)     # rows 121 to 130 only
    made = rl.fuel_over(series_of(0.2, 0.3, 0.05))                 # the made-up runs of these tests
    assert made["fuel"] == pytest.approx(0.2) and made["fuel early"] == pytest.approx(0.3)
    assert made["fuel last fifth"] == pytest.approx(0.05)


def test_slopes_match_a_hand_count(monkeypatch):
    """Two steps of three predators each by hand, against a least-squares line with a level per step."""
    monkeypatch.setattr(rl, "MIN_STEPS", 6)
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
        w._add_step(tally, np.array(now))
    out = rl.slopes_of(tally.tolist())
    centred = np.concatenate([f - f.mean() for f in fuel])
    line = {name: np.polyfit(centred, np.concatenate([v - v.mean() for v in values]), 1)[0]
            for name, values in y.items()}
    assert out["food"] == pytest.approx(line["hunt"]) and out["food as caught"] == pytest.approx(line["food"])
    assert out["warmth"] == pytest.approx(line["saved"]) and out["members"] == pytest.approx(line["members"])
    assert out["births"] == pytest.approx(line["births"]) and out["deaths"] == pytest.approx(line["deaths"])
    assert out["arrivals"] == pytest.approx(line["arrivals"]) and out["arrivals"] > 0
    assert out["hunters"] == pytest.approx(line["hunters"]) and out["hunters"] < out["members"]
    assert out["guest"] == pytest.approx(line["guest"])
    assert out["following"] == pytest.approx(line["move"]) and out["following"] < 0
    assert out["food and warmth"] == pytest.approx(line["hunt"] + line["saved"])
    assert out["net"] == pytest.approx(line["hunt"] + line["saved"] - rl.PRICE)
    assert out["net / cost"] == pytest.approx(out["net"] / rl.PRICE) and out["food / cost"] == out["food"] / rl.PRICE
    assert out["steps"] == 6 and out["fuel"] == pytest.approx(np.concatenate(fuel).mean())
    assert out["spread"] == pytest.approx((centred ** 2).mean())
    assert out["members around a predator"] == pytest.approx(55 / 6)
    assert out["hunters on its ground"] == pytest.approx(43 / 6)
    assert out["share of guests"] == pytest.approx(3 / 6) and out["warmth per step"] == pytest.approx(0.023 / 6)
    assert out["trait for following"] == pytest.approx(3.6 / 6)


def test_made_up_sums_give_the_slopes_asked_for():
    out = rl.slopes_of(sums_for(food=-0.03, warmth=0.013, arrivals=0.002, caught=-0.02, hunters=0.5, guests=0.3,
                                guest=0.2, trait=0.7, following=-0.4))
    assert out["food"] == pytest.approx(-0.03) and out["warmth"] == pytest.approx(0.013)
    assert out["arrivals"] == pytest.approx(0.002) and out["food as caught"] == pytest.approx(-0.02)
    assert out["members"] == pytest.approx(2.0) and out["food and warmth"] == pytest.approx(-0.017)
    assert out["hunters"] == pytest.approx(0.5) and out["guest"] == pytest.approx(0.2)
    assert out["following"] == pytest.approx(-0.4) and out["trait for following"] == pytest.approx(0.7)
    assert out["share of guests"] == pytest.approx(0.3)
    assert out["hunters on its ground"] == pytest.approx(7.5) and out["members around a predator"] == pytest.approx(8)
    assert out["warmth per step"] == pytest.approx(0.001)
    spared = rl.slopes_of(sums_for(**SPARED))                      # the made-up runs: just below the fuel's cost
    assert spared["net"] == pytest.approx(0.011 - rl.PRICE) and -0.11 < spared["net / cost"] < -0.09


def test_no_slope_with_too_few_steps_or_with_hardly_any_spread_of_fuel():
    few = rl.slopes_of(sums_for(steps=rl.MIN_STEPS - 1, trait=0.8, following=-0.2))
    assert few["steps"] == rl.MIN_STEPS - 1 and few["fuel"] == pytest.approx(0.01)
    assert few["spread"] == pytest.approx(0.004) and few["share of guests"] == 0
    assert few["trait for following"] == pytest.approx(0.8)    # an average, not a slope: it has a value
    assert all(math.isnan(few[k]) for k in (*rl.SLOPES, "food and warmth", "net", "net / cost", "food / cost"))
    assert math.isfinite(rl.slopes_of(sums_for(steps=rl.MIN_STEPS))["net"])
    flat = rl.slopes_of(sums_for(spread=rl.MIN_SPREAD / 2))
    assert flat["spread"] == pytest.approx(rl.MIN_SPREAD / 2) and all(math.isnan(flat[k]) for k in rl.SLOPES)
    assert math.isfinite(rl.slopes_of(sums_for(spread=rl.MIN_SPREAD * 1.01))["following"])
    nothing = rl.slopes_of([0.0] * len(SUMS))
    assert nothing["steps"] == 0 and math.isnan(nothing["fuel"]) and math.isnan(nothing["net"])
    assert math.isnan(nothing["spread"]) and math.isnan(nothing["trait for following"])


def test_pooled_slopes_add_the_sums_of_the_runs_that_did_not_die_out():
    other = dict(food=-0.1, warmth=0.0, steps=1.5e7)
    ev = runs(slopes={(rl.TESTED, 0.0): (5, other)})
    pooled = rl.table_of(ev)["slopes, runs pooled"][rl.TESTED]
    weight = 5 * 1.5e7 / (5 * 1.5e7 + 15 * 5e6)                # same mean and spread of fuel: weighted by the steps
    assert pooled["from 0"]["rare"]["food"] == pytest.approx(weight * -0.1 + (1 - weight) * -0.002)
    assert pooled["from 0"]["rare"]["steps"] == 5 * 1.5e7 + 15 * 5e6
    assert pooled["from 1"]["rare"]["food"] == pytest.approx(-0.002)
    assert math.isnan(pooled["from 0"]["common"]["food"]) and pooled["from 0"]["common"]["steps"] == 0
    assert pooled["both starts"]["rare"]["steps"] == 5 * 1.5e7 + 35 * 5e6
    assert set(pooled) == {"both starts", "from 0", "from 1"}
    gone = rl.table_of(runs(slopes={(rl.TESTED, 0.0): (5, other)}, died={(rl.TESTED, 0.0): 5}))
    assert gone["slopes, runs pooled"][rl.TESTED]["from 0"]["rare"]["food"] == pytest.approx(-0.002)
    assert rl.pooled([one(rl.TESTED, 0.0, 0.5, died=True)], "rare") == [0.0] * len(SUMS)


def test_the_registered_tests_and_the_verdict():
    result, tests = verdict()                                  # random birth at 0.27 throughout: helping holds
    assert result == "HOLDS"
    assert tests["reference"] == {rl.REFERENCE: True, "holds": True,
                                  "lost runs with random birth over rows 21 to 40, from 0 and 1": [0, 0]}
    assert tests[rl.TEST_L] == {
        rl.STAYS: True, rl.FIRE_LOST: True, rl.BIRTH_LOST: False, rl.ABOVE: True, rl.NO_FALL: True, rl.HIGHER: True,
        rl.BIRTH_HOLDS: True, "kept runs in the tested setting, from 0 and 1": [20, 20],
        "lost runs with a random fire, from 0 and 1": [20, 20], "lost runs with random birth, from 0 and 1": [0, 0],
        "runs above the bar for lost with random birth, from 0 and 1": [20, 20],
        "change of fuel with random birth, from 0 and 1": [pytest.approx(0.0, abs=1e-12)] * 2}
    assert list(tests) == ["reference", rl.TEST_L]
    result, tests = verdict(fuel={rl.BIRTH: 0.05}, early=WAS)  # as before over rows 21 to 40, lost later on
    assert result == "FALLS" and tests["reference"]["holds"]
    found = tests[rl.TEST_L]
    assert found[rl.STAYS] and found[rl.FIRE_LOST] and found[rl.BIRTH_LOST]
    assert not found[rl.ABOVE] and not found[rl.NO_FALL] and not found[rl.HIGHER] and not found[rl.BIRTH_HOLDS]
    assert found["lost runs with random birth, from 0 and 1"] == [20, 20]
    assert found["change of fuel with random birth, from 0 and 1"] == [pytest.approx(-0.22)] * 2


LOW_LATE = {"fuel": {rl.BIRTH: 0.2}, "early": WAS, "late": {rl.BIRTH: 0.14}, "step": 0}


@pytest.mark.parametrize("settings, failing, result", (
    ({"low": {(rl.TESTED, 0.0): 3}}, [rl.STAYS], "UNDECIDED"),                 # the tested setting loses helping
    ({"low": {(rl.TESTED, 1.0): 3}}, [rl.STAYS], "UNDECIDED"),
    ({"high": {(rl.FIRE, 0.0): 3}}, [rl.FIRE_LOST], "UNDECIDED"),              # the random fire keeps some
    ({"high": {(rl.FIRE, 1.0): 3}}, [rl.FIRE_LOST], "UNDECIDED"),
    ({"low": {(rl.BIRTH, 0.0): 3}}, [rl.ABOVE, rl.BIRTH_HOLDS], "UNDECIDED"),  # lost in 3 runs: above in 17
    ({"low": {(rl.BIRTH, 1.0): 3}}, [rl.ABOVE, rl.BIRTH_HOLDS], "UNDECIDED"),
    (LOW_LATE, [rl.NO_FALL, rl.BIRTH_HOLDS], "UNDECIDED"),                     # not lost, but it fell by 0.13
    ({"fuel": {rl.BIRTH: 0.155}}, [rl.HIGHER, rl.BIRTH_HOLDS], "UNDECIDED"),   # above the bar, 0.095 above the fire
    ({"values": {(rl.BIRTH, 0.0): [0.05] * 20}, "early": WAS}, [rl.ABOVE, rl.NO_FALL, rl.HIGHER, rl.BIRTH_HOLDS],
     "UNDECIDED"),                                                             # lost from one start only
    ({"fuel": {rl.BIRTH: 0.05}, "early": WAS, "low": {(rl.TESTED, 0.0): 3}},
     [rl.STAYS, rl.ABOVE, rl.NO_FALL, rl.HIGHER, rl.BIRTH_HOLDS], "UNDECIDED"),    # lost, in the tested setting too
    ({"fuel": {rl.BIRTH: 0.05}, "early": WAS, "high": {(rl.FIRE, 1.0): 3}},
     [rl.FIRE_LOST, rl.ABOVE, rl.NO_FALL, rl.HIGHER, rl.BIRTH_HOLDS], "UNDECIDED")))
def test_what_leaves_the_test_undecided(settings, failing, result):
    found, tests = verdict(**settings)
    assert found == result and tests["reference"]["holds"]
    parts = (rl.STAYS, rl.FIRE_LOST, rl.ABOVE, rl.NO_FALL, rl.HIGHER, rl.BIRTH_HOLDS)
    assert [name for name in parts if not tests[rl.TEST_L][name]] == failing


def test_the_bars_of_test_l():
    both = {(rl.TESTED, st): 2 for st in rl.STARTS}
    assert verdict(low=both)[0] == "HOLDS"                         # kept in 18 of 20 from each start
    assert verdict(high={(rl.FIRE, st): 2 for st in rl.STARTS})[0] == "HOLDS"      # lost in 18 of 20
    found, tests = verdict(low={(rl.BIRTH, st): 2 for st in rl.STARTS})            # above the bar in 18 of 20
    assert found == "HOLDS" and tests[rl.TEST_L]["runs above the bar for lost with random birth, from 0 and 1"] == [
        18, 18]
    assert tests[rl.TEST_L]["lost runs with random birth, from 0 and 1"] == [2, 2]
    mostly = {(rl.BIRTH, st): [0.05] * 18 + [0.3] * 2 for st in rl.STARTS}         # lost in 18 of 20
    assert verdict(values=mostly, early=WAS)[0] == "FALLS"
    nearly = {**mostly, (rl.BIRTH, 1.0): [0.05] * 17 + [0.3] * 3}
    found, tests = verdict(values=nearly, early=WAS)               # lost in 17 from one start: neither outcome
    assert found == "UNDECIDED" and not tests[rl.TEST_L][rl.BIRTH_LOST] and not tests[rl.TEST_L][rl.ABOVE]
    between = verdict(fuel={rl.BIRTH: 0.2}, step=0)                # in between in every run: above the bar for lost,
    assert between[0] == "HOLDS" and between[1][rl.TEST_L][rl.ABOVE]       # no fall, 0.14 above the random fire
    at = verdict(fuel={rl.BIRTH: rl.LOST}, early=WAS, step=0)      # fuel exactly at the bar for lost: lost
    assert at[0] == "FALLS" and at[1][rl.TEST_L]["runs above the bar for lost with random birth, from 0 and 1"] == [
        0, 0]
    gone = verdict(died={(rl.BIRTH, 0.0): 3})                      # 17 runs left: not above the bar in 18
    assert gone[0] == "UNDECIDED" and not gone[1][rl.TEST_L][rl.ABOVE] and not gone[1][rl.TEST_L][rl.NO_FALL]
    assert not gone[1][rl.TEST_L][rl.HIGHER]                       # too few runs to compare
    assert verdict(died={(rl.BIRTH, 0.0): 2, (rl.FIRE, 1.0): 2, (rl.TESTED, 0.0): 2})[0] == "HOLDS"
    dead = verdict(fuel={rl.BIRTH: 0.05}, early=WAS, died={(rl.BIRTH, 1.0): 3})
    assert dead[0] == "UNDECIDED" and dead[1][rl.TEST_L]["lost runs with random birth, from 0 and 1"] == [20, 17]
    assert verdict(died={(rl.TESTED, 1.0): 3})[0] == "UNDECIDED"   # a run that died out is not a run with helping


def test_a_fall_of_less_than_the_step_does_not_count(monkeypatch):
    monkeypatch.setattr(rl, "STEP", 0.125)                         # a step that is exact in binary
    held = verdict(fuel={rl.BIRTH: 0.4}, early={rl.BIRTH: 0.5}, late={rl.BIRTH: 0.4375}, step=0)
    assert held[0] == "HOLDS" and held[1][rl.TEST_L]["change of fuel with random birth, from 0 and 1"] == [-0.0625] * 2
    fell = verdict(fuel={rl.BIRTH: 0.4}, early={rl.BIRTH: 0.5}, late={rl.BIRTH: 0.375}, step=0)
    assert fell[0] == "UNDECIDED" and not fell[1][rl.TEST_L][rl.NO_FALL]           # a fall of exactly the step
    assert fell[1][rl.TEST_L]["change of fuel with random birth, from 0 and 1"] == [-0.125] * 2
    one_start = verdict(fuel={rl.BIRTH: 0.4}, early={rl.BIRTH: 0.5}, late={(rl.BIRTH, 1.0): 0.25}, step=0)
    assert one_start[0] == "UNDECIDED" and not one_start[1][rl.TEST_L][rl.NO_FALL]         # it fell from one start
    rose = verdict(fuel={rl.BIRTH: 0.4}, early={rl.BIRTH: 0.25}, late={rl.BIRTH: 0.5}, step=0)
    assert rose[0] == "HOLDS"                                      # a rise is not a fall


@pytest.mark.parametrize("settings, lost", (
    ({"fuel": {rl.BIRTH: 0.05}}, [20, 20]),                        # lost over rows 21 to 40 already
    ({"early": {rl.BIRTH: [0.1] * 18 + [0.3] * 2}}, [18, 18]),     # lost in 18 of 20 from each start
    ({"early": {rl.BIRTH: rl.LOST}}, [20, 20])))                   # exactly at the bar: lost
def test_what_fails_the_reference(settings, lost):
    result, tests = verdict(**settings)
    assert result == "INVALID: the reference does not hold"
    assert tests["reference"] == {rl.REFERENCE: False, "holds": False,
                                  "lost runs with random birth over rows 21 to 40, from 0 and 1": lost}


def test_the_reference_asks_that_helping_is_not_lost_at_the_bar_from_at_least_one_start():
    one_start = {(rl.BIRTH, 0.0): [0.1] * 18 + [0.3] * 2, (rl.BIRTH, 1.0): [0.1] * 17 + [0.3] * 3}
    result, tests = verdict(early=one_start)                       # lost in 18 from one start, in 17 from the other
    assert result == "HOLDS" and tests["reference"]["holds"]
    assert tests["reference"]["lost runs with random birth over rows 21 to 40, from 0 and 1"] == [18, 17]
    died = verdict(fuel={rl.BIRTH: 0.05}, died={(rl.BIRTH, 0.0): 3})       # three died out: lost in 17 that lasted
    assert died[0] == "UNDECIDED" and died[1]["reference"]["holds"]


def test_the_reference_comes_before_test_l():
    result, tests = verdict(fuel={rl.BIRTH: 0.05})
    assert result.startswith("INVALID") and tests[rl.TEST_L][rl.BIRTH_LOST] and tests[rl.TEST_L][rl.STAYS]
    result, tests = verdict(early={rl.BIRTH: 0.1})
    assert result.startswith("INVALID") and tests[rl.TEST_L][rl.ABOVE] and tests[rl.TEST_L][rl.HIGHER]


def test_the_verdict_reads_the_second_half_and_the_reference_rows_21_to_40():
    """The tested setting and the random fire are read over the second half only: what they do over rows 21 to 40 is
    outside the verdict."""
    late_riser = verdict(early={rl.TESTED: 0.1, rl.FIRE: 0.3})
    assert late_riser[0] == "HOLDS"
    table = rl.table_of(runs(early={rl.TESTED: 0.1, rl.FIRE: 0.3}))
    assert table[rl.KEPT_RUNS]["early"][rl.TESTED] == [0, 0] and table[rl.KEPT_RUNS]["second half"][rl.TESTED] == [
        20, 20]
    assert table[rl.LOST_RUNS]["early"][rl.FIRE] == [0, 0] and table[rl.LOST_RUNS]["last fifth"][rl.FIRE] == [20, 20]
    seconds = rl.seconds_of(table)
    assert not seconds[S_EARLY]["holds"] and not seconds[S_EARLY_FIRE]["holds"]
    last = verdict(late={rl.TESTED: 0.1, rl.FIRE: 0.3})            # the last fifth of those two arms is not read
    assert last[0] == "HOLDS"


def test_fuel_exactly_at_a_bar_counts_and_a_run_that_died_out_does_not():
    table = rl.table_of(runs(fuel={rl.TESTED: rl.KEPT, rl.FIRE: rl.LOST}, step=0))
    for window in rl.WINDOWS:
        assert table[rl.KEPT_RUNS][window][rl.TESTED] == [20, 20] and table[rl.LOST_RUNS][window][rl.FIRE] == [20, 20]
        assert table[rl.ABOVE_RUNS][window][rl.FIRE] == [0, 0] and table[rl.ABOVE_RUNS][window][rl.TESTED] == [20, 20]
    table = rl.table_of(runs(fuel={rl.TESTED: rl.KEPT - 1e-9, rl.FIRE: rl.LOST + 1e-9}, step=0))
    assert table[rl.KEPT_RUNS]["second half"][rl.TESTED] == [0, 0]
    assert table[rl.LOST_RUNS]["second half"][rl.FIRE] == [0, 0]
    assert table[rl.ABOVE_RUNS]["second half"][rl.FIRE] == [20, 20]
    table = rl.table_of(runs(died={(rl.TESTED, 0.0): 3, (rl.FIRE, 1.0): 4, (rl.BIRTH, 1.0): 1}))
    assert table[rl.KEPT_RUNS]["second half"][rl.TESTED] == [17, 20]
    assert table[rl.LOST_RUNS]["early"][rl.FIRE] == [20, 16] == table[rl.LOST_RUNS]["second half"][rl.FIRE]
    assert table[rl.ABOVE_RUNS]["second half"][rl.BIRTH] == [20, 19]
    assert table["died out"][rl.TESTED + ", from 0"] == 3 and table["died out"][rl.FIRE + ", from 1"] == 4
    assert table["mean fuel"]["second half"][rl.FIRE + ", from 0"] == pytest.approx(0.06)
    assert set(table["mean fuel"]) == set(rl.WINDOWS) and len(table["mean fuel"]["early"]) == 6


def test_missing_runs_are_refused():
    with pytest.raises(RuntimeError, match="runs are missing"):
        rl.table_of(runs()[1:])


def test_the_order_of_the_runs_on_file_does_not_matter():
    """The workers write the runs in the order in which they finish; every mean and every pooled sum is taken over
    the runs in the order of their number."""
    ev = runs(early=WAS, late={rl.BIRTH: [0.2 + 0.003 * s for s in range(20)]},
              slopes={(rl.BIRTH, 1.0): (7, dict(food=-0.1, steps=1.5e7))})
    mixed = [ev[i] for i in np.random.default_rng(1).permutation(len(ev))]
    assert mixed != ev and json.dumps(rl.strict(rl.table_of(mixed))) == json.dumps(rl.strict(rl.table_of(ev)))
    assert [r["s"] for r in rl.arms_of(mixed)[rl.BIRTH, 1.0]] == list(range(20))


def test_a_comparison_needs_a_small_p_and_a_gap(monkeypatch):
    table = rl.table_of(runs())                                    # random fire 0.06, random birth from 0.27 on
    higher = table[rl.HIGHER]
    assert higher["shown"] and higher["from 0"]["gap"] == pytest.approx(0.2195) and higher["from 0"]["p"] < 1e-6
    assert higher["from 0"]["runs"] == [rl.SEEDS, rl.SEEDS] and higher["from 0"]["mean low"] == pytest.approx(0.06)
    lower = table[rl.LOWER]                                        # the tested setting from 0.5 on
    assert lower["shown"] and lower["from 1"]["gap"] == pytest.approx(0.23)
    assert lower["from 1"]["mean low"] == pytest.approx(0.2795)
    assert lower["from 1"]["mean high"] == pytest.approx(0.5095)
    near = rl.table_of(runs(fuel={rl.BIRTH: 0.155, rl.TESTED: 0.2}, step=0))
    assert not near[rl.HIGHER]["shown"] and near[rl.HIGHER]["from 0"]["p"] < 0.01          # apart by 0.095
    assert not near[rl.LOWER]["shown"] and near[rl.LOWER]["from 1"]["gap"] == pytest.approx(0.045)
    split = {(rl.BIRTH, 0.0): [0.0] * 10 + [0.9] * 10}             # a large gap, with half the runs below the fire's
    compared = rl.table_of(runs(values=split))[rl.HIGHER]
    assert compared["from 0"]["p"] > 0.4 and not compared["from 0"]["shown"] and compared["from 1"]["shown"]
    assert not compared["shown"] and compared["from 0"]["gap"] == pytest.approx(0.39)
    monkeypatch.setattr(rl, "NEED", 5)                             # five against five without overlap, by hand:
    a, b = [0.10, 0.11, 0.12, 0.13, 0.14], [0.30, 0.31, 0.32, 0.33, 0.34]      # U = 0, mean 12.5, correction 0.5
    z = (0 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)
    out = rl.lower([one(rl.FIRE, 0.0, v) for v in a], [one(rl.BIRTH, 0.0, v) for v in b])
    assert out["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9) and out["shown"]
    few = rl.lower([one(rl.FIRE, 0.0, v, died=v < 0.11) for v in a], [one(rl.BIRTH, 0.0, v) for v in b])
    assert few["runs"] == [4, 5] and not few["shown"] and math.isnan(few["p"])


def phi(z):
    """The share of a normal distribution below z."""
    return 0.5 * math.erfc(-z / math.sqrt(2))


def test_a_change_needs_a_small_p_and_a_step(monkeypatch):
    """The paired test by hand. With n differences that all fall and no ties, the sum of the ranks of the rises is
    0, against a mean of n (n + 1) / 4 and a variance of n (n + 1) (2 n + 1) / 24, with a correction of 0.5."""
    early = [0.40 + 0.001 * s for s in range(20)]
    fallen = [v - 0.06 - 0.002 * s for s, v in enumerate(early)]   # every run falls, each by another amount
    found = rl.change_of([one(rl.BIRTH, 0.0, 0.3, early=a, late=b) for a, b in zip(early, fallen)])
    z = (0 + 0.5 - 105) / math.sqrt(20 * 21 * 41 / 24)
    assert found["runs"] == 20 and found["change"] == pytest.approx(-0.079)
    assert found["mean early"] == pytest.approx(0.4095) and found["mean last fifth"] == pytest.approx(0.3305)
    assert found["p of a fall"] == pytest.approx(phi(z), rel=1e-9) and found["p of a fall"] < 1e-4
    assert found["p of a rise"] > 0.9999 and found["fall shown"] and not found["rise shown"] and not found["holds"]
    risen = rl.change_of([one(rl.BIRTH, 0.0, 0.3, early=b, late=a) for a, b in zip(early, fallen)])    # the mirror
    assert risen["p of a rise"] == pytest.approx(phi(z), rel=1e-9) and risen["rise shown"] and risen["holds"]
    assert not risen["fall shown"] and risen["change"] == pytest.approx(0.079)
    small = [v - 0.03 - 0.001 * s for s, v in enumerate(early)]    # every run falls, by 0.0395 on average
    found = rl.change_of([one(rl.BIRTH, 0.0, 0.3, early=a, late=b) for a, b in zip(early, small)])
    assert found["p of a fall"] < 1e-4 and not found["fall shown"] and found["holds"]      # below the step
    mixed = [v + (0.3 if s % 2 else -0.5) + 0.001 * s for s, v in enumerate(early)]        # half rise, half fall more
    found = rl.change_of([one(rl.BIRTH, 0.0, 0.3, early=a, late=b) for a, b in zip(early, mixed)])
    assert found["change"] < -rl.STEP and found["p of a fall"] > rl.P_BAR and not found["fall shown"]
    assert not found["holds"]                                      # a mean fall beyond the step, not shown as a fall
    same = rl.change_of([one(rl.BIRTH, 0.0, 0.3) for _ in range(20)])                      # no run changed at all
    assert same["change"] == 0 and same["holds"] and math.isnan(same["p of a fall"]) and not same["fall shown"]
    # the paired test needs 18 runs with a difference: ten runs unchanged and ten that fall by 0.2 are 20 runs with
    # a mean fall of 0.1, but only ten to rank, so nothing is tested; the mean still counts every run
    half = rl.change_of([one(rl.BIRTH, 0.0, 0.3, early=0.5, late=0.5 if s < 10 else 0.25) for s in range(20)])
    assert half["runs"] == 20 and half["change"] == -0.125 and not half["holds"]
    assert math.isnan(half["p of a fall"]) and not half["fall shown"] and not half["rise shown"]
    most = rl.change_of([one(rl.BIRTH, 0.0, 0.3, early=0.5, late=0.5 if s < 2 else 0.25) for s in range(20)])
    ties = (0 + 0.5 - 18 * 19 / 4) / math.sqrt(18 * 19 * 37 / 24 - (18 ** 3 - 18) / 48)    # 18 equal falls: one tie
    assert most["p of a fall"] == pytest.approx(phi(ties), rel=1e-9) and most["fall shown"]
    assert most["change"] == -0.225
    died = rl.change_of([one(rl.BIRTH, 0.0, 0.3, early=a, late=b, died=s < 3)
                         for s, (a, b) in enumerate(zip(early, fallen))])
    assert died["runs"] == 17 and not died["holds"] and not died["fall shown"] and math.isnan(died["p of a fall"])
    assert died["change"] == pytest.approx(np.mean([b - a for a, b in zip(early, fallen)][3:]))
    monkeypatch.setattr(rl, "NEED", 5)                             # five runs, all falling: p = 0.0295, not shown
    five = rl.change_of([one(rl.BIRTH, 0.0, 0.3, early=0.6, late=0.6 - d) for d in (0.1, 0.2, 0.3, 0.4, 0.5)])
    assert five["p of a fall"] == pytest.approx(phi((0 + 0.5 - 7.5) / math.sqrt(5 * 6 * 11 / 24)), rel=1e-9)
    assert 0.029 < five["p of a fall"] < 0.030 and not five["fall shown"] and five["change"] == pytest.approx(-0.3)


def test_the_change_is_in_the_table_for_every_arm_and_start():
    table = rl.table_of(runs(early=WAS, late={rl.BIRTH: 0.2, (rl.TESTED, 1.0): 0.3}))
    change = table[rl.CHANGE]
    assert set(change) == set(rl.ARMS) and set(change[rl.BIRTH]) == {"from 0", "from 1"}
    assert change[rl.BIRTH]["from 0"]["change"] == pytest.approx(-0.07) and not change[rl.BIRTH]["from 0"]["holds"]
    assert change[rl.TESTED]["from 0"]["change"] == pytest.approx(0.0, abs=1e-12)
    assert change[rl.TESTED]["from 1"]["change"] == pytest.approx(0.3 - 0.5095)
    assert change[rl.TESTED]["from 1"]["fall shown"] and not change[rl.TESTED]["from 0"]["fall shown"]


def test_the_tests_outside_the_verdict():
    seconds = rl.seconds_of(rl.table_of(runs()))
    assert list(seconds) == [S_EARLY, S_EARLY_FIRE, S_FALL, S_RISE, S_KEPT, S_TESTED_FALL, rl.LOWER, S_NET]
    assert seconds[S_EARLY] == {"holds": True, rl.KEPT_RUNS: [20, 20]}
    assert seconds[S_EARLY_FIRE] == {"holds": True, rl.LOST_RUNS: [20, 20]}
    assert not seconds[S_FALL]["holds"] and not seconds[S_RISE]["holds"] and not seconds[S_TESTED_FALL]["holds"]
    assert set(seconds[S_FALL]) == {"holds", "change from 0 and 1", "p of a fall from 0 and 1"}
    assert set(seconds[S_RISE]) == {"holds", "change from 0 and 1", "p of a rise from 0 and 1"}
    assert seconds[S_KEPT] == {"holds": True, rl.KEPT_RUNS: [20, 20]}
    assert seconds[rl.LOWER]["holds"] and seconds[rl.LOWER]["from 0: gap"] == pytest.approx(0.23)
    assert set(seconds[rl.LOWER]) == {"holds", "from 0: gap", "from 0: p", "from 0: shown", "from 1: gap",
                                      "from 1: p", "from 1: shown"}
    assert seconds[S_NET]["holds"] and -0.11 < seconds[S_NET]["net slope in fuel's costs"]["rare"] < -0.09
    assert math.isnan(seconds[S_NET]["net slope in fuel's costs"]["common"])
    falls = {rl.BIRTH: [0.27 - 0.06 - 0.002 * s for s in range(20)]}
    other = rl.seconds_of(rl.table_of(runs(
        early={**WAS, (rl.TESTED, 0.0): 0.1, (rl.FIRE, 1.0): 0.3}, late={**falls, (rl.TESTED, 1.0): 0.3},
        fuel={rl.TESTED: 0.28}, low={(rl.BIRTH, 1.0): 3},
        slopes={(rl.BIRTH, st): (20, dict(warmth=0.02)) for st in rl.STARTS})))
    assert other[S_EARLY] == {"holds": False, rl.KEPT_RUNS: [0, 20]}
    assert other[S_EARLY_FIRE] == {"holds": False, rl.LOST_RUNS: [20, 0]}
    assert other[S_FALL]["holds"] and other[S_FALL]["change from 0 and 1"] == [pytest.approx(-0.079)] * 2
    assert all(p < 1e-4 for p in other[S_FALL]["p of a fall from 0 and 1"]) and not other[S_RISE]["holds"]
    assert other[S_KEPT] == {"holds": False, rl.KEPT_RUNS: [20, 17]}
    assert not other[S_TESTED_FALL]["holds"]                       # a fall from one start only
    assert other[S_TESTED_FALL]["change from 0 and 1"] == [pytest.approx(0.1895), pytest.approx(0.3 - 0.2895)]
    assert not other[rl.LOWER]["holds"]                            # 0.28 against 0.27: no gap
    assert not other[S_NET]["holds"] and other[S_NET]["net slope in fuel's costs"]["rare"] > 0
    rises = {rl.BIRTH: [0.27 + 0.06 + 0.002 * s for s in range(20)]}
    risen = rl.seconds_of(rl.table_of(runs(early=WAS, late=rises)))
    assert risen[S_RISE]["holds"] and not risen[S_FALL]["holds"]
    none = rl.seconds_of(rl.table_of(runs(slopes={(rl.BIRTH, st): (20, dict(steps=1000.0)) for st in rl.STARTS})))
    assert not none[S_NET]["holds"]                                # no state has a slope: not shown
    assert all(math.isnan(v) for v in none[S_NET]["net slope in fuel's costs"].values())


def test_more_own_fuel_goes_with_a_lower_balance_in_every_state_that_has_a_slope():
    def table(rare, common):
        ev = runs()
        for r in ev:
            if r["arm"] == rl.BIRTH:
                kept = dict(zip(SUMS, sums_for(**{**SPARED, "warmth": common, "mean": 0.4})))
                r["sums"] = {**r["sums"], "rare": sums_for(**{**SPARED, "warmth": rare}),
                             "common": [kept[name] for name in SUMS]}
        return rl.table_of(ev)

    both = rl.net_of(table(0.013, 0.012), rl.BIRTH)
    assert both["holds"] and both["net slope in fuel's costs"]["common"] == pytest.approx((0.01 - rl.PRICE) / rl.PRICE)
    assert math.isnan(both["net slope in fuel's costs"]["between"])
    assert not rl.net_of(table(0.013, 0.02), rl.BIRTH)["holds"] and not rl.net_of(table(0.02, 0.013), rl.BIRTH)["holds"]
    assert not rl.net_of(table(0.013, rl.PRICE + 0.002), rl.BIRTH)["holds"]    # a balance of 0 is not below 0


def test_fifth_by_fifth():
    table = rl.table_of(runs(fuel={rl.BIRTH: 0.05}, early=WAS, died={(rl.BIRTH, 1.0): 2}))
    fifths = table["fifth by fifth"]
    assert len(fifths) == 6 and set(fifths[rl.BIRTH + ", from 0"]) == {"mean fuel", "kept", "lost", "in between"}
    found = fifths[rl.BIRTH + ", from 0"]                          # 0.27 over the first half, 0.05 over the second
    assert found["mean fuel"] == [pytest.approx(v) for v in (0.27, 0.27, 0.16, 0.05, 0.05)]
    assert found["kept"] == [20, 20, 0, 0, 0] and found["lost"] == [0, 0, 0, 20, 20]
    assert found["in between"] == [0, 0, 20, 0, 0]
    assert fifths[rl.BIRTH + ", from 1"]["kept"] == [18, 18, 0, 0, 0]              # two died out
    assert fifths[rl.TESTED + ", from 1"]["kept"] == [20] * 5 and fifths[rl.FIRE + ", from 0"]["lost"] == [20] * 5
    assert fifths[rl.TESTED + ", from 0"]["mean fuel"] == [pytest.approx(0.5095)] * 5
    none = rl.fifths_of([one(rl.BIRTH, 0.0, 0.3, died=True)])
    assert none["kept"] == [0] * 5 and all(math.isnan(v) for v in none["mean fuel"])
    at = rl.fifths_of([one(rl.BIRTH, 0.0, rl.KEPT), one(rl.BIRTH, 0.0, rl.LOST), one(rl.BIRTH, 0.0, 0.2)])
    assert at["kept"] == [1] * 5 and at["lost"] == [1] * 5 and at["in between"] == [1] * 5     # the bars count


def test_warmer_against_colder_camps_by_hand():
    run = one(rl.TESTED, 0.0, 0.01)
    warmer = dict(zip(CAMP_SUMS, [0.0] * len(CAMP_SUMS)))
    warmer.update(steps=2000.0, fuel=400.0, food=250.0, hunt=240.0, saved=30.0, members=24000.0, births=10.0,
                  deaths=16.0, left=2.0, came=12.0, camps=200.0, camp_members=2000.0, camp_prey=3000.0,
                  hunters=15000.0, guest=800.0, heir=0.0, fire=30.0, outsider=0.0, born_outsider=0.0)
    run["camp sums"]["rare"]["warmer"] = [warmer[name] for name in CAMP_SUMS]
    out = rl.camps_of([run, one(rl.TESTED, 0.0, 0.01, died=True)], "rare")
    found = out["warmer"]
    assert found["share of the predator-steps"] == pytest.approx(2000 / (2000 + 5e6))
    assert found["members per camp"] == 10 and found["members around a predator"] == 12
    assert found["hunters on its ground"] == 7.5 and found["share of guests"] == 0.4
    assert found["prey on the ground"] == 15
    assert found["food caught"] == 0.125 and found["food from the hunt"] == 0.12 and found["warmth"] == 0.015
    assert found["fuel trait"] == 0.2 and found["fuel's cost"] == pytest.approx(0.2 * rl.PRICE)
    assert found["balance"] == pytest.approx(0.12 - UPKEEP + 0.015 - 0.2 * rl.PRICE)
    assert found["births per 1000"] == 5 and found["deaths per 1000"] == 8
    assert found["net arrivals per camp per 1000 steps"] == 50
    assert out["colder"]["members per camp"] == pytest.approx(5e6 / (CAMPS * rl.STEPS))
    assert out["colder"]["net arrivals per camp per 1000 steps"] == 0 and out["colder"]["prey on the ground"] == 20
    assert out["colder"]["share of guests"] == pytest.approx(0.3)
    empty = rl.camps_of([run], "common")
    assert all(math.isnan(v) for v in empty["warmer"].values())
    table = rl.table_of(runs())
    assert set(table["camps, runs pooled"]) == set(rl.ARMS)
    assert set(table["camps, runs pooled"][rl.BIRTH]) == set(STATES)
    assert math.isnan(rl.over(1.0, 0.0)) and math.isnan(rl.over(NAN, 2.0)) and rl.over(1.0, 2.0) == 0.5


def test_reported_measures():
    table = rl.table_of(runs(rates={(rl.BIRTH, 1.0): 0.006}))
    assert set(table["measures"]) == set(rl.ARMS)
    assert set(table["measures"][rl.BIRTH]) == {"both starts", "from 0", "from 1"}
    assert table["measures"][rl.TESTED]["both starts"]["fuel"] == pytest.approx(0.5 + 0.001 * 9.5)
    assert table["measures"][rl.TESTED]["from 1"]["fuel early"] == pytest.approx(0.5 + 0.001 * 9.5)
    assert table["measures"][rl.BIRTH]["from 0"]["moves"] == pytest.approx(0.004)
    assert table["measures"][rl.BIRTH]["from 1"]["moves"] == pytest.approx(0.006)
    assert table["measures"][rl.BIRTH]["both starts"]["moves"] == pytest.approx(0.005)
    assert table[rl.RATES][rl.BIRTH] == [pytest.approx(0.004), pytest.approx(0.006)]
    assert table["slopes, runs pooled"][rl.BIRTH]["both starts"]["rare"]["trait for following"] == pytest.approx(1.0)
    assert table["slopes, runs pooled"][rl.BIRTH]["both starts"]["rare"]["following"] == 0
    assert "r_c" not in rl.ARM_FIELDS                              # it takes a predator to hunt around its camp


def on_file(**settings):
    """Made-up rows for every registered run, with the registered seeds."""
    ev, count = runs(**settings), {}
    for r in ev:
        key = (r["arm"], r["start"])
        r["s"] = count[key] = count.get(key, -1) + 1
        r["seed"] = rl.seed_of(r["arm"], r["start"], r["s"])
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
    fewer camps counted (it stopped in the last step before the next row would have been written)."""
    out = []
    for r in ev:
        if (r["arm"], r["s"]) == (arm, s):
            series = {k: r[k][:rows] + [NAN] * (ROWS - rows)
                      for k in ("moves over time", "fuel over time", "move over time")}
            late_moves = series["moves over time"][HALF:rows]
            r = {**r, **series, "rows": rows, "died out": True, **rl.fuel_over(series["fuel over time"]),
                 "moves": sum(late_moves) / len(late_moves) if late_moves else NAN,
                 "most moves": max(series["moves over time"][:rows], default=NAN),
                 "highest move": max(series["move over time"][:rows], default=NAN),
                 "lowest move": min(series["move over time"][:rows], default=NAN),
                 "camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * rl.EVERY * (rows + 1)))}
            if not rows:
                r = {**r, "most turned away": NAN, "largest camp ever": NAN}
        out.append(r)
    return out


def test_the_runs_on_file_must_be_the_registered_ones():
    ev = on_file()
    rl.check_runs(ev)
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rl.check_runs(ev[1:] + ev[-1:])                            # the right number of runs, one of them twice
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rl.check_runs([{**ev[0], "seed": ev[0]["seed"] + 1}] + ev[1:])
    with pytest.raises(RuntimeError, match="not the registered ones"):             # a run of the test before
        rl.check_runs([{**ev[0], "seed": before.seed_of(rl.TESTED, 0.0, 0)}] + ev[1:])
    rl.check_runs(on_file(fuel={rl.BIRTH: 0.05}, early=WAS, late={rl.TESTED: 0.4}))        # windows that differ


def test_a_run_that_lasted_must_have_every_row():
    ev = on_file()
    refused = "rows and dying out do not agree in a run"
    with pytest.raises(RuntimeError, match=refused):
        rl.check_runs(changed(ev, rl.BIRTH, 3, rows=ROWS - 1))
    with pytest.raises(RuntimeError, match=refused):
        rl.check_runs(changed(ev, rl.BIRTH, 3, **{"died out": True}))              # every row, yet marked as died out
    with pytest.raises(RuntimeError, match=refused):
        rl.check_runs(changed(cut(ev, rl.BIRTH, 3, 12), rl.BIRTH, 3, **{"died out": False}))
    rl.check_runs(cut(ev, rl.BIRTH, 3, 12))                        # died out before row 21: no fuel in any window
    rl.check_runs(cut(ev, rl.FIRE, 5, 30))                         # within rows 21 to 40
    rl.check_runs(cut(ev, rl.TESTED, 5, 130))                      # in the second half
    rl.check_runs(cut(ev, rl.TESTED, 5, ROWS - 1))
    for arm in rl.ARMS:
        rl.check_runs(cut(ev, arm, 3, 0))                          # no row at all
    with pytest.raises(RuntimeError, match="a run has values after a row without them"):
        rl.check_runs(changed(cut(ev, rl.BIRTH, 3, 12), rl.BIRTH, 3, **{"values after the last row": 2}))


def test_a_run_without_its_fuel_is_refused(monkeypatch):
    ev = on_file()
    monkeypatch.setattr(rl, "series_agree", lambda r: True)        # so that the check after it is reached
    for key in rl.WINDOWS.values():
        with pytest.raises(RuntimeError, match="a run that did not die out has no fuel"):
            rl.check_runs(changed(ev, rl.BIRTH, 3, **{key: NAN}))
    with pytest.raises(RuntimeError, match="a run that did not die out has no fuel"):
        rl.check_runs(changed(ev, rl.BIRTH, 3, **{"fuel per fifth": [0.27, 0.27, NAN, 0.27, 0.27]}))
    rl.check_runs(ev)


def test_a_runs_summary_must_agree_with_its_rows_over_time():
    ev = on_file(fuel={rl.BIRTH: 0.2}, early=WAS, late={rl.BIRTH: 0.14}, step=0)
    r = next(r for r in ev if (r["arm"], r["s"]) == (rl.BIRTH, 15))
    last = r["fuel over time"][:-1] + [r["fuel over time"][-1] + 0.2]      # the last row differs: the last fifth
    #                                                                moves by 0.005, the second half by 0.002
    first = [r["fuel over time"][0] + 0.1] + r["fuel over time"][1:]       # the first row: the first fifth only
    early = r["fuel over time"][:20] + [r["fuel over time"][20] + 0.02] + r["fuel over time"][21:]     # row 21
    fifths = r["fuel per fifth"]
    for wrong in ({"fuel": NAN}, {"fuel": r["fuel"] + 0.0006}, {"fuel": r["fuel"] - 0.0006}, {"fuel over time": last},
                  {"fuel over time": first}, {"fuel over time": early},
                  {"fuel early": r["fuel early"] + 0.0006}, {"fuel early": NAN}, {"fuel early": r["fuel"]},
                  {"fuel last fifth": r["fuel last fifth"] - 0.0006}, {"fuel last fifth": r["fuel"]},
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
            rl.check_runs(changed(ev, rl.BIRTH, 15, **wrong))
    for key in rl.WINDOWS.values():                                # written rounded: within 0.0005
        rl.check_runs(changed(ev, rl.BIRTH, 15, **{key: r[key] + 0.0005}))
    rl.check_runs(changed(ev, rl.BIRTH, 15, **{"fuel per fifth": [v - 0.0005 for v in fifths]}))
    assert rl.ROUNDING == pytest.approx(0.0005, rel=0.01) and rl.ROUNDING > 0.0005


def test_a_runs_tallies_must_agree():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rl.BIRTH, 5, 0.0))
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
              {"camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * rl.STEPS - 1)},      # a camp-step missing
              {"camp sums": with_sum(r, "common", "warmer", "camps", 1.0)},                     # one too many
              {"camp sums": with_sum(r, "rare", "colder", "camp_members", steps - 1)},
              {"camp sums": with_sum(r, "rare", "warmer", "camp_prey", NAN)},
              {"camp sums": {**r["camp sums"], "rare": {"colder": r["camp sums"]["rare"]["colder"]}}}]
    for new in wrong:
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rl.check_runs([{**x, **new} if x is r else x for x in ev])
    for name in ("fuel", "hunt"):                                  # added in another order: within the margin
        fine = {"sums": with_state_sum(r, "rare", name, value[name] * (1 + 5e-7))}
        rl.check_runs([{**x, **fine} if x is r else x for x in ev])
    moved = with_sum(r, "rare", "colder", "camps", CAMPS * (rl.STEPS - 1))         # a step counted for another state:
    moved["common"]["warmer"][CAMP_SUMS.index("camps")] = float(CAMPS)             # the total is right, no state is
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rl.check_runs([{**x, "camp sums": moved} if x is r else x for x in ev])
    for camps in (steps / PLACES - CAMPS, CAMPS * 2 * rl.STEPS):   # more than 14 a camp; a run twice as long
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rl.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", camps)} if x is r else x
                           for x in ev])
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):        # a run as long as the test before
        rl.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * before.STEPS))}
                       if x is r else x for x in ev])
    slack = rl.MARGIN * value["fuel2"]                             # the spread: a little below 0 by rounding is fine
    rl.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", -0.5 * slack)} if x is r else x for x in ev])
    rl.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", value["fuel2"])} if x is r else x for x in ev])
    for spread in (-2 * slack, value["fuel2"] + 2 * slack):
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rl.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", spread)} if x is r else x for x in ev])
    half = {"sums": with_state_sum(r, "rare", "births", value["births"] + 0.5),     # the same in both tallies, but
            "camp sums": with_sum(r, "rare", "colder", "births", value["births"] + 0.5)}       # not a whole number
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rl.check_runs([{**x, **half} if x is r else x for x in ev])
    fine = {"camp sums": with_sum(r, "rare", "colder", "camp_prey", 1.0)}          # prey is in one tally only
    rl.check_runs([{**x, **fine} if x is r else x for x in ev])
    nothing = tallies([0.0] * len(SUMS))                           # a run without a single predator-step
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rl.check_runs([{**x, **nothing} if x is r else x for x in ev])
    many = tallies(sums_for(**{**SPARED, "guests": 1.2}))          # more guests than predator-steps
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rl.check_runs([{**x, **many} if x is r else x for x in ev])
    few = tallies(sums_for(**{**SPARED, "steps": 1.9e6}))          # fewer than 2 predators per step
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rl.check_runs([{**x, **few} if x is r else x for x in ev])


def test_a_run_that_died_out_has_the_steps_that_go_with_its_rows():
    """The world counts the camps of the step in which it stops and writes no row in that step: a run with 12 rows
    stopped at a step from 60,001 to 65,000."""
    ev = cut(on_file(), rl.BIRTH, 3, 12)
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rl.BIRTH, 3, 0.0))

    def check(steps):
        new = {"camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * steps))}
        rl.check_runs([{**x, **new} if x is r else x for x in ev])

    for steps in (12 * rl.EVERY + 1, 13 * rl.EVERY):
        check(steps)
    for steps in (12 * rl.EVERY, 13 * rl.EVERY + 1, 0, rl.STEPS):
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            check(steps)
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):       # not a whole number of steps
        rl.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * 60_001 + 1.0)} if x is r
                       else x for x in ev])
    last = cut(on_file(), rl.BIRTH, 3, ROWS - 1)                   # died out in the last 5,000 steps
    r = next(r for r in last if (r["arm"], r["s"], r["start"]) == (rl.BIRTH, 3, 0.0))
    ended = {"camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * rl.STEPS))}
    rl.check_runs([{**x, **ended} if x is r else x for x in last])                 # also in the very last step


def test_the_tallies_of_a_real_run_that_died_out_agree():
    """Fuel that costs far more than a hunt brings: everybody starves within a few dozen steps."""
    rows, sums, camp_sums, faults = w.simulate(5, 1.0, 0, 3, PLACES, PLACES, 0.0, False, OWN, OWN, 1.0, False, False,
                                               False, SELF, HERE, 1.0, 10_000, 5_000)
    assert np.isnan(rows).all() and faults == 0
    run = {"arm": rl.TESTED, "died out": True, "rows": 0, "highest move": NAN, "lowest move": NAN,
           "sums": {state: sums[i].tolist() for i, state in enumerate(STATES)},
           "camp sums": {state: {kind: camp_sums[i, j].tolist() for j, kind in enumerate(CLASSES)}
                         for i, state in enumerate(STATES)}}
    ran = camp_sums[:, :, CAMP_SUMS.index("camps")].sum() / CAMPS
    assert ran == int(ran) and 5 < ran < 200 and rl.tallies_agree(run) and rl.statuses_agree(run)
    assert rl.following_agrees(run)
    assert not rl.tallies_agree({**run, "died out": False}) and not rl.tallies_agree({**run, "rows": 1})


def test_a_recount_that_found_a_fault_is_refused():
    ev = on_file()
    for arm in rl.ARMS:
        with pytest.raises(RuntimeError, match="a run's members, hunters or hearths do not add up"):
            rl.check_runs(changed(ev, arm, 7, faults=1))


def test_outsiders_and_born_guests_are_refused_in_every_arm():
    ev = on_file()
    refused = "a run has guests or outsiders that its arm does not allow"

    def check(arm, **other):
        r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (arm, 3, 1.0))
        new = tallies(sums_for(**{**SPARED, **other}))
        rl.check_runs([{**x, **new} if x is r else x for x in ev])

    for arm in rl.ARMS:                                            # no arm lets offspring keep the ground, and in
        with pytest.raises(RuntimeError, match=refused):           # every arm the fire warms whoever is there
            check(arm, heirs=1e-6, guests=0.5)
        for other in (dict(outsiders=0.001), dict(missed=1e-6), dict(missed=-1e-6)):
            with pytest.raises(RuntimeError, match=refused):
                check(arm, **other)
        check(arm, guests=0.9, hunters=-0.5)                       # newcomers hunt at home: any share of guests,
        check(arm, guests=0.0)                                     # none included


def test_following_must_stay_at_1_in_every_arm(monkeypatch):
    ev = on_file()
    refused = "a run has following that its arm does not allow"
    for arm in rl.ARMS:
        at = rl.settings_of(arm)[4]
        assert at == 1.0 and not rl.settings_of(arm)[3]
        below, other = at - 0.0004, 0.9                            # within the rounding of a row; another value held
        for wrong in ({"highest move": below, "lowest move": below, "move over time": [below] * ROWS},
                      {"move over time": [at] * (ROWS - 1) + [below]},             # one row off, within the rounding
                      {"lowest move": at - 0.0002},     # every row on file is right, but one was lower as computed
                      {"highest move": at + 2e-9}, {"lowest move": at - 2e-9},     # beyond what rounding can do
                      {"highest move": other, "lowest move": other, "move over time": [other] * ROWS},
                      {"highest move": 0.0, "lowest move": 0.0, "move over time": [0.0] * ROWS}):
            with pytest.raises(RuntimeError, match=refused):
                rl.check_runs(changed(ev, arm, 3, **wrong))
        rl.check_runs(changed(ev, arm, 3, **{"highest move": at + 5e-10, "lowest move": at - 5e-10}))  # rounding
        rl.check_runs(changed(ev, arm, 3, **{"most turned away": 0.5}))            # moving and turned away: allowed
        with pytest.raises(RuntimeError, match="does not agree with its rows over time"):      # no row, yet a value
            rl.check_runs(changed(cut(ev, arm, 3, 0), arm, 3, **{"highest move": at}))
        r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (arm, 3, 1.0))
        value = dict(zip(SUMS, r["sums"]["rare"]))
        assert value["move"] == at * value["steps"] and value["with_move"] == 0
        for name, new in (("move", value["move"] * (1 - 3e-6)), ("move", value["move"] - 0.1 * value["steps"]),
                          ("move", -1e-9), ("move", NAN), ("with_move", float("inf")),
                          ("with_move", 2 * rl.HELD * value["fuel"]), ("with_move", -2 * rl.HELD * value["fuel"])):
            with pytest.raises(RuntimeError, match=f"{refused}|a run's tallies do not agree"):
                rl.check_runs([{**x, "sums": with_state_sum(r, "rare", name, new)} if x is r else x for x in ev])
        for name, new in (("move", value["move"] * (1 - 5e-7)), ("with_move", 0.5 * rl.HELD * value["fuel"])):
            rl.check_runs([{**x, "sums": with_state_sum(r, "rare", name, new)} if x is r else x for x in ev])
    assert rl.HELD * dict(zip(SUMS, ev[0]["sums"]["rare"]))["fuel"] < 1 and rl.HELD * 1e9 == 1  # a sum below 1: of 1
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rl.TESTED, 3, 1.0))           # going with fuel
    small = tallies(sums_for(**{**SPARED, "mean": 1e-9}))          # hardly any fuel: against 1
    rl.check_runs([{**x, **small} if x is r else x for x in ev])
    for with_move, fine in ((0.5 * rl.HELD, True), (2 * rl.HELD, False)):
        new = {**small, "sums": with_state_sum({**r, **small}, "rare", "with_move", with_move)}
        if fine:
            rl.check_runs([{**x, **new} if x is r else x for x in ev])
        else:
            with pytest.raises(RuntimeError, match=refused):
                rl.check_runs([{**x, **new} if x is r else x for x in ev])
    monkeypatch.setitem(rl.ARMS, rl.BIRTH, (SELF, OWN, RANDOM_CAMP, True, 1.0))    # an arm in which it could evolve
    with pytest.raises(RuntimeError, match=refused):               # is not an arm of this test
        rl.check_runs(ev)


def test_a_camp_beyond_its_places_is_refused_in_every_arm():
    ev = on_file()
    for arm in rl.ARMS:
        with pytest.raises(RuntimeError, match="a camp grew beyond its places"):
            rl.check_runs(changed(ev, arm, 2, **{"largest camp ever": 15.0}))


def test_rows_are_counted_from_the_first_while_they_are_whole():
    rows = np.ones((8, len(COLUMNS)))
    assert rl.filled_rows(rows) == (8, 0)
    for name in ("sorting", "gain", "mover_fuel"):                 # measures that may lack a value: still whole
        holed = rows.copy()
        holed[3, COLUMNS.index(name)] = NAN
        assert rl.filled_rows(holed) == (8, 0)
    died = rows.copy()
    died[5:] = NAN                                                 # the world stopped filling rows
    assert rl.filled_rows(died) == (5, 0)
    assert rl.filled_rows(np.full((8, len(COLUMNS)), NAN)) == (0, 0)
    for name in rl.NEEDED:
        holed = rows.copy()
        holed[5, COLUMNS.index(name)] = NAN                        # one needed value missing in row 6 of 8
        assert rl.filled_rows(holed) == (5, 3)                     # that row and the two after it still hold values


def test_numbers_without_a_value_are_written_as_null_and_read_back(tmp_path, monkeypatch):
    messy = {"a": [NAN, 1.0, float("inf")], "b": {"c": NAN}, "d": "x"}
    assert rl.strict(messy) == {"a": [None, 1.0, None], "b": {"c": None}, "d": "x"}
    monkeypatch.setattr(rl, "DATA", tmp_path)
    row = {"fuel": NAN, "s": 1, "moves over time": [0.001, NAN], "sums": {"rare": [1.0, NAN]},
           "camp sums": {"rare": {"colder": [NAN, 2.0]}}, "fuel per fifth": [0.1, NAN]}
    (tmp_path / "evolve.jsonl").write_text(json.dumps(rl.strict(row), allow_nan=False) + "\n")
    (back,) = rl.rows_of("evolve")
    assert math.isnan(back["fuel"]) and back["s"] == 1
    assert back["moves over time"][0] == 0.001 and math.isnan(back["moves over time"][1])
    assert back["sums"]["rare"][0] == 1.0 and math.isnan(back["sums"]["rare"][1])
    assert math.isnan(back["camp sums"]["rare"]["colder"][0]) and back["camp sums"]["rare"]["colder"][1] == 2.0
    assert back["fuel per fifth"][0] == 0.1 and math.isnan(back["fuel per fifth"][1])


@pytest.mark.parametrize("settings, verdict", (
    ({}, "HOLDS"),
    ({"fuel": {rl.BIRTH: 0.05}, "early": WAS}, "FALLS"),
    ({"low": {(rl.TESTED, 1.0): 3}}, "UNDECIDED"),
    ({"low": {(rl.BIRTH, 0.0): 3}}, "UNDECIDED"),
    (LOW_LATE, "UNDECIDED"),
    ({"fuel": {rl.BIRTH: 0.05}}, "INVALID"),                       # lost over rows 21 to 40 already
    ({"early": {rl.TESTED: 0.1, rl.FIRE: 0.3}}, "HOLDS")))         # those rows of the other two arms are not read
def test_the_verdict_stage_on_made_up_runs(tmp_path, monkeypatch, settings, verdict):
    """The whole verdict stage, from a file of made-up runs to the verdict on file."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rl.experiment_hash())
    monkeypatch.setattr(rl, "DATA", tmp_path)
    monkeypatch.setattr(rl, "REGISTERED", registered)
    ev = on_file(**settings)
    (tmp_path / "evolve.jsonl").write_text("".join(json.dumps(rl.strict(r), allow_nan=False) + "\n" for r in ev))
    (tmp_path / "evolve.json").write_text(json.dumps({"hash": rl.experiment_hash(), "cpu hours": 0.0}))
    rl.judge()
    result = json.loads((tmp_path / "judge.json").read_text())
    assert result["verdict"].startswith(verdict)
    assert result["fuel's cost in energy per step"] == pytest.approx(rl.PRICE)
    if verdict in ("HOLDS", "FALLS"):                              # the two outcomes exclude each other
        assert result["tests"][rl.TEST_L][rl.BIRTH_HOLDS] == (verdict == "HOLDS")
        assert result["tests"][rl.TEST_L][rl.BIRTH_LOST] == (verdict == "FALLS")
    assert len(result["table"]["fifth by fifth"]) == 6 and len(result["tests outside the verdict"]) == 8
    assert set(result["table"][rl.KEPT_RUNS]) == set(rl.WINDOWS)


SHORT = (("STEPS", 10_000), ("EVERY", 1_000))


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Every stage on a tiny scale, in its own folder, with its own seeds and the present code as registered."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rl.experiment_hash())
    for name, value in (("DATA", tmp_path / "data"), ("REGISTERED", registered), ("SEEDS", 2), *SHORT, ("NEED", 2),
                        ("WORKERS", 2), ("BASE", 9_800_000), ("MIN_STEPS", 100_000)):
        monkeypatch.setattr(rl, name, value)
    return tmp_path / "data"


def test_dry_run_of_every_stage(tiny):
    """The numbers mean nothing. Checks the order of the stages, the files, the one-run rule and the runs on file."""
    with pytest.raises(RuntimeError, match="evolve must run before judge"):
        rl.judge()
    assert not tiny.exists() or not list(tiny.glob("*.started"))        # a stage refused for its order is not marked
    rl.evolve()
    with pytest.raises(RuntimeError, match="evolve was started before: one run only"):
        rl.evolve()
    ev = rl.rows_of("evolve")
    assert len(ev) == 3 * 2 * 2 and min(r["seed"] for r in ev) >= 9_800_000        # not the registered seeds
    assert all(not r["died out"] and r["rows"] == 10 and r["values after the last row"] == 0 for r in ev)
    assert all(len(r["fuel over time"]) == len(r["moves over time"]) == 10 and r["faults"] == 0 for r in ev)
    assert all(r["most moves"] > 0 and r["move over time"] == [1.0] * 10 for r in ev)
    assert all(abs(r["highest move"] - 1) <= 1e-12 >= abs(r["lowest move"] - 1) for r in ev)
    assert all(r["largest camp ever"] <= 14 and r["born_away"] > 0 for r in ev)
    for r in ev:                                                   # a run from nobody helping starts rare, one from
        first = "rare" if r["start"] == 0.0 else "common"          # everybody helping starts common
        assert r["sums"][first][0] > 0 and sum(r["sums"][state][0] for state in STATES) > 7_500_000
        assert sum(r["camp sums"][state][kind][CAMP_SUMS.index("camps")] for state in STATES
                   for kind in CLASSES) == CAMPS * 10_000
        total = {name: sum(r["sums"][state][SUMS.index(name)] for state in STATES)
                 for name in ("steps", "guest", "outsider", "moves", "fire", "saved", "move")}
        assert total["guest"] > 0 and total["moves"] > 0           # newcomers hunt at home, and predators move
        assert total["outsider"] == 0 and total["fire"] == total["saved"]
        assert total["move"] == pytest.approx(total["steps"], rel=1e-12)           # the trait, as the world counts it
        fuel = r["fuel over time"]                                 # the windows of a run of 10 rows
        assert r["fuel early"] == pytest.approx(fuel[1], abs=0.0005)
        assert r["fuel"] == pytest.approx(np.mean(fuel[5:]), abs=0.0005)
        assert r["fuel last fifth"] == pytest.approx(np.mean(fuel[8:]), abs=0.0005)
        assert r["fuel per fifth"] == [pytest.approx(np.mean(fuel[i:i + 2]), abs=0.0005) for i in range(0, 10, 2)]
    rl.check_runs(ev)
    rl.judge()
    result = json.loads((tiny / "judge.json").read_text())
    assert result["verdict"] in ("FALLS", "HOLDS", "UNDECIDED") or result["verdict"].startswith("INVALID")
    assert result["hash"] == rl.experiment_hash() and set(result["table"]["measures"]) == set(rl.ARMS)
    assert len(result["tests outside the verdict"]) == 8 and len(result["table"]["fifth by fifth"]) == 6
    pooled = result["table"]["slopes, runs pooled"][rl.TESTED]["from 1"]["common"]
    assert pooled["steps"] > 1_500_000 and pooled["warmth"] is not None and pooled["warmth"] > 0
    assert pooled["trait for following"] == pytest.approx(1.0, rel=1e-12) and abs(pooled["following"]) < 1e-9
    assert sorted(p.name for p in tiny.glob("*.started")) == ["evolve.started", "judge.started"]
    before_text = (tiny / "judge.json").read_text()
    with pytest.raises(RuntimeError, match="judge was started before: one run only"):
        rl.judge()                                                 # the verdict cannot be made or written twice
    assert (tiny / "judge.json").read_text() == before_text


def test_a_stage_that_was_interrupted_cannot_start_again(tiny):
    tiny.mkdir()
    (tiny / "evolve.started").write_text("an earlier start")
    with pytest.raises(RuntimeError, match="evolve was started before"):
        rl.evolve()
    assert not (tiny / "evolve.jsonl").exists()


def test_a_stage_refuses_code_that_changed_after_an_earlier_stage(tiny):
    tiny.mkdir()
    (tiny / "evolve.json").write_text(json.dumps({"hash": "something else"}))
    with pytest.raises(RuntimeError, match="the code changed after evolve"):
        rl.start("judge")


def test_a_stage_refuses_code_that_is_not_the_registered_code(tiny, monkeypatch):
    rl.REGISTERED.write_text("0123456789abcdef")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rl.evolve()
    monkeypatch.setattr(rl, "REGISTERED", tiny / "no such file")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rl.evolve()


def test_a_run_here_is_a_run_of_the_test_before_only_longer(monkeypatch):
    """With the same seed, an arm here gives the run of the same arm in camp_fire_fixed_following row for row, and a
    longer run starts as the shorter one: the first rows of a run do not depend on its length."""
    for module in (rl, before):
        monkeypatch.setattr(module, "seed_of", lambda arm, start_fuel, s: 424_242 + s)
    for name, value in SHORT:
        monkeypatch.setattr(rl, name, value)
    monkeypatch.setattr(before, "STEPS", 5_000)                    # half as long there
    monkeypatch.setattr(before, "EVERY", 1_000)
    for arm, start in ((rl.TESTED, 0.0), (rl.FIRE, 1.0), (rl.BIRTH, 1.0)):
        here, there = rl.one_run((arm, start, 1)), before.one_run((arm, start, 1))
        assert here["seed"] == there["seed"] == 424_243 and here["rows"] == 10 and there["rows"] == 5
        for key in ("fuel over time", "moves over time", "move over time"):
            assert here[key][:5] == there[key] and len(here[key]) == 10
        assert here["fuel over time"][5:] != there["fuel over time"]           # the run goes on
        assert not here["died out"] and here["faults"] == 0
    monkeypatch.setattr(before, "STEPS", 10_000)                   # as long there: the same run, sums included
    here, there = rl.one_run((rl.BIRTH, 0.0, 2)), before.one_run((rl.BIRTH, 0.0, 2))
    for key in ("fuel over time", "moves over time", "sums", "camp sums", "fuel", "moves", "r", "sorting",
                "predators", "most moves", "largest camp ever"):
        assert here[key] == there[key]
    assert here["fuel"] == pytest.approx(np.mean(here["fuel over time"][5:]), abs=0.0005)
