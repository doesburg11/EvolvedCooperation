"""The amended verdict stage (judge_amended.py): one margin wider, counts to the last digit, everything else the
registered stage."""

import json

import pytest

from ecological_models.camp_fire_crowding_check import judge_amended as ja
from ecological_models.camp_fire_crowding_check import run_crowding as cr
from ecological_models.camp_fire_crowding_check.tests.test_crowding import on_file, with_state_sum, with_sum
from ecological_models.camp_fire_crowding_check.world import CAMP_SUMS, SUMS

STOPPED = "a run's tallies do not agree"
NOT_FIXED = "the amended stage or the runs on file are not the ones fixed beforehand"
MISSES = {"slopes": {(cr.WARM, 1.0): (3, dict(food=-0.001))}}      # made-up runs on which test C does not hold


def off(ev, name, by, arm=cr.FAR, s=13):
    """The same runs, but in one run the sum `name` of the tally per camp differs from the other tally by the share
    `by` of the sum (the difference that adding up in another order leaves, or a larger one)."""
    out = []
    for r in ev:
        if (r["arm"], r["s"], r["start"]) == (arm, s, 1.0):
            value = r["camp sums"]["rare"]["colder"][CAMP_SUMS.index(name)]
            whole = r["sums"]["rare"][SUMS.index(name)]
            r = {**r, "camp sums": with_sum(r, "rare", "colder", name, value + by * whole)}
        out.append(r)
    return out


def put(folder, ev, fixed=True):
    """Made-up runs on file, as the evolve stage leaves them; and the amended stage and these runs fixed."""
    (folder / "evolve.jsonl").write_text("".join(json.dumps(cr.strict(r), allow_nan=False) + "\n" for r in ev))
    (folder / "evolve.json").write_text(json.dumps({"hash": cr.experiment_hash(), "cpu hours": 0.0}))
    if fixed:
        (folder / "amended_hash.txt").write_text(ja.amended_hash())


@pytest.fixture
def folder(tmp_path, monkeypatch):
    registered = tmp_path / "registered_hash.txt"
    registered.write_text(cr.experiment_hash())
    monkeypatch.setattr(cr, "DATA", tmp_path)
    monkeypatch.setattr(cr, "REGISTERED", registered)
    monkeypatch.setattr(ja, "AMENDED", tmp_path / "amended_hash.txt")
    return tmp_path


def registered_stage_stops(folder):
    with pytest.raises(RuntimeError, match=STOPPED):
        cr.judge()
    assert (folder / "judge.started").exists() and not (folder / "judge.json").exists()


def test_the_margins():
    assert (ja.REGISTERED_MARGIN, ja.MARGIN) == (1e-9, 1e-7)
    big = 2.9e8
    assert cr.close(big, big * (1 + 0.9e-9)) and not cr.close(big, big * (1 + 1.12e-9))       # as registered
    assert ja.close(big, big * (1 + 1.12e-9)) and ja.close(big, big * (1 + 0.9e-7))
    assert not ja.close(big, big * (1 + 1.2e-7)) and not ja.close(big * (1 + 1.2e-7), big)
    assert ja.close(0.5, 0.5 + 0.9e-7) and not ja.close(0.5, 0.5 + 1.2e-7)         # below 1: the margin is that of 1
    assert ja.close(0.0, 0.0) and not ja.close(float("nan"), 1.0) and not ja.close(1.0, float("inf"))
    # above what rounding can do: adding n numbers of one sign one by one is off by at most g = n u / (1 - n u) of
    # their sum (u = 2^-53); a run has at most 144 camps x 14 places x 200,000 steps predator-steps; two tallies,
    # and the difference is set against the larger of the two sums as found
    g = 144 * 14 * 200_000 * 2.0 ** -53
    g = g / (1 - g)
    assert 8.9e-8 < 2 * g / (1 - g) < ja.MARGIN


