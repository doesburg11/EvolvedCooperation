import csv
import math
from pathlib import Path

import numpy as np
import pytest

from ecological_models.restrained_grazing.model import (
    RESTRAINED,
    UNRESTRAINED,
    Params,
    burn_in,
    initial_state,
    lineage_trial,
    run_state,
    simulate,
    window_d_share,
)
from ecological_models.restrained_grazing.run import (
    MAINT_ARMS,
    N_BURNIN,
    S2_SEEDS,
    STARTS,
    TRIAL_ARMS,
    burnin_seed,
    cell_index,
    judge2,
    keeps_down,
    maint_params,
    maint_seed,
    s2_tasks,
    seed_of,
    takeover,
    trial_params,
)

DATA = Path(__file__).resolve().parents[1] / "data" / "step1" / "runs.csv"


# --- model ---------------------------------------------------------------------------------

def test_mu_zero_replays_step1_exactly():
    rows = [r for r in csv.DictReader(open(DATA)) if r["arm"] == "T2" and r["w"] == "4" and r["g"] == "5"]
    for r in rows[:3]:
        out = simulate(Params(w=4, g=5, mu=0.0), seed_of("T2", cell_index(4, 5), int(r["seed"])))
        assert out["births"] == int(r["births"]) and out["deaths"] == int(r["deaths"])
        assert out["nR_end"] == int(r["nR_end"]) and out["nU_end"] == int(r["nU_end"])


def _birth_child_type(mu, typ, seed):
    L = 23
    has_plant = np.ones(L * L, dtype=np.bool_)
    S0 = np.full(L * L, 10.0)
    *_, pos, E, ty = run_state(Params(w=1, g=0, mu=mu), L, has_plant, S0, np.array([100], np.int64),
                               np.array([99.0]), np.array([typ], np.int64), seed, 1)
    assert len(ty) == 2
    return int(ty[1])


def test_mutation_flips_type_at_rate_mu():
    assert all(_birth_child_type(1.0, RESTRAINED, s) == UNRESTRAINED for s in range(10))
    assert all(_birth_child_type(1.0, UNRESTRAINED, s) == RESTRAINED for s in range(10))
    assert all(_birth_child_type(0.0, UNRESTRAINED, s) == UNRESTRAINED for s in range(10))
    flips = sum(_birth_child_type(0.3, RESTRAINED, s) == UNRESTRAINED for s in range(2000))
    assert 0.26 < flips / 2000 < 0.34


def test_window_d_share():
    c = np.zeros((10, 2), np.int64)
    c[:, 0] = 3
    c[:, 1] = 1
    c[5:, 1] = 3
    c[9] = 0  # extinct step is skipped
    assert window_d_share(c, 0, 5) == pytest.approx(0.25)
    assert window_d_share(c, 5, 10) == pytest.approx(0.5)
    assert math.isnan(window_d_share(np.zeros((4, 2), np.int64), 0, 4))


def test_early_stop_when_watched_type_absent():
    prm = Params(w=4, g=5, n_restrained=40, n_unrestrained=0)
    L, hp, S0, pos0, E0, typ0 = initial_state(prm, 1)
    counts, *_ = run_state(prm, L, hp, S0, pos0, E0, typ0, 1, 500, watch=UNRESTRAINED)
    assert counts.shape[0] == 1
    counts, *_ = run_state(prm, L, hp, S0, pos0, E0, typ0, 1, 500)
    assert counts.shape[0] == 500


def test_burn_in_and_lineage_trial():
    prm = Params(w=4, g=5)
    state = burn_in(prm, 3, RESTRAINED, 2000)
    assert state is not None and (state[5] == RESTRAINED).all()
    outcomes = set()
    for k in range(20):
        t = lineage_trial(prm, state, 100 + k, 5000)
        assert t["outcome"] in ("fixed", "lost", "unresolved", "extinct") and 1 <= t["steps"] <= 5000
        assert t["resident_n"] == len(state[3])
        outcomes.add(t["outcome"])
    assert "lost" in outcomes
    # the trial does not change the burn-in state
    again = lineage_trial(prm, state, 100, 5000)
    assert again == lineage_trial(prm, state, 100, 5000)


def test_burn_in_extinct_returns_none():
    assert burn_in(Params(w=4, g=5, metabolic=500.0), 1, RESTRAINED, 50) is None


# --- per-run classes -----------------------------------------------------------------------

def m(d=0.1, extinct=False, pop=100, end=100, d_end=None):
    return {"extinct": extinct, "d_long": d, "d_end": d if d_end is None else d_end, "pop_long": pop,
            "R_end": end, "U_end": 0, "births_per_step": 0.4}


def test_keeps_down_and_takeover():
    assert keeps_down(m(0.25)) and not keeps_down(m(0.26)) and not keeps_down(m(0.1, d_end=0.3))
    assert not keeps_down(m(0.1, pop=39)) and not keeps_down(m(0.1, end=19)) and not keeps_down(m(extinct=True))
    assert takeover(m(0.75)) and not takeover(m(0.74)) and not takeover(m(0.9, d_end=0.7))
    assert not takeover(m(0.9, extinct=True))


# --- verdicts ------------------------------------------------------------------------------

