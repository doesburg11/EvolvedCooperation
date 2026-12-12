"""Step 4 (PREREG_STEP4.md): tracked replay, lifetime measure, candidate rule and verdict rules."""
import json

import numpy as np
import pytest

from ecological_models.restrained_grazing import costly as c
from ecological_models.restrained_grazing.model import RESTRAINED, UNRESTRAINED, burn_in, run_state

S = (4, 4, 2.0, False)


@pytest.mark.parametrize("s", [(4, 4, 2.0, False), (6, 6, 1.0, True)])
def test_track_equals_registered_simulator_and_parents_add_up(s):
    prm = c.params(s)
    state = burn_in(prm, 5, RESTRAINED, 2_000)
    typ = state[5].copy()
    typ[0] = UNRESTRAINED
    counts, nb, death, parent = c.track(prm, state, typ, 9)
    ref = run_state(prm, state[0], state[1], state[2].copy(), state[3].copy(), state[4].copy(), typ, 9, len(counts))
    assert np.array_equal(counts, ref[0])
    n0 = len(typ)
    assert (parent[:n0] == -1).all() and len(nb) - n0 == ref[1].sum() == nb.sum()
    for i in range(n0):
        assert nb[i] == (parent == i).sum()
    assert (death[:n0] >= 0).all() and (death[parent < n0] >= 0).all()  # stopped only when all these were dead


def test_neutral_switch_is_identical():
    r = c.lifetime(c.params(S, (0.5, 0.5)), RESTRAINED, 4_100_000_100, 5)
    assert r["alive"] and all(t["sw_births"] == t["cf_births"] and t["sw_breeders"] == t["cf_breeders"]
                              and t["sw_mates"] == t["cf_mates"] for t in r["trials"])


def test_seeds_unique_and_in_range():
    a = [c.a_seed(s, k, b) for s in c.ALL for k in range(4) for b in range(c.A_BURNINS)]
    b = [c.b_seed(x, y, z) for x in range(3) for y in range(len(c.B_ARMS)) for z in range(c.B_T_BURNINS)]
    allv = sorted(a + b)
    assert min(np.diff(allv)) >= 1_000 > c.B_T_TRIALS and allv[-1] + 1_000 < 2**32


def _life(sd, rel, harm, n=20, trials=4, N=100, alive=True, cens=False, breeders=None):
    """sd = self difference, rel = focal minus mates, harm = change in mates' births."""
    rows = []
    for b in range(n):
        e = 0.05 * (1 if b % 2 else -1)
        t = {"mates": 3, "sw_births": 10 + sd + e, "cf_births": 10, "sw_mates": 10 + sd + e - rel - e,
             "sw_breeders": 5 + (sd if breeders is None else breeders) + e, "cf_breeders": 5,
             "sw_kids_cens": 0, "cf_kids_cens": 0, "sw_cens": cens, "cf_cens": False, "sw_mates_cens": 0, "cf_mates_cens": 0}
        t["cf_mates"] = t["sw_mates"] - harm - e
        t["sw_mates_breeders"], t["cf_mates_breeders"] = t["sw_mates"] - 5, t["cf_mates"] - 5
        rows.append({"alive": alive, "n": N, "trials": [t] * trials if alive else []})
    return rows


def _m(d, extinct=False, pop=100):
    return {"extinct": extinct, "d_long": float("nan") if extinct else d, "d_end": d, "pop_long": pop,
            "births_per_step": 1.0, "R_end": 50, "U_end": 50}


def _map(good, ctrl_d=0.99, sd=1.0, keep_d=0.01, ualive=True):
    out = []
    for s in c.SETTINGS:
        hit = s in good
        for res in (RESTRAINED, UNRESTRAINED):
            x = good[s] if hit else -1.0
            rows = _life(x if res == 0 else -1.0, 0.5 if x > 0 else -0.5, -0.5, alive=ualive or res == 0)
            out += [{"kind": "life", "setting": list(s), "x": res, "b": b, "r": r} for b, r in enumerate(rows)]
        for st in ("common", "rare"):
            out += [{"kind": "maint", "setting": list(s), "x": st, "b": b, "r": _m(keep_d)} for b in range(10)]
    for s in c.CONTROLS:
        out += [{"kind": "maint", "setting": list(s), "x": "common", "b": b, "r": _m(ctrl_d)} for b in range(10)]
    return json.loads(json.dumps(out))


def test_candidate_rule():
    g = {c.SETTINGS[i]: v for i, v in ((0, 0.3), (5, 1.0), (9, 0.6), (30, 0.8))}
    v = c.judge_map(_map(g))
    assert v["n_dilemma"] == v["n_candidates"] == 4
    assert [tuple(x) for x in v["candidates"]] == [c.SETTINGS[i] for i in (5, 30, 9)]  # largest cost first, max 3
    assert c.judge_map(_map(g, ctrl_d=0.1))["candidates"] == []  # control must show takeover
    assert c.judge_map(_map(g, keep_d=0.9))["candidates"] == []  # restraint must be kept
    assert c.judge_map(_map(g, ualive=False))["candidates"] == []  # over-grazers must live alone
    assert c.judge_map(_map({}))["n_dilemma"] == 0


def test_is_dilemma_needs_all_three():
    assert c.is_dilemma(c.life_summary(_life(1, 0.5, -0.5)))
    assert not c.is_dilemma(c.life_summary(_life(-1, 0.5, -0.5)))
    assert not c.is_dilemma(c.life_summary(_life(1, -0.5, -0.5)))
    assert not c.is_dilemma(c.life_summary(_life(1, 0.5, 0.5)))
    assert not c.is_dilemma(c.life_summary(_life(0.0, 0.5, -0.5)))  # spans 0


