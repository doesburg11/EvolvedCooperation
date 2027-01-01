"""The slopes, the pattern, the registered tests, the verdict rule, the checks on the runs on file, the seeds, the
one-run rule and a dry run."""

import json
import math

import numpy as np
import pytest

from ecological_models.camp_fire_crowding_check import run_crowding as cr
from ecological_models.camp_fire_crowding_check import world as w
from ecological_models.camp_fire_crowding_check.world import CAMP_SUMS, CLASSES, COLUMNS, MEASURES, STATES, SUMS
from ecological_models.camp_fire_screen.world import CAMPS, G0, PLACES, UPKEEP

NAN = float("nan")
ROWS = cr.STEPS // cr.EVERY
FUEL = {cr.STILL: 0.55, cr.WARM: 0.01, cr.WANDER: 0.5, cr.MIXED: 0.02, cr.LIMIT: 0.01, cr.NEAR: 0.35, cr.FAR: 0.48}
CROWDED = dict(food=-0.03, warmth=0.013, arrivals=0.002)       # the pattern: the food lost is above the warmth
SPARED = dict(food=-0.002, warmth=0.03, arrivals=0.002)        # members arrive; food and warmth together rise
SLOPES = {cr.STILL: dict(food=-0.002, warmth=0.03, arrivals=0.0, moves=0.0), cr.WARM: CROWDED,
          cr.WANDER: dict(food=-0.002, warmth=0.03, arrivals=0.0), cr.MIXED: CROWDED, cr.LIMIT: CROWDED,
          cr.NEAR: SPARED, cr.FAR: SPARED}
MEANS = {"food": 0.14, "hunt": 0.14, "saved": 0.001, "members": 8.0, "births": 0.007, "deaths": 0.007,
         "arrivals": 0.0}
LOST_TOO = "with moves to warmer camps the pattern holds, and helping is lost, in enough runs from each start"
FAR_TEST = "49 grounds: more predators move into its camp, and food and warmth together rise with fuel"


def sums_for(food=-0.03, warmth=0.013, arrivals=0.002, members=2.0, steps=5e6, mean=0.01, spread=0.004, moves=100.0,
             caught=None, births=-0.001, deaths=0.001):
    """Sums of one state, in the order of SUMS, that give these slopes on own fuel (`caught`: the slope of the food
    as caught, by default that of the hunt)."""
    slopes = {"food": food if caught is None else caught, "hunt": food, "saved": warmth, "members": members,
              "births": births, "deaths": deaths, "arrivals": arrivals}
    s = {"steps": steps, "fuel": steps * mean, "fuel2": steps * (spread + mean ** 2), "spread": steps * spread,
         "moves": moves}
    for name, level in MEANS.items():
        s[name] = steps * level
        s["with_" + name] = steps * spread * slopes[name]
    return [s[name] for name in SUMS]


def tallies(rare):
    """The two tallies of a made-up run: everything in the state where helping is rare, in the colder camps."""
    s = dict(zip(SUMS, rare))
    colder = {**{name: s[name] for name in cr.SAME}, "left": s["moves"], "came": s["moves"],
              "camps": float(CAMPS * cr.STEPS), "camp_members": s["steps"], "camp_prey": 20.0 * CAMPS * cr.STEPS}
    none, no_camp = [0.0] * len(SUMS), [0.0] * len(CAMP_SUMS)
    return {"sums": {"rare": rare, "between": none, "common": none},
            "camp sums": {"rare": {"colder": [colder[name] for name in CAMP_SUMS], "warmer": no_camp},
                          "between": {kind: no_camp for kind in CLASSES},
                          "common": {kind: no_camp for kind in CLASSES}}}


def one(arm, start, fuel, died=False, **slopes):
    follow, still = cr.settings_of(arm)[4], arm == cr.STILL
    moves, move = [0.0 if still else 0.0005] * ROWS, 0.8 if follow else 0.0
    return {"arm": arm, "start": start, "died out": died, "fuel": fuel, "rows": ROWS, "values after the last row": 0,
            "highest move": move, "most moves": max(moves), "moves over time": moves,
            "fuel over time": [fuel] * ROWS, "move over time": [move] * ROWS,
            "most turned away": 0.0 if still else 0.0001, "largest camp ever": 14.0,
            **{k: 1.0 for k in cr.ARM_FIELDS if k != "fuel"}, **tallies(sums_for(**{**SLOPES[arm], **slopes}))}


def runs(fuel=None, low=None, high=None, died=None, values=None, slopes=None, step=0.001):
    """Rows of every arm. `fuel`: fuel per arm (default FUEL). `low`: {(arm, start): n} runs of that arm fall to 0.1;
    `high`: the same, n runs at 0.3; `died`: n runs die out; `values`: {(arm, start): the fuel of each run};
    `slopes`: {(arm, start): (n, slopes)} the first n runs of that arm and start get these slopes. Within an arm the
    runs differ by `step`, so that a comparison has no ties."""
    level = {**FUEL, **(fuel or {})}
    low, high, died, values, slopes = low or {}, high or {}, died or {}, values or {}, slopes or {}
    ev = []
    for arm in cr.ARMS:
        for st in cr.STARTS:
            for s in range(cr.SEEDS):
                value = level[arm] + step * s if 0.2 < level[arm] < 0.6 else level[arm]
                if s < low.get((arm, st), 0):
                    value = 0.1
                if s < high.get((arm, st), 0):
                    value = 0.3
                if (arm, st) in values:
                    value = values[arm, st][s]
                n, other = slopes.get((arm, st), (0, {}))
                ev.append(one(arm, st, value, died=s < died.get((arm, st), 0), **(other if s < n else {})))
    return ev


def verdict(**settings):
    tests = cr.tests_of(cr.table_of(runs(**settings)))
    return cr.verdict_of(tests), tests


def test_the_arms_and_their_settings():
    assert list(cr.ARMS) == ["own ground, no moves", "own ground, to warmer camps", "own ground, random moves",
                             "own ground, leaves for warmth, lands at random",
                             "own ground, to warmer camps, limit 7", "9 grounds, to warmer camps",
                             "49 grounds, to warmer camps"]
    assert cr.settings_of(cr.STILL) == (0, PLACES, 0.0, False, False)      # hunt, join, chance, lands at random, follow
    assert cr.settings_of(cr.WARM) == (0, PLACES, 0.0, False, True)
    assert cr.settings_of(cr.WANDER) == (0, PLACES, 0.0012, False, False)
    assert cr.settings_of(cr.MIXED) == (0, PLACES, 0.0, True, True)
    assert cr.settings_of(cr.LIMIT) == (0, 7, 0.0, False, True)
    assert cr.settings_of(cr.NEAR) == (1, PLACES, 0.0, False, True)
    assert cr.settings_of(cr.FAR) == (3, PLACES, 0.0, False, True)


