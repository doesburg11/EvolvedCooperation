"""Tests of rung 17i's registered verdict functions (run_refusal.py)."""

import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17i_refusal_matched_drain import run_refusal as R


def _run(i, lasts, b=0.01, ext=False, due=0.0, unpaid=0.0, unpaid_after_fall=0.0):
    return dict(i=i, lasts=lasts, mean_b=b, extinct=ext, mv_pre=[due, unpaid],
                mv=[due + 1.0, unpaid + unpaid_after_fall, 0.0, 0.0, 1.0, 1.0], first_fall=None if lasts else 1000)


def _S(l0, l1, b0=0.01, b1=0.05, ext1=0, unp=0.0, lm=None, unp_after=0.0):
    A0 = [_run(i, i < l0, b0) for i in range(100)]
    A1 = [_run(i, i < l1, b1 + 0.001 * (i % 7), ext=i < ext1, due=1.0, unpaid=unp, unpaid_after_fall=unp_after)
          for i in range(100)]
    A05 = [_run(i, True, b0, due=1.0) for i in range(100)]
    Am = [_run(i, i < (l0 if lm is None else lm), b0, due=1.0) for i in range(100)]
    return dict(A0=A0, A05=A05, A1=A1, Am=Am)


def test_sign_test():
    assert R.sign_test_p(0, 0) == 1.0
    assert R.sign_test_p(5, 0) == pytest.approx(1 / 32)
    assert R.sign_test_p(44, 1) < 1e-11


def test_c1_supported_and_not():
    v = R.verdicts(_S(99, 60), True, False)
    assert v["C1"] == "supported" and v["gap"] == 39 and v["only_A0"] == 39 and v["only_A1"] == 0
    v = R.verdicts(_S(99, 85), True, False)
    assert v["C1"] == "not supported"                       # gap 14 < 20


def test_paired_bootstrap():
    lo, hi = R.boot_paired([0.2] * 50, [0.1] * 50)
    assert lo == pytest.approx(0.1) and hi == pytest.approx(0.1)


def test_c2():
    assert R.verdicts(_S(99, 60, b0=0.01, b1=0.2), True, False)["C2"] == "supported"
    assert R.verdicts(_S(99, 60, b0=0.2, b1=0.01), True, False)["C2"] == "not supported"


def test_invalid_and_incomplete():
    assert R.verdicts(_S(99, 60, ext1=6), True, False)["C1"] == "invalid"
    assert R.verdicts(_S(99, 60, unp=0.02), True, False)["C1"] == "invalid"
    assert R.verdicts(_S(99, 60, unp=0.005), True, False)["C1"] == "supported"
    assert R.verdicts(_S(99, 60), False, False)["C1"] == "incomplete, no verdict"
    assert R.verdicts(_S(99, 60), True, True)["C2"] == "incomplete, no verdict"


def test_c3():
    v = R.verdicts(_S(99, 60, lm=95), True, False)
    assert v["C3"] == "supported" and v["gap_Am_A1"] == 35 and v["only_Am"] == 35 and v["gap_A0_Am"] == 4
    assert R.verdicts(_S(99, 60, lm=70), True, False)["C3"] == "not supported"       # gap 10 < 20
    assert R.verdicts(_S(99, 60, lm=95, unp=0.02), True, False)["C3"] == "invalid"


def test_validity_counts_only_up_to_first_fall():
    """Unpaid charges after a run's first fall (here 0.5 of a unit per run) do not count against validity; they are
    reported in unpaid_whole_runs."""
    v = R.verdicts(_S(99, 60, unp=0.005, unp_after=0.5), True, False)
    assert v["C1"] == "supported" and v["unpaid"]["A1"] == pytest.approx(0.005)
    assert v["unpaid_whole_runs"]["A1"] > 0.1


def test_pre_fall():
    import numpy as np
    run = dict(mvc=np.array([[100, 1.0, 0.0], [200, 2.0, 0.1], [300, 3.0, 0.5]]))
    assert R.pre_fall(run, dict(first_fall=250, last_state=300)) == [2.0, 0.1]
    assert R.pre_fall(run, dict(first_fall=None, last_state=300)) == [3.0, 0.5]
    assert R.pre_fall(run, dict(first_fall=50, last_state=300)) == [0.0, 0.0]


def test_am_alone_can_make_the_test_invalid():
    S = _S(99, 60, lm=95)
    for r in S["Am"]:
        r["mv_pre"] = [1.0, 0.02]
    assert R.verdicts(S, True, False)["C3"] == "invalid"


def test_pre_fall_ignores_rows_after_extinction():
    """p2_summary's last_state is at most the extinction state, so rows recorded after it are not used."""
    import numpy as np
    run = dict(mvc=np.array([[100, 1.0, 0.0], [200, 2.0, 0.1], [300, 3.0, 0.9]]))
    assert R.pre_fall(run, dict(first_fall=None, last_state=250)) == [2.0, 0.1]


def test_checkpoint_round_trip_and_real_summary(tmp_path, monkeypatch):
    """save_run/load_run keep mv and mvc; summarise on a real run gives pre_fall equal to the totals when it did not
    fall."""
    import numpy as np
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as RD
    monkeypatch.setattr(R, "RAW", tmp_path)
    run = R.RR.continuation(RD._p2_start(0)["state"], R.P2_STATES)
    run["mv"] = np.zeros(R.MM.NMV)
    run["mvc"] = np.zeros((0, 3))
    run = R.RR.run_block("T", 6000, run, 1.0, block=1000, states=R.P2_STATES, rmode=1)
    R.save_run("Am", 0, run)
    back = R.load_run("Am", 0, must_exist=True)
    np.testing.assert_array_equal(back["mvc"], run["mvc"])
    np.testing.assert_array_equal(back["mv"], run["mv"])
    s = R.summarise(back, 1000)
    assert s["first_fall"] is None and s["last_state"] == 1000
    assert s["mv_pre"] == pytest.approx([run["mv"][0], run["mv"][1]])
