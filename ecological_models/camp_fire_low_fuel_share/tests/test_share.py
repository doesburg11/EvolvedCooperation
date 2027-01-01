import json
from itertools import combinations

import numpy as np
import pytest

from ecological_models.camp_fire_food_at_home.world import HERE, SELF
from ecological_models.camp_fire_low_fuel_share import run_share as rs
from ecological_models.camp_fire_low_fuel_share.world import LABEL, simulate
from ecological_models.camp_fire_random_birth_cause.world import simulate as earlier
from ecological_models.camp_fire_screen.world import OWN, RANDOM_CAMP

LOOK, P = rs.LOOK_RANGE, rs.PRICE


@pytest.mark.parametrize("fire", (OWN, RANDOM_CAMP))
@pytest.mark.parametrize("birth", (OWN, RANDOM_CAMP))
@pytest.mark.parametrize("look", (LOOK, 0))
def test_the_world_is_that_of_the_earlier_module(fire, birth, look):
    for seed in (11, 12):
        row = earlier(seed, P, 0, look, 14, 14, 0.0, False, fire, birth, 0.5, True, False, False, SELF, HERE, 1.0,
                      3000, 3000, 0, 1.0)[0][0]
        seen, _, faults = simulate(seed, P, look, 14, fire, birth, np.array([0.5, 0.5]), np.array([0.0, 0.0]), True, 0,
                                   0.0, np.array([500, 3000]))
        n, low = seen[-1]
        assert faults == 0 and n == row[0] and 0 < low < n
        assert row[1] == pytest.approx(0.5 * (n - low) / n, abs=1e-12)


def test_a_label_changes_nothing_in_the_world():
    def run(share):
        return simulate(5, P, LOOK, 14, OWN, RANDOM_CAMP, np.array([0.25, 0.75]), np.array([LABEL, LABEL]), False, 500,
                        share, np.array([500, 1000]))
    (a, ca, _), (b, cb, _) = run(1.0), run(1.0)
    assert (a == b).all() and np.allclose(ca, cb)                   # the same seed gives the same run
    assert (a[:, 0] == a[:, 1]).all() and ca[0, 0] == 0             # all switched: one kind, and it stays so
    none = run(0.0)[0]
    assert (none[:, 1] == 0).all()


def test_the_switch_and_the_counts_add_up():
    for arm in rs.ARMS:
        for p in (0.02, 0.5):
            r = rs.one_run((arm, p, 0), seed=77)
            seen, counts = r[4], r[5]
            assert r[6] == 0 and seen[0][1] == round(p * seen[0][0])
            for k in (0, 1):
                num = [low if k else n - low for n, low in seen]
                assert num[-1] - num[0] == counts[k][1] - counts[k][2]
            moves = counts[0][6] + counts[1][6]
            assert (moves == 0) == (arm == rs.STILL)


def test_growth():
    seen = np.array([[[100, 20], [100, 20], [100, 20], [200, 72]]], float)
    assert rs.growth(seen, 2)[0] == pytest.approx(0.16 / 0.16)
    assert rs.growth(seen, 0)[0] == 0


def test_growth_is_neutral_for_a_label_at_every_share():
    left = [0, 9, 1, 0, 4, 2, 0]                       # the later descendants of seven predators, very unequal
    for k in range(1, 7):                              # every way to give k of them the label
        seen = [[[7, k]] * 3 + [[sum(left), sum(left[i] for i in who)]] for who in combinations(range(7), k)]
        assert rs.growth(np.array(seen, float), 2).mean() == pytest.approx(0, abs=1e-12)


def test_runs_without_a_growth():
    whole = [[100, 2], [100, 3], [90, 1], [80, 0]]
    def run(seen):
        return [rs.JUDGED, 0.02, 0, rs.seed_of(rs.JUDGED, 0.02, 0), seen, [[0] * 9] * 2, 0, 0.0]
    assert not rs.unreadable(run(whole))
    for seen in ([[-1, -1]] * 4, whole[:2] + [[-1, -1]] * 2, [[20, 0]] + whole[1:], [[1, 0]] + [[-1, -1]] * 3):
        assert rs.unreadable(run(seen))


@pytest.mark.parametrize("seen", ([[-1, -1]] * 4, [[100, 10], [-1, -1], [-1, -1], [-1, -1]]))
def test_a_whole_share_that_died_out_gives_invalid(monkeypatch, tmp_path, seen):
    job = (rs.JUDGED, 0.1, 0)
    monkeypatch.setattr(rs, "jobs_of", lambda: [job])
    monkeypatch.setattr(rs, "DATA", tmp_path)
    monkeypatch.setattr(rs, "start", lambda stage: "x")
    (tmp_path / "evolve.jsonl").write_text(json.dumps([*job, rs.seed_of(*job), seen, [[0] * 9] * 2, 0, 0.0]))
    rs.judge()
    assert json.loads((tmp_path / "judge.json").read_text())["verdict"] == "INVALID"


def test_outcome():
    e = 0.01
    assert rs.outcome(0.03, e) == "GROWS" and rs.outcome(-0.03, e) == "SHRINKS"
    assert rs.outcome(0.02, e) == "WITHIN THE MARGIN" and rs.outcome(0.02, 0.05) == "UNCLEAR"


def test_verdict():
    g, s, n, u = "GROWS", "SHRINKS", "WITHIN THE MARGIN", "UNCLEAR"
    assert rs.verdict_of([g] * 6) == "GROWS AT ALL TESTED SHARES"
    assert rs.verdict_of([s, n, s, s, n, s]) == "GROWS AT NO TESTED SHARE"
    assert rs.verdict_of([s, n, n, g, g, g]) == "GROWS AT THE HIGHER TESTED SHARES"
    assert rs.verdict_of([s] * 5 + [g]) == "GROWS AT THE HIGHER TESTED SHARES"
    assert rs.verdict_of([g, g, n, s, s, s]) == "GROWS AT THE LOWER TESTED SHARES"
    assert rs.verdict_of([s, g, g, s, s, s]) == "NO SIMPLE PATTERN"
    assert rs.verdict_of([g, s, s, s, s, g]) == "NO SIMPLE PATTERN"
    assert rs.verdict_of([g, g, u, g, g, g]) == "UNDECIDED"


def test_the_seeds_are_all_different():
    jobs = rs.jobs_of()
    assert len({rs.seed_of(*j) for j in jobs}) == len(jobs) == 78_000


def test_spoilt_runs_are_found(monkeypatch):
    monkeypatch.setattr(rs, "jobs_of", lambda: [(rs.JUDGED, 0.1, 0)])
    good = rs.one_run((rs.JUDGED, 0.1, 0), seed=78)
    good[3] = rs.seed_of(rs.JUDGED, 0.1, 0)
    rs.check_runs([good])
    for spoil in (lambda r: r.__setitem__(6, 1), lambda r: r.__setitem__(3, 1), lambda r: r[4][0].__setitem__(1, 7),
                  lambda r: r[5][1].__setitem__(1, r[5][1][1] + 1)):
        bad = [*good[:4], [list(x) for x in good[4]], [list(x) for x in good[5]], *good[6:]]
        spoil(bad)
        with pytest.raises(RuntimeError):
            rs.check_runs([bad])


def test_the_registered_hash():
    assert rs.REGISTERED.read_text().strip() == rs.experiment_hash()
