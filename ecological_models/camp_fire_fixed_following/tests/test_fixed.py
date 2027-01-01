"""The slopes, the registered tests, the verdict rule, the checks on the runs on file, the seeds, the one-run rule
and a dry run."""

import json
import math

import numpy as np
import pytest

from ecological_models.camp_fire_fixed_following import run_fixed as rf
from ecological_models.camp_fire_fixed_following import world as w
from ecological_models.camp_fire_fixed_following.world import (CAMP_SUMS, CLASSES, COLUMNS, HERE, MEASURES, SELF,
                                                                STATES, SUMS)
from ecological_models.camp_fire_screen.world import CAMPS, G0, OWN, PLACES, RANDOM_CAMP, UPKEEP

NAN = float("nan")
ROWS = rf.STEPS // rf.EVERY
CONTROLS = tuple(arm + world for arm in rf.TRIPLES for world in (rf.FIRE, rf.BIRTH))
HELD_AT = {arm: rf.settings_of(arm)[4] for arm in rf.ARMS if not rf.settings_of(arm)[3] and rf.settings_of(arm)[4] > 0}
FUEL = {rf.STILL: 0.55, rf.WARM: 0.01, rf.HOME: 0.3, rf.FIXED: 0.5, rf.NEAR: 0.5, rf.FREED: 0.45, rf.ALONG: 0.01,
        **{arm: 0.01 if arm.endswith(rf.FIRE) else 0.02 for arm in CONTROLS}}
FALLEN = {(rf.HOME, 0.0): 12}                                  # where following evolves from 0: lost in 12 runs
RATE = {rf.STILL: 0.0, rf.WARM: 0.0005, rf.HOME: 0.002, rf.FIXED: 0.002, rf.NEAR: 0.002, rf.FREED: 0.002,
        rf.ALONG: 0.001, **{arm: 0.001 for arm in CONTROLS}}
CROWDED = dict(food=-0.03, warmth=0.013, arrivals=0.002)       # the hunt goes along: the food lost is above the warmth
SPARED = dict(food=-0.002, warmth=0.013, arrivals=0.002, hunters=0.5, guests=0.3)      # newcomers hunt at home
MEANS = {"food": 0.14, "hunt": 0.14, "saved": 0.001, "members": 8.0, "births": 0.007, "deaths": 0.007,
         "arrivals": 0.0}
LOST = "with moves to warmer camps helping is lost"
STAYS = "without moves helping arises and stays"
S_MISSES = "following evolves from 0: helping does not arise and stay"
S_NEAR, S_FREED = "following held fixed at 0.9: test F", "following evolves from 1: test F"
S_ALONG = "following held fixed at 1, the hunt goes along: helping arises and stays"
S_ALONG_LOST = "following held fixed at 1, the hunt goes along: helping is lost"
S_HIGHER = [f"{rf.HIGHER} {name}" for name in rf.COMPARISONS]
S_LESS = [f"{arm}: {rf.LESS}" for arm in (rf.HOME, rf.FREED)]


def shape(arm):
    """The made-up slopes and the made-up trait for following of an arm: where following evolves the trait is 0.8
    on average and falls by 0.2 per unit of own fuel; where it is held fixed it is the value it is held at."""
    home, _, _, follow, start_move = rf.settings_of(arm)
    base = dict(food=-0.02, warmth=0.03, arrivals=0.0, moves=0.0) if arm == rf.STILL else (
        CROWDED if home == HERE else SPARED)
    return {**base, **(dict(trait=0.8, following=-0.2) if follow else dict(trait=start_move))}


SLOPES = {arm: shape(arm) for arm in rf.ARMS}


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
        s[name] = float(round(steps * level)) if name in rf.COUNTS else steps * level
        s["with_" + name] = steps * spread * slopes[name]
    return [s[name] for name in SUMS]


def tallies(rare):
    """The two tallies of a made-up run: everything in the state where helping is rare, in the colder camps."""
    s = dict(zip(SUMS, rare))
    colder = {**{name: s[name] for name in (*rf.FLOATS, *rf.COUNTS)}, "left": s["moves"], "came": s["moves"],
              "camps": float(CAMPS * rf.STEPS), "camp_members": s["steps"], "camp_prey": 20.0 * CAMPS * rf.STEPS}
    none, no_camp = [0.0] * len(SUMS), [0.0] * len(CAMP_SUMS)
    return {"sums": {"rare": rare, "between": none, "common": none},
            "camp sums": {"rare": {"colder": [colder[name] for name in CAMP_SUMS], "warmer": no_camp},
                          "between": {kind: no_camp for kind in CLASSES},
                          "common": {kind: no_camp for kind in CLASSES}}}


def one(arm, start, fuel, died=False, rate=None, **slopes):
    follow, start_move = rf.settings_of(arm)[3:]
    rate = RATE[arm] if rate is None else rate
    moves, move = [rate] * ROWS, 0.8 if follow else start_move
    return {"arm": arm, "start": start, "died out": died, "fuel": fuel, "rows": ROWS, "values after the last row": 0,
            "faults": 0, "highest move": move, "lowest move": move, "most moves": rate, "moves over time": moves,
            "fuel over time": [fuel] * ROWS, "move over time": [move] * ROWS,
            "most turned away": 0.0001 if rf.moving(arm) else 0.0, "largest camp ever": 14.0,
            **{k: 1.0 for k in rf.ARM_FIELDS if k not in ("fuel", "moves", "move")}, "moves": rate, "move": move,
            **tallies(sums_for(**{**SLOPES[arm], **slopes}))}


def runs(fuel=None, low=None, high=None, died=None, values=None, slopes=None, rates=None, step=0.001):
    """Rows of every arm. `fuel`: fuel per arm (default FUEL). `low`: {(arm, start): n} runs of that arm fall to 0.1
    (by default the 12 of FALLEN, where following evolves from 0); `high`: the same, n runs at 0.3; `died`: n runs
    die out; `values`: {(arm, start): the fuel of each run}; `slopes`: {(arm, start): (n, slopes)} the first n runs
    of that arm and start get these slopes; `rates`: {(arm, start): the moves per predator-step of every run}.
    Within an arm the runs differ by `step`, so that a comparison has no ties."""
    level = {**FUEL, **(fuel or {})}
    low = {**FALLEN, **(low or {})}
    high, died, values, slopes, rates = (x or {} for x in (high, died, values, slopes, rates))
    ev = []
    for arm in rf.ARMS:
        for st in rf.STARTS:
            for s in range(rf.SEEDS):
                value = level[arm] + step * s if 0.2 < level[arm] < 0.6 else level[arm]
                if s < low.get((arm, st), 0):
                    value = 0.1
                if s < high.get((arm, st), 0):
                    value = 0.3
                if (arm, st) in values:
                    value = values[arm, st][s]
                n, other = slopes.get((arm, st), (0, {}))
                ev.append(one(arm, st, value, died=s < died.get((arm, st), 0), rate=rates.get((arm, st)),
                              **(other if s < n else {})))
    return ev


def verdict(**settings):
    tests = rf.tests_of(rf.table_of(runs(**settings)))
    return rf.verdict_of(tests), tests


def test_the_arms_and_their_settings():
    assert list(rf.ARMS) == [
        "no moves", "moves", "moves, newcomers hunt at home",
        "following held fixed at 1, newcomers hunt at home",
        "following held fixed at 1, newcomers hunt at home, random fire",
        "following held fixed at 1, newcomers hunt at home, random birth",
        "following held fixed at 0.9, newcomers hunt at home",
        "following held fixed at 0.9, newcomers hunt at home, random fire",
        "following held fixed at 0.9, newcomers hunt at home, random birth",
        "following evolves from 1, newcomers hunt at home",
        "following evolves from 1, newcomers hunt at home, random fire",
        "following evolves from 1, newcomers hunt at home, random birth",
        "following held fixed at 1"]
    # home, fire, birth, following can evolve, the trait for following at the start
    assert rf.settings_of(rf.STILL) == (HERE, OWN, OWN, False, 0.0)
    assert rf.settings_of(rf.WARM) == (HERE, OWN, OWN, True, 0.0)
    assert rf.settings_of(rf.HOME) == (SELF, OWN, OWN, True, 0.0)
    assert rf.settings_of(rf.ALONG) == (HERE, OWN, OWN, False, 1.0)
    for arm, follow, start_move in ((rf.FIXED, False, 1.0), (rf.NEAR, False, 0.9), (rf.FREED, True, 1.0)):
        assert rf.settings_of(arm) == (SELF, OWN, OWN, follow, start_move)
        assert rf.settings_of(arm + rf.FIRE) == (SELF, RANDOM_CAMP, OWN, follow, start_move)       # one thing differs
        assert rf.settings_of(arm + rf.BIRTH) == (SELF, OWN, RANDOM_CAMP, follow, start_move)
    assert rf.TRIPLES == (rf.FIXED, rf.NEAR, rf.FREED) and len(CONTROLS) == 6 and set(CONTROLS) < set(rf.ARMS)
    assert [arm for arm in rf.ARMS if not rf.moving(arm)] == [rf.STILL]
    assert rf.EVOLVING == (rf.WARM, rf.HOME, rf.FREED, rf.FREED + rf.FIRE, rf.FREED + rf.BIRTH)
    assert HELD_AT == {rf.FIXED: 1.0, rf.FIXED + rf.FIRE: 1.0, rf.FIXED + rf.BIRTH: 1.0, rf.NEAR: 0.9,
                       rf.NEAR + rf.FIRE: 0.9, rf.NEAR + rf.BIRTH: 0.9, rf.ALONG: 1.0}
    assert list(rf.COMPARISONS.values()) == [(rf.HOME, rf.FIXED), (rf.HOME, rf.NEAR), (rf.FREED, rf.FIXED),
                                             (rf.HOME, rf.FREED), (rf.ALONG, rf.FIXED)]
    # the test arm differs from the arm where following evolves from 0 in how following comes about only, and from
    # the arm with the hunt going along in the rule for the ground only
    assert rf.settings_of(rf.FIXED)[:3] == rf.settings_of(rf.HOME)[:3]
    assert rf.settings_of(rf.FIXED)[1:] == rf.settings_of(rf.ALONG)[1:]