def test_counts_must_be_the_same_to_the_last_digit(monkeypatch):
    assert ja.COUNTS == ("steps", "food", "members", "births", "deaths")
    assert set(ja.COUNTS) < set(cr.SAME) and set(cr.SAME) - set(ja.COUNTS) == {"fuel", "hunt", "saved"}
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (cr.WARM, 5, 0.0))
    rare = dict(zip(SUMS, r["sums"]["rare"]))
    monkeypatch.setattr(cr, "close", ja.close)
    assert ja.tallies_agree(r) and rare["steps"] >= 1e6
    for name in ja.COUNTS:
        value = r["camp sums"]["rare"]["colder"][CAMP_SUMS.index(name)]
        for by in (0.25, -0.25, 1.0, 1e-6):    # a quarter of a count: within the wider margin where the sum is large
            there = {**r, "camp sums": with_sum(r, "rare", "colder", name, value + by)}
            assert not ja.tallies_agree(there), (name, by)
            assert ja.REGISTERED_TALLIES(there) == ja.close(rare[name], rare[name] + by), (name, by)
        assert ja.REGISTERED_TALLIES({**r, "camp sums": with_sum(r, "rare", "colder", name, value + 1e-6)})
        here = {**r, "sums": with_state_sum(r, "rare", name, rare[name] + 1)}
        assert not ja.tallies_agree(here), name
    for name in ("fuel", "hunt", "saved"):     # sums that rounding can move: the wider margin, and no more
        value = r["camp sums"]["rare"]["colder"][CAMP_SUMS.index(name)]
        assert ja.tallies_agree({**r, "camp sums": with_sum(r, "rare", "colder", name, value + 0.9e-7 * rare[name])})
        assert not ja.tallies_agree({**r, "camp sums": with_sum(r, "rare", "colder", name, value + 2e-7 * rare[name])})


@pytest.mark.parametrize("settings, verdict", (({}, "PASSED"), (MISSES, "NOT PASSED")))
def test_the_amended_stage_gives_the_verdict_the_registered_stage_gives_without_the_rounding(
        folder, tmp_path_factory, monkeypatch, settings, verdict):
    clean = tmp_path_factory.mktemp("clean")
    monkeypatch.setattr(cr, "DATA", clean)
    put(clean, on_file(**settings), fixed=False)
    cr.judge()                                                     # the registered stage, nothing off
    wanted = json.loads((clean / "judge.json").read_text())
    monkeypatch.setattr(cr, "DATA", folder)
    put(folder, off(on_file(**settings), "fuel", 1.12e-9))
    registered_stage_stops(folder)
    ja.judge()
    found = json.loads((folder / "judge_amended.json").read_text())
    assert found["stage"] == "judge_amended" and found["hash"] == cr.experiment_hash()
    assert found["hash of the amended stage and the runs on file"] == ja.amended_hash()
    assert found["amendment"]["registered margin"] == 1e-9 and found["amendment"]["margin used"] == 1e-7
    assert found["verdict"] == wanted["verdict"] == verdict
    for key in ("tests", "tests outside the verdict", "cost", "fuel's cost in energy per step", "looking range",
                "chance of a random move", "cpu hours"):
        assert found[key] == wanted[key]
    assert set(found) == set(wanted) | {"amendment", "hash of the amended stage and the runs on file"}
    # the table too: every part of it, but the camps of the one arm whose tally per camp was moved
    assert set(found["table"]) == set(wanted["table"])
    for key in wanted["table"]:
        if key == "camps, runs pooled":
            for arm in cr.ARMS:
                assert (found["table"][key][arm] == wanted["table"][key][arm]) == (arm != cr.FAR)
        else:
            assert found["table"][key] == wanted["table"][key]
    assert not (folder / "judge.json").exists() and (folder / "judge_amended.started").exists()


@pytest.mark.parametrize("name", ("fuel", "saved", "hunt"))
def test_a_larger_difference_stops_the_amended_stage_too(folder, name):
    put(folder, off(on_file(), name, 2e-7))
    registered_stage_stops(folder)
    with pytest.raises(RuntimeError, match=STOPPED):
        ja.judge()
    assert not (folder / "judge_amended.json").exists()
    assert (folder / "judge_amended.started").exists()             # and the one amended run is used up


@pytest.mark.parametrize("name, by", (("steps", 1e-8), ("births", 1e-8), ("food", 0.9e-7), ("deaths", -1e-8)))
def test_a_count_that_is_off_within_the_wider_margin_stops_the_amended_stage(folder, name, by):
    put(folder, off(on_file(), name, by))
    registered_stage_stops(folder)
    with pytest.raises(RuntimeError, match=STOPPED):
        ja.judge()


def test_every_other_check_is_the_registered_one(folder, monkeypatch):
    ev = on_file()
    r = next(r for r in ev if (r["arm"], r["s"], r["start"]) == (cr.WARM, 5, 0.0))
    rare = dict(zip(SUMS, r["sums"]["rare"]))
    put(folder, [{**x, "camp sums": with_sum(r, "rare", "colder", "left", rare["moves"] - 1)} if x is r else x
                 for x in ev])
    registered_stage_stops(folder)
    with pytest.raises(RuntimeError, match=STOPPED):               # a move that is missing
        ja.judge()
    monkeypatch.setattr(cr, "close", ja.close)                     # the checks as the amended stage has them
    monkeypatch.setattr(cr, "tallies_agree", ja.tallies_agree)
    cr.check_runs(ev)
    for wrong in ({"camp sums": with_sum(r, "rare", "colder", "camp_members", rare["steps"] - 1)},
                  {"camp sums": with_sum(r, "rare", "colder", "camps", 1.0)},
                  {"sums": with_state_sum(r, "rare", "spread", -1.0)},
                  {"sums": with_state_sum(r, "rare", "food", float("nan"))},
                  {"sums": {k: v for k, v in r["sums"].items() if k != "common"}}):
        with pytest.raises(RuntimeError, match=STOPPED):
            cr.check_runs([{**x, **wrong} if x is r else x for x in ev])
    with pytest.raises(RuntimeError, match="not the registered ones"):
        cr.check_runs(ev[1:] + ev[-1:])
    with pytest.raises(RuntimeError, match="a camp grew beyond its places"):
        cr.check_runs([{**x, "largest camp ever": 15} if x is r else x for x in ev])


