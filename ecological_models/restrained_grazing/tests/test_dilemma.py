"""Step 3 (PREREG_STEP3.md): Price split, replay with ids, bootstrap and verdict rules."""
import numpy as np

from ecological_models.restrained_grazing import dilemma as d
from ecological_models.restrained_grazing.model import Params, initial_state


def test_price_split_is_exact_and_excludes_gap_foragers():
    rng = np.random.default_rng(1)
    w = rng.integers(0, 4, 200)
    z = rng.integers(0, 2, 200)
    g = rng.integers(-1, 12, 200)
    b, wi, W, n = d.price_terms(w, z, g)
    m = g >= 0
    cov = np.mean((w[m] - w[m].mean()) * (z[m] - z[m].mean()))
    assert np.isclose(b + wi, cov)
    assert n == m.sum() and np.isclose(W, w[m].mean())


def test_price_split_pure_cases():
    # within-patch only: in each patch the over-grazer has more offspring, patch means equal
    w, z, g = np.array([2, 0, 2, 0]), np.array([1, 0, 1, 0]), np.array([0, 0, 1, 1])
    b, wi, _, _ = d.price_terms(w, z, g)
    assert b == 0 and wi > 0
    # between only: uniform patches, the restrained patch does better
    w, z, g = np.array([2, 2, 0, 0]), np.array([0, 0, 1, 1]), np.array([0, 0, 1, 1])
    b, wi, _, _ = d.price_terms(w, z, g)
    assert b < 0 and wi == 0


def test_price_window_replays_with_mutation_and_advances_state():
    prm = Params(w=4, g=5, mu=0.05)
    state = initial_state(prm, 11)
    r, s2 = d.price_window(prm, state, 300, 11)  # asserts the id replay equals the registered simulator
    assert r["n"] > 0 and len(s2[3]) > 0
    r2, _ = d.price_window(prm, s2, 300, 12)
    assert np.isfinite(r2["within"])


def test_boot_ci_resamples_units():
    m, lo, hi = d.boot_ci([[1.0, 1.0], [1.0], [1.0, 1.0, 1.0]])
    assert m == lo == hi == 1.0
    m, lo, hi = d.boot_ci([[0.0] * 50, [2.0] * 50])
    assert m == 1.0 and lo < 1.0 < hi


def _life(arm, diffs_by_b, self_by_b=None, cens=0, fcens=False):
    rows = []
    for b, diffs in enumerate(diffs_by_b):
        for k, x in enumerate(diffs):
            sd = (self_by_b or diffs_by_b)[b][k]
            rows.append({"arm": arm, "burnin": b, "alive": True, "trial": k, "n_mates": 2, "focal_births": 0,
                         "focal_censored": fcens and k == 0, "focal_births_cf": -sd, "focal_cf_censored": False,
                         "mates_births_mean": -x, "mates_censored": cens})
    return rows


def _price(arm, within, between, n=50, spread=0.01):
    return [{"arm": arm, "T": T, "seed": s, "windows": 5, "between": between + spread * ((s % 3) - 1),
             "within": within + spread * ((s % 3) - 1), "end_n": 100, "end_u_share": 0.0}
            for T in d.P_WINDOWS for s in range(n)]


def _vary(x):
    return [[x - 0.05 + 0.4 * (b % 2 - 0.5), x + 0.05] for b in range(40)]


def _world(px_within, cd, lr, neutral_ok=True, ld=None, spread=0.01, fcens=False):
    pr, lf = [], []
    ld = cd if ld is None else ld
    for pl in ("near", "rand"):
        pr += _price(f"PX_P_{pl}", px_within, -0.2, spread=spread)
        pr += _price(f"PX_N_{pl}", 0.0 if neutral_ok else 0.3, 0.0)
        pr += _price(f"PX_W_{pl}", 0.1, 0.1)
        pr += _price(f"PE_P_{pl}", 0.0, 0.0, 20)
        lf += _life(f"L_D_P_{pl}", _vary(ld), _vary(cd), fcens=fcens)
        lf += _life(f"L_D_N_{pl}", [[-0.05, 0.05]] * 40)
        lf += _life(f"L_D_W_{pl}", [[1.0, 1.1]] * 40)
        lf += _life(f"L_R_P_{pl}", [[lr - 0.05, lr + 0.05]] * 40)
        lf += _life(f"L_R_N_{pl}", [[-0.05, 0.05]] * 40)
    return d.judge3(pr, lf)


def test_judge_verdicts():
    v = _world(0.1, 0.3, 0.5)["verdicts"]["near"]
    assert v["dilemma"] == "DILEMMA" and v["P2"] and v["CR_restraint_pays_rare_individual"]
    assert _world(-0.1, -0.3, 0.5)["verdicts"]["rand"]["dilemma"] == "NO_DILEMMA"
    assert _world(0.1, -0.3, 0.5)["verdicts"]["near"]["dilemma"] == "SHORT_RUN_TEMPTATION"
    assert _world(-0.1, 0.3, 0.5)["verdicts"]["near"]["dilemma"] == "UNRESOLVED"
    assert _world(0.1, 0.0, 0.5)["verdicts"]["near"]["dilemma"] == "UNRESOLVED"
    # within-patch interval spanning zero is not evidence of no dilemma
    v = _world(0.0, -0.3, 0.5, spread=0.2)["verdicts"]["near"]
    assert not v["P1"] and not v["P0"] and v["dilemma"] == "UNRESOLVED"
    # the verdict uses the counterfactual (self) difference, not the patch-mate difference
    v = _world(0.1, -0.3, 0.5, ld=0.3)["verdicts"]["near"]
    assert v["L1"] and v["C0"] and v["dilemma"] == "SHORT_RUN_TEMPTATION"
    assert _world(0.1, 0.3, 0.5, neutral_ok=False)["verdicts"]["near"]["dilemma"] == "INVALID"


def test_judge_focal_censoring_checked_separately():
    assert _world(0.1, 0.3, 0.5)["validity"]["V3_near"]
    # 1 of 2 focals per burn-in censored (50%), mates never: pooled share would be small, focal share is not
    assert not _world(0.1, 0.3, 0.5, fcens=True)["validity"]["V3_near"]


def test_lifetime_neutral_switch_changes_nothing():
    # a label-only switch leaves the dynamics identical, so the counterfactual difference is exactly 0
    rows = d.lifetime_burnin(("L_D_N_near", 0))
    assert rows and all(r["alive"] for r in rows)
    assert all(r["focal_births"] == r["focal_births_cf"] for r in rows)
    assert any(r["focal_births"] > 0 for r in rows)