def test_every_registered_run_has_its_own_seed():
    seeds = [rf.seed_of(*job) for job in rf.jobs_of()]
    assert len(seeds) == 13 * 2 * 20 == 520 and len(set(seeds)) == 520
    assert 7_000_000 <= min(seeds) and max(seeds) < 7_100_000


def test_cost_bars_and_sizes_are_the_registered_ones():
    assert rf.COST == pytest.approx(1.8976, abs=1e-4) and rf.PRICE == pytest.approx(1.8976 * G0, rel=1e-4)
    assert rf.LOOK_RANGE == 3 and PLACES == 14
    assert (rf.SEEDS, rf.NEED, rf.KEPT, rf.LOST, rf.P_BAR, rf.GAP) == (20, 18, 0.25, 0.15, 0.01, 0.10)
    assert (rf.STEPS, rf.EVERY, rf.MIN_STEPS, rf.MIN_SPREAD) == (200_000, 5_000, 1_000_000, 1e-6)
    assert list(rf.SLOPES) == ["food", "food as caught", "warmth", "members", "hunters", "guest", "births", "deaths",
                               "arrivals", "following"]
    assert set(rf.SLOPES.values()) == set(MEASURES) - {"heir", "fire", "outsider", "born_outsider"}
    assert set(rf.FLOATS) | set(rf.COUNTS) == (set(SUMS) & set(CAMP_SUMS)) and not set(rf.FLOATS) & set(rf.COUNTS)
    assert "move" in SUMS and "move" not in CAMP_SUMS          # the trait is in the sums per state only


def test_the_code_is_the_registered_code():
    assert rf.REGISTERED.read_text().strip() == rf.experiment_hash()


def test_the_margins_are_above_what_rounding_can_do():
    n, u = CAMPS * PLACES * rf.STEPS, 2.0 ** -53               # the most predator-steps a run can have
    one_tally = n * u / (1 - n * u)
    assert n == 403_200_000 and 2 * one_tally / (1 - one_tally) < 9e-8 < rf.MARGIN == 1e-7
    assert rf.close(1.34e8, 1.34e8 * (1 + 1.12e-9))            # what stopped the verdict stage of the crowding check
    assert rf.close(1.34e8, 1.34e8 * (1 + 9e-8)) and not rf.close(1.34e8, 1.34e8 * (1 + 2e-7))
    assert rf.close(0.0, 9e-8) and not rf.close(0.0, 2e-7)     # a sum below 1: against 1
    assert not rf.close(NAN, NAN) and not rf.close(1.0, float("inf"))
    # the spread of a step is a difference of two sums over at most 14 x 144 predators, added up over the steps: off
    # by less than (3 x 2016 + 200,000) u of the sum of squares, far below the margin taken of that sum
    assert (3 * PLACES * CAMPS + rf.STEPS) * u < 1e-10 < rf.MARGIN
    # following held fixed: the mean of at most 2,016 equal numbers, and a step's covariance of the trait with fuel
    camp = PLACES * CAMPS
    assert camp == 2016 and (camp + 1) * u < 3e-13 < rf.HELD == 1e-9
    assert (3 * camp + 4) * u < 7e-13 < rf.HELD
    assert 7e-13 / rf.MIN_SPREAD < rf.FLAT == 1e-6             # what rounding can make of a slope of a constant trait
    assert 0.1 / camp > 1e4 * rf.HELD                          # one predator with a trait 0.1 off moves a mean by more
    values = np.full(camp, 0.9)
    assert abs(values.mean() - 0.9) <= 3e-13 and abs(sum(values.tolist()) / camp - 0.9) <= 3e-13


def test_slopes_match_a_hand_count(monkeypatch):
    """Two steps of three predators each by hand, against a least-squares line with a level per step."""
    monkeypatch.setattr(rf, "MIN_STEPS", 6)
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
    out = rf.slopes_of(tally.tolist())
    centred = np.concatenate([f - f.mean() for f in fuel])
    line = {name: np.polyfit(centred, np.concatenate([v - v.mean() for v in values]), 1)[0]
            for name, values in y.items()}
    assert out["food"] == pytest.approx(line["hunt"]) and out["food as caught"] == pytest.approx(line["food"])
    assert out["warmth"] == pytest.approx(line["saved"]) and out["members"] == pytest.approx(line["members"])
    assert out["births"] == pytest.approx(line["births"]) and out["deaths"] == pytest.approx(line["deaths"])
    assert out["arrivals"] == pytest.approx(line["arrivals"]) and out["arrivals"] > 0
    assert out["hunters"] == pytest.approx(line["hunters"]) and out["hunters"] < out["members"]
    assert out["guest"] == pytest.approx(line["guest"])
    assert out["following"] == pytest.approx(line["move"]) and out["following"] < 0        # more fuel, less following
    assert out["food and warmth"] == pytest.approx(line["hunt"] + line["saved"])
    assert out["net"] == pytest.approx(line["hunt"] + line["saved"] - rf.PRICE)
    assert out["net / cost"] == pytest.approx(out["net"] / rf.PRICE) and out["food / cost"] == out["food"] / rf.PRICE
    assert out["steps"] == 6 and out["fuel"] == pytest.approx(np.concatenate(fuel).mean())
    assert out["spread"] == pytest.approx((centred ** 2).mean())
    assert out["members around a predator"] == pytest.approx(55 / 6)
    assert out["hunters on its ground"] == pytest.approx(43 / 6)
    assert out["share of guests"] == pytest.approx(3 / 6) and out["warmth per step"] == pytest.approx(0.023 / 6)
    assert out["trait for following"] == pytest.approx(3.6 / 6)


def test_made_up_sums_give_the_slopes_asked_for():
    out = rf.slopes_of(sums_for(food=-0.03, warmth=0.013, arrivals=0.002, caught=-0.02, hunters=0.5, guests=0.3,
                                guest=0.2, trait=0.7, following=-0.4))
    assert out["food"] == pytest.approx(-0.03) and out["warmth"] == pytest.approx(0.013)
    assert out["arrivals"] == pytest.approx(0.002) and out["food as caught"] == pytest.approx(-0.02)
    assert out["members"] == pytest.approx(2.0) and out["food and warmth"] == pytest.approx(-0.017)
    assert out["hunters"] == pytest.approx(0.5) and out["guest"] == pytest.approx(0.2)
    assert out["following"] == pytest.approx(-0.4) and out["trait for following"] == pytest.approx(0.7)
    assert out["share of guests"] == pytest.approx(0.3)
    assert out["hunters on its ground"] == pytest.approx(7.5) and out["members around a predator"] == pytest.approx(8)
    assert out["warmth per step"] == pytest.approx(0.001)


def test_no_slope_with_too_few_steps_or_with_hardly_any_spread_of_fuel():
    few = rf.slopes_of(sums_for(steps=rf.MIN_STEPS - 1, trait=0.8, following=-0.2))
    assert few["steps"] == rf.MIN_STEPS - 1 and few["fuel"] == pytest.approx(0.01)
    assert few["spread"] == pytest.approx(0.004) and few["share of guests"] == 0
    assert few["trait for following"] == pytest.approx(0.8)    # an average, not a slope: it has a value
    assert all(math.isnan(few[k]) for k in (*rf.SLOPES, "food and warmth", "net", "net / cost", "food / cost"))
    assert math.isfinite(rf.slopes_of(sums_for(steps=rf.MIN_STEPS))["net"])
    flat = rf.slopes_of(sums_for(spread=rf.MIN_SPREAD / 2))
    assert flat["spread"] == pytest.approx(rf.MIN_SPREAD / 2) and all(math.isnan(flat[k]) for k in rf.SLOPES)
    assert math.isfinite(rf.slopes_of(sums_for(spread=rf.MIN_SPREAD * 1.01))["following"])
    nothing = rf.slopes_of([0.0] * len(SUMS))
    assert nothing["steps"] == 0 and math.isnan(nothing["fuel"]) and math.isnan(nothing["net"])
    assert math.isnan(nothing["spread"]) and math.isnan(nothing["trait for following"])


def test_pooled_slopes_add_the_sums_of_the_runs_that_did_not_die_out():
    other = dict(food=-0.1, warmth=0.0, steps=1.5e7)
    ev = runs(slopes={(rf.STILL, 0.0): (5, other)})
    pooled = rf.table_of(ev)["slopes, runs pooled"][rf.STILL]
    weight = 5 * 1.5e7 / (5 * 1.5e7 + 15 * 5e6)                # same mean and spread of fuel: weighted by the steps
    assert pooled["from 0"]["rare"]["food"] == pytest.approx(weight * -0.1 + (1 - weight) * -0.02)
    assert pooled["from 0"]["rare"]["steps"] == 5 * 1.5e7 + 15 * 5e6
    assert pooled["from 1"]["rare"]["food"] == pytest.approx(-0.02)
    assert math.isnan(pooled["from 0"]["common"]["food"]) and pooled["from 0"]["common"]["steps"] == 0
    assert pooled["both starts"]["rare"]["steps"] == 5 * 1.5e7 + 35 * 5e6
    gone = rf.table_of(runs(slopes={(rf.STILL, 0.0): (5, other)}, died={(rf.STILL, 0.0): 5}))
    assert gone["slopes, runs pooled"][rf.STILL]["from 0"]["rare"]["food"] == pytest.approx(-0.02)
    assert rf.pooled([one(rf.STILL, 0.0, 0.5, died=True)], "rare") == [0.0] * len(SUMS)
    per_run = rf.table_of(ev)["slopes per run, helping rare"][rf.STILL + ", from 0"]
    assert len(per_run) == 20 and per_run[0]["food"] == pytest.approx(-0.1)
    assert per_run[5]["food"] == pytest.approx(-0.02)


