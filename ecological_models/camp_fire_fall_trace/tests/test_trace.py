"""Tests of the fall trace: the world with the record of descent, what is kept of a run, and the two tests."""

import copy
import functools
import json
import math

import numpy as np
import pytest

import ecological_models.camp_fire_fall_trace.run_trace as rt
from ecological_models.camp_fire_fall_trace.world import HERE, LOW, SELF
from ecological_models.camp_fire_random_birth_cause.world import simulate as earlier
from ecological_models.camp_fire_screen.world import OWN, PLACES, RANDOM_CAMP

HORIZONS = (150, 600, 2000)
STARTS = (0.0, 1.0)


@functools.lru_cache(maxsize=None)
def short(seed, start_fuel, factor, fire=OWN, birth=RANDOM_CAMP, steps=6000, every=500, ped=400_000):
    return rt.run_world(seed, fire, birth, start_fuel, factor, steps, every, HORIZONS, 30_000, 200_000, ped)


# seed, fuel at the start, factor on the chance of a fuel mutation, the fire, where newborns start
CASES = ((21, 1.0, 1.0, OWN, RANDOM_CAMP), (22, 0.0, 0.1, OWN, RANDOM_CAMP), (23, 0.5, 5.0, OWN, RANDOM_CAMP),
         (24, 0.1, 10.0, OWN, RANDOM_CAMP), (25, 1.0, 3.0, OWN, OWN), (26, 0.5, 3.0, RANDOM_CAMP, OWN))


class Pedigree:
    """The predators of a run, from the pedigree the world keeps for the tests."""

    def __init__(self, out):
        self.mother, self.born, died, self.fuel, self.line, self.marked = (np.array(x) for x in out[9])
        self.died = np.where(died < 0, 10 ** 12, died)
        self.people = len(self.mother)
        self.children = [[] for _ in range(self.people)]
        for q in range(self.people):
            if self.mother[q] >= 0:
                self.children[self.mother[q]].append(q)

    def at_end(self, t):
        """Who is alive at the end of step t."""
        return np.nonzero((self.born <= t) & (self.died > t))[0]

    def at_start(self, t):
        """Who is alive at the start of step t: born in an earlier step and not dead before it."""
        return np.nonzero((self.born < t) & (self.died >= t))[0]

    def descendants(self, q, t):
        """The predators descending from q, q included, that are alive at the end of step t."""
        total, stack = 0, [q]
        while stack:
            x = stack.pop()
            total += int(self.born[x] <= t < self.died[x])
            stack.extend(self.children[x])
        return total

    def firsts(self, of):
        """Per line (fuel lines or marked lines): its first predator."""
        return {int(of[q]): q for q in range(self.people) if self.mother[q] >= 0 and of[q] != of[self.mother[q]]}

    def entry(self, q):
        """The predator at which the descent of q came to low fuel."""
        while self.mother[q] >= 0 and self.fuel[self.mother[q]] <= LOW:
            q = self.mother[q]
        return int(q)


@pytest.mark.parametrize("seed,start_fuel,factor,fire,birth", CASES)
def test_the_record_changes_nothing_in_the_world(seed, start_fuel, factor, fire, birth):
    """The rows, the sums, the sums per class of camp, the faults and the counts of births and mutations are those of
    camp_fire_random_birth_cause for the same settings and seed: the record draws no number and changes no value."""
    new = short(seed, start_fuel, factor, fire, birth)
    old = earlier(seed, rt.PRICE, 0, rt.LOOK_RANGE, PLACES, PLACES, 0.0, False, fire, birth, start_fuel, False,
                  True, False, SELF, HERE, 1.0, 6000, 500, 0, factor)
    for a, b in zip(new[:3], old[:3]):
        assert np.array_equal(a, b, equal_nan=True)
    assert new[3] == old[3] == 0
    assert np.array_equal(new[4], old[4])
    assert new[8] == 0                                           # everything fitted


def test_the_record_is_the_same_with_and_without_a_pedigree():
    with_one, without = short(23, 0.5, 5.0), short(23, 0.5, 5.0, ped=0)
    for a, b in zip(with_one[5], without[5]):
        assert np.array_equal(a, b, equal_nan=True)
    for a, b in zip(with_one[6], without[6]):
        assert np.array_equal(a, b)
    for a, b in zip(with_one[7], without[7]):
        assert np.array_equal(a, b)
    assert all(len(x) == 0 for x in without[9])


@pytest.mark.parametrize("seed,start_fuel,factor,fire,birth", CASES)
def test_a_fuel_line_is_what_its_first_predator_is(seed, start_fuel, factor, fire, birth):
    out = short(seed, start_fuel, factor, fire, birth)
    born, parent, fuel, mother, kind, mean, low, _ = out[5]
    ped = Pedigree(out)
    firsts = ped.firsts(ped.line)
    assert sorted(firsts) == list(range(1, len(born)))           # every line has one, and the numbers run on
    assert born[0] == 0 and parent[0] == -1 and fuel[0] == start_fuel and math.isnan(mother[0])
    changed = 0
    for q in range(ped.people):                                  # a line starts exactly where fuel changes
        if ped.mother[q] >= 0:
            differs = ped.fuel[q] != ped.fuel[ped.mother[q]]
            changed += differs
            assert differs == (ped.line[q] != ped.line[ped.mother[q]])
        assert fuel[ped.line[q]] == ped.fuel[q]                  # all of a line bring its fuel
    assert changed == len(born) - 1 <= out[4][:, 1].sum()
    for c, q in firsts.items():
        m = ped.mother[q]
        assert (born[c], fuel[c], mother[c], parent[c]) == (ped.born[q], ped.fuel[q], ped.fuel[m], ped.line[m])
        assert kind[c] in (1, 2)
        if kind[c] == 2:
            assert abs(abs(fuel[c] - mother[c]) - 0.1) < 1e-12 or fuel[c] in (0.0, 1.0)
        before = ped.at_start(born[c])                           # the world at the start of the step of its birth
        assert mean[c] == pytest.approx(ped.fuel[before].mean(), abs=1e-12)
        assert low[c] == pytest.approx((ped.fuel[before] <= LOW).mean(), abs=1e-12)
    assert np.all(np.diff(born) >= 0)