def test_the_amended_stage_starts_only_after_the_registered_stage_started_and_left_no_verdict_and_once(folder):
    put(folder, off(on_file(), "fuel", 1.12e-9))
    with pytest.raises(RuntimeError, match="the registered verdict stage was not started"):
        ja.judge()
    registered_stage_stops(folder)
    ja.judge()
    with pytest.raises(RuntimeError, match="the amended verdict stage was started before: one run only"):
        ja.judge()


def test_the_amended_stage_refuses_a_registered_verdict_and_other_code(folder):
    put(folder, on_file())
    cr.judge()                                                     # the registered stage gives its verdict
    with pytest.raises(RuntimeError, match="the registered verdict stage gave a verdict"):
        ja.judge()
    (folder / "judge.json").unlink()
    (folder / "evolve.json").write_text(json.dumps({"hash": "another", "cpu hours": 0.0}))
    with pytest.raises(RuntimeError, match="the code changed after evolve"):
        ja.judge()
    (folder / "registered_hash.txt").write_text("another")
    with pytest.raises(RuntimeError, match="the code is not the registered code"):
        ja.judge()
    assert not (folder / "judge_amended.started").exists()


def test_the_amended_stage_and_the_runs_must_be_the_ones_fixed_beforehand(folder):
    ev = off(on_file(), "fuel", 1.12e-9)
    put(folder, ev, fixed=False)
    registered_stage_stops(folder)
    with pytest.raises(RuntimeError, match=NOT_FIXED):             # nothing fixed
        ja.judge()
    (folder / "amended_hash.txt").write_text("another")
    with pytest.raises(RuntimeError, match=NOT_FIXED):
        ja.judge()
    (folder / "amended_hash.txt").write_text(ja.amended_hash())
    with (folder / "evolve.jsonl").open("a") as file:              # the runs on file changed afterwards
        file.write("\n")
    with pytest.raises(RuntimeError, match=NOT_FIXED):
        ja.judge()
    assert not (folder / "judge_amended.started").exists()
    put(folder, ev)
    ja.judge()
    assert json.loads((folder / "judge_amended.json").read_text())["verdict"] == "PASSED"


def test_runs_that_change_while_the_amended_stage_runs_give_no_verdict(folder, monkeypatch):
    put(folder, off(on_file(), "fuel", 1.12e-9))
    registered_stage_stops(folder)
    read = cr.rows_of

    def read_and_change(stage):
        rows = read(stage)
        with (folder / "evolve.jsonl").open("a") as file:          # changed after the start, after it was read
            file.write("\n")
        return rows

    monkeypatch.setattr(cr, "rows_of", read_and_change)
    with pytest.raises(RuntimeError, match="the amended stage or the runs on file changed while the stage ran"):
        ja.judge()
    assert (folder / "judge_amended.started").exists() and not (folder / "judge_amended.json").exists()


def test_the_hash_of_the_amended_stage_reads_this_file_and_the_runs(folder):
    put(folder, on_file())
    one = ja.amended_hash()
    (folder / "evolve.jsonl").write_text((folder / "evolve.jsonl").read_text() + " ")
    assert ja.amended_hash() != one and len(one) == 16


def test_the_amended_stage_on_file_is_the_one_fixed_beforehand():
    """The hash in amended_hash.txt is that of judge_amended.py and of the registered runs as they are on file."""
    if not (cr.DATA / "evolve.jsonl").exists():
        pytest.skip("no runs on file")
    assert ja.AMENDED.read_text().strip() == ja.amended_hash()
    assert cr.REGISTERED.read_text().strip() == cr.experiment_hash()


def test_the_registered_helpers_are_back_after_the_amended_stage(folder):
    before = cr.close, cr.tallies_agree, cr.start, cr.finish
    assert ja.REGISTERED_TALLIES is cr.tallies_agree
    put(folder, off(on_file(), "fuel", 2e-7))
    registered_stage_stops(folder)
    with pytest.raises(RuntimeError, match=STOPPED):
        ja.judge()
    assert (cr.close, cr.tallies_agree, cr.start, cr.finish) == before