def test_every_registered_run_has_its_own_seed():
    seeds = [cr.seed_of(*job) for job in cr.jobs_of()]
    assert len(seeds) == 7 * 2 * 20 == 280 and len(set(seeds)) == 280
    assert 6_700_000 <= min(seeds) and max(seeds) < 6_800_000


def test_cost_bars_and_sizes_are_the_registered_ones():
    assert cr.COST == pytest.approx(1.8976, abs=1e-4) and cr.PRICE == pytest.approx(1.8976 * G0, rel=1e-4)
    assert cr.LOOK_RANGE == 3 and cr.CHANCE == 0.0012 and PLACES == 14
    assert (cr.SEEDS, cr.NEED, cr.KEPT, cr.LOST, cr.P_BAR, cr.GAP) == (20, 18, 0.25, 0.15, 0.01, 0.10)
    assert (cr.STEPS, cr.EVERY, cr.MIN_STEPS, cr.MIN_SPREAD) == (200_000, 5_000, 1_000_000, 1e-6)
    assert cr.PARTS == ("more predators moved into its camp, net of those that moved out",
                        "its camp holds more members", "its hunt brings less",
                        "the food lost is at least the warmth received")
    assert list(cr.SLOPES) == ["food", "food as caught", "warmth", "members", "births", "deaths", "arrivals"]
    assert set(cr.SLOPES.values()) == set(MEASURES)


def test_the_code_is_the_registered_code():
    assert cr.REGISTERED.read_text().strip() == cr.experiment_hash()


def test_slopes_match_a_hand_count(monkeypatch):
    """Two steps of three predators each by hand, against a least-squares line with a level per step."""
    monkeypatch.setattr(cr, "MIN_STEPS", 6)
    fuel = [np.array([0.0, 0.5, 1.0]), np.array([0.2, 0.0, 0.0])]
    y = {"food": [np.array([5.0, 0.0, 0.0]), np.array([5.0, 0.0, 5.0])],
         "hunt": [np.array([0.16, 0.12, 0.08]), np.array([0.20, 0.25, 0.24])],
         "saved": [np.array([0.0, 0.006, 0.013]), np.array([0.003, 0.0, 0.001])],
         "members": [np.array([7.0, 11, 14]), np.array([9.0, 6, 8])],
         "births": [np.array([1.0, 0, 0]), np.array([0.0, 1, 0])],
         "deaths": [np.array([0.0, 0, 1]), np.array([0.0, 0, 0])],
         "arrivals": [np.array([-1.0, 1, 2]), np.array([1.0, 0, -1])]}
    tally = np.zeros(len(SUMS))
    for step in range(2):
        now = [3.0, fuel[step].sum(), (fuel[step] ** 2).sum()]
        for name in MEASURES:
            now += [y[name][step].sum(), (fuel[step] * y[name][step]).sum()]
        w._add_step(tally, np.array(now))
    out = cr.slopes_of(tally.tolist())
    centred = np.concatenate([f - f.mean() for f in fuel])
    line = {name: np.polyfit(centred, np.concatenate([v - v.mean() for v in values]), 1)[0]
            for name, values in y.items()}
    assert out["food"] == pytest.approx(line["hunt"]) and out["food as caught"] == pytest.approx(line["food"])
    assert out["warmth"] == pytest.approx(line["saved"]) and out["members"] == pytest.approx(line["members"])
    assert out["births"] == pytest.approx(line["births"]) and out["deaths"] == pytest.approx(line["deaths"])
    assert out["arrivals"] == pytest.approx(line["arrivals"]) and out["arrivals"] > 0
    assert out["food and warmth"] == pytest.approx(line["hunt"] + line["saved"])
    assert out["net"] == pytest.approx(line["hunt"] + line["saved"] - cr.PRICE)
    assert out["net / cost"] == pytest.approx(out["net"] / cr.PRICE) and out["food / cost"] == out["food"] / cr.PRICE
    assert out["steps"] == 6 and out["fuel"] == pytest.approx(np.concatenate(fuel).mean())
    assert out["spread"] == pytest.approx((centred ** 2).mean())
    # the step with less fuel has more food for everybody: a line through all six at once would say that food falls
    # faster with fuel than it does among the predators of one step
    everything = np.polyfit(np.concatenate(fuel), np.concatenate(y["hunt"]), 1)[0]
    assert everything < out["food"] < 0


def test_made_up_sums_give_the_slopes_asked_for():
    out = cr.slopes_of(sums_for(food=-0.03, warmth=0.013, arrivals=0.002, caught=-0.02))
    assert out["food"] == pytest.approx(-0.03) and out["warmth"] == pytest.approx(0.013)
    assert out["arrivals"] == pytest.approx(0.002) and out["food as caught"] == pytest.approx(-0.02)
    assert out["members"] == pytest.approx(2.0) and out["food and warmth"] == pytest.approx(-0.017)


def test_no_slope_with_too_few_steps_or_with_hardly_any_spread_of_fuel():
    few = cr.slopes_of(sums_for(steps=cr.MIN_STEPS - 1))
    assert few["steps"] == cr.MIN_STEPS - 1 and few["fuel"] == pytest.approx(0.01)
    assert few["spread"] == pytest.approx(0.004)
    assert all(math.isnan(few[k]) for k in (*cr.SLOPES, "food and warmth", "net", "net / cost", "food / cost"))
    assert math.isfinite(cr.slopes_of(sums_for(steps=cr.MIN_STEPS))["net"])
    flat = cr.slopes_of(sums_for(spread=cr.MIN_SPREAD / 2))
    assert flat["spread"] == pytest.approx(cr.MIN_SPREAD / 2) and all(math.isnan(flat[k]) for k in cr.SLOPES)
    assert math.isfinite(cr.slopes_of(sums_for(spread=cr.MIN_SPREAD * 1.01))["food"])
    nothing = cr.slopes_of([0.0] * len(SUMS))
    assert nothing["steps"] == 0 and math.isnan(nothing["fuel"]) and math.isnan(nothing["net"])
    assert math.isnan(nothing["spread"])
    assert not cr.pattern_of(few)["holds"] and not any(cr.pattern_of(nothing).values())