@pytest.mark.parametrize("seed,start_fuel,factor,fire,birth", CASES)
def test_a_twin_is_the_next_newborn_whose_fuel_did_not_change(seed, start_fuel, factor, fire, birth):
    out = short(seed, start_fuel, factor, fire, birth)
    born = out[5][0]
    t_born, t_parent, t_pair, _ = out[6]
    ped = Pedigree(out)
    firsts, first_twins = ped.firsts(ped.line), ped.firsts(ped.marked)
    assert sorted(first_twins) == list(range(1, len(t_born)))
    assert list(t_pair[1:]) == list(range(1, len(t_born)))       # the lines get their twins in order
    waiting, expected = [], {}                                   # the same rule, played over the births in order
    line_of_first = {q: c for c, q in firsts.items()}
    for q in range(ped.people):
        if ped.mother[q] < 0:
            continue
        if q in line_of_first:
            waiting.append(line_of_first[q])
        elif waiting:
            expected[waiting.pop(0)] = q
    assert {int(t_pair[m]): q for m, q in first_twins.items()} == expected
    for m, q in first_twins.items():
        assert ped.fuel[q] == ped.fuel[ped.mother[q]]
        assert (t_born[m], t_parent[m]) == (ped.born[q], ped.marked[ped.mother[q]])
        assert t_born[m] >= born[t_pair[m]]
    for q in range(ped.people):                                  # everybody else is of its mother's marked line
        if ped.mother[q] >= 0 and q not in first_twins.values():
            assert ped.marked[q] == ped.marked[ped.mother[q]]


@pytest.mark.parametrize("seed,start_fuel,factor,fire,birth", CASES)
def test_descendants_are_those_of_the_pedigree(seed, start_fuel, factor, fire, birth):
    out = short(seed, start_fuel, factor, fire, birth)
    ped = Pedigree(out)
    rng = np.random.default_rng(seed)
    for of, table_born, size in ((ped.line, out[5][0], out[5][7]), (ped.marked, out[6][0], out[6][3])):
        firsts = ped.firsts(of)
        chosen = sorted(firsts) if len(firsts) <= 300 else sorted(rng.choice(sorted(firsts), 300, replace=False))
        seen = 0
        for c in chosen:
            for j, h in enumerate(HORIZONS):
                if table_born[c] + h <= 6000:
                    assert size[c, j] == ped.descendants(firsts[c], table_born[c] + h)
                    seen += 1
                else:
                    assert size[c, j] == -1                      # the run ended before that
        assert seen > 0
        for j, h in enumerate(HORIZONS):                         # the predators of the start: everybody
            assert size[0, j] == len(ped.at_end(h))


@pytest.mark.parametrize("seed,start_fuel,factor,fire,birth", CASES)
def test_who_is_there_is_who_the_pedigree_has(seed, start_fuel, factor, fire, birth):
    out = short(seed, start_fuel, factor, fire, birth)
    first, ids, numbers = out[7]
    ped = Pedigree(out)
    for r in range(12):
        alive = ped.at_end((r + 1) * 500)
        want = {}
        for q in alive:
            want[int(ped.line[q])] = want.get(int(ped.line[q]), 0) + 1
        assert dict(zip(ids[first[r]:first[r + 1]].tolist(), numbers[first[r]:first[r + 1]].tolist())) == want
        assert len(alive) == out[0][r, 0]


def test_a_table_that_is_too_small_is_reported():
    out = rt.run_world(23, OWN, RANDOM_CAMP, 0.5, 5.0, 3000, 500, HORIZONS, 50, 200_000, 0)
    assert out[8] > 0 and out[3] > 0                             # overflow, and then the lines no longer fit the fuel
    assert rt.run_world(23, OWN, RANDOM_CAMP, 0.5, 5.0, 3000, 500, HORIZONS, 30_000, 5, 0)[8] > 0
    assert rt.run_world(23, OWN, RANDOM_CAMP, 0.5, 5.0, 3000, 500, HORIZONS, 30_000, 200_000, 2000)[8] > 0


def test_falls_of():
    f = rt.falls_of
    assert f([0.3, 0.2, 0.1]) == [{"up": -1, "high": 0, "low": 2}]           # up from the start of the run
    assert f([0.1, 0.2, 0.3, 0.4, 0.2, 0.1, 0.1]) == [{"up": 2, "high": 3, "low": 5}]
    assert f([0.25, 0.15]) == [{"up": -1, "high": 0, "low": 1}]              # the bars themselves count
    assert f([0.2499, 0.15]) == [] and f([0.25, 0.1501]) == []
    assert f([0.1, 0.2, 0.1, 0.24, 0.1]) == []                               # never up
    assert f([0.1, 0.3, 0.2, 0.3, 0.2, 0.1, 0.3, 0.0]) == [{"up": 1, "high": 3, "low": 5},
                                                           {"up": 6, "high": 6, "low": 7}]
    assert f([0.2, 0.3, 0.1]) == [{"up": -1, "high": 1, "low": 2}]           # no low row before it
    assert f([0.3, None, 0.1]) == [] and f([0.3, float("nan"), 0.1]) == []   # a row without a value ends it
    assert f([]) == []
    assert rt.up_step_of({"up": -1}, 5000) == 0 and rt.up_step_of({"up": 0}, 5000) == 5000
    assert rt.up_step_of({"up": 7}, 500) == 4000