def test_the_registered_tests_and_the_verdict():
    result, tests = verdict()
    assert result == "PASSED"
    assert tests["reference"] == {STAYS: True, LOST: True, rf.LOWER: True, "holds": True}
    assert tests[rf.TEST_F] == {
        rf.ARISES: True, rf.FIRE_LOST: True, rf.BIRTH_LOST: True, rf.MOVING: True, "holds": True,
        rf.KEPT_RUNS: [20, 20], "lost runs with a random fire, from 0 and 1": [20, 20],
        "lost runs with random birth, from 0 and 1": [20, 20], rf.MOVING_RUNS: [20, 20],
        rf.KEPT_RATES: [pytest.approx(0.002)] * 2,
        "rate of moves over all runs, from 0 and 1": [pytest.approx(0.002)] * 2,
        "rate of moves in the arm with moves, from 0 and 1": [pytest.approx(0.0005)] * 2}
    assert list(tests) == ["reference", rf.TEST_F]


@pytest.mark.parametrize("settings, failing", (
    ({"low": {(rf.FIXED, 0.0): 3}}, rf.ARISES),
    ({"low": {(rf.FIXED, 1.0): 3}}, rf.ARISES),
    ({"high": {(rf.FIXED + rf.FIRE, 0.0): 3}}, rf.FIRE_LOST),
    ({"high": {(rf.FIXED + rf.FIRE, 1.0): 3}}, rf.FIRE_LOST),
    ({"high": {(rf.FIXED + rf.BIRTH, 0.0): 3}}, rf.BIRTH_LOST),
    ({"high": {(rf.FIXED + rf.BIRTH, 1.0): 3}}, rf.BIRTH_LOST),
    ({"values": {(rf.FIXED + rf.BIRTH, 1.0): [0.2] * 20}}, rf.BIRTH_LOST),     # in between: neither kept nor lost
    ({"rates": {(rf.FIXED, 0.0): 0.0004}}, rf.MOVING),         # fewer moves than in the arm with moves
    ({"rates": {(rf.FIXED, 1.0): 0.0004}}, rf.MOVING),
    ({"rates": {(rf.FIXED, 1.0): 0.0, (rf.WARM, 1.0): 0.0}}, rf.MOVING),       # as many as there, but none at all
    ({"rates": {(rf.FIXED, 0.0): NAN}}, rf.MOVING)))
def test_what_fails_test_f(settings, failing):
    result, tests = verdict(**settings)
    assert result == "NOT PASSED" and tests["reference"]["holds"]
    assert not tests[rf.TEST_F][failing] and not tests[rf.TEST_F]["holds"]
    # that part and the whole, no other; but where helping is kept in 17 runs, it is kept with moves in at most 17
    assert sum(v is False for v in tests[rf.TEST_F].values()) == (3 if failing == rf.ARISES else 2)
    assert tests[rf.TEST_F][rf.MOVING] == (failing in (rf.FIRE_LOST, rf.BIRTH_LOST))


def test_the_bars_of_test_f():
    assert verdict(low={(rf.FIXED, 0.0): 2, (rf.FIXED, 1.0): 2})[0] == "PASSED"    # 18 of 20 from each start
    both = {(arm, st): 2 for arm in (rf.FIXED + rf.FIRE, rf.FIXED + rf.BIRTH) for st in rf.STARTS}
    assert verdict(high=both)[0] == "PASSED"                   # lost in 18 of 20 runs in both control worlds
    bar = rf.table_of(runs())[rf.RATES][rf.WARM]               # the mean of the 20 runs of the arm with moves
    assert bar == [pytest.approx(0.0005)] * 2
    assert verdict(rates={(rf.FIXED, 0.0): bar[0], (rf.FIXED, 1.0): bar[1]})[0] == "PASSED"    # as many moves: counts
    assert verdict(rates={(rf.FIXED, 0.0): bar[0] - 1e-9})[0] == "NOT PASSED"
    assert verdict(rates={(rf.FIXED, 0.0): 0.001, (rf.FIXED, 1.0): 0.001})[0] == "PASSED"      # fewer than where
    #                                                            following evolves from 0: part 4 reads the arm "moves"
    lost = verdict(fuel={rf.FIXED: 0.01})                      # helping is lost: no run in which it is kept
    assert lost[0] == "NOT PASSED" and not lost[1][rf.TEST_F][rf.ARISES] and not lost[1][rf.TEST_F][rf.MOVING]
    assert lost[1][rf.TEST_F][rf.FIRE_LOST] and lost[1][rf.TEST_F][rf.BIRTH_LOST]
    assert lost[1][rf.TEST_F][rf.KEPT_RUNS] == [0, 0] and lost[1][rf.TEST_F][rf.MOVING_RUNS] == [0, 0]
    assert all(math.isnan(v) for v in lost[1][rf.TEST_F][rf.KEPT_RATES])
    assert lost[1][rf.TEST_F]["rate of moves over all runs, from 0 and 1"] == [pytest.approx(0.002)] * 2
    gone = verdict(died={(rf.FIXED, 0.0): 3})                  # 17 runs left: not kept in 18
    assert gone[0] == "NOT PASSED" and not gone[1][rf.TEST_F][rf.ARISES] and not gone[1][rf.TEST_F][rf.MOVING]
    assert gone[1][rf.TEST_F][rf.KEPT_RUNS] == [17, 20] == gone[1][rf.TEST_F][rf.MOVING_RUNS]
    assert verdict(died={(rf.FIXED, 0.0): 2})[0] == "PASSED"
    dead = verdict(died={(rf.FIXED + rf.BIRTH, 1.0): 3})       # a control run that died out is not a run with helping
    assert dead[0] == "NOT PASSED" and not dead[1][rf.TEST_F][rf.BIRTH_LOST]                   # lost
    assert dead[1][rf.TEST_F]["lost runs with random birth, from 0 and 1"] == [20, 17]
    kept = verdict(fuel={rf.FIXED + rf.FIRE: 0.5})             # helping stays with a random fire
    assert kept[0] == "NOT PASSED" and not kept[1][rf.TEST_F][rf.FIRE_LOST] and kept[1][rf.TEST_F][rf.BIRTH_LOST]


def moves_set(ev, arm, start, rate_of):
    """The runs with the moves of one arm and start set by `rate_of(run, its number among the runs kept)`."""
    number = 0
    for r in ev:
        if (r["arm"], r["start"]) == (arm, start):
            r["moves"] = rate_of(r, number)
            number += r["fuel"] >= rf.KEPT
    return ev


def test_part_4_counts_the_runs_in_which_helping_is_kept_and_predators_move():
    """Part 4 is a count of runs, like part 1: helping kept and moves at the bar in the same run."""
    bar = rf.table_of(runs())[rf.RATES][rf.WARM][0]            # the rate of the arm with moves in the made-up runs
    # helping is kept in 18 runs in which nobody moves any more, and lost in two in which predators move a lot
    ev = moves_set(runs(low={(rf.FIXED, 0.0): 2}), rf.FIXED, 0.0, lambda r, n: 0.0 if r["fuel"] >= rf.KEPT else 0.006)
    table = rf.table_of(ev)
    tests = rf.tests_of(table)
    assert table[rf.RATES][rf.FIXED][0] == pytest.approx(0.0006) and table[rf.RATES][rf.WARM][0] == pytest.approx(bar)
    assert table[rf.KEPT_RATES][rf.FIXED] == [0.0, pytest.approx(0.002)] and table[rf.MOVING_RUNS][rf.FIXED] == [0, 20]
    assert tests[rf.TEST_F][rf.ARISES] and not tests[rf.TEST_F][rf.MOVING]
    assert rf.verdict_of(tests) == "NOT PASSED"
    # helping is kept in all 20 runs; two of them carry the moves: the mean over the kept runs is above the bar
    ev = moves_set(runs(), rf.FIXED, 1.0, lambda r, n: 0.006 if n < 2 else 0.0)
    table = rf.table_of(ev)
    assert table[rf.KEPT_RATES][rf.FIXED][1] == pytest.approx(0.0006) and table[rf.KEPT_RATES][rf.FIXED][1] > bar
    assert table[rf.MOVING_RUNS][rf.FIXED] == [20, 2]
    assert not rf.tests_of(table)[rf.TEST_F][rf.MOVING] and rf.verdict_of(rf.tests_of(table)) == "NOT PASSED"
    # the bar of the count: 18 of 20 runs with helping kept and moves at the bar; the two lost runs do not count
    ev = moves_set(runs(low={(rf.FIXED, 0.0): 2}), rf.FIXED, 0.0, lambda r, n: bar if r["fuel"] >= rf.KEPT else 0.0)
    table = rf.table_of(ev)
    assert table[rf.MOVING_RUNS][rf.FIXED] == [18, 20] and rf.verdict_of(rf.tests_of(table)) == "PASSED"
    ev = moves_set(runs(), rf.FIXED, 0.0, lambda r, n: 0.99 * bar if n < 3 else bar)          # three just below it
    table = rf.table_of(ev)
    assert table[rf.MOVING_RUNS][rf.FIXED] == [17, 20] and rf.verdict_of(rf.tests_of(table)) == "NOT PASSED"
    assert rf.tests_of(table)[rf.TEST_F][rf.ARISES] and table[rf.KEPT_RATES][rf.FIXED][0] < bar
    ev = moves_set(runs(), rf.FIXED, 0.0, lambda r, n: 0.99 * bar if n < 2 else bar)
    assert rf.table_of(ev)[rf.MOVING_RUNS][rf.FIXED] == [18, 20]
    assert rf.verdict_of(rf.tests_of(rf.table_of(ev))) == "PASSED"
    # a bar of 0 is met only by a run in which predators move at all; a run that died out is not a run with helping
    still = runs(rates={(rf.WARM, 0.0): 0.0, (rf.WARM, 1.0): 0.0, (rf.FIXED, 0.0): 0.0})
    assert rf.table_of(still)[rf.MOVING_RUNS][rf.FIXED] == [0, 20]
    died = runs(died={(rf.FIXED, 1.0): 2}, rates={(rf.FIXED, 1.0): 0.003})
    assert rf.table_of(died)[rf.KEPT_RATES][rf.FIXED] == [pytest.approx(0.002), pytest.approx(0.003)]
    assert rf.table_of(died)[rf.MOVING_RUNS][rf.FIXED] == [20, 18]
    none = runs(died={(rf.WARM, 0.0): 20})                     # no bar from that start: no run counts
    assert rf.table_of(none)[rf.MOVING_RUNS][rf.FIXED] == [0, 20]