def test_the_pattern_at_its_bars():
    def pattern(**slopes):
        return cr.pattern_of(cr.slopes_of(sums_for(**slopes)))
    assert pattern() == {**{part: True for part in cr.PARTS}, "holds": True}
    at_bar = {"arrivals": 1e-9, "members": 1e-9, "food": -0.013, "warmth": 0.013, "food and warmth": 0.0}
    assert cr.pattern_of(at_bar)["holds"]                      # the food lost equals the warmth received: counts
    assert not cr.pattern_of({**at_bar, "food and warmth": 1e-12})["holds"]
    for name in ("arrivals", "members", "food", "warmth"):     # a slope of exactly 0 is not a rise or a fall
        assert not cr.pattern_of({**at_bar, name: 0.0})["holds"]
        assert not cr.pattern_of({**at_bar, name: NAN})["holds"]
    assert not cr.pattern_of({**at_bar, "food and warmth": NAN})["holds"]
    short = pattern(food=-0.0129, warmth=0.013)
    assert short[cr.PARTS[2]] and not short[cr.PARTS[3]] and not short["holds"]
    none = pattern(arrivals=0.0)
    assert not none[cr.PARTS[0]] and none[cr.PARTS[3]] and not none["holds"]
    assert not pattern(arrivals=-0.001)["holds"]
    emptier = pattern(members=-0.5)
    assert not emptier[cr.PARTS[1]] and emptier[cr.PARTS[0]] and not emptier["holds"]
    gain = pattern(food=0.001, warmth=-0.002)                  # food rises and warmth falls with fuel: not the pattern,
    assert not gain[cr.PARTS[2]] and not gain[cr.PARTS[3]] and not gain["holds"]   # though their sum is below 0


def test_the_runs_with_the_pattern_are_counted_per_start():
    short = dict(food=-0.001)
    kept = {(cr.LIMIT, 0.0): [0.3] * 4 + [0.01] * 16}              # helping is kept in four runs with the pattern
    table = cr.table_of(runs(slopes={(cr.WARM, 0.0): (2, short), (cr.WARM, 1.0): (3, dict(arrivals=-0.001))},
                             died={(cr.MIXED, 1.0): 4}, values=kept))
    found = table["runs with the pattern, helping rare"]
    assert found[cr.WARM]["holds"] == [18, 17] == found[cr.WARM]["holds, helping lost"]
    assert found[cr.WARM][cr.PARTS[3]] == [18, 20] and found[cr.WARM][cr.PARTS[0]] == [20, 17]
    assert found[cr.WARM][cr.PARTS[1]] == [20, 20] == found[cr.WARM][cr.PARTS[2]]
    assert found[cr.MIXED]["holds"] == [20, 16]                # a run that died out is not counted
    assert found[cr.LIMIT]["holds"] == [20, 20] and found[cr.LIMIT]["holds, helping lost"] == [16, 20]
    assert found[cr.STILL]["holds"] == [0, 0] and found[cr.FAR]["holds"] == [0, 0]
    assert found[cr.FAR]["holds, helping lost"] == [0, 0]
    per_run = table["slopes per run, helping rare"][cr.WARM + ", from 0"]
    assert len(per_run) == 20 and per_run[0]["food"] == pytest.approx(-0.001)
    assert per_run[5]["food"] == pytest.approx(-0.03)


def test_the_runs_in_which_food_and_warmth_together_rise_with_fuel_are_counted():
    ev = runs(slopes={(cr.STILL, 0.0): (5, dict(food=-0.05)), (cr.WANDER, 0.0): (3, dict(steps=1000.0))},
              died={(cr.FAR, 0.0): 2})
    spared = cr.table_of(ev)["runs from 0 in which food and warmth together rise with fuel, helping rare"]
    assert spared[cr.STILL] == {"runs with slopes": 20, "runs with it": 15}
    assert spared[cr.WANDER] == {"runs with slopes": 17, "runs with it": 17}       # three runs with too few steps
    assert spared[cr.FAR] == {"runs with slopes": 18, "runs with it": 18}          # two runs died out
    assert spared[cr.WARM] == {"runs with slopes": 20, "runs with it": 0}


def test_pooled_slopes_add_the_sums_of_the_runs_that_did_not_die_out():
    other = dict(food=-0.1, warmth=0.0, steps=1.5e7)
    ev = runs(slopes={(cr.STILL, 0.0): (5, other)})
    pooled = cr.table_of(ev)["slopes, runs pooled"][cr.STILL]
    weight = 5 * 1.5e7 / (5 * 1.5e7 + 15 * 5e6)                # same mean and spread of fuel: weighted by the steps
    assert pooled["from 0"]["rare"]["food"] == pytest.approx(weight * -0.1 + (1 - weight) * -0.002)
    assert pooled["from 0"]["rare"]["steps"] == 5 * 1.5e7 + 15 * 5e6
    assert pooled["from 1"]["rare"]["food"] == pytest.approx(-0.002)
    assert math.isnan(pooled["from 0"]["common"]["food"]) and pooled["from 0"]["common"]["steps"] == 0
    assert pooled["both starts"]["rare"]["steps"] == 5 * 1.5e7 + 35 * 5e6
    gone = cr.table_of(runs(slopes={(cr.STILL, 0.0): (5, other)}, died={(cr.STILL, 0.0): 5}))
    assert gone["slopes, runs pooled"][cr.STILL]["from 0"]["rare"]["food"] == pytest.approx(-0.002)
    assert cr.pooled([one(cr.STILL, 0.0, 0.5, died=True)], "rare") == [0.0] * len(SUMS)


def test_the_registered_tests_and_the_verdict():
    result, tests = verdict()
    assert result == "PASSED"
    assert tests["reference"] == {"without moves helping arises and stays": True,
                                  "with moves to warmer camps helping is lost": True,
                                  "with random moves helping arises and stays": True,
                                  "fuel lower with moves to warmer camps than with no moves": True, "holds": True}
    assert tests[cr.TEST_C] == {
        LOST_TOO: True, "without moves food and warmth together rise with own fuel": True,
        "with random moves food and warmth together rise with own fuel": True, "holds": True,
        "runs with the pattern and helping lost, from 0 and 1": [20, 20],
        "runs with the pattern from 0 and 1": [20, 20],
        "runs with each part from 0 and 1": {part: [20, 20] for part in cr.PARTS}}