def test_the_classes():
    own = [0.15, 0.15, 0.15, 0.25, 0.3, 0.5, 0.2, 0.3, 0.3, 0.0, 0.1501]
    mother = [0.25, 0.2, 0.15, 0.15, 0.5, 0.3, 0.5, 0.2, 0.3, float("nan"), 0.9]
    assert rt.class_of(own, mother).tolist() == [0, 1, 2, 3, 4, 5, 6, 6, 6, 6, 6]
    assert rt.CLASSES[0] == "low from a helper" and rt.CLASSES[3] == "helper from low"
    assert rt.mean_class([0.0, 0.15, 0.1501, 0.2499, 0.25, 0.3499, 0.35, 0.4499, 0.45, 1.0]).tolist() == [
        0, 0, 1, 1, 2, 2, 3, 3, 4, 4]
    assert len(rt.MEANS) == 5 and rt.UP == (2, 3, 4)
    assert rt.share_class([0.0, 0.02, 0.0201, 0.05, 0.0501, 0.1, 0.2, 0.5, 0.51, 1.0]).tolist() == [
        0, 0, 1, 1, 2, 2, 3, 4, 5, 5]
    assert rt.rare_shares() == (0, 1)                            # at most 0.02, and above it up to 0.05


def test_what_is_kept_of_a_run_agrees_with_the_pedigree(monkeypatch):
    """The lines of a fall, its mutants, the series per row, and the fates and the lines started per cell, all
    recounted from the pedigree and the world's tables one by one."""
    out = short(24, 0.1, 10.0)
    ped = Pedigree(out)
    chosen = [{"up": -1, "high": 2, "low": 5}, {"up": 6, "high": 8, "low": 11}]
    monkeypatch.setattr(rt, "falls_of", lambda fuel: copy.deepcopy(chosen))
    rec = rt.record_of(out, 6000, 500, 1000, HORIZONS)
    born, parent, fuel, mother, kind, mean, low, size = out[5]
    firsts = ped.firsts(ped.line)
    line_of_first = {q: c for c, q in firsts.items()}
    assert not rec["died out"] and rec["rows"] == 12 and rec["faults"] == 0 and rec["overflow"] == 0
    assert rec["last step"] == 6000 and rec["predators at the end"] == len(ped.at_end(6000))
    for r in range(12):
        f = ped.fuel[ped.at_end((r + 1) * 500)]
        assert rec["predators over time"][r] == len(f)
        assert rec["fuel over time"][r] == pytest.approx(f.mean(), abs=1e-6)
        assert rec["low share over time"][r] == pytest.approx((f <= LOW).mean(), abs=1e-6)
        assert rec["high share over time"][r] == pytest.approx((f >= rt.HIGH).mean(), abs=1e-6)
        assert rec["spread of fuel over time"][r] == pytest.approx(f.std(), abs=1e-6)
        assert rec["fuel lines alive over time"][r] == len(set(ped.line[ped.at_end((r + 1) * 500)].tolist()))
    assert rec["largest gap between the rows and the fuel lines"] < 1e-12
    assert len(rec["falls"]) == 2
    for fall, rows in zip(rec["falls"], chosen):
        counts = []
        for r in (rows["low"], rows["high"]):
            found = {}
            for q in ped.at_end((r + 1) * 500):
                if ped.fuel[q] <= LOW:
                    a = ped.entry(q)
                    a = "start" if ped.mother[a] < 0 else a      # the predators of the start are one line
                    found[a] = found.get(a, 0) + 1
            counts.append(found)
        at_low, at_high = counts
        want = []
        for a, k in at_low.items():
            if a == "start":
                want.append([0, 0, None, 0.1, k, at_high.get(a, 0)])
            else:
                want.append([int(ped.born[a]), int(kind[line_of_first[a]]),
                             float(ped.fuel[ped.mother[a]]), float(ped.fuel[a]), k,         # not rounded
                             at_high.get(a, 0)])
        assert sorted(fall["lines"], key=str) == sorted(want, key=str)
        assert [line[4] for line in fall["lines"]] == sorted((line[4] for line in fall["lines"]), reverse=True)
        assert fall["low predators"] == sum(at_low.values()) > 0
        assert fall["low predators at the last high row"] == sum(at_high.values())
        assert fall["low predators"] == round(rec["low share over time"][rows["low"]] * fall["predators"])
        assert fall["low predators at the last high row"] == round(
            rec["low share over time"][rows["high"]] * fall["predators at the last high row"])
        assert fall["predators"] == rec["predators over time"][rows["low"]]
        assert fall["predators at the last high row"] == rec["predators over time"][rows["high"]]
        began, ended = (0 if rows["up"] < 0 else (rows["up"] + 1) * 500), (rows["low"] + 1) * 500
        during = [c for c in range(1, len(born)) if began < born[c] <= ended]
        assert fall["fuel lines started while up"] == len(during) > 0
        assert fall["low mutants of helpers while up"] == sum(fuel[c] <= LOW and mother[c] >= rt.HIGH
                                                              for c in during)
    twin_of = {int(c): m for m, c in enumerate(out[6][2]) if m > 0}
    started, fates = {}, {}
    for c in range(1, len(born)):
        if born[c] <= 1000:
            continue
        cell = (int(rt.class_of([fuel[c]], [mother[c]])[0]), int(rt.mean_class([mean[c]])[0]),
                int(rt.share_class([low[c]])[0]))
        started[cell] = started.get(cell, 0) + 1
        for j in range(len(HORIZONS)):
            if c in twin_of and size[c, j] >= 0 and out[6][3][twin_of[c], j] >= 0:
                mine, theirs = int(size[c, j]), int(out[6][3][twin_of[c], j])
                at = fates.setdefault((*cell, j), [0] * 7)
                for i, v in enumerate((1, mine, theirs, mine > 0, theirs > 0, mine >= rt.BIG, theirs >= rt.BIG)):
                    at[i] += int(v)
    assert {tuple(x[:3]): x[3] for x in rec["started"]} == started
    assert {tuple(x[:4]): x[4:] for x in rec["fates"]} == fates
    assert len(fates) > 20 and sum(v[0] for v in fates.values()) > 500
    assert rec["fuel lines"] == len(born) - 1 and rec["twins"] == len(out[6][0]) - 1
    assert rec["births"] == rec["births in the sums"] == ped.people - 7 * 144
    assert rec["fuel mutations"] == out[4][:, 1].sum()
    assert rec["longest wait for a twin"] == max(out[6][0][m] - born[c] for c, m in twin_of.items())


