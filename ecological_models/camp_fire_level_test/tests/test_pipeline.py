"""The stages in their order, on a tiny scale and in temporary folders, and the rules that order them."""

import json

import numpy as np
import pytest

from ecological_models.camp_fire_level_test import analysis, level, run_level as r


def test_the_two_halves_split_every_combination_in_two():
    a, b = r.plan()
    assert r.plan() == (a, b) and not set(a) & set(b)
    assert sorted(a + b) == sorted((c, f) for c, combo in enumerate(r.COMBOS) for f in range(0, combo[3], r.PER_JOB))
    for c, combo in enumerate(r.COMBOS):
        assert sum(j[0] == c for j in a) == combo[3] // r.PER_JOB // 2 == sum(j[0] == c for j in b)


def test_trial_seeds_do_not_overlap():
    spans = [(10_000_000 + 1_000_000 * c, 10_000_000 + 1_000_000 * c + combo[3]) for c, combo in enumerate(r.COMBOS)]
    spans += [(5_000_000 + 1_000_000 * i, 5_000_000 + 1_000_000 * i + r.CALIBRATION_TRIALS) for i in range(len(level.RESIDENTS))]
    spans.sort()
    assert all(end <= begin for (_, end), (begin, _) in zip(spans, spans[1:]))


def test_order_of_the_verdicts():
    passed = {"a": "pass", "b": "pass"}
    assert r.decide(passed, [], False) == "passed"
    assert r.decide({**passed, "c": "fail"}, [], False) == "failed"
    assert r.decide({**passed, "c": "inconclusive"}, [], False) == "inconclusive"
    assert r.decide({"a": "fail", "c": "inconclusive"}, [], False) == "failed"
    assert r.decide(passed, [], True) == "failed (stopped for futility)"
    assert r.decide({"a": "fail"}, ["own: more than 1% of trials censored"], True).startswith("inconclusive: own")


def test_tally_counts_and_judges_the_fourth_mark():
    m = len(level.MARKS)
    trials = [[r.LOST, 10] + [0] * m + [0] * m, [r.FIXED_1, 900] + [5] * m + [0] * m, [r.FIXED_2, 800] + [0] * m + [3, 3, 3, 2, 1],
              [r.RUNNING, 99] + [1] * m + [1] * m, [r.EXTINCT, 5] + [0] * m + [0] * m]
    jobs = [{"first": 0, "trials": trials[:2], "cpu": 1800.0}, {"first": 2, "trials": trials[2:], "cpu": 1800.0}]
    t, values = r.tally(jobs, seed=0)
    assert (t["trials"], t["both lost"], t["tagged fixed"], t["marker fixed"], t["censored"], t["died out"]) == (5, 1, 1, 1, 1, 1)
    assert t["unresolved"] == 2 and t["cpu hours"] == 1 and t["R"] == pytest.approx(6 / 3) and t["R at the marks"][4] == pytest.approx(6 / 2)
    assert len(values) == analysis.RESAMPLES and t["lower"] <= t["R"] <= t["upper"]
    again, same = r.tally(jobs[::-1], seed=0)                        # the order in which jobs came back does not matter
    assert np.array_equal(values, same, equal_nan=True) and again == t


@pytest.fixture
def small(tmp_path, monkeypatch):
    monkeypatch.setattr(r, "DATA", tmp_path / "data")
    monkeypatch.setattr(r, "RAW", tmp_path / "raw")
    (tmp_path / "data").mkdir()
    monkeypatch.setattr(r, "WORKERS", 4)
    monkeypatch.setattr(r, "PER_JOB", 20)
    monkeypatch.setattr(r, "CALIBRATION_TRIALS", 400)
    monkeypatch.setattr(r, "COMBOS", tuple((k, a, f, 80 if a == "own" else 40) for k, a, f, _ in r.COMBOS))
    monkeypatch.setattr(r, "LONG_STEPS", 30_000)
    monkeypatch.setattr(r, "LONG_RUNS", 2)
    monkeypatch.setattr(r, "NEED", 2)
    monkeypatch.setattr(r, "DILEMMA_STEPS", 7_000)
    monkeypatch.setattr(r, "MIXED_RUNS", 3)
    monkeypatch.setattr(r, "GROUP_RUNS", 2)
    monkeypatch.setattr(r, "SPOILED", 1.0)
    monkeypatch.setattr(level, "BURN_INS", 2)
    monkeypatch.setattr(level, "BURN_STEPS", {"helping": 10_000, "following": 10_000, "staying": 5_000})
    monkeypatch.setattr(analysis, "FLOOR", 0.0)                      # too short for helping to rise: the gate must not stop the dry run
    monkeypatch.setattr(analysis, "RISEN_BY", 20_000)
    monkeypatch.setattr(analysis, "WINDOW", 10_000)
    monkeypatch.setattr(analysis, "LAST", 10_000)
    monkeypatch.setattr(analysis, "RESAMPLES", 400)
    r._saved.clear()
    yield tmp_path
    r._saved.clear()