@pytest.mark.parametrize("settings, failing", (
    ({"slopes": {(cr.WARM, 0.0): (3, dict(food=-0.001))}}, LOST_TOO),
    ({"slopes": {(cr.WARM, 1.0): (3, dict(arrivals=0.0))}}, LOST_TOO),
    ({"slopes": {(cr.WARM, 1.0): (3, dict(members=-0.1))}}, LOST_TOO),
    ({"slopes": {(cr.WARM, 0.0): (3, dict(warmth=-0.001))}}, LOST_TOO),
    ({"died": {(cr.WARM, 1.0): 2}, "slopes": {(cr.WARM, 1.0): (3, dict(food=-0.001))}}, LOST_TOO),     # 17 of 18 left
    # the pattern in 19 runs and helping lost in 18, but both in 17 only
    ({"slopes": {(cr.WARM, 1.0): (1, dict(food=-0.001))}, "values": {(cr.WARM, 1.0): [0.01] * 18 + [0.3] * 2}},
     LOST_TOO),
    ({"slopes": {(cr.STILL, 0.0): (20, dict(food=-0.03))}},
     "without moves food and warmth together rise with own fuel"),
    ({"slopes": {(cr.WANDER, 0.0): (20, dict(food=-0.04))}},
     "with random moves food and warmth together rise with own fuel"),
    ({"slopes": {(cr.WANDER, 0.0): (20, dict(steps=1000.0))}},                 # too few steps: no slope, not shown
     "with random moves food and warmth together rise with own fuel")))
def test_what_fails_test_c(settings, failing):
    result, tests = verdict(**settings)
    assert result == "NOT PASSED" and tests["reference"]["holds"]
    assert not tests[cr.TEST_C][failing] and not tests[cr.TEST_C]["holds"]
    assert sum(v is False for v in tests[cr.TEST_C].values()) == 2             # that part and the whole, no other


def test_food_and_warmth_that_together_stay_level_do_not_rise():
    table = cr.table_of(runs())
    for arm in (cr.STILL, cr.WANDER):
        slopes = table["slopes, runs pooled"][arm]["from 0"]["rare"]
        kept = slopes["food and warmth"]
        slopes["food and warmth"] = 0.0
        assert cr.verdict_of(cr.tests_of(table)) == "NOT PASSED"
        slopes["food and warmth"] = 1e-12
        assert cr.verdict_of(cr.tests_of(table)) == "PASSED"
        slopes["food and warmth"] = kept


def test_the_pattern_may_miss_in_two_runs_from_each_start():
    result, tests = verdict(slopes={(cr.WARM, 0.0): (2, dict(food=-0.001)), (cr.WARM, 1.0): (2, dict(arrivals=0.0))})
    assert result == "PASSED"
    assert tests[cr.TEST_C]["runs with the pattern and helping lost, from 0 and 1"] == [18, 18]


def test_without_moves_the_runs_from_everybody_helping_do_not_count():
    """Helping is never rare there; only the runs from nobody helping are pooled."""
    result, tests = verdict(slopes={(cr.STILL, 1.0): (20, dict(food=-0.3)), (cr.WANDER, 1.0): (20, dict(food=-0.3))})
    assert result == "PASSED"


UNEVEN = {(cr.WARM, st): [0.15] * 18 + [3.0] * 2 for st in cr.STARTS}          # lost in 18 runs, yet a mean of 0.435


@pytest.mark.parametrize("settings, failing", (
    ({"low": {(cr.STILL, 0.0): 3}}, "without moves helping arises and stays"),
    ({"low": {(cr.STILL, 1.0): 3}}, "without moves helping arises and stays"),
    ({"high": {(cr.WARM, 1.0): 3}}, "with moves to warmer camps helping is lost"),
    ({"low": {(cr.WANDER, 0.0): 3}}, "with random moves helping arises and stays"),
    ({"died": {(cr.WANDER, 1.0): 3}}, "with random moves helping arises and stays"),
    ({"values": UNEVEN, "fuel": {cr.STILL: 0.4}}, "fuel lower with moves to warmer camps than with no moves")))
def test_what_fails_the_reference(settings, failing):
    result, tests = verdict(**settings)
    assert result == "INVALID: the reference does not hold"
    assert not tests["reference"][failing] and not tests["reference"]["holds"]
    assert sum(not v for v in tests["reference"].values()) == 2                # that part and the whole, no other


def test_the_reference_comes_before_test_c():
    result, tests = verdict(low={(cr.STILL, 0.0): 3}, slopes={(cr.WARM, 0.0): (20, dict(food=0.01))})
    assert result.startswith("INVALID") and not tests[cr.TEST_C]["holds"]


def test_the_verdict_reads_only_its_own_arms():
    changed = runs(slopes={(arm, st): (20, dict(food=0.02, arrivals=-0.01, warmth=0.001))
                           for arm in (cr.MIXED, cr.LIMIT, cr.NEAR, cr.FAR) for st in cr.STARTS},
                   fuel={cr.MIXED: 0.5, cr.LIMIT: 0.5, cr.NEAR: 0.01, cr.FAR: 0.01})
    table = cr.table_of(changed)
    assert cr.verdict_of(cr.tests_of(table)) == "PASSED"
    assert not any(v["holds"] for k, v in cr.seconds_of(table).items() if k.split(":")[0] in (
        "leaving as for warmth, landing at random", "a limit of 7 on joining"))


def test_fuel_exactly_at_a_bar_counts_and_a_run_that_died_out_does_not():
    table = cr.table_of(runs(fuel={cr.STILL: cr.KEPT, cr.WARM: cr.LOST}, step=0))
    kept, lost = table["kept runs from 0 and 1"], table["lost runs from 0 and 1"]
    assert kept[cr.STILL] == [20, 20] and lost[cr.WARM] == [20, 20]
    table = cr.table_of(runs(fuel={cr.STILL: cr.KEPT - 1e-9, cr.WARM: cr.LOST + 1e-9}, step=0))
    assert table["kept runs from 0 and 1"][cr.STILL] == [0, 0] and table["lost runs from 0 and 1"][cr.WARM] == [0, 0]
    table = cr.table_of(runs(died={(cr.STILL, 0.0): 3, (cr.WARM, 1.0): 4}))
    assert table["kept runs from 0 and 1"][cr.STILL] == [17, 20]
    assert table["lost runs from 0 and 1"][cr.WARM] == [20, 16]
    assert table["died out"][cr.STILL + ", from 0"] == 3 and table["died out"][cr.WARM + ", from 1"] == 4
    assert math.isnan(cr.table_of(runs(fuel={cr.WANDER: NAN}))["mean fuel"][cr.WANDER + ", from 0"])


