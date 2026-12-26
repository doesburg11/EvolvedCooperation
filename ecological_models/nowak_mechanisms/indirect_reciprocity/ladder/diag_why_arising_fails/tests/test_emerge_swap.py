"""emerge_swap.py: with pswap 0 the copied run_block reproduces rung 17c's stored T run (first 4,000 states, seed 2000)
and rung 17c's own run_block; with pswap 1 it runs and differs."""
from pathlib import Path

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES

E = ES.E
H = 4000


def _run(pswap, seed=2000):
    run = dict(state=None, next_block=0, extinct_at=-1, mean_g=np.full(H, np.nan, np.float32), n=[])
    ES.run_block("T", seed, run, pswap, states=H)
    return run


def test_identity_with_rung17c_run_block():
    a = _run(0.0)
    b = E.run_block("T", 2000, E.new_run(states=H), states=H)
    assert np.array_equal(a["mean_g"], b["mean_g"], equal_nan=True)


@pytest.mark.skipif(not (ES.RAW17C / "T_2000.npz").exists(), reason="rung 17c raw data not present")
def test_identity_with_stored_rung17c():
    ref = np.load(ES.RAW17C / "T_2000.npz")["mean_g"][:H]
    assert np.array_equal(_run(0.0)["mean_g"], ref, equal_nan=True)


def test_swap_runs_and_differs():
    a, b = _run(1.0), _run(0.0)
    assert a["extinct_at"] < 0 and not np.array_equal(a["mean_g"], b["mean_g"], equal_nan=True)


def test_summarise_g():
    g = np.zeros(5000, np.float32)
    g[2000:] = 1.0
    s = ES.summarise_g(g, -1)
    assert s["first_rise"] == 2500 and s["established"] == 2900 and s["high_at_end"]
    assert ES.summarise_g(g, 10)["first_rise"] is None


def test_arms():
    assert ES.PSWAP == {"S0": 0.0, "S0.05": 0.05, "S0.1": 0.1, "S0.25": 0.25, "S0.5": 0.5, "S0.75": 0.75, "S1": 1.0, "M1": 1.0, "S1c": 1.0}
    assert ES.MATCHED == {"M1"} and ES.kw(5, 1.0, True)["swapmatch"] is True and "swapmatch" not in ES.kw(5, 1.0)