def run(arm=rt.USUAL, start=0.0, s=0, falls=(), fates=(), started=()):
    """A made-up run on file that passes check_run (for the tests of the two tests)."""
    rows, factor = rt.settings_of(arm)[5] // rt.EVERY, rt.settings_of(arm)[2]
    fuel = [0.2] * rows
    for f in falls:
        fuel[f["high"]], fuel[f["low"]] = 0.4, 0.1
        if f["up"] > 0:                                          # a low row, and then the row at which helping came up
            fuel[f["up"] - 1], fuel[f["up"]] = 0.1, 0.4
    low_share = [0.1] * rows
    for f in falls:                                              # the low share of a fall's rows is that of the fall
        low_share[f["low"]] = f["low predators"] / f["predators"]
        low_share[f["high"]] = f["low predators at the last high row"] / f["predators at the last high row"]
    total = sum(x[3] for x in started)
    births = 1_000_000.0
    return {"arm": arm, "start": start, "s": s, "seed": rt.seed_of(arm, start, s), "died out": False, "rows": rows,
            "values after the last row": 0, "last step": rows * rt.EVERY, "predators at the end": 1000,
            "faults": 0, "overflow": 0, "fuel over time": fuel,
            "predators over time": [1000] * rows, "low share over time": low_share,
            "high share over time": [0.5] * rows, "spread of fuel over time": [0.1] * rows,
            "fuel lines alive over time": [50] * rows, "largest gap between the rows and the fuel lines": 0.0,
            "fuel lines": max(total, int(births * 0.01 * factor)) - 5, "twins": max(
                total, int(births * 0.01 * factor)) - 6, "longest wait for a twin": 3, "births": births,
            "fuel mutations": float(max(total, int(births * 0.01 * factor))), "births in the sums": births,
            "falls": list(falls), "started": list(started), "fates": list(fates)}


def fall(up, high, low, new, old, predators=1000):
    """A made-up fall with `new` low predators in a line that started during its time up and `old` in one from
    before it."""
    began = 0 if up < 0 else (up + 1) * rt.EVERY
    lines = []
    if new:
        lines.append([began + 1, 1, 0.5, 0.01, new, 1])
    if old:
        lines.append([began, 1, 0.5, 0.02, old, 3] if began else [0, 0, None, 0.0, old, 3])
    lines.sort(key=lambda x: -x[4])
    return {"up": up, "high": high, "low": low, "predators": predators, "low predators": new + old,
            "predators at the last high row": predators, "low predators at the last high row": 10, "lines": lines,
            "fuel lines started while up": 40, "low mutants of helpers while up": 4}