UNEVEN = {(rf.WARM, st): [0.15] * 18 + [3.0] * 2 for st in rf.STARTS}          # lost in 18 runs, yet a mean of 0.435


@pytest.mark.parametrize("settings, failing", (
    ({"low": {(rf.STILL, 0.0): 3}}, STAYS),
    ({"low": {(rf.STILL, 1.0): 3}}, STAYS),
    ({"high": {(rf.WARM, 1.0): 3}}, LOST),
    ({"values": UNEVEN, "fuel": {rf.STILL: 0.4}}, rf.LOWER)))
def test_what_fails_the_reference(settings, failing):
    result, tests = verdict(**settings)
    assert result == "INVALID: the reference does not hold"
    assert not tests["reference"][failing] and not tests["reference"]["holds"]
    assert sum(not v for v in tests["reference"].values()) == 2                # that part and the whole, no other


def test_runs_that_died_out_fail_the_reference_twice():
    result, tests = verdict(died={(rf.STILL, 1.0): 3})             # 17 runs left: not kept in 18, too few to compare
    assert result.startswith("INVALID") and not tests["reference"][STAYS]
    assert not tests["reference"][rf.LOWER] and tests["reference"][LOST]
    assert verdict(died={(rf.STILL, 1.0): 2, (rf.WARM, 0.0): 2})[0] == "PASSED"


def test_the_reference_comes_before_test_f():
    result, tests = verdict(low={(rf.STILL, 0.0): 3}, fuel={rf.FIXED: 0.01})
    assert result.startswith("INVALID") and not tests[rf.TEST_F]["holds"]
    result, tests = verdict(low={(rf.STILL, 0.0): 3})
    assert result.startswith("INVALID") and tests[rf.TEST_F]["holds"]


def test_the_verdict_reads_only_its_own_arms():
    """The arm where following evolves from 0, the arms with following held at 0.9 or evolving from 1 and the arm
    with the hunt going along are outside the verdict, whatever they give."""
    other = {rf.HOME: 0.5, rf.NEAR: 0.01, rf.NEAR + rf.FIRE: 0.4, rf.NEAR + rf.BIRTH: 0.4, rf.FREED: 0.01,
             rf.FREED + rf.FIRE: 0.4, rf.FREED + rf.BIRTH: 0.4, rf.ALONG: 0.5}
    changed = runs(fuel=other, low={(rf.HOME, 0.0): 0},
                   slopes={(arm, st): (20, dict(food=-0.05, arrivals=-0.01, warmth=0.001, following=0.3))
                           for arm in rf.EVOLVING for st in rf.STARTS},
                   rates={(arm, st): 0.0 for arm in (rf.HOME, rf.NEAR, rf.FREED, rf.ALONG) for st in rf.STARTS})
    table = rf.table_of(changed)
    assert rf.verdict_of(rf.tests_of(table)) == "PASSED"
    seconds = rf.seconds_of(table)
    assert not seconds[S_MISSES]["holds"] and not seconds[S_NEAR]["holds"] and not seconds[S_FREED]["holds"]
    assert seconds[S_ALONG]["holds"] and not seconds[S_ALONG_LOST]["holds"]
    assert not any(seconds[name]["holds"] for name in S_LESS)


def test_fuel_exactly_at_a_bar_counts_and_a_run_that_died_out_does_not():
    table = rf.table_of(runs(fuel={rf.STILL: rf.KEPT, rf.WARM: rf.LOST}, step=0))
    kept, lost = table[rf.KEPT_RUNS], table[rf.LOST_RUNS]
    assert kept[rf.STILL] == [20, 20] and lost[rf.WARM] == [20, 20]
    table = rf.table_of(runs(fuel={rf.STILL: rf.KEPT - 1e-9, rf.WARM: rf.LOST + 1e-9}, step=0))
    assert table[rf.KEPT_RUNS][rf.STILL] == [0, 0] and table[rf.LOST_RUNS][rf.WARM] == [0, 0]
    table = rf.table_of(runs(died={(rf.STILL, 0.0): 3, (rf.WARM, 1.0): 4}))
    assert table[rf.KEPT_RUNS][rf.STILL] == [17, 20]
    assert table[rf.LOST_RUNS][rf.WARM] == [20, 16]
    assert table["died out"][rf.STILL + ", from 0"] == 3 and table["died out"][rf.WARM + ", from 1"] == 4
    assert math.isnan(rf.table_of(runs(fuel={rf.ALONG: NAN}))["mean fuel"][rf.ALONG + ", from 0"])


def test_missing_runs_are_refused():
    with pytest.raises(RuntimeError, match="runs are missing"):
        rf.table_of(runs()[1:])


