"""emerge_swap.py: with pswap 0 the copied run_block reproduces rung 17c's stored T run (first 4,000 states, seed 2000)
and rung 17c's own run_block; with pswap 1 it runs and differs."""
from pathlib import Path

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import probe as P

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
    assert ES.PSWAP == {"S0": 0.0, "S0.05": 0.05, "S0.1": 0.1, "S0.25": 0.25, "S0.5": 0.5, "S0.75": 0.75, "S1": 1.0, "M1": 1.0, "S1c": 1.0,
                        "C0.25": 1.0, "C0.5": 1.0, "C1": 1.0, "C1X": 1.0, "E1": 1.0, "S1v": 1.0,
                        "E1X": 1.0, "E1v": 1.0, "S0r": 0.0, "E1r": 1.0, "P1": 1.0, "P0.25": 1.0, "I0.25": 1.0}
    assert ES.MATCHED == {"M1"} and ES.kw(5, 1.0, True)["swapmatch"] is True and "swapmatch" not in ES.kw(5, 1.0)


def test_copy_arms_defined():
    for a in ("C0.25", "C0.5", "C1", "C1X", "E1", "S1v"):
        assert ES.PSWAP[a] == 1.0
    assert ES.IMIT["E1"] == (1.0, False) and ES.IMIT["C1"] == (1.0, True) and ES.STAND["C1X"] == "X"
    k = ES.kw(10, 1.0, imit=(0.5, True))
    assert k["imit_p"] == 0.5 and k["imit_neutral"] is True and k["pswap"] == 1.0
    assert ES.kw(10, 1.0).get("imit_p", 0.0) == 0.0 and "imit_neutral" not in ES.kw(10, 1.0)


def test_copyx_arms_defined():
    assert ES.IMIT["E1X"] == ES.IMIT["E1v"] == ES.IMIT["E1"] and ES.STAND["E1X"] == "X" and "E1v" not in ES.STAND
    assert ES.RELATED == {"E1X", "E1v", "S0r"} and "S0r" not in ES.IMIT


def test_relatedness_is_read_only_and_runs_match():
    """Recording relatedness changes no outcome: the same short run with and without it is identical."""
    def go(rel):
        run = dict(state=None, next_block=0, extinct_at=-1, mean_g=np.full(H, np.nan, np.float32), n=[],
                   attempts=0, copies=0, ind_states=0)
        if rel:
            run["rel"] = {name: [0.0, 0.0, 0] for _, _, name in ES.PHASES}
        ES.run_block("T", 2001, run, 1.0, states=H, imit=(1.0, False))
        return run
    a, b = go(False), go(True)
    assert np.array_equal(a["mean_g"], b["mean_g"], equal_nan=True) and a["copies"] == b["copies"]
    assert sum(v[2] for v in b["rel"].values()) > 0


def test_record_rel_phases():
    W, H2 = ES.E.GRID
    G = np.array([0.0, 0.0, 1.0, 1.0])
    pos = np.array([0, 1, 5 * W, 5 * W + 1])
    rel = {name: [0.0, 0.0, 0] for _, _, name in ES.PHASES}
    ES.record_rel(rel, (0, 0, None, None, pos, None, None, G, None))
    assert rel["rising"][2] == 1 and rel["rising"][0] / rel["rising"][1] == 1.0


def test_copyx_reading_and_pooling():
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import analyse_copyx as AX
    assert AX.reading(5, 35).startswith("establishment was strongly reduced")
    assert AX.reading(6, 35).startswith("establishment persisted") and AX.reading(17, 35).startswith("establishment persisted")
    assert "E1X above E1" in AX.reading(40, 35) and "E1X below E1" in AX.reading(18, 35)
    rows = [dict(rel={"rare": [1.0, 2.0, 1]}), dict(rel={"rare": [1.0, 2.0, 1]})]
    assert AX.pooled(rows, "rare") == (0.5, 2) and AX.pooled([dict(rel={"rare": [0.0, 0.0, 0]})], "rare")[0] is None


def test_record_rel_centres_within_state():
    """Two states with different means: the pooled slope is within-state (1.0), not inflated by the mean shift."""
    W, _ = ES.E.GRID
    rel = {name: [0.0, 0.0, 0] for _, _, name in ES.PHASES}
    pos = np.array([0, 1, 5 * W, 5 * W + 1])
    ES.record_rel(rel, (0, 0, None, None, pos, None, None, np.array([0.0, 0.0, 0.2, 0.2]), None))
    ES.record_rel(rel, (0, 0, None, None, pos, None, None, np.array([0.2, 0.2, 0.4, 0.4]), None))
    assert rel["rare"][2] == 1 and rel["rising"][2] == 1          # means 0.1 and 0.3
    assert abs((rel["rare"][0] + rel["rising"][0]) / (rel["rare"][1] + rel["rising"][1]) - 1.0) < 1e-12
    ES.record_rel(rel, (0, 0, None, None, pos, None, None, np.full(4, 0.5), None))   # all equal: adds nothing
    assert rel["rising"][2] == 1


def test_pre_arms_defined():
    assert ES.IMIT["P1"] == (1.0, False, "pre") and ES.IMIT["P0.25"] == (0.25, False, "pre")
    assert ES.IMIT["I0.25"] == (0.25, False, "income") and ES.P_INCOME == P.P_INCOME == 0.25
    assert ES.IMIT["E1r"] == (1.0, False) and not set(ES.PRE_ARMS) & set(ES.STAND)
    assert ES.kw(10, 1.0, imit=ES.IMIT["P1"])["imit_sig"] == "pre" and "imit_sig" not in ES.kw(10, 1.0, imit=ES.IMIT["E1"])
    assert ES.E1R_SEEDS == tuple(range(2000, 2020)) and ES.PRE_ARMS == ("P0.25", "I0.25", "P1")


def test_rate_arms_and_choice():
    assert ES.rate_arm("E@0.43") == (0.43, False, "post") and ES.rate_arm("P@0.55") == (0.55, False, "pre")
    assert ES.rate_arm("E1") is None
    for bad in ("X@0.5", "E@0", "E@1.5"):
        with pytest.raises(ValueError):
            ES.rate_arm(bad)
    assert ES.choose_p((0.3, 0.5), (0.04, 0.06), 0.05) == 0.4
    assert ES.choose_p((0.4, 0.6), (0.1, 0.2), 0.15) == 0.5
    assert ES.choose_p((0.4, 0.6), (0.1, 0.2), 0.5) == 1.0 and ES.choose_p((0.4, 0.6), (0.1, 0.2), -1.0) == 0.05
    assert not set(ES.CAL_SEEDS) & set(ES.SEEDS)
    k = ES.kw(10, 1.0, imit=ES.rate_arm("P@0.55"))
    assert k["imit_p"] == 0.55 and k["imit_sig"] == "pre" and "imit_sig" not in ES.kw(10, 1.0, imit=ES.rate_arm("E@0.4"))


def test_rate_arm_job_short(monkeypatch):
    """A rate arm runs through job with p and signal recorded (short horizon)."""
    monkeypatch.setattr(ES, "HORIZON", 1200)
    r = ES.job(("P@0.5", 2200))
    assert r["imit_p"] == 0.5 and r["imit_sig"] == "pre" and r["pswap"] == 1.0 and r["standing"] == "T"
    assert 0 <= r["copies"] <= r["attempts"]