def test_stages_run_in_order_and_only_once(small):
    with pytest.raises(RuntimeError, match="residents must run before calibration"):
        r.calibration()
    r.residents()
    made = json.loads((small / "data" / "residents.json").read_text())
    assert len(made["residents"]) == 6 and made["gate"] and len(list((small / "raw" / "residents").glob("*.npz"))) == 8
    for m in made["residents"]:                                      # helping residents all bring their population's mean fuel
        n, state = level.load(small / "raw" / "residents" / f"{m['kind']}_{m['number']}.npz")
        fuel = state[2][:n]
        assert n == m["predators at the end"] and fuel.std() < 1e-12 and fuel[0] == pytest.approx(m["fuel at the end"])
        if m["kind"] == "helping":
            evolved = level.load(small / "raw" / "residents" / f"helping_as_evolved_{m['number']}.npz")[1]
            assert evolved[2][:n].std() > 0 and evolved[2][:n].mean() == pytest.approx(fuel[0])
            assert all(np.array_equal(a[:n], b[:n]) for a, b in zip(evolved[:2] + evolved[3:4], state[:2] + state[3:4]))
    with pytest.raises(RuntimeError, match="one run only"):
        r.residents()
    with pytest.raises(RuntimeError, match="calibration must run before trials_a"):
        r.trials_a()
    r.calibration()
    done = json.loads((small / "data" / "calibration.json").read_text())
    assert set(done["kinds"]) == set(level.RESIDENTS) and all(k["trials"] == 400 for k in done["kinds"].values())
    path = small / "data" / "calibration.json"                       # the tiny calibration decides nothing: let the stages go on
    path.write_text(json.dumps({**done, "ok": True}))
    r.trials_a()
    r.interim()
    check = json.loads((small / "data" / "interim.json").read_text())
    assert len(check["combinations"]) == 12 and all(c["trials"] == r.COMBOS[c["combo"]][3] // 2 for c in check["combinations"])
    assert not check["over budget"]
    r.trials_b()
    r.dilemma()
    r.long_runs()
    r.judge()
    verdict = json.loads((small / "data" / "verdict.json").read_text())
    assert verdict["label"] in ("level 1", "level 2", "level 3", "no level") and verdict["dilemma"] in ("yes", "not shown")
    assert set(verdict["lasts"]) == {level.NEVER, level.HALF} and set(verdict["arises"]) == set(r.STARTS) == set(verdict["long run"])
    for invader in (level.NEVER, level.HALF):
        assert sum(key.startswith("c2") for key in verdict["lasts"][invader]["criteria"]) == 2
    for start in r.STARTS:
        assert all(len(runs) == 2 for runs in verdict["long run"][start]["runs"].values())
    for t in verdict["combinations"]:
        stopped = t["combo"] in check["stopped for futility"]
        assert t["trials"] == (t["planned"] // 2 if stopped else t["planned"]) and t["stopped for futility"] == stopped
    hashes = {json.loads(p.read_text())["hash"] for p in (small / "data").glob("*.json") if p.name != "verdict.json"}
    assert hashes == {r.experiment_hash()}


def test_a_stage_that_was_interrupted_does_not_start_again(small):
    (small / "raw").mkdir()
    (small / "raw" / "residents.started").touch()
    with pytest.raises(RuntimeError, match="was started before and did not finish"):
        r.residents()


def test_a_failed_gate_stops_the_later_stages(small, monkeypatch):
    monkeypatch.setattr(analysis, "FLOOR", 2.0)                      # no population can keep that much fuel
    r.residents()
    assert not json.loads((small / "data" / "residents.json").read_text())["gate"]
    with pytest.raises(RuntimeError, match="stopped at the gate"):
        r.calibration()


def test_a_changed_hash_stops_the_next_stage(small, monkeypatch):
    r.residents()
    monkeypatch.setattr(r, "experiment_hash", lambda: "changed")
    with pytest.raises(RuntimeError, match="the code changed after residents"):
        r.calibration()


def test_spoiled_invader_trials_leave_arises_undecided():
    assert r.decide({"a": "pass", "b2": "inconclusive"}, [], False) == "inconclusive"