def test_a_comparison_needs_a_small_p_and_a_gap(monkeypatch):
    table = rf.table_of(runs())                                    # no moves 0.55, to warmer camps 0.01
    warm = table[rf.LOWER]
    assert warm["shown"] and warm["from 0"]["gap"] == pytest.approx(0.5495) and warm["from 0"]["p"] < 1e-6
    assert warm["from 0"]["runs"] == [rf.SEEDS, rf.SEEDS] and warm["from 0"]["mean low"] == pytest.approx(0.01)
    higher = table[rf.HIGHER]
    assert list(higher) == list(rf.COMPARISONS)
    first, second, third, fourth, fifth = (higher[name] for name in rf.COMPARISONS)
    assert first["shown"] and first["from 1"]["gap"] == pytest.approx(0.2)         # 0.5 against 0.3, run by run
    assert first["from 1"]["mean low"] == pytest.approx(0.3095)
    assert first["from 1"]["mean high"] == pytest.approx(0.5095)
    assert first["from 0"]["mean low"] == pytest.approx((12 * 0.1 + 8 * 0.3155) / 20)
    assert second["shown"] and second["from 0"]["gap"] == pytest.approx(first["from 0"]["gap"])
    assert not third["shown"] and third["from 0"]["gap"] == pytest.approx(0.05)    # 0.5 against 0.45: below the gap
    assert third["from 0"]["p"] < 0.01 and not third["from 0"]["shown"]
    assert fourth["shown"] and fourth["from 1"]["gap"] == pytest.approx(0.15)      # 0.45 against 0.3
    assert fifth["shown"] and fifth["from 0"]["mean low"] == pytest.approx(0.01)   # against the hunt going along
    near = rf.table_of(runs(fuel={rf.WARM: 0.47, rf.STILL: 0.5, rf.HOME: 0.47}, low={(rf.HOME, 0.0): 0}, step=0))
    assert not near[rf.LOWER]["shown"] and not near[rf.HIGHER][list(rf.COMPARISONS)[0]]["shown"]   # apart by 0.03
    split = {(rf.WARM, 0.0): [0.0] * 10 + [0.9] * 10}              # a large gap, with half the runs above the other arm
    compared = rf.table_of(runs(values=split))[rf.LOWER]
    assert compared["from 0"]["p"] > 0.4 and not compared["from 0"]["shown"] and compared["from 1"]["shown"]
    assert not compared["shown"]
    one_start = rf.table_of(runs(values={(rf.HOME, 1.0): [0.45] * 20}))[rf.HIGHER][list(rf.COMPARISONS)[0]]
    assert one_start["from 0"]["shown"] and not one_start["from 1"]["shown"] and not one_start["shown"]
    monkeypatch.setattr(rf, "NEED", 5)                             # five against five without overlap, by hand:
    a, b = [0.10, 0.11, 0.12, 0.13, 0.14], [0.30, 0.31, 0.32, 0.33, 0.34]      # U = 0, mean 12.5, correction 0.5
    z = (0 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)
    out = rf.lower([one(rf.WARM, 0.0, v) for v in a], [one(rf.STILL, 0.0, v) for v in b])
    assert out["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9) and out["shown"]
    few = rf.lower([one(rf.WARM, 0.0, v, died=v < 0.11) for v in a], [one(rf.STILL, 0.0, v) for v in b])
    assert few["runs"] == [4, 5] and not few["shown"] and math.isnan(few["p"])


def test_the_rate_of_moves_is_the_mean_over_the_runs_that_did_not_die_out():
    ev = runs(died={(rf.FIXED, 0.0): 5})
    for r in ev:
        if (r["arm"], r["start"]) == (rf.FIXED, 0.0):
            r["moves"] = 0.5 if r["died out"] else 0.003
    table = rf.table_of(ev)
    assert table[rf.RATES][rf.FIXED] == [pytest.approx(0.003), pytest.approx(0.002)]
    assert table[rf.KEPT_RATES][rf.FIXED] == [pytest.approx(0.003), pytest.approx(0.002)]
    assert table[rf.RATES][rf.STILL] == [0.0, 0.0] == table[rf.KEPT_RATES][rf.STILL]
    assert all(math.isnan(v) for v in table[rf.KEPT_RATES][rf.WARM])           # no run with helping kept there
    assert table[rf.KEPT_RATES][rf.HOME] == [pytest.approx(0.002)] * 2         # 8 and 20 runs
    assert table["trait for following from 0 and 1"][rf.HOME] == [pytest.approx(0.8)] * 2
    assert table["trait for following from 0 and 1"][rf.STILL] == [0.0, 0.0]
    assert table["trait for following from 0 and 1"][rf.FIXED] == [1.0, 1.0]
    assert table["trait for following from 0 and 1"][rf.NEAR] == [pytest.approx(0.9)] * 2


def test_the_tests_outside_the_verdict():
    seconds = rf.seconds_of(rf.table_of(runs()))
    assert list(seconds) == [S_MISSES, S_NEAR, S_FREED, S_ALONG, S_ALONG_LOST, *S_HIGHER, *S_LESS]
    assert len(seconds) == 12
    assert seconds[S_MISSES] == {"holds": True, rf.KEPT_RUNS: [8, 20]}
    for name in (S_NEAR, S_FREED):
        assert seconds[name]["holds"] and seconds[name][rf.KEPT_RUNS] == [20, 20]
        assert all(seconds[name][part] for part in (rf.ARISES, rf.FIRE_LOST, rf.BIRTH_LOST, rf.MOVING))
    assert seconds[S_ALONG] == {"holds": False, rf.KEPT_RUNS: [0, 0]}
    assert seconds[S_ALONG_LOST] == {"holds": True, rf.LOST_RUNS: [20, 20]}
    assert [seconds[name]["holds"] for name in S_HIGHER] == [True, True, False, True, True]
    assert seconds[S_HIGHER[0]]["from 1: gap"] == pytest.approx(0.2) and seconds[S_HIGHER[0]]["from 0: shown"]
    assert seconds[S_HIGHER[2]]["from 0: gap"] == pytest.approx(0.05) and not seconds[S_HIGHER[2]]["from 1: shown"]
    assert set(seconds[S_HIGHER[0]]) == {"holds", "from 0: gap", "from 0: p", "from 0: shown", "from 1: gap",
                                         "from 1: p", "from 1: shown"}
    for name in S_LESS:
        assert seconds[name]["holds"]
        assert seconds[name]["slope of following on own fuel"]["rare"] == pytest.approx(-0.2)
        assert math.isnan(seconds[name]["slope of following on own fuel"]["common"])
    other = rf.seconds_of(rf.table_of(runs(
        fuel={rf.NEAR: 0.3, rf.NEAR + rf.BIRTH: 0.2, rf.FREED: 0.01, rf.ALONG: 0.5, rf.HOME: 0.5},
        low={(rf.HOME, 0.0): 0, (rf.NEAR, 1.0): 3}, rates={(rf.FREED, 0.0): 0.0001},
        slopes={(rf.HOME, 0.0): (20, dict(following=0.5)), (rf.HOME, 1.0): (20, dict(following=0.5)),
                (rf.FREED, 1.0): (20, dict(steps=1000.0))})))
    assert other[S_MISSES] == {"holds": False, rf.KEPT_RUNS: [20, 20]}
    assert not other[S_NEAR][rf.ARISES] and other[S_NEAR][rf.FIRE_LOST] and not other[S_NEAR][rf.BIRTH_LOST]
    assert not other[S_NEAR][rf.MOVING] and other[S_NEAR][rf.KEPT_RUNS] == [20, 17]
    assert other[S_NEAR]["lost runs with random birth, from 0 and 1"] == [0, 0]
    assert not other[S_FREED][rf.ARISES] and not other[S_FREED][rf.MOVING] and other[S_FREED][rf.FIRE_LOST]
    assert other[S_ALONG]["holds"] and not other[S_ALONG_LOST]["holds"]
    assert [other[name]["holds"] for name in S_HIGHER] == [False, False, True, False, False]
    assert not other[S_LESS[0]]["holds"] and other[S_LESS[1]]["holds"]        # from 0 alone: the 20 runs that have one
    none = rf.seconds_of(rf.table_of(runs(slopes={(rf.FREED, st): (20, dict(steps=1000.0)) for st in rf.STARTS})))
    assert not none[S_LESS[1]]["holds"] and none[S_LESS[0]]["holds"]          # no state has a slope: not shown
    assert all(math.isnan(v) for v in none[S_LESS[1]]["slope of following on own fuel"].values())


def test_those_with_more_fuel_follow_less_in_every_state_that_has_a_slope():
    def table(rare, common):
        ev = runs()
        for r in ev:
            if r["arm"] == rf.HOME:
                kept = dict(zip(SUMS, sums_for(**{**SLOPES[rf.HOME], "following": common, "mean": 0.4})))
                r["sums"] = {**r["sums"], "rare": sums_for(**{**SLOPES[rf.HOME], "following": rare}),
                             "common": [kept[name] for name in SUMS]}
                r["camp sums"] = {**r["camp sums"],
                                  "common": tallies([kept[name] for name in SUMS])["camp sums"]["rare"]}
        return rf.table_of(ev)

    both = rf.less_of(table(-0.2, -0.1), rf.HOME)
    assert both["holds"] and both["slope of following on own fuel"]["common"] == pytest.approx(-0.1)
    assert math.isnan(both["slope of following on own fuel"]["between"])
    assert not rf.less_of(table(-0.2, 0.1), rf.HOME)["holds"] and not rf.less_of(table(0.2, -0.1), rf.HOME)["holds"]
    assert not rf.less_of(table(-0.2, 0.0), rf.HOME)["holds"]                 # a slope of 0 is not below 0,
    assert not rf.less_of(table(-0.2, -0.9 * rf.FLAT), rf.HOME)["holds"]      # nor is one that rounding could give
    assert rf.less_of(table(-0.2, -1.1 * rf.FLAT), rf.HOME)["holds"]


def test_the_runs_in_which_following_falls_with_own_fuel_are_counted():
    ev = runs(slopes={(rf.HOME, 0.0): (5, dict(following=0.3)), (rf.HOME, 1.0): (3, dict(steps=1000.0)),
                      (rf.FREED, 0.0): (20, dict(following=0.0)), (rf.FREED, 1.0): (4, dict(following=-0.5 * rf.FLAT))},
              died={(rf.WARM, 1.0): 4})
    signs = rf.table_of(ev)[rf.SIGNS]
    assert set(signs) == set(rf.EVOLVING) and set(signs[rf.HOME]) == {"from 0", "from 1", "both starts"}
    assert signs[rf.HOME]["from 0"]["rare"] == {"runs with a slope": 20, "below 0": 15}
    assert signs[rf.HOME]["from 1"]["rare"] == {"runs with a slope": 17, "below 0": 17}        # three: too few steps
    assert signs[rf.HOME]["both starts"]["rare"] == {"runs with a slope": 37, "below 0": 32}
    assert signs[rf.HOME]["from 0"]["common"] == {"runs with a slope": 0, "below 0": 0}
    assert signs[rf.FREED]["from 0"]["rare"] == {"runs with a slope": 20, "below 0": 0}        # 0 is not below 0
    assert signs[rf.FREED]["from 1"]["rare"] == {"runs with a slope": 20, "below 0": 16}       # four within rounding
    assert signs[rf.WARM]["from 1"]["rare"] == {"runs with a slope": 16, "below 0": 16}        # four died out


def test_warmer_against_colder_camps_by_hand():
    run = one(rf.FIXED, 0.0, 0.01)
    warmer = dict(zip(CAMP_SUMS, [0.0] * len(CAMP_SUMS)))
    warmer.update(steps=2000.0, fuel=400.0, food=250.0, hunt=240.0, saved=30.0, members=24000.0, births=10.0,
                  deaths=16.0, left=2.0, came=12.0, camps=200.0, camp_members=2000.0, camp_prey=3000.0,
                  hunters=15000.0, guest=800.0, heir=0.0, fire=30.0, outsider=0.0, born_outsider=0.0)
    run["camp sums"]["rare"]["warmer"] = [warmer[name] for name in CAMP_SUMS]
    out = rf.camps_of([run, one(rf.FIXED, 0.0, 0.01, died=True)], "rare")
    found = out["warmer"]
    assert found["share of the predator-steps"] == pytest.approx(2000 / (2000 + 5e6))
    assert found["members per camp"] == 10 and found["members around a predator"] == 12
    assert found["hunters on its ground"] == 7.5 and found["share of guests"] == 0.4
    assert found["prey on the ground"] == 15
    assert found["food caught"] == 0.125 and found["food from the hunt"] == 0.12 and found["warmth"] == 0.015
    assert found["fuel trait"] == 0.2 and found["fuel's cost"] == pytest.approx(0.2 * rf.PRICE)
    assert found["balance"] == pytest.approx(0.12 - UPKEEP + 0.015 - 0.2 * rf.PRICE)
    assert found["births per 1000"] == 5 and found["deaths per 1000"] == 8
    assert found["net arrivals per camp per 1000 steps"] == 50
    assert out["colder"]["members per camp"] == pytest.approx(5e6 / (CAMPS * rf.STEPS))
    assert out["colder"]["net arrivals per camp per 1000 steps"] == 0 and out["colder"]["prey on the ground"] == 20
    assert out["colder"]["share of guests"] == pytest.approx(0.3)
    empty = rf.camps_of([run], "common")
    assert all(math.isnan(v) for v in empty["warmer"].values())
    table = rf.table_of(runs())
    assert set(table["camps, runs pooled"]) == set(rf.ARMS)
    assert set(table["camps, runs pooled"][rf.ALONG]) == set(STATES)
    assert math.isnan(rf.over(1.0, 0.0)) and math.isnan(rf.over(NAN, 2.0)) and rf.over(1.0, 2.0) == 0.5


def test_reported_measures():
    table = rf.table_of(runs())
    assert set(table["measures, both starts"]) == set(rf.ARMS)
    assert table["measures, both starts"][rf.FIXED]["fuel"] == pytest.approx(0.5 + 0.001 * 9.5)
    assert table["measures, both starts"][rf.FIXED]["moves"] == pytest.approx(0.002)
    assert table["slopes, runs pooled"][rf.NEAR]["both starts"]["rare"]["trait for following"] == pytest.approx(0.9)
    assert table["slopes, runs pooled"][rf.NEAR]["both starts"]["rare"]["following"] == 0
    assert "r_c" not in rf.ARM_FIELDS                              # it takes a predator to hunt around its camp


def on_file(**settings):
    """Made-up rows for every registered run, with the registered seeds."""
    ev, count = runs(**settings), {}
    for r in ev:
        key = (r["arm"], r["start"])
        r["s"] = count[key] = count.get(key, -1) + 1
        r["seed"] = rf.seed_of(r["arm"], r["start"], r["s"])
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
            late = series["fuel over time"][ROWS // 2:rows]
            late_moves = series["moves over time"][ROWS // 2:rows]
            r = {**r, **series, "rows": rows, "died out": True, "fuel": sum(late) / len(late) if late else NAN,
                 "moves": sum(late_moves) / len(late_moves) if late_moves else NAN,
                 "most moves": max(series["moves over time"][:rows], default=NAN),
                 "highest move": max(series["move over time"][:rows], default=NAN),
                 "lowest move": min(series["move over time"][:rows], default=NAN),
                 "camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * rf.EVERY * (rows + 1)))}
            if not rows:
                r = {**r, "most turned away": NAN, "largest camp ever": NAN}
        out.append(r)
    return out


def test_the_runs_on_file_must_be_the_registered_ones():
    ev = on_file()
    rf.check_runs(ev)
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rf.check_runs(ev[1:] + ev[-1:])                            # the right number of runs, one of them twice
    with pytest.raises(RuntimeError, match="not the registered ones"):
        rf.check_runs([{**ev[0], "seed": ev[0]["seed"] + 1}] + ev[1:])


def test_a_run_that_lasted_must_have_every_row():
    ev = on_file()
    refused = "rows and dying out do not agree in a run"
    with pytest.raises(RuntimeError, match=refused):
        rf.check_runs(changed(ev, rf.FIXED, 3, rows=ROWS - 1))
    with pytest.raises(RuntimeError, match=refused):
        rf.check_runs(changed(ev, rf.FIXED, 3, **{"died out": True}))              # every row, yet marked as died out
    with pytest.raises(RuntimeError, match=refused):
        rf.check_runs(changed(cut(ev, rf.FIXED, 3, 12), rf.FIXED, 3, **{"died out": False}))
    rf.check_runs(cut(ev, rf.FIXED, 3, 12))                        # died out before the second half: no fuel
    rf.check_runs(cut(ev, rf.WARM, 5, 30))
    rf.check_runs(cut(ev, rf.FREED, 5, ROWS - 1))
    for arm in (rf.STILL, rf.FIXED, rf.NEAR, rf.HOME):
        rf.check_runs(cut(ev, arm, 3, 0))                          # no row at all
    with pytest.raises(RuntimeError, match="a run has values after a row without them"):
        rf.check_runs(changed(cut(ev, rf.FIXED, 3, 12), rf.FIXED, 3, **{"values after the last row": 2}))


def test_a_runs_summary_must_agree_with_its_rows_over_time():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"]) == (rf.HOME, 15))
    late = [r["fuel"]] * (ROWS - 1) + [r["fuel"] + 0.2]            # the last row differs: the mean moves by 0.01
    for wrong in ({"fuel": NAN}, {"fuel": r["fuel"] + 0.0006}, {"fuel": r["fuel"] - 0.0006}, {"fuel over time": late},
                  {"highest move": r["highest move"] + 0.0006}, {"lowest move": r["lowest move"] - 0.0006},
                  {"most moves": r["most moves"] * 1.001}, {"highest move": 0.5},
                  {"moves": r["moves"] * 1.001}, {"moves": NAN},   # the rate that part 4 of the test reads
                  {"moves over time": r["moves over time"] + [0.0004]},            # one row too many
                  {"moves over time": r["moves over time"][:-1]},
                  {"moves over time": r["moves over time"][:-1] + [0.1], "most moves": 0.1},
                  {"fuel over time": r["fuel over time"][:-1] + [NAN]},            # a row counted, without its fuel
                  {"move over time": [NAN] + r["move over time"][1:]}, {"rows": ROWS + 1}):
        with pytest.raises(RuntimeError, match="a run's summary does not agree with its rows over time"):
            rf.check_runs(changed(ev, rf.HOME, 15, **wrong))
    rf.check_runs(changed(ev, rf.HOME, 15, fuel=r["fuel"] + 0.0005))               # written rounded: within 0.0005
    assert rf.ROUNDING == pytest.approx(0.0005, rel=0.01) and rf.ROUNDING > 0.0005


def test_a_runs_tallies_must_agree():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rf.HOME, 5, 0.0))
    value = {name: r["sums"]["rare"][SUMS.index(name)] for name in SUMS}
    steps, moves = value["steps"], value["moves"]
    wrong = [{"sums": with_state_sum(r, "rare", name, value[name] * (1 + 3e-7))} for name in ("fuel", "hunt")]
    wrong += [{"sums": with_state_sum(r, "rare", name, value[name] + 1)}
              for name in ("steps", "members", "births", "deaths", "hunters", "guest")]
    wrong += [{"sums": with_state_sum(r, "rare", "food", value["food"] + 5)},     # one prey more in one tally
              {"sums": with_state_sum(r, "rare", "members", value["members"] * (1 + 1e-9))},   # a count: no margin
              {"sums": with_state_sum(r, "rare", "moves", moves + 1)},
              {"sums": with_state_sum(r, "rare", "spread", -1.0)},                 # a sum of squares below 0
              {"sums": with_state_sum(r, "rare", "spread", 2 * value["fuel2"])},
              {"sums": with_state_sum(r, "rare", "food", NAN)},
              {"sums": with_state_sum(r, "rare", "move", -1e-9)},                  # the trait for following below 0,
              {"sums": with_state_sum(r, "rare", "move", steps + 1e-3)},           # above 1 per predator-step,
              {"sums": with_state_sum(r, "rare", "move", NAN)},                    # or without a value
              {"sums": with_state_sum(r, "rare", "with_move", float("inf"))},
              {"sums": with_state_sum(r, "between", "steps", 1.0)},                # steps in one tally only
              {"sums": {**r["sums"], "rare": r["sums"]["rare"][:-1]}},             # a sum short
              {"sums": {k: v for k, v in r["sums"].items() if k != "common"}},     # a state missing
              {"camp sums": with_sum(r, "rare", "colder", "left", moves - 1)},
              {"camp sums": with_sum(r, "rare", "warmer", "came", 1.0)},
              {"camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * rf.STEPS - 1)},      # a camp-step missing
              {"camp sums": with_sum(r, "common", "warmer", "camps", 1.0)},                     # one too many
              {"camp sums": with_sum(r, "rare", "colder", "camp_members", steps - 1)},
              {"camp sums": with_sum(r, "rare", "warmer", "camp_prey", NAN)},
              {"camp sums": {**r["camp sums"], "rare": {"colder": r["camp sums"]["rare"]["colder"]}}}]
    for new in wrong:
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rf.check_runs([{**x, **new} if x is r else x for x in ev])
    for name in ("fuel", "hunt"):                                  # added in another order: within the margin
        fine = {"sums": with_state_sum(r, "rare", name, value[name] * (1 + 5e-8))}
        rf.check_runs([{**x, **fine} if x is r else x for x in ev])
    for move in (0.0, steps, 0.3 * steps):                         # following evolves: any mean from 0 to 1
        rf.check_runs([{**x, "sums": with_state_sum(r, "rare", "move", move)} if x is r else x for x in ev])
    moved = with_sum(r, "rare", "colder", "camps", CAMPS * (rf.STEPS - 1))         # a step counted for another state:
    moved["common"]["warmer"][CAMP_SUMS.index("camps")] = float(CAMPS)             # the total is right, no state is
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rf.check_runs([{**x, "camp sums": moved} if x is r else x for x in ev])
    for camps in (steps / PLACES - CAMPS, CAMPS * 2 * rf.STEPS):   # more than 14 a camp; a run twice as long
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rf.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", camps)} if x is r else x
                           for x in ev])
    slack = rf.MARGIN * value["fuel2"]                             # the spread: a little below 0 by rounding is fine
    rf.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", -0.5 * slack)} if x is r else x for x in ev])
    rf.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", value["fuel2"])} if x is r else x for x in ev])
    for spread in (-2 * slack, value["fuel2"] + 2 * slack):
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            rf.check_runs([{**x, "sums": with_state_sum(r, "rare", "spread", spread)} if x is r else x for x in ev])
    half = {"sums": with_state_sum(r, "rare", "births", value["births"] + 0.5),     # the same in both tallies, but
            "camp sums": with_sum(r, "rare", "colder", "births", value["births"] + 0.5)}       # not a whole number
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rf.check_runs([{**x, **half} if x is r else x for x in ev])
    fine = {"camp sums": with_sum(r, "rare", "colder", "camp_prey", 1.0)}          # prey is in one tally only
    rf.check_runs([{**x, **fine} if x is r else x for x in ev])
    nothing = tallies([0.0] * len(SUMS))                           # a run without a single predator-step
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rf.check_runs([{**x, **nothing} if x is r else x for x in ev])
    many = tallies(sums_for(**{**SLOPES[rf.HOME], "guests": 1.2}))                 # more guests than predator-steps
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        rf.check_runs([{**x, **many} if x is r else x for x in ev])


def test_a_run_that_died_out_has_the_steps_that_go_with_its_rows():
    """The world counts the camps of the step in which it stops and writes no row in that step: a run with 12 rows
    stopped at a step from 60,001 to 65,000."""
    ev = cut(on_file(), rf.FIXED, 3, 12)
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rf.FIXED, 3, 0.0))

    def check(steps):
        new = {"camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * steps))}
        rf.check_runs([{**x, **new} if x is r else x for x in ev])

    for steps in (12 * rf.EVERY + 1, 13 * rf.EVERY):
        check(steps)
    for steps in (12 * rf.EVERY, 13 * rf.EVERY + 1, 0, rf.STEPS):
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            check(steps)
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):       # not a whole number of steps
        rf.check_runs([{**x, "camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * 60_001 + 1.0)} if x is r
                       else x for x in ev])
    last = cut(on_file(), rf.FIXED, 3, ROWS - 1)                   # died out in the last 5,000 steps
    r = next(r for r in last if (r["arm"], r["s"], r["start"]) == (rf.FIXED, 3, 0.0))
    ended = {"camp sums": with_sum(r, "rare", "colder", "camps", float(CAMPS * rf.STEPS))}
    rf.check_runs([{**x, **ended} if x is r else x for x in last])                 # also in the very last step


def test_the_tallies_of_a_real_run_that_died_out_agree():
    """Fuel that costs far more than a hunt brings: everybody starves within a few dozen steps."""
    rows, sums, camp_sums, faults = w.simulate(5, 1.0, 0, 3, PLACES, PLACES, 0.0, False, OWN, OWN, 1.0, False, False,
                                               False, SELF, HERE, 1.0, 10_000, 5_000)
    assert np.isnan(rows).all() and faults == 0
    run = {"arm": rf.FIXED, "died out": True, "rows": 0, "highest move": NAN, "lowest move": NAN,
           "sums": {state: sums[i].tolist() for i, state in enumerate(STATES)},
           "camp sums": {state: {kind: camp_sums[i, j].tolist() for j, kind in enumerate(CLASSES)}
                         for i, state in enumerate(STATES)}}
    ran = camp_sums[:, :, CAMP_SUMS.index("camps")].sum() / CAMPS
    assert ran == int(ran) and 5 < ran < 200 and rf.tallies_agree(run) and rf.statuses_agree(run)
    assert rf.following_agrees(run) and not rf.following_agrees({**run, "arm": rf.NEAR})
    assert not rf.tallies_agree({**run, "died out": False}) and not rf.tallies_agree({**run, "rows": 1})


def test_a_recount_that_found_a_fault_is_refused():
    ev = on_file()
    for arm in (rf.STILL, rf.FIXED, rf.NEAR + rf.BIRTH, rf.FREED):
        with pytest.raises(RuntimeError, match="a run's members, hunters or hearths do not add up"):
            rf.check_runs(changed(ev, arm, 7, faults=1))


def test_guests_and_outsiders_where_the_arm_has_none_are_refused():
    ev = on_file()
    refused = "a run has guests, outsiders or moves that its arm does not allow"

    def check(arm, **other):
        r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (arm, 3, 1.0))
        new = tallies(sums_for(**{**SLOPES[arm], **other}))
        rf.check_runs([{**x, **new} if x is r else x for x in ev])

    for arm in (rf.STILL, rf.WARM, rf.ALONG):                      # the hunt goes along: no guests, hunters = members
        for other in (dict(guests=0.001), dict(guest=0.01), dict(hunters=1.9)):
            with pytest.raises(RuntimeError, match=refused):
                check(arm, **other)
    for arm in rf.ARMS:                                            # no arm lets offspring keep the ground, and in
        with pytest.raises(RuntimeError, match=refused):           # every arm the fire warms whoever is there
            check(arm, heirs=1e-6, guests=0.5)
        for other in (dict(outsiders=0.001), dict(missed=1e-6), dict(missed=-1e-6)):
            with pytest.raises(RuntimeError, match=refused):
                check(arm, **other)
    for arm in (rf.HOME, rf.FIXED, rf.NEAR + rf.FIRE, rf.FREED + rf.BIRTH):        # newcomers hunt at home: any share
        check(arm, guests=0.9, hunters=-0.5)                       # of guests, none included
        check(arm, guests=0.0)
    with pytest.raises(RuntimeError, match=refused):               # no moves: none in the tallies either
        check(rf.STILL, moves=2.0)
    with pytest.raises(RuntimeError, match=refused):
        check(rf.STILL, arrivals=0.001)


