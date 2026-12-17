"""Tests of step 3 (PREREG3.md)."""

import numpy as np

from pair_bonding.gavrilets2012 import analyze, config as C, variants as V, variants_choice as VC


def test_settings_are_arm_e_with_added_copies_and_arm_b_is_the_run_of_step_2():
    _, _, _, e = VC.job(VC.ARM_E, 200)
    assert e["omega"] == 0.0 and e["mut_w"] == 0.10 and not e["group_competition"]
    b = VC.job(VC.ARM_B, 200)
    assert b in V.jobs() and {k for k in e if e[k] != b[3][k]} == {"omega"}


def test_judge_gives_step_1s_verdict_on_step_1s_runs():
    load = lambda arm: [analyze.load("main", arm, s, dict(C.MAIN_BASE, **C.MAIN_ARMS[arm]))
                        for s in C.MAIN_SEEDS]
    e, b = load(VC.ARM_E), load(VC.ARM_B)
    old = analyze.main_verdict()
    new = VC.judge(e, b)
    assert new["H_choice_met"] == old["H_choice_met"] is True
    assert new["n_f_low"] == old["arms"][VC.ARM_E]["n_f_low"]
    assert np.isclose(new["p_gap_to_B"], old["arms"][VC.ARM_E]["p_gap_to_B"])
    assert not VC.judge(b, b)["H_choice_met"]            # arm B against itself: f high, no gap


def fake_runs(f, p):
    return [dict(f=np.full(20, x), p=np.full(20, p), P=np.full(20, 0.5), p_rank=np.full((20, 8), p)) for x in f]


def test_edges_of_the_two_bars(monkeypatch):
    monkeypatch.setattr(analyze, "tail_means", lambda r: {k: r[k].mean(0) for k in r})
    b = fake_runs([0.9] * 10, 0.75)
    low = lambda n: [0.1] * n + [0.25] * (10 - n)                   # f of exactly 0.25 does not count
    assert VC.judge(fake_runs(low(8), 0.50), b)["H_choice_met"]
    seven = VC.judge(fake_runs(low(7), 0.50), b)
    assert seven["n_f_low"] == 7 and not seven["H_choice_met"]
    gap = lambda p_e: VC.judge(fake_runs(low(10), p_e), b)
    monkeypatch.setattr(analyze, "E_P_GAP", 0.25)                   # exact in binary, unlike 0.20
    assert gap(0.50)["p_gap_to_B"] == 0.25 and gap(0.50)["H_choice_met"]
    assert not gap(0.51)["H_choice_met"]


def test_bars_are_those_of_step_1():
    assert (analyze.MAIN_MIN_SEEDS, analyze.E_F_MAX, analyze.E_P_GAP) == (8, 0.25, 0.20)