def test_a_made_up_run_passes_the_checks_and_a_spoilt_one_does_not():
    good = run(falls=[fall(50, 60, 62, 700, 100)], started=[[0, 2, 0, 500]],
               fates=[[0, 2, 0, j, 400, 300, 350, 100, 120, 5, 6] for j in range(3)])
    rt.check_run(good)
    edge = copy.deepcopy(good)                                   # a mother a hair above low fuel: a valid entry
    edge["falls"][0]["lines"][0][2] = 0.1500003
    rt.check_run(edge)

    def spoilt(change):
        r = copy.deepcopy(good)
        change(r)
        with pytest.raises(RuntimeError):
            rt.check_run(r)

    spoilt(lambda r: r.update({"faults": 1}))
    spoilt(lambda r: r.update({"overflow": 1}))
    spoilt(lambda r: r.update({"died out": True}))
    spoilt(lambda r: r.update({"rows": 199}))
    spoilt(lambda r: r.update({"predators at the end": 1}))                  # the world says it died out
    spoilt(lambda r: r.update({"last step": 999_999}))                       # the world stopped, the rows are all there
    spoilt(lambda r: r.update({"last step": 0}))
    spoilt(lambda r: r.update({"values after the last row": 2}))
    spoilt(lambda r: r["fuel over time"].__setitem__(5, None))
    spoilt(lambda r: r["fuel over time"].__setitem__(slice(100, 102), [0.4, 0.1]))       # a fall not on file
    spoilt(lambda r: r["fuel over time"].__setitem__(62, 0.2))               # a fall on file that is not in the fuel
    spoilt(lambda r: r["predators over time"].pop())
    spoilt(lambda r: r.update({"largest gap between the rows and the fuel lines": 1e-6}))
    spoilt(lambda r: r["falls"][0].update({"low predators": 801}))
    spoilt(lambda r: r["falls"][0].update({"predators": 999}))
    spoilt(lambda r: r["falls"][0].update({"low predators at the last high row": 3}))
    spoilt(lambda r: r["low share over time"].__setitem__(62, 0.1))          # the row says 100 low predators, not 800
    spoilt(lambda r: r["low share over time"].__setitem__(60, 0.5))          # and the last high row 500, not 10
    spoilt(lambda r: r["falls"][0].update({"predators at the last high row": 999}))
    spoilt(lambda r: r["falls"][0].update({"low mutants of helpers while up": 41}))
    spoilt(lambda r: r["falls"][0]["lines"][0].__setitem__(3, 0.16))         # a line above low fuel
    spoilt(lambda r: r["falls"][0]["lines"][0].__setitem__(2, 0.15))         # a mother at low fuel
    spoilt(lambda r: r["falls"][0]["lines"][0].__setitem__(0, 400_000))      # an entry after the fall
    spoilt(lambda r: r["falls"][0]["lines"][0].__setitem__(1, 0))            # no mutation, but not from the start
    spoilt(lambda r: r.update({"births": r["births"] + 1}))
    spoilt(lambda r: r.update({"fuel mutations": r["fuel mutations"] * 3}))
    spoilt(lambda r: r.update({"twins": r["fuel lines"] - 11}))
    spoilt(lambda r: r.update({"twins": r["fuel lines"] + 1}))
    spoilt(lambda r: r.update({"fuel lines": r["fuel mutations"] + 1, "twins": r["fuel mutations"] + 1}))
    spoilt(lambda r: r["fates"][0].__setitem__(4, 501))                      # more pairs than lines started
    spoilt(lambda r: r["fates"][0].__setitem__(7, 401))                      # more lines alive than pairs
    spoilt(lambda r: r["fates"][0].__setitem__(9, 101))                      # more large than alive
    spoilt(lambda r: r["fates"][0].__setitem__(5, 99))                       # fewer descendants than lines alive
    spoilt(lambda r: r["fates"][0].__setitem__(9, 16))                       # 16 large lines need 320 descendants
    spoilt(lambda r: r["fates"][0].__setitem__(10, -1))                      # a number below 0
    spoilt(lambda r: r["fates"].append(copy.deepcopy(r["fates"][0])))        # a cell twice
    spoilt(lambda r: r["fates"][2].__setitem__(0, 7))                        # a class that does not exist
    spoilt(lambda r: r["fates"][2].__setitem__(0, 0.5))                      # a class that is no whole number
    spoilt(lambda r: r["started"][0].__setitem__(2, 0.5))
    spoilt(lambda r: r["fates"][2].__setitem__(3, 5))                        # a horizon that does not exist
    spoilt(lambda r: r["fates"][2].__setitem__(4, 401))                      # more pairs than at the horizon before
    spoilt(lambda r: r["fates"].pop(1))                                      # a horizon without the one before it
    spoilt(lambda r: r["fates"][0].pop())                                    # a cell that is not whole
    spoilt(lambda r: r["started"].append(list(r["started"][0])))             # a cell of the lines started twice
    spoilt(lambda r: r["started"][0].__setitem__(1, 5))                      # a class of mean fuel that does not exist
    spoilt(lambda r: r["started"].clear())


def test_a_run_that_died_out_passes_the_checks_only_with_the_rows_of_its_last_step():
    r = run()
    r.update({"died out": True, "rows": 100, "last step": 501_234, "predators at the end": 1})
    r["fuel over time"][100:] = [None] * 100
    for key in ("predators over time", "low share over time", "high share over time", "spread of fuel over time",
                "fuel lines alive over time"):
        r[key] = r[key][:100]
    rt.check_run(r)
    rt.check_run({**r, "last step": 505_000})                    # it stopped at the step of a row: that row is not made
    rt.check_run({**r, "predators at the end": 0})
    for change in ({"last step": 500_000}, {"last step": 505_001}, {"predators at the end": 2}, {"died out": False},
                   {"rows": 99}):
        with pytest.raises(RuntimeError):
            rt.check_run({**r, **change})
    whole = run()
    with pytest.raises(RuntimeError):
        rt.check_run({**whole, "predators at the end": 1})       # all rows, but the world counted one predator


def test_the_runs_on_file_must_be_the_registered_ones():
    ev = [run(arm, st, s) for arm, st, s in rt.jobs_of()]
    rt.check_runs(ev)
    assert len(ev) == 720 and len({r["seed"] for r in ev}) == 720            # 80 + 200 + 40 + 400
    assert min(r["seed"] for r in ev) == 7_300_000 and max(r["seed"] for r in ev) == 7_330_399
    assert {arm: sum(r["arm"] == arm for r in ev) for arm in rt.ARMS} == {rt.USUAL: 80, rt.TENTH: 200,
                                                                         rt.TESTED: 40, rt.FIRE: 400}
    with pytest.raises(RuntimeError):
        rt.check_runs(ev[1:])
    with pytest.raises(RuntimeError):
        rt.check_runs(ev + ev[:1])
    ev[3]["seed"] += 1
    with pytest.raises(RuntimeError):
        rt.check_runs(ev)