def test_following_or_moves_where_the_arm_has_none_are_refused():
    ev = on_file()
    refused = "a run has following or moves that its arm does not allow"
    following = {"highest move": 0.01, "lowest move": 0.01, "move over time": [0.01] * ROWS}
    moving = {"most moves": 1e-6, "moves": 1e-6, "moves over time": [1e-6] * ROWS}
    small = {"move over time": [0.0] * (ROWS - 1) + [0.0004]}      # agrees with a highest `move` of 0 once rounded,
    for wrong in (following, moving, {"most turned away": 1e-6}, small):   # but every row on file must be 0
        with pytest.raises(RuntimeError, match=refused):
            rf.check_runs(changed(ev, rf.STILL, 3, **wrong))
    with pytest.raises(RuntimeError, match=refused):               # no row, yet a number where none can be
        rf.check_runs(changed(cut(ev, rf.STILL, 3, 0), rf.STILL, 3, **{"most turned away": 0.0}))
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rf.STILL, 3, 1.0))
    for name in ("move", "with_move"):                             # the trait in the tallies: 0 exactly
        new = {"sums": with_state_sum(r, "rare", name, 1e-12)}
        with pytest.raises(RuntimeError, match=refused):
            rf.check_runs([{**x, **new} if x is r else x for x in ev])
    for arm in rf.EVOLVING:                                        # following evolves: any value
        rf.check_runs(changed(ev, arm, 3, **{"highest move": 0.9, "lowest move": 0.3,
                                             "move over time": [0.3] + [0.9] * (ROWS - 1)}))