def test_missing_runs_are_refused():
    with pytest.raises(RuntimeError, match="runs are missing"):
        cr.table_of(runs()[1:])


def test_a_comparison_needs_a_small_p_and_a_gap(monkeypatch):
    table = cr.table_of(runs())                                    # no moves 0.55, to warmer camps 0.01
    warm = table["fuel lower with moves to warmer camps than with no moves"]
    assert warm["shown"] and warm["from 0"]["gap"] == pytest.approx(0.5495) and warm["from 0"]["p"] < 1e-6
    assert warm["from 0"]["runs"] == [cr.SEEDS, cr.SEEDS] and warm["from 0"]["mean low"] == pytest.approx(0.01)
    near = cr.table_of(runs(fuel={cr.WARM: 0.47, cr.STILL: 0.5}, step=0))
    assert not near["fuel lower with moves to warmer camps than with no moves"]["shown"]       # lower by 0.03 only
    split = {(cr.WARM, 0.0): [0.0] * 10 + [0.9] * 10}              # a large gap, with half the runs above the other arm
    compared = cr.table_of(runs(values=split))["fuel lower with moves to warmer camps than with no moves"]
    assert compared["from 0"]["p"] > 0.4 and not compared["from 0"]["shown"] and compared["from 1"]["shown"]
    assert not compared["shown"]
    monkeypatch.setattr(cr, "NEED", 5)                             # five against five without overlap, by hand:
    a, b = [0.10, 0.11, 0.12, 0.13, 0.14], [0.30, 0.31, 0.32, 0.33, 0.34]      # U = 0, mean 12.5, correction 0.5
    z = (0 + 0.5 - 12.5) / math.sqrt(25 * 11 / 12)
    out = cr.lower([one(cr.WARM, 0.0, v) for v in a], [one(cr.STILL, 0.0, v) for v in b])
    assert out["p"] == pytest.approx(0.5 * math.erfc(-z / math.sqrt(2)), rel=1e-9) and out["shown"]
    few = cr.lower([one(cr.WARM, 0.0, v, died=v < 0.11) for v in a], [one(cr.STILL, 0.0, v) for v in b])
    assert few["runs"] == [4, 5] and not few["shown"] and math.isnan(few["p"])


def test_the_tests_outside_the_verdict():
    seconds = cr.seconds_of(cr.table_of(runs()))
    assert list(seconds) == [
        "leaving as for warmth, landing at random: the pattern", "a limit of 7 on joining: the pattern", FAR_TEST,
        "9 grounds: the same", "with moves to warmer camps the food as caught says the same",
        "births less deaths fall with own fuel with moves to warmer camps and rise without moves",
        "without moves helping pays in energy where it is rare"]
    assert seconds["leaving as for warmth, landing at random: the pattern"] == {
        "holds": True, "runs with the pattern from 0 and 1": [20, 20]}
    assert seconds["a limit of 7 on joining: the pattern"]["holds"]
    assert seconds[FAR_TEST] == {cr.PARTS[0]: True, "food and warmth together rise with own fuel": True,
                                 "holds": True} == seconds["9 grounds: the same"]
    assert seconds["with moves to warmer camps the food as caught says the same"]["holds"]
    assert not seconds["births less deaths fall with own fuel with moves to warmer camps and rise without moves"][
        "holds"]                                                   # births fall with fuel in every made-up arm
    assert seconds["without moves helping pays in energy where it is rare"]["holds"]       # 0.028 above the cost
    other = cr.seconds_of(cr.table_of(runs(slopes={
        (cr.MIXED, 0.0): (3, dict(food=-0.001)), (cr.LIMIT, 1.0): (3, dict(arrivals=0.0)),
        (cr.FAR, 0.0): (20, dict(food=-0.05)), (cr.NEAR, 0.0): (20, dict(arrivals=-0.001)),
        (cr.WARM, 1.0): (20, dict(caught=0.01)), (cr.STILL, 0.0): (20, dict(births=0.002, warmth=0.013))})))
    assert other["leaving as for warmth, landing at random: the pattern"] == {
        "holds": False, "runs with the pattern from 0 and 1": [17, 20]}
    assert not other["a limit of 7 on joining: the pattern"]["holds"]
    assert other[FAR_TEST] == {cr.PARTS[0]: True, "food and warmth together rise with own fuel": False,
                               "holds": False}
    assert other["9 grounds: the same"] == {cr.PARTS[0]: False,
                                            "food and warmth together rise with own fuel": True, "holds": False}
    assert not other["with moves to warmer camps the food as caught says the same"]["holds"]
    assert other["births less deaths fall with own fuel with moves to warmer camps and rise without moves"]["holds"]
    assert not other["without moves helping pays in energy where it is rare"]["holds"]     # 0.011 is below the cost


def test_warmer_against_colder_camps_by_hand():
    run = one(cr.WARM, 0.0, 0.01)
    warmer = dict(zip(CAMP_SUMS, [0.0] * len(CAMP_SUMS)))
    warmer.update(steps=2000.0, fuel=400.0, food=250.0, hunt=240.0, saved=30.0, members=24000.0, births=10.0,
                  deaths=16.0, left=2.0, came=12.0, camps=200.0, camp_members=2000.0, camp_prey=3000.0)
    run["camp sums"]["rare"]["warmer"] = [warmer[name] for name in CAMP_SUMS]
    out = cr.camps_of([run, one(cr.WARM, 0.0, 0.01, died=True)], "rare")
    w = out["warmer"]
    assert w["share of the predator-steps"] == pytest.approx(2000 / (2000 + 5e6))
    assert w["members per camp"] == 10 and w["members around a predator"] == 12 and w["prey on the ground"] == 15
    assert w["food caught"] == 0.125 and w["food from the hunt"] == 0.12 and w["warmth"] == 0.015
    assert w["fuel trait"] == 0.2 and w["fuel's cost"] == pytest.approx(0.2 * cr.PRICE)
    assert w["balance"] == pytest.approx(0.12 - UPKEEP + 0.015 - 0.2 * cr.PRICE)
    assert w["births per 1000"] == 5 and w["deaths per 1000"] == 8
    assert w["net arrivals per camp per 1000 steps"] == 50
    assert out["colder"]["members per camp"] == pytest.approx(5e6 / (CAMPS * cr.STEPS))
    assert out["colder"]["net arrivals per camp per 1000 steps"] == 0 and out["colder"]["prey on the ground"] == 20
    empty = cr.camps_of([run], "common")
    assert all(math.isnan(v) for v in empty["warmer"].values())
    table = cr.table_of(runs())
    assert set(table["camps, runs pooled"]) == set(cr.ARMS) and set(table["camps, runs pooled"][cr.FAR]) == set(STATES)
    assert math.isnan(cr.over(1.0, 0.0)) and math.isnan(cr.over(NAN, 2.0)) and cr.over(1.0, 2.0) == 0.5


