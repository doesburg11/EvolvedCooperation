"""Tests of rung 17g's registered verdict functions (run_refusal.py)."""

import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17g_refusal_cost import run_refusal as R


def _run(i, lasts, b=0.01, ext=False, due=0.0, unpaid=0.0):
    return dict(i=i, lasts=lasts, mean_b=b, extinct=ext, mv=[due, unpaid, due - unpaid, 0.0, 1.0, 1.0],
                first_fall=None if lasts else 1000)


def _S(l0, l1, b0=0.01, b1=0.05, ext1=0, unp=0.0):
    A0 = [_run(i, i < l0, b0) for i in range(100)]
    A1 = [_run(i, i < l1, b1 + 0.001 * (i % 7), ext=i < ext1, due=1.0, unpaid=unp) for i in range(100)]
    A05 = [_run(i, True, b0, due=1.0) for i in range(100)]
    return dict(A0=A0, A05=A05, A1=A1)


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