def test_new_share_of_a_fall():
    assert rt.new_share_of(fall(50, 60, 62, 700, 100)) == 700 / 800
    assert rt.new_share_of(fall(-1, 60, 62, 300, 500)) == 300 / 800
    assert rt.new_share_of(fall(-1, 60, 62, 0, 500)) == 0
    f = fall(50, 60, 62, 700, 100)
    f["lines"][0][0] = 51 * rt.EVERY                             # an entry at the very step helping came up: not new
    assert rt.new_share_of(f) == 0


def runs_with(new, old, per_run=1, runs=40, up=50, arm=rt.USUAL):
    """`runs` runs per start; in each, `per_run` falls (helping up at row `up`, low 12 rows later), of which the
    first `new` runs have falls made of new lines and the next `old` runs falls made of old lines (the rest: no
    fall)."""
    out = []
    for st in STARTS:
        for s in range(runs):
            kind = "new" if s < new else ("old" if s < new + old else None)
            falls = [fall(up + 20 * i, up + 10 + 20 * i, up + 12 + 20 * i,
                          *((700, 100) if kind == "new" else (100, 700))) for i in range(per_run)] if kind else []
            out.append(run(arm, st, s, falls=falls))
    for r in out:
        rt.check_run(r)
    return out


def test_test_a():
    a = rt.test_a(runs_with(36, 4))
    assert (a["falls"], a["falls made of new lines"], a["share"], a["outcome"]) == (80, 72, 0.9, "NEW")
    assert 0.5 < a["interval"][0] < 0.9 < a["interval"][1] <= 1
    assert rt.test_a(runs_with(4, 36))["outcome"] == "OLD"
    both = rt.test_a(runs_with(20, 20))
    assert both["outcome"] == "BOTH" and 0.25 <= both["interval"][0] < 0.5 < both["interval"][1] <= 0.75
    near = rt.test_a(runs_with(28, 12))                          # 70%: not most, and the interval reaches past 75%
    assert near["outcome"] == "UNCLEAR" and near["interval"][1] > 0.75
    assert rt.test_a(runs_with(12, 28))["outcome"] == "UNCLEAR"  # 30%: not few, and the interval reaches below 25%
    assert rt.test_a(runs_with(30, 10))["outcome"] == "NEW"      # 75%: most, and the interval is above a half
    assert rt.test_a(runs_with(10, 30))["outcome"] == "OLD"      # 25%: few, and the interval is below a half
    assert rt.test_a(runs_with(10, 10, runs=40))["outcome"] == "BOTH"
    few = rt.test_a(runs_with(14, 0))
    assert (few["falls"], few["outcome"]) == (28, "TOO FEW") and math.isnan(few["share"])
    assert rt.test_a(runs_with(15, 0))["outcome"] == "NEW"       # 30 falls: enough
    early = rt.test_a(runs_with(36, 4, up=27))                   # low at the row of step 200,000: not read
    assert (early["falls"], early["outcome"]) == (0, "TOO FEW")
    assert rt.test_a(runs_with(36, 4, up=28))["falls"] == 80     # low at the row after it: read
    half = [run(falls=[fall(50, 60, 62, 400, 400)], s=s, start=st) for st in STARTS for s in range(40)]
    assert rt.test_a(half)["falls made of new lines"] == 0       # exactly half is not more than half
    clustered = [run(falls=[fall(50 + 3 * i, 51 + 3 * i, 52 + 3 * i, 700, 100) for i in range(40)], s=0, start=st)
                 for st in STARTS]
    clustered += [run(falls=[fall(50, 60, 62, 100, 700)], s=s, start=st) for st in STARTS for s in range(1, 10)]
    c = rt.test_a(clustered)                                     # most falls new, but all in one run per start:
    assert c["share"] > 0.75 and c["interval"][0] <= 0.5         # the interval is over runs, so it is wide
    assert c["outcome"] == "UNCLEAR"


def cells(lines, twins, pairs=1000, kind=0, mean=2, share=0, horizon=2, last=None, elsewhere=None):
    """The cells of a made-up run for one class: the same pairs at every horizon up to `last` (or `horizon`), with
    `lines` and `twins` descendants at `horizon`, and `elsewhere` (or the same) at the other horizons."""
    out = []
    for j in range((horizon if last is None else last) + 1):
        mine, theirs = (lines, twins) if j == horizon or elsewhere is None else elsewhere
        out.append([kind, mean, share, j, pairs, mine, theirs, min(pairs, mine), min(pairs, theirs), 0, 0])
    return out