def _trial_rows(arm, fixed, n_burn=40, per=50, resident=100, unresolved=0, dead_burnins=0):
    rows = []
    live = n_burn - dead_burnins
    for b in range(n_burn):
        if b < dead_burnins:
            rows.append({"kind": "trial", "arm": arm, "burnin": b, "burnin_alive": False, "trials": []})
            continue
        j = b - dead_burnins  # spread fixed and unresolved trials evenly over burn-ins
        nf = fixed // live + (j < fixed % live)
        nu = unresolved // live + (j < unresolved % live)
        ts = []
        for q in range(per):
            oc = "fixed" if q < nf else ("unresolved" if q < nf + nu else "lost")
            ts.append({"outcome": oc, "steps": 10, "reached_half": oc == "fixed", "resident_n": resident})
        rows.append({"kind": "trial", "arm": arm, "burnin": b, "burnin_alive": True, "resident_n": resident,
                     "trials": ts})
    return rows


def _batch(rho=None, maint=None, **kw):
    rho = {**{"D_P": 0, "D_N": 20, "D_W": 80, "D_NW": 20, "R_P": 60, "R_N": 20}, **(rho or {})}
    maint = {**{"M_P_common": 20, "M_W_common": 20, "M_P_rare": 20}, **(maint or {})}
    out = []
    for pl in ("near", "rand"):
        for k, f in rho.items():
            out += _trial_rows(f"{k}_{pl}", f, **kw.get(k, {}))
        for s in range(20):
            out.append({"kind": "maint", "arm": f"M_P_{pl}", "start": "common", "seed": s,
                        **m(0.1 if s < maint["M_P_common"] else 0.5)})
            out.append({"kind": "maint", "arm": f"M_P_{pl}", "start": "rare", "seed": s,
                        **m(0.1 if s < maint["M_P_rare"] else 0.5)})
            out.append({"kind": "maint", "arm": f"M_W_{pl}", "start": "common", "seed": s,
                        **m(0.9 if s < maint["M_W_common"] else 0.5)})
    return out


def test_judge2_all_met():
    v = judge2(_batch())
    for pl in ("near", "rand"):
        assert v["verdicts"][pl]["level2"] == "MET" and v["verdicts"][pl]["level1"] == "MET", v["verdicts"][pl]


def test_judge2_fails_each_component():
    assert judge2(_batch(rho={"D_P": 20}))["verdicts"]["near"]["level2"] == "NOT MET"  # I2: not below neutral
    assert judge2(_batch(maint={"M_P_common": 14}))["verdicts"]["near"]["level2"] == "NOT MET"  # M2
    assert judge2(_batch(rho={"D_W": 20}))["verdicts"]["near"]["level2"] == "NOT MET"  # C: no takeover advantage
    assert judge2(_batch(maint={"M_W_common": 14}))["verdicts"]["near"]["level2"] == "NOT MET"  # C takeover runs
    assert judge2(_batch(rho={"R_P": 20}))["verdicts"]["near"]["level1"] == "NOT MET"  # I1a
    v = judge2(_batch(rho={"R_P": 25, "D_P": 25, "R_N": 5}))
    assert v["verdicts"]["near"]["level1"] == "NOT MET"  # I1b: not above rho_D
    assert judge2(_batch(maint={"M_P_rare": 14}))["verdicts"]["near"]["level1"] == "NOT MET"  # M1 persistence
    v = judge2(_batch(rho={"R_P": 19, "R_N": 6, "D_N": 20}))  # rho_R 0.0095 < 1/N = 0.01, neutral valid
    assert v["verdicts"]["near"]["level1"] == "NOT MET" and not v["verdicts"]["near"]["I1a_above_1_over_N"]


def test_permutation_respects_burnin_clustering():
    from ecological_models.restrained_grazing.run import perm_greater
    # 20 fixed trials all from one burn-in vs 0: pooled Fisher would be tiny, cluster permutation is not
    a = (np.array([20.0] + [0.0] * 39), np.full(40, 50.0))
    b = (np.zeros(40), np.full(40, 50.0))
    assert perm_greater(a, b) > 0.01
    spread = (np.array([1.0] * 20 + [0.0] * 20), np.full(40, 50.0))
    assert perm_greater(spread, b) < 0.01


def test_judge2_validity():
    v = judge2(_batch(D_P={"dead_burnins": 11}))  # V1: fewer than 30 burn-ins alive
    assert v["verdicts"]["near"]["level2"] == "INVALID"
    v = judge2(_batch(rho={"D_N": 1}))  # V2: neutral rho 0.0005 < 0.25/100
    assert v["verdicts"]["near"]["level2"] == "INVALID"
    v = judge2(_batch(D_N={"unresolved": 101}))  # V1: more than 5% unresolved
    assert v["verdicts"]["near"]["level2"] == "INVALID"


def test_s2_tasks_layout():
    ts = s2_tasks()
    assert len(ts) == len(TRIAL_ARMS) * N_BURNIN + len(MAINT_ARMS) * len(STARTS) * S2_SEEDS
    seeds = {burnin_seed(a, b) for a in TRIAL_ARMS for b in range(N_BURNIN)}
    assert len(seeds) == len(TRIAL_ARMS) * N_BURNIN
    ms = {maint_seed(a, st, s) for a in MAINT_ARMS for st in STARTS for s in range(S2_SEEDS)}
    assert len(ms) == len(MAINT_ARMS) * 2 * S2_SEEDS and not (ms & seeds)
    assert trial_params("D_N_near").rate_unrestrained == 0.5 and trial_params("R_N_rand").rate_restrained == 0.99
    assert trial_params("D_W_rand").w == 8 and trial_params("D_W_rand").random_placement
    assert maint_params("M_U").w == 1 and maint_params("M_P_near_mu05").mu == 0.05
    assert STARTS["common"] == (36, 4) and STARTS["rare"] == (4, 36)