def test_reported_measures():
    table = cr.table_of(runs())
    assert set(table["measures, both starts"]) == set(cr.ARMS)
    assert table["measures, both starts"][cr.WANDER]["fuel"] == pytest.approx(0.5 + 0.001 * 9.5)
    assert table["measures, both starts"][cr.WANDER]["moves"] == 1.0


def on_file(**settings):
    """Made-up rows for every registered run, with the registered seeds."""
    ev, count = runs(**settings), {}
    for r in ev:
        key = (r["arm"], r["start"])
        r["s"] = count[key] = count.get(key, -1) + 1
        r["seed"] = cr.seed_of(r["arm"], r["start"], r["s"])
    return ev


def changed(ev, arm, s, **new):
    return [{**r, **new} if (r["arm"], r["s"]) == (arm, s) else r for r in ev]


def cut(ev, arm, s, rows):
    """The same runs, but one run of an arm (from each start) died out after `rows` rows: nothing after them, and
    fewer camps counted."""
    out = []
    for r in ev:
        if (r["arm"], r["s"]) == (arm, s):
            series = {k: r[k][:rows] + [NAN] * (ROWS - rows)
                      for k in ("moves over time", "fuel over time", "move over time")}
            late = series["fuel over time"][ROWS // 2:rows]
            r = {**r, **series, "rows": rows, "died out": True, "fuel": sum(late) / len(late) if late else NAN,
                 "most moves": max(series["moves over time"][:rows], default=NAN),
                 "highest move": max(series["move over time"][:rows], default=NAN),
                 "camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * cr.EVERY * rows + CAMPS)}
            if not rows:
                r = {**r, "most turned away": NAN, "largest camp ever": NAN}
        out.append(r)
    return out


def with_sum(r, state, kind, name, value):
    """The camp sums of a run with one sum changed."""
    camps = {st: {k: list(v) for k, v in by_class.items()} for st, by_class in r["camp sums"].items()}
    camps[state][kind][CAMP_SUMS.index(name)] = value
    return camps


def with_state_sum(r, state, name, value):
    sums = {st: list(v) for st, v in r["sums"].items()}
    sums[state][SUMS.index(name)] = value
    return sums


def test_the_runs_on_file_must_be_the_registered_ones():
    ev = on_file()
    cr.check_runs(ev)
    with pytest.raises(RuntimeError, match="not the registered ones"):
        cr.check_runs(ev[1:] + ev[-1:])                            # the right number of runs, one of them twice
    with pytest.raises(RuntimeError, match="not the registered ones"):
        cr.check_runs([{**ev[0], "seed": ev[0]["seed"] + 1}] + ev[1:])


def test_a_run_that_lasted_must_have_every_row():
    ev = on_file()
    refused = "rows and dying out do not agree in a run"
    with pytest.raises(RuntimeError, match=refused):
        cr.check_runs(changed(ev, cr.WANDER, 3, rows=ROWS - 1))
    with pytest.raises(RuntimeError, match=refused):
        cr.check_runs(changed(ev, cr.WANDER, 3, **{"died out": True}))             # every row, yet marked as died out
    with pytest.raises(RuntimeError, match=refused):
        cr.check_runs(changed(cut(ev, cr.WANDER, 3, 12), cr.WANDER, 3, **{"died out": False}))
    cr.check_runs(cut(ev, cr.WANDER, 3, 12))                       # died out before the second half: no fuel
    cr.check_runs(cut(ev, cr.WARM, 5, 30))
    cr.check_runs(cut(ev, cr.MIXED, 5, ROWS - 1))
    cr.check_runs(cut(ev, cr.STILL, 3, 0))                         # no row at all
    with pytest.raises(RuntimeError, match="a run has values after a row without them"):
        cr.check_runs(changed(cut(ev, cr.WANDER, 3, 12), cr.WANDER, 3, **{"values after the last row": 2}))


def test_a_runs_summary_must_agree_with_its_rows_over_time():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"]) == (cr.WARM, 5))
    late = [r["fuel"]] * (ROWS - 1) + [r["fuel"] + 0.2]            # the last row differs: the mean moves by 0.01
    for wrong in ({"fuel": NAN}, {"fuel": r["fuel"] + 0.0006}, {"fuel": r["fuel"] - 0.0006}, {"fuel over time": late},
                  {"highest move": r["highest move"] + 0.0006},
                  {"most moves": r["most moves"] * 1.001}, {"highest move": 0.5},
                  {"moves over time": r["moves over time"] + [0.0004]},            # one row too many
                  {"moves over time": r["moves over time"][:-1]},
                  {"fuel over time": r["fuel over time"][:-1] + [NAN]},            # a row counted, without its fuel
                  {"move over time": [NAN] + r["move over time"][1:]}, {"rows": ROWS + 1}):
        with pytest.raises(RuntimeError, match="a run's summary does not agree with its rows over time"):
            cr.check_runs(changed(ev, cr.WARM, 5, **wrong))
    cr.check_runs(changed(ev, cr.WARM, 5, fuel=r["fuel"] + 0.0005))                # written rounded: within 0.0005
    assert cr.ROUNDING == pytest.approx(0.0005, rel=0.01) and cr.ROUNDING > 0.0005


def test_a_runs_tallies_must_agree():
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (cr.WARM, 5, 0.0))
    steps, moves = r["sums"]["rare"][0], r["sums"]["rare"][SUMS.index("moves")]
    wrong = [{"sums": with_state_sum(r, "rare", name, r["sums"]["rare"][SUMS.index(name)] * 1.001)} for name in cr.SAME]
    wrong += [{"sums": with_state_sum(r, "rare", "moves", moves + 1)},
              {"sums": with_state_sum(r, "rare", "spread", -1.0)},                 # a sum of squares below 0
              {"sums": with_state_sum(r, "rare", "spread", 2 * r["sums"]["rare"][SUMS.index("fuel2")])},
              {"sums": with_state_sum(r, "rare", "food", NAN)},
              {"sums": with_state_sum(r, "between", "steps", 1.0)},                # steps in one tally only
              {"sums": {**r["sums"], "rare": r["sums"]["rare"][:-1]}},             # a sum short
              {"sums": {k: v for k, v in r["sums"].items() if k != "common"}},     # a state missing
              {"camp sums": with_sum(r, "rare", "colder", "left", moves - 1)},
              {"camp sums": with_sum(r, "rare", "warmer", "came", 1.0)},
              {"camp sums": with_sum(r, "rare", "colder", "camps", CAMPS * cr.STEPS - 1)},      # a camp-step missing
              {"camp sums": with_sum(r, "common", "warmer", "camps", 1.0)},                     # one too many
              {"camp sums": with_sum(r, "rare", "colder", "camp_members", steps - 1)},
              {"camp sums": with_sum(r, "rare", "warmer", "camp_prey", NAN)},
              {"camp sums": {**r["camp sums"], "rare": {"colder": r["camp sums"]["rare"]["colder"]}}}]
    for new in wrong:
        with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
            cr.check_runs([{**x, **new} if x is r else x for x in ev])
    fine = {"camp sums": with_sum(r, "rare", "colder", "camp_prey", 1.0)}          # prey is in one tally only
    cr.check_runs([{**x, **fine} if x is r else x for x in ev])
    nothing = tallies([0.0] * len(SUMS))                           # a run without a single predator-step
    with pytest.raises(RuntimeError, match="a run's tallies do not agree"):
        cr.check_runs([{**x, **nothing} if x is r else x for x in ev])


def test_following_or_moves_where_the_arm_has_none_are_refused():
    ev = on_file()
    refused = "a run has following or moves that its arm does not allow"
    following = {"highest move": 0.01, "move over time": [0.01] * ROWS}
    moving = {"most moves": 1e-6, "moves over time": [1e-6] * ROWS}
    small = {"move over time": [0.0] * (ROWS - 1) + [0.0004]}      # agrees with a highest `move` of 0 once rounded,
    for wrong in (following, moving, {"most turned away": 1e-6}, small):   # but every row on file must be 0
        with pytest.raises(RuntimeError, match=refused):
            cr.check_runs(changed(ev, cr.STILL, 3, **wrong))
    with pytest.raises(RuntimeError, match=refused):               # no row, yet a number where none can be
        cr.check_runs(changed(cut(ev, cr.STILL, 3, 0), cr.STILL, 3, **{"most turned away": 0.0}))
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (cr.STILL, 3, 1.0))
    counted = tallies(sums_for(**{**SLOPES[cr.STILL], "moves": 2.0}))              # moves in the tallies only
    with pytest.raises(RuntimeError, match=refused):
        cr.check_runs([{**x, **counted} if x is r else x for x in ev])
    for wrong in (following, small):                               # random moves: no trait for following either
        with pytest.raises(RuntimeError, match=refused):
            cr.check_runs(changed(ev, cr.WANDER, 3, **wrong))
    cr.check_runs(changed(ev, cr.WANDER, 3, **{"most moves": 0.002, "moves over time": [0.002] * ROWS}))
    for arm in (cr.WARM, cr.MIXED, cr.LIMIT, cr.NEAR, cr.FAR):
        cr.check_runs(changed(ev, arm, 3, **{"highest move": 0.9, "move over time": [0.9] * ROWS}))