def test_test_b():
    def runs(lines, twins, **how):
        return [run(rt.USUAL, st, s, started=[[how.get("kind", 0), how.get("mean", 2), how.get("share", 0), 1000]],
                    fates=cells(lines + 10 * (s % 3), twins + 10 * ((s + 1) % 3), **how))
                for st in STARTS for s in range(10)]
    b = rt.test_b(runs(900, 300))
    assert b["outcome"] == "MORE" and b["pairs"] == 20_000
    assert b["ratio"] == pytest.approx(b["descendants of the lines"] / b["descendants of the twins"])
    assert 1 < b["interval"][0] <= b["ratio"] <= b["interval"][1]
    assert rt.test_b(runs(300, 900))["outcome"] == "FEWER"
    same = rt.test_b(runs(500, 500))
    assert same["outcome"] == "SAME" and 0.5 <= same["interval"][0] <= 1 <= same["interval"][1] <= 2
    for how in ({"kind": 1}, {"kind": 3}, {"mean": 0}, {"mean": 1}, {"share": 2}, {"share": 5}, {"horizon": 1}):
        assert rt.test_b(runs(900, 300, **how))["outcome"] == "TOO FEW"      # other cells are not read
    other = rt.test_b(runs(500, 500, last=4, elsewhere=(900, 300)))          # nor are the other horizons
    assert other["outcome"] == "SAME" and other["pairs"] == 20_000
    for how in ({"mean": 3}, {"mean": 4}, {"share": 1}):         # these are
        assert rt.test_b(runs(900, 300, **how))["outcome"] == "MORE"
    assert rt.test_b(runs(900, 300, pairs=49))["outcome"] == "TOO FEW"       # 980 pairs
    assert rt.test_b(runs(900, 300, pairs=50))["outcome"] == "MORE"        # 1,000 pairs
    none = [run(start=st, s=s, started=[[0, 2, 0, 1000]], fates=cells(5, 0)) for st in STARTS for s in range(10)]
    assert rt.test_b(none)["outcome"] == "TOO FEW" and math.isnan(rt.test_b(none)["ratio"])
    one = runs(500, 500)                                         # one run with nearly all the descendants:
    one[0]["fates"] = cells(500_000, 500)                        # the interval is over runs, so it is wide
    one[0]["started"] = [[0, 2, 0, 1000]]
    assert rt.test_b(one)["ratio"] > 20 and rt.test_b(one)["interval"][1] > 2
    assert rt.test_b(one)["outcome"] == "NOT SHOWN"
    for arm in (rt.TESTED, rt.FIRE):                             # the same test for the arms beside the verdict
        st = rt.settings_of(arm)[3][0]
        beside = [run(arm, st, s, started=[[0, 2, 0, 1000]], fates=cells(900 + s, 300)) for s in range(10)]
        assert rt.test_b(beside)["outcome"] == "MORE"


def test_the_interval():
    same = rt.interval([30] * 12, [10] * 12, [0.0] * 6 + [1.0] * 6, 1)
    assert same == [3.0, 3.0]
    tops = [(37 * i) % 61 + (i % 7) ** 2 for i in range(60)]     # 30 runs per start, all different
    bottoms, starts = [10 + i % 3 for i in range(60)], [0.0] * 30 + [1.0] * 30
    a = rt.interval(tops, bottoms, starts, 7)
    assert a == rt.interval(tops, bottoms, starts, 7)            # the same seed: the same resamples
    assert a != rt.interval(tops, bottoms, starts, 8)
    assert a[0] < sum(tops) / sum(bottoms) < a[1]
    wide = rt.interval(tops[:5] + tops[30:35], bottoms[:5] + bottoms[30:35], [0.0] * 5 + [1.0] * 5, 7)
    assert wide[1] - wide[0] > a[1] - a[0]                       # fewer runs: a wider interval
    by_start = rt.interval([10, 10, 50, 50], [10, 10, 10, 10], [0.0, 0.0, 1.0, 1.0], 3)
    assert by_start == [3.0, 3.0]                                # each start is resampled on its own
    assert all(math.isnan(v) for v in rt.interval([1, 2], [0, 5], [0.0, 0.0], 3))      # a resample without a bottom


def test_the_readings_and_the_verdict():
    v = rt.reading_of
    assert v("NEW", "MORE") == "NEW AND MORE"
    for a in ("OLD", "BOTH", "UNCLEAR", "TOO FEW"):              # more, but the falls are not made of new lines
        assert v(a, "MORE") == "UNDECIDED"
    for a in ("NEW", "OLD", "BOTH", "UNCLEAR", "TOO FEW"):       # test B decides, whatever a fall is made of
        assert v(a, "SAME") == v(a, "FEWER") == "NO EXCESS FOUND"
        assert v(a, "NOT SHOWN") == v(a, "TOO FEW") == "UNDECIDED"
    more, none = "NEW AND MORE", "NO EXCESS FOUND"
    assert rt.overall([more, more], True) == more
    assert rt.overall([none, none], True) == none
    assert rt.overall([more, none], True) == rt.overall([none, more], True) == "READINGS DIFFER"
    assert rt.overall([more, "UNDECIDED"], True) == rt.overall(["UNDECIDED", none], True) == "UNDECIDED"
    assert rt.overall([none, none], False) == rt.overall([more, more], False) == "UNDECIDED"
    assert rt.JUDGED == (rt.USUAL, rt.TENTH)
    # the check of the method: more descendants where the fire warms a random camp, and by more than double
    assert rt.check_of({"outcome": "MORE", "interval": [2.01, 9.0]})
    assert not rt.check_of({"outcome": "MORE", "interval": [2.0, 9.0]})
    assert not rt.check_of({"outcome": "MORE", "interval": [1.2, 9.0]})
    for outcome in ("SAME", "FEWER", "NOT SHOWN", "TOO FEW"):
        assert not rt.check_of({"outcome": outcome, "interval": [3.0, 9.0]})
    nan = float("nan")
    assert rt.apart({"interval": [0.4, 0.6]}, {"interval": [0.61, 1.3]})
    assert not rt.apart({"interval": [0.4, 0.6]}, {"interval": [0.6, 1.3]})
    assert not rt.apart({"interval": [nan, nan]}, {"interval": [0.7, 1.3]})
    assert not rt.apart({"interval": [0.4, 0.6]}, {"interval": [nan, nan]})