def _tr(rate, n=60, trials=100, N=100, oc="lost"):
    rows = []
    for b in range(n):
        f = int(round(rate * trials * (b + 1))) - int(round(rate * trials * b))
        rows.append({"burnin_alive": True, "resident_n": N,
                     "trials": [{"outcome": "fixed" if i < f else oc, "steps": 5, "reached_half": False}
                                for i in range(trials)]})
    return rows


def _confirm(k=1, **o):
    rows = {"L_D": _life(1, 0.5, -0.5, 40), "L_N": _life(0, 0, 0, 40), "L_R": _life(-1, -0.5, 0.5, 40),
            "D_P": _tr(0.0), "D_N": _tr(0.01), "D_W": _tr(0.9), "D_NW": _tr(0.01), "R_P": _tr(0.3), "R_N": _tr(0.01),
            "M_common": [_m(0.01)] * 20, "M_rare": [_m(0.01)] * 20, "M_W": [_m(0.99)] * 20}
    for r in rows["L_N"]:
        for t in r["trials"]:
            t["sw_births"] = t["cf_births"]
    rows.update(o)
    res = [{"cand": i, "arm": a, "b": b, "r": r} for i in range(k) for a, rs in rows.items() for b, r in enumerate(rs)]
    v = c.judge_confirm([list(S)] + [[5, 4, 2.0, False]] * (k - 1), json.loads(json.dumps(res)))
    return v["candidates"][c.name(S)], v


def test_confirm_verdicts():
    r, v = _confirm()
    assert r["dilemma"] == "YES" and r["level2"] == r["level1"] == "MET"
    assert v["level2_with_dilemma"] and v["level1_with_dilemma"]
    r, v = _confirm(L_D=_life(-1, 0.5, -0.5, 40))
    assert r["dilemma"] == "NO" and r["level2"] == "MET" and not v["level2_with_dilemma"]
    r, v = _confirm(L_R=_life(1, 0.5, 0.5, 40))  # restraint pays the rare restrainer: level 1 is the easy case
    assert v["level2_with_dilemma"] and not v["level1_with_dilemma"]
    r, v = _confirm(L_R=_life(-1, 0.5, 0.5, 40, alive=False))
    assert not r["over_grazers_viable_alone"] and not v["level2_with_dilemma"]
    r, _ = _confirm(D_P=_tr(0.05))
    assert r["level2"] == "NOT MET"
    r, _ = _confirm(M_common=[_m(0.01)] * 14 + [_m(0.9)] * 6)
    assert r["level2"] == "NOT MET" and r["level1"] == "MET"
    r, _ = _confirm(M_W=[_m(0.5)] * 20)
    assert r["level2"] == r["level1"] == "NOT MET"


def test_confirm_validity():
    assert _confirm(D_P=_tr(0.0, oc="extinct"))[0]["level2"] == "INVALID"
    assert _confirm(D_P=_tr(0.0, oc="unresolved"))[0]["level2"] == "INVALID"
    assert _confirm(D_N=_tr(0.2))[0]["level2"] == "INVALID"
    assert _confirm(L_D=_life(1, 0.5, -0.5, 40, cens=True))[0]["dilemma"] == "INVALID"
    assert _confirm(M_W=[_m(0.99)] * 14 + [_m(0.9, extinct=True)] * 6)[0]["level2"] == "INVALID"


def test_confirm_corrects_for_number_of_candidates():
    assert _confirm(1)[0]["bar"] == 0.01
    assert _confirm(2)[0]["bar"] == 0.005


def test_run_tasks_writes_and_kills(tmp_path, monkeypatch):
    assert sorted(c.run_tasks(abs, [-1, -2], tmp_path / "a", 1)) == [1, 2]
    monkeypatch.setattr(c, "KILL_HOURS", 1e-6)
    import time
    with pytest.raises(SystemExit):
        c.run_tasks(time.sleep, [3], tmp_path / "b", 1)
    assert (tmp_path / "b" / "KILLED.txt").exists()


def test_unresolved_trials_count_against_the_claim():
    rows = _tr(0.0)
    for b in rows:
        for t in b["trials"][:4]:
            t["outcome"] = "unresolved"  # 240 of 6,000, inside the 5% validity bar
    r, v = _confirm(D_P=rows)
    assert r["level2"] == "NOT MET" and not v["level2_with_dilemma"]


def test_breeding_offspring_dilemma_needs_all_three():
    assert _confirm()[0]["dilemma_also_in_breeding_offspring"]
    r, _ = _confirm(L_D=_life(1, 0.5, -0.5, 40, breeders=-1))
    assert r["dilemma"] == "YES" and not r["dilemma_also_in_breeding_offspring"]
    rows = _life(1, 0.5, -0.5, 40)
    for b in rows:
        for t in b["trials"]:
            t["cf_mates_breeders"] = t["sw_mates_breeders"] - 1  # patch-mates gain in breeding offspring
    assert not _confirm(L_D=rows)[0]["dilemma_also_in_breeding_offspring"]


def test_one_censored_focal_invalidates():
    rows = _life(1, 0.5, -0.5, 40)
    rows[0]["trials"] = [dict(t) for t in rows[0]["trials"]]
    rows[0]["trials"][0]["sw_cens"] = True
    assert _confirm(L_D=rows)[0]["dilemma"] == "INVALID"


def test_interval_widens_with_candidates():
    u = [[float(x)] for x in range(40)]
    a, b = c.boot(u, 0.05), c.boot(u, 0.05 / 3)
    assert b[1] < a[1] and b[2] > a[2]