def test_a_run_with_random_moves_must_have_moves():
    ev = on_file()
    with pytest.raises(RuntimeError, match="a run with random moves has no moves"):
        cr.check_runs(changed(ev, cr.WANDER, 4, **{"most moves": 0.0, "moves over time": [0.0] * ROWS}))
    cr.check_runs(cut(ev, cr.WANDER, 4, 0))                        # died out before its first row: none to check


def test_a_camp_beyond_its_places_is_refused_in_every_arm():
    ev = on_file()
    for arm in cr.ARMS:
        with pytest.raises(RuntimeError, match="a camp grew beyond its places"):
            cr.check_runs(changed(ev, arm, 2, **{"largest camp ever": 15.0}))


def test_rows_are_counted_from_the_first_while_they_are_whole():
    rows = np.ones((8, len(COLUMNS)))
    assert cr.filled_rows(rows) == (8, 0)
    for name in ("sorting", "gain", "mover_fuel"):                 # measures that may lack a value: still whole
        holed = rows.copy()
        holed[3, COLUMNS.index(name)] = NAN
        assert cr.filled_rows(holed) == (8, 0)
    died = rows.copy()
    died[5:] = NAN                                                 # the world stopped filling rows
    assert cr.filled_rows(died) == (5, 0)
    assert cr.filled_rows(np.full((8, len(COLUMNS)), NAN)) == (0, 0)
    for name in cr.NEEDED:
        holed = rows.copy()
        holed[5, COLUMNS.index(name)] = NAN                        # one needed value missing in row 6 of 8
        assert cr.filled_rows(holed) == (5, 3)                     # that row and the two after it still hold values


def test_numbers_without_a_value_are_written_as_null_and_read_back(tmp_path, monkeypatch):
    messy = {"a": [NAN, 1.0, float("inf")], "b": {"c": NAN}, "d": "x"}
    assert cr.strict(messy) == {"a": [None, 1.0, None], "b": {"c": None}, "d": "x"}
    monkeypatch.setattr(cr, "DATA", tmp_path)
    row = {"fuel": NAN, "s": 1, "moves over time": [0.001, NAN], "sums": {"rare": [1.0, NAN]},
           "camp sums": {"rare": {"colder": [NAN, 2.0]}}}
    (tmp_path / "evolve.jsonl").write_text(json.dumps(cr.strict(row), allow_nan=False) + "\n")
    (back,) = cr.rows_of("evolve")
    assert math.isnan(back["fuel"]) and back["s"] == 1
    assert back["moves over time"][0] == 0.001 and math.isnan(back["moves over time"][1])
    assert back["sums"]["rare"][0] == 1.0 and math.isnan(back["sums"]["rare"][1])
    assert math.isnan(back["camp sums"]["rare"]["colder"][0]) and back["camp sums"]["rare"]["colder"][1] == 2.0