def test_what_is_reported_about_the_falls_and_the_times():
    runs = [run(start=st, s=s, falls=[fall(50, 60, 63, 700, 100), fall(70, 80, 82, 100, 700)])
            for st in STARTS for s in range(3)]
    t = rt.falls_table(runs)
    assert t["together"]["falls"] == 12 and t["from 0"]["falls"] == t["from 1"]["falls"] == 6
    assert t["together"]["runs with a fall"] == 6
    assert t["together"]["rows from the last high row to the low row"] == 2.5
    assert t["together"]["lines holding nine tenths"] == 2
    assert t["together"]["share of the largest line"] == 0.875
    assert t["together"]["largest line a new value from a helper"] == 1.0
    assert t["together"]["low mutants of helpers while up"] == 4
    assert t["together"]["falls per 1,000 low mutants of helpers"] == 250
    assert t["together"]["share in new lines"] == pytest.approx((0.875 + 0.125) / 2)
    assert t["together"]["rows up before the fall, falls of new lines"] == 63 - 50       # to the row before low
    assert t["together"]["rows up before the fall, other falls"] == 82 - 70
    times = rt.times_of(runs)
    assert times["falls"] == 12
    assert times["rows up"] + times["rows down"] + times["rows before either"] == 6 * 160
    assert times["rows up"] == 6 * ((63 - 50) + (82 - 70))       # up from the row it came up to the row before low
    assert times["falls per 100 rows up"] == pytest.approx(100 * 12 / times["rows up"])


def test_the_seeds_and_the_settings():
    assert rt.ARMS == {rt.USUAL: (OWN, RANDOM_CAMP, 1.0, (0.0, 1.0), 40, 1_000_000, 200_000),
                       rt.TENTH: (OWN, RANDOM_CAMP, 0.1, (0.0, 1.0), 100, 1_000_000, 200_000),
                       rt.TESTED: (OWN, OWN, 1.0, (0.0, 1.0), 20, 1_000_000, 200_000),
                       rt.FIRE: (RANDOM_CAMP, OWN, 1.0, (0.5,), 400, 20_000, 0)}
    assert (rt.EVERY, rt.READ, rt.HORIZONS) == (5_000, 5_000, (1_000, 2_000, 5_000, 10_000, 20_000))
    assert (rt.HIGH, LOW, rt.RARE, rt.MOST, rt.FEW, rt.DOUBLE) == (0.25, 0.15, 0.05, 0.75, 0.25, 2.0)
    assert (rt.MIN_FALLS, rt.MIN_PAIRS, rt.DRAWS) == (30, 1_000, 10_000)
    seeds = [rt.seed_of(*job) for job in rt.jobs_of()]
    assert len(seeds) == len(set(seeds)) == 720
    assert rt.PRICE == pytest.approx(1.8976 * 0.15 * 0.30 / 7, rel=1e-4)


def test_the_registered_code():
    """The code is the registered code (the hash in registered_hash.txt); PREREG.md names the same hash."""
    assert rt.REGISTERED.read_text().strip() == rt.experiment_hash()
    assert rt.experiment_hash() in rt.REGISTERED.with_name("PREREG.md").read_text()


def test_a_dry_run_of_both_stages(tmp_path, monkeypatch):
    """Both stages from start to end on a small scale, in another folder: the files are written, a stage starts
    once, and the order of the stages is kept."""
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(rt.experiment_hash())
    monkeypatch.setattr(rt, "DATA", tmp_path / "data")
    monkeypatch.setattr(rt, "REGISTERED", registered)
    monkeypatch.setattr(rt, "WORKERS", 2)
    monkeypatch.setattr(rt, "ARMS", {rt.USUAL: (OWN, RANDOM_CAMP, 1.0, (0.0, 1.0), 2, 6000, 1000),
                                     rt.TENTH: (OWN, RANDOM_CAMP, 0.1, (0.0, 1.0), 2, 6000, 1000),
                                     rt.TESTED: (OWN, OWN, 1.0, (0.0, 1.0), 1, 6000, 1000),
                                     rt.FIRE: (RANDOM_CAMP, OWN, 1.0, (0.5,), 3, 3000, 0)})
    monkeypatch.setattr(rt, "BASE", 9_900_000)
    monkeypatch.setattr(rt, "EVERY", 500)
    monkeypatch.setattr(rt, "HORIZONS", HORIZONS)
    monkeypatch.setattr(rt, "READ", 600)
    with pytest.raises(RuntimeError):
        rt.judge()                                               # evolve must run first
    assert not (tmp_path / "data" / "judge.started").exists()
    rt.evolve()
    with pytest.raises(RuntimeError):
        rt.evolve()                                              # one run only
    ev = rt.rows_of("evolve")
    assert len(ev) == 13 and rt.summary("evolve")["runs"] == 13
    assert {r["rows"] for r in ev if r["arm"] == rt.FIRE} == {6}
    assert {r["rows"] for r in ev if r["arm"] != rt.FIRE} == {12}
    rt.judge()
    done = json.loads((tmp_path / "data" / "judge.json").read_text())
    assert done["verdict"] == "UNDECIDED" and done["check of the method"] is False         # far too small
    assert set(done["beside the verdict"].values()) == {False}
    assert set(done["table"]) == set(rt.ARMS)
    for arm in rt.ARMS:
        assert done["table"][arm]["runs"] == len(rt.ARMS[arm][3]) * rt.ARMS[arm][4]
        assert done["table"][arm]["test A"]["outcome"] == "TOO FEW"
    registered.write_text("another hash")
    (tmp_path / "data" / "judge.started").unlink()
    (tmp_path / "data" / "judge.json").unlink()
    with pytest.raises(RuntimeError):
        rt.judge()                                               # not the registered code