def test_following_that_is_held_fixed_must_stay_where_it_started():
    ev = on_file()
    refused = "a run has following or moves that its arm does not allow"
    assert len(HELD_AT) == 7
    for arm, at in HELD_AT.items():
        below, other = at - 0.0004, 1.9 - at                       # within the rounding of a row; the other value held
        for wrong in ({"highest move": below, "lowest move": below, "move over time": [below] * ROWS},
                      {"move over time": [at] * (ROWS - 1) + [below]},             # one row off, within the rounding
                      {"lowest move": at - 0.0002},     # every row on file is right, but one was lower as computed
                      {"highest move": at + 2e-9}, {"lowest move": at - 2e-9},     # beyond what rounding can do
                      {"highest move": other, "lowest move": other, "move over time": [other] * ROWS},
                      {"highest move": 0.0, "lowest move": 0.0, "move over time": [0.0] * ROWS}):
            with pytest.raises(RuntimeError, match=refused):
                rf.check_runs(changed(ev, arm, 3, **wrong))
        rf.check_runs(changed(ev, arm, 3, **{"highest move": at + 5e-10, "lowest move": at - 5e-10}))  # rounding
        rf.check_runs(changed(ev, arm, 3, **{"most turned away": 0.5}))            # moving and turned away: allowed
        with pytest.raises(RuntimeError, match="does not agree with its rows over time"):      # no row, yet a value
            rf.check_runs(changed(cut(ev, arm, 3, 0), arm, 3, **{"highest move": at}))
        r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (arm, 3, 1.0))
        value = dict(zip(SUMS, r["sums"]["rare"]))
        assert value["move"] == at * value["steps"] and value["with_move"] == 0
        for name, new in (("move", value["move"] * (1 - 3e-7)), ("move", value["move"] - 0.1 * value["steps"]),
                          ("with_move", 2 * rf.HELD * value["fuel"]), ("with_move", -2 * rf.HELD * value["fuel"])):
            with pytest.raises(RuntimeError, match=refused):       # the trait in the tallies: not the value held, or
                rf.check_runs([{**x, "sums": with_state_sum(r, "rare", name, new)} if x is r else x for x in ev])
        for name, new in (("move", value["move"] * (1 - 5e-8)), ("with_move", 0.5 * rf.HELD * value["fuel"])):
            rf.check_runs([{**x, "sums": with_state_sum(r, "rare", name, new)} if x is r else x for x in ev])
    assert rf.HELD * dict(zip(SUMS, ev[0]["sums"]["rare"]))["fuel"] < 1 and rf.HELD * 1e9 == 1  # a sum below 1: of 1
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (rf.FIXED, 3, 1.0))            # going with fuel
    small = tallies(sums_for(**{**SLOPES[rf.FIXED], "mean": 1e-9}))                 # hardly any fuel: against 1
    rf.check_runs([{**x, **small} if x is r else x for x in ev])
    for with_move, fine in ((0.5 * rf.HELD, True), (2 * rf.HELD, False)):
        new = {**small, "sums": with_state_sum({**r, **small}, "rare", "with_move", with_move)}
        if fine:
            rf.check_runs([{**x, **new} if x is r else x for x in ev])
        else:
            with pytest.raises(RuntimeError, match=refused):
                rf.check_runs([{**x, **new} if x is r else x for x in ev])


def test_a_camp_beyond_its_places_is_refused_in_every_arm():
    ev = on_file()
    for arm in rf.ARMS:
        with pytest.raises(RuntimeError, match="a camp grew beyond its places"):
            rf.check_runs(changed(ev, arm, 2, **{"largest camp ever": 15.0}))