@pytest.mark.parametrize("settings, verdict", (
    ({}, "PASSED"),
    ({"slopes": {(cr.WARM, 1.0): (3, dict(food=-0.001))}}, "NOT PASSED"),
    ({"slopes": {(cr.STILL, 0.0): (20, dict(food=-0.05))}}, "NOT PASSED"),
    ({"slopes": {(cr.FAR, 0.0): (20, dict(food=-0.05)), (cr.MIXED, 0.0): (20, dict(food=0.01))}}, "PASSED"),
    ({"fuel": {cr.WARM: 0.30}}, "INVALID"),                        # helping stays with moves to warmer camps
    ({"low": {(cr.WANDER, 1.0): 3}}, "INVALID")))
def test_the_verdict_stage_on_made_up_runs(tmp_path, monkeypatch, settings, verdict):
    """The whole verdict stage, from a file of made-up runs to the verdict on file."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(cr.experiment_hash())
    monkeypatch.setattr(cr, "DATA", tmp_path)
    monkeypatch.setattr(cr, "REGISTERED", registered)
    ev = on_file(**settings)
    (tmp_path / "evolve.jsonl").write_text("".join(json.dumps(cr.strict(r), allow_nan=False) + "\n" for r in ev))
    (tmp_path / "evolve.json").write_text(json.dumps({"hash": cr.experiment_hash(), "cpu hours": 0.0}))
    cr.judge()
    result = json.loads((tmp_path / "judge.json").read_text())
    assert result["verdict"].startswith(verdict) and result["chance of a random move"] == 0.0012
    assert result["fuel's cost in energy per step"] == pytest.approx(cr.PRICE)
    # where helping stays with moves to warmer camps, the pattern holds in no run in which helping is lost
    assert result["tests"][cr.TEST_C]["holds"] == (verdict == "PASSED" or "low" in settings)
    assert len(result["table"]["slopes per run, helping rare"]) == 14


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Every stage on a tiny scale, in its own folder, with its own seeds and the present code as registered."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(cr.experiment_hash())
    for name, value in (("DATA", tmp_path / "data"), ("REGISTERED", registered), ("SEEDS", 2), ("STEPS", 2000),
                        ("EVERY", 1000), ("NEED", 2), ("WORKERS", 2), ("BASE", 9_600_000), ("MIN_STEPS", 100_000)):
        monkeypatch.setattr(cr, name, value)
    return tmp_path / "data"


def test_dry_run_of_every_stage(tiny):
    """The numbers mean nothing. Checks the order of the stages, the files, the one-run rule and the runs on file."""
    with pytest.raises(RuntimeError, match="evolve must run before judge"):
        cr.judge()
    assert not tiny.exists() or not list(tiny.glob("*.started"))        # a stage refused for its order is not marked
    cr.evolve()
    with pytest.raises(RuntimeError, match="evolve was started before: one run only"):
        cr.evolve()
    ev = cr.rows_of("evolve")
    assert len(ev) == 7 * 2 * 2 and min(r["seed"] for r in ev) >= 9_600_000        # not the registered seeds
    assert all(not r["died out"] and r["rows"] == 2 and r["values after the last row"] == 0 for r in ev)
    assert all(len(r["fuel over time"]) == len(r["moves over time"]) == 2 for r in ev)
    still = [r for r in ev if r["arm"] == cr.STILL]
    assert len(still) == 4 and all(r["highest move"] == r["most moves"] == r["most turned away"] == 0 for r in still)
    wandering = [r for r in ev if r["arm"] == cr.WANDER]
    assert all(r["highest move"] == 0 and 0.6 * cr.CHANCE < r["moves"] < 1.1 * cr.CHANCE for r in wandering)
    following = [r for r in ev if cr.settings_of(r["arm"])[4]]
    assert len(following) == 5 * 2 * 2 and all(r["highest move"] > 0 for r in following)
    assert all(r["largest camp ever"] <= 14 and r["born_away"] > 0 for r in ev)
    for r in ev:                                                   # a run from nobody helping starts rare, one from
        first = "rare" if r["start"] == 0.0 else "common"          # everybody helping starts common
        assert r["sums"][first][0] > 0 and sum(r["sums"][state][0] for state in STATES) > 1_500_000
        assert sum(r["camp sums"][state][kind][CAMP_SUMS.index("camps")] for state in STATES
                   for kind in CLASSES) == CAMPS * 2000
    cr.check_runs(ev)
    cr.judge()
    result = json.loads((tiny / "judge.json").read_text())
    assert result["verdict"] in ("PASSED", "NOT PASSED") or result["verdict"].startswith("INVALID")
    assert result["hash"] == cr.experiment_hash() and set(result["table"]["measures, both starts"]) == set(cr.ARMS)
    assert len(result["tests outside the verdict"]) == 7
    pooled = result["table"]["slopes, runs pooled"][cr.WARM]["from 0"]["rare"]
    assert pooled["steps"] > 1_500_000 and pooled["warmth"] is not None and pooled["warmth"] > 0
    assert sorted(p.name for p in tiny.glob("*.started")) == ["evolve.started", "judge.started"]
    before = (tiny / "judge.json").read_text()
    with pytest.raises(RuntimeError, match="judge was started before: one run only"):
        cr.judge()                                                 # the verdict cannot be made or written twice
    assert (tiny / "judge.json").read_text() == before


def test_a_stage_that_was_interrupted_cannot_start_again(tiny):
    tiny.mkdir()
    (tiny / "evolve.started").write_text("an earlier start")
    with pytest.raises(RuntimeError, match="evolve was started before"):
        cr.evolve()
    assert not (tiny / "evolve.jsonl").exists()


def test_a_stage_refuses_code_that_changed_after_an_earlier_stage(tiny):
    tiny.mkdir()
    (tiny / "evolve.json").write_text(json.dumps({"hash": "something else"}))
    with pytest.raises(RuntimeError, match="the code changed after evolve"):
        cr.start("judge")


def test_a_stage_refuses_code_that_is_not_the_registered_code(tiny, monkeypatch):
    cr.REGISTERED.write_text("0123456789abcdef")
    with pytest.raises(RuntimeError, match="not the registered code"):
        cr.evolve()
    monkeypatch.setattr(cr, "REGISTERED", tiny / "no such file")
    with pytest.raises(RuntimeError, match="not the registered code"):
        cr.evolve()