def test_rows_are_counted_from_the_first_while_they_are_whole():
    rows = np.ones((8, len(COLUMNS)))
    assert rf.filled_rows(rows) == (8, 0)
    for name in ("sorting", "gain", "mover_fuel"):                 # measures that may lack a value: still whole
        holed = rows.copy()
        holed[3, COLUMNS.index(name)] = NAN
        assert rf.filled_rows(holed) == (8, 0)
    died = rows.copy()
    died[5:] = NAN                                                 # the world stopped filling rows
    assert rf.filled_rows(died) == (5, 0)
    assert rf.filled_rows(np.full((8, len(COLUMNS)), NAN)) == (0, 0)
    for name in rf.NEEDED:
        holed = rows.copy()
        holed[5, COLUMNS.index(name)] = NAN                        # one needed value missing in row 6 of 8
        assert rf.filled_rows(holed) == (5, 3)                     # that row and the two after it still hold values


def test_numbers_without_a_value_are_written_as_null_and_read_back(tmp_path, monkeypatch):
    messy = {"a": [NAN, 1.0, float("inf")], "b": {"c": NAN}, "d": "x"}
    assert rf.strict(messy) == {"a": [None, 1.0, None], "b": {"c": None}, "d": "x"}
    monkeypatch.setattr(rf, "DATA", tmp_path)
    row = {"fuel": NAN, "s": 1, "moves over time": [0.001, NAN], "sums": {"rare": [1.0, NAN]},
           "camp sums": {"rare": {"colder": [NAN, 2.0]}}}
    (tmp_path / "evolve.jsonl").write_text(json.dumps(rf.strict(row), allow_nan=False) + "\n")
    (back,) = rf.rows_of("evolve")
    assert math.isnan(back["fuel"]) and back["s"] == 1
    assert back["moves over time"][0] == 0.001 and math.isnan(back["moves over time"][1])
    assert back["sums"]["rare"][0] == 1.0 and math.isnan(back["sums"]["rare"][1])
    assert math.isnan(back["camp sums"]["rare"]["colder"][0]) and back["camp sums"]["rare"]["colder"][1] == 2.0


@pytest.mark.parametrize("settings, verdict", (
    ({}, "PASSED"),
    ({"low": {(rf.FIXED, 1.0): 3}}, "NOT PASSED"),
    ({"fuel": {rf.FIXED: 0.01}}, "NOT PASSED"),
    ({"high": {(rf.FIXED + rf.BIRTH, 1.0): 3}}, "NOT PASSED"),
    ({"rates": {(rf.FIXED, 0.0): 0.0001}}, "NOT PASSED"),
    ({"fuel": {rf.NEAR: 0.01, rf.FREED + rf.FIRE: 0.5, rf.ALONG: 0.5}, "low": {(rf.HOME, 0.0): 0}}, "PASSED"),
    ({"fuel": {rf.WARM: 0.30}}, "INVALID"),                        # helping stays with moves to warmer camps
    ({"low": {(rf.STILL, 1.0): 3}}, "INVALID")))
def test_the_verdict_stage_on_made_up_runs(tmp_path, monkeypatch, settings, verdict):
    """The whole verdict stage, from a file of made-up runs to the verdict on file."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rf.experiment_hash())
    monkeypatch.setattr(rf, "DATA", tmp_path)
    monkeypatch.setattr(rf, "REGISTERED", registered)
    ev = on_file(**settings)
    (tmp_path / "evolve.jsonl").write_text("".join(json.dumps(rf.strict(r), allow_nan=False) + "\n" for r in ev))
    (tmp_path / "evolve.json").write_text(json.dumps({"hash": rf.experiment_hash(), "cpu hours": 0.0}))
    rf.judge()
    result = json.loads((tmp_path / "judge.json").read_text())
    assert result["verdict"].startswith(verdict)
    assert result["fuel's cost in energy per step"] == pytest.approx(rf.PRICE)
    assert result["tests"][rf.TEST_F]["holds"] == (verdict != "NOT PASSED")
    assert len(result["table"]["slopes per run, helping rare"]) == 26 and len(result["tests outside the verdict"]) == 12


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Every stage on a tiny scale, in its own folder, with its own seeds and the present code as registered."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rf.experiment_hash())
    for name, value in (("DATA", tmp_path / "data"), ("REGISTERED", registered), ("SEEDS", 2), ("STEPS", 2000),
                        ("EVERY", 1000), ("NEED", 2), ("WORKERS", 2), ("BASE", 9_800_000), ("MIN_STEPS", 100_000)):
        monkeypatch.setattr(rf, name, value)
    return tmp_path / "data"


def test_dry_run_of_every_stage(tiny):
    """The numbers mean nothing. Checks the order of the stages, the files, the one-run rule and the runs on file."""
    with pytest.raises(RuntimeError, match="evolve must run before judge"):
        rf.judge()
    assert not tiny.exists() or not list(tiny.glob("*.started"))        # a stage refused for its order is not marked
    rf.evolve()
    with pytest.raises(RuntimeError, match="evolve was started before: one run only"):
        rf.evolve()
    ev = rf.rows_of("evolve")
    assert len(ev) == 13 * 2 * 2 and min(r["seed"] for r in ev) >= 9_800_000       # not the registered seeds
    assert all(not r["died out"] and r["rows"] == 2 and r["values after the last row"] == 0 for r in ev)
    assert all(len(r["fuel over time"]) == len(r["moves over time"]) == 2 and r["faults"] == 0 for r in ev)
    assert all(0 <= r["lowest move"] <= r["highest move"] <= 1 for r in ev)
    still = [r for r in ev if r["arm"] == rf.STILL]
    assert len(still) == 4 and all(r["highest move"] == r["most moves"] == r["most turned away"] == 0 for r in still)
    following = [r for r in ev if r["arm"] in rf.EVOLVING]
    assert len(following) == 5 * 2 * 2 and all(0 < r["lowest move"] <= r["highest move"] < 1 for r in following)
    held = [r for r in ev if r["arm"] in HELD_AT]
    assert len(held) == 7 * 2 * 2 and all(r["most moves"] > 0 for r in held)
    for r in held:
        at = HELD_AT[r["arm"]]
        assert abs(r["highest move"] - at) <= 1e-12 >= abs(r["lowest move"] - at) and r["move over time"] == [at, at]
    assert all(r["largest camp ever"] <= 14 and r["born_away"] > 0 for r in ev)
    for r in ev:                                                   # a run from nobody helping starts rare, one from
        first = "rare" if r["start"] == 0.0 else "common"          # everybody helping starts common
        assert r["sums"][first][0] > 0 and sum(r["sums"][state][0] for state in STATES) > 1_500_000
        assert sum(r["camp sums"][state][kind][CAMP_SUMS.index("camps")] for state in STATES
                   for kind in CLASSES) == CAMPS * 2000
        total = {name: sum(r["sums"][state][SUMS.index(name)] for state in STATES)
                 for name in ("steps", "guest", "outsider", "moves", "fire", "saved", "move")}
        home, _, _, follow, start_move = rf.settings_of(r["arm"])
        assert total["guest"] == 0 if home == HERE else (total["guest"] > 0) == (total["moves"] > 0)
        assert total["outsider"] == 0 and total["fire"] == total["saved"]
        if follow:                                                 # the trait for following, as the world counts it
            assert 0 < total["move"] < total["steps"]
        else:
            assert total["move"] == pytest.approx(start_move * total["steps"], rel=1e-12)
    rf.check_runs(ev)
    rf.judge()
    result = json.loads((tiny / "judge.json").read_text())
    assert result["verdict"] in ("PASSED", "NOT PASSED") or result["verdict"].startswith("INVALID")
    assert result["hash"] == rf.experiment_hash() and set(result["table"]["measures, both starts"]) == set(rf.ARMS)
    assert len(result["tests outside the verdict"]) == 12 and set(result["table"][rf.SIGNS]) == set(rf.EVOLVING)
    pooled = result["table"]["slopes, runs pooled"][rf.WARM]["from 1"]["common"]
    assert pooled["steps"] > 1_500_000 and pooled["warmth"] is not None and pooled["warmth"] > 0
    assert pooled["following"] is not None and 0 < pooled["trait for following"] < 1
    held = result["table"]["slopes, runs pooled"][rf.NEAR]["from 1"]["common"]
    assert held["trait for following"] == pytest.approx(0.9, rel=1e-12) and abs(held["following"]) < 1e-9
    assert sorted(p.name for p in tiny.glob("*.started")) == ["evolve.started", "judge.started"]
    before = (tiny / "judge.json").read_text()
    with pytest.raises(RuntimeError, match="judge was started before: one run only"):
        rf.judge()                                                 # the verdict cannot be made or written twice
    assert (tiny / "judge.json").read_text() == before


def test_a_stage_that_was_interrupted_cannot_start_again(tiny):
    tiny.mkdir()
    (tiny / "evolve.started").write_text("an earlier start")
    with pytest.raises(RuntimeError, match="evolve was started before"):
        rf.evolve()
    assert not (tiny / "evolve.jsonl").exists()


def test_a_stage_refuses_code_that_changed_after_an_earlier_stage(tiny):
    tiny.mkdir()
    (tiny / "evolve.json").write_text(json.dumps({"hash": "something else"}))
    with pytest.raises(RuntimeError, match="the code changed after evolve"):
        rf.start("judge")


def test_a_stage_refuses_code_that_is_not_the_registered_code(tiny, monkeypatch):
    rf.REGISTERED.write_text("0123456789abcdef")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rf.evolve()
    monkeypatch.setattr(rf, "REGISTERED", tiny / "no such file")
    with pytest.raises(RuntimeError, match="not the registered code"):
        rf.evolve()
