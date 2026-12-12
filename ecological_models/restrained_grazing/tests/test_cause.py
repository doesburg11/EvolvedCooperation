"""Step 5 (PREREG_STEP5.md): simulator equals the registered model, swaps, verdict rules."""
import json

import numpy as np
import pytest

from ecological_models.restrained_grazing import cause as k
from ecological_models.restrained_grazing import costly as c
from ecological_models.restrained_grazing.model import Params, initial_state, run_state

P = k.world()


@pytest.mark.parametrize("rand", [False, True])
def test_sim_equals_registered_model(rand):
    prm = Params(w=5, g=6, mu=0.05, random_placement=rand)
    ref = run_state(prm, *initial_state(prm, 3), 3, 3_000)
    o = k.sim(P, k.RAND if rand else k.NEAR, k.start(P, k.NEAR, 3, 20, 20, (0.5, 0.99)), 3_000, 3, mu=0.05)
    assert np.array_equal(o["counts"], ref[0])
    for a, b in ((o["S"], ref[3]), (o["pos"], ref[4]), (o["E"], ref[5]), (o["typ"], ref[6])):
        assert np.array_equal(a, b)


def test_tracking_equals_step4_replay():
    st = k.burned(P, k.NEAR, 4)
    s = k.switched(st, 0, 0.99)
    o = k.sim(P, k.NEAR, s, 50_000, 8, track=True)
    ref = c.track(Params(w=5, g=6), (st["L"], st["hp"], st["S"], st["pos"], st["E"], None), s["typ"], 8)
    assert np.array_equal(o["counts"], ref[0]) and np.array_equal(o["nb"], ref[1])
    assert np.array_equal(o["died"], ref[2]) and np.array_equal(o["parent"], ref[3])


def test_block_of_patches_and_gaps():
    L = 5 * 11
    assert k._block(0, L, 5, 6) == 0 and k._block(4 * L + 4, L, 5, 6) == 0
    assert k._block(7 * L, L, 5, 6) == 0 and k._block(8 * L, L, 5, 6) == 5  # gap split halfway
    assert k._block(54, L, 5, 6) == 0  # wraps round the torus


@pytest.mark.parametrize("mode", ["swap_out", "swap_in"])
def test_swap_sends_newborns_to_the_right_patch(mode):
    """One birth at a time: the newborn lands at the waiting site, and the parent's site takes its place."""
    L, hp, *_ = initial_state(P, 1)
    home = 2 * L + 2
    other = 2 * L + 13
    n_sites = k.empty_sites(k.MODES[mode], P, L)
    wait = other if mode == "swap_out" else 4 * L + 4
    if mode == "swap_out":
        n_sites[:] = home  # only one eligible site
        n_sites[7] = other
        slot = 7
    else:
        slot = 0
        n_sites[slot] = wait
    st = {"L": L, "hp": hp, "S": np.where(hp, 5.0, 0.0), "pos": np.array([home]), "E": np.array([150.0]),
          "typ": np.array([0]), "rate": np.array([0.5]), "sites": n_sites}
    o = k.sim(P, k.MODES[mode], st, 1, 5, track=True)
    assert o["births"] == 1 and o["fallback"] == 0
    assert max(abs(o["pos"][1] // L - wait // L), abs(o["pos"][1] % L - wait % L)) == 0
    assert o["sites"][slot] == o["pos"][0] and np.delete(o["sites"], slot).tolist() == np.delete(n_sites, slot).tolist()


def test_swap_out_removes_assortment_and_swap_in_keeps_it():
    def f(m):
        o = k.sim(P, k.MODES[m], k.start(P, k.MODES[m], 6, 20, 20, (0.5, 0.5)), 40_000, 6, mu=0.01, rates=(0.5, 0.5),
                  sample=100)
        return o["num"] / o["den"]
    assert abs(f("swap_out")) < 0.05 and f("swap_in") > 0.1 and f("near") > 0.1


def test_continuous_rate_mutates_within_bounds():
    o = k.sim(P, k.NEAR, k.start(P, k.NEAR, 7, 40, 0, (0.9, 0.9)), 5_000, 7, mu=0.5, sd=0.3)
    assert o["rate"].min() >= 0.05 and o["rate"].max() <= 0.99 and np.unique(o["rate"]).size > 5
    assert (o["typ"] == 0).all()


def test_seeds_unique_and_in_range():
    s = sorted(k.seed_of(a, b) for a, v in k.ARMS.items() for b in range(k.UNITS[v[0]]))
    assert min(np.diff(s)) >= 1_000 > k.T_TRIALS and s[-1] < 4_100_000_000


def _tr(rate, oc="lost"):
    n = round(rate * 100 * 100)
    f = [n // 100 + (b < n % 100) for b in range(100)]
    return [{"burnin_alive": True, "resident_n": 100, "trials": [
        {"outcome": "fixed" if i < x else oc, "steps": 5, "reached_half": False} for i in range(100)]} for x in f]


def _m(d):
    return {"extinct": False, "d_long": d, "d_end": d, "pop_long": 100, "R_end": 50, "U_end": 50, "births": 1000,
            "fallback": 5, "assort": None}


def _life(sd):
    t = {"mates": 2, "sw_births": 10 + sd, "cf_births": 10, "sw_breeders": 5 + sd, "cf_breeders": 5, "sw_mates": 9,
         "cf_mates": 10, "sw_mates_breeders": 4, "cf_mates_breeders": 5, "sw_cens": False, "cf_cens": False,
         "sw_kids_cens": 0, "cf_kids_cens": 0, "sw_mates_cens": 0, "cf_mates_cens": 0}
    return [{"alive": True, "n": 100, "trials": [t] * 3}] * 40


def _judge(resist=("D_near_99", "D_swap_in_99") + tuple(f"D_near_{x}" for x in (60, 70, 80, 90)), f_out=0.0,
           f_in=0.18, **o):
    res = []
    for a, v in k.ARMS.items():
        key = a.replace("M_", "D_", 1)
        if a in o:
            rs = o[a]
        elif v[0] == "trial":
            rs = [{**r, "births": 1000, "fallback": 5} for r in _tr(0.01 if a[0] == "N" else 0.0 if a in resist else 0.5)]
        elif v[0] == "maint":
            rs = [_m(0.05 if key in resist else 0.95)] * 20
        elif v[0] == "life":
            rs = _life(1)
        elif v[0] == "assort":
            f = {"A_swap_out": f_out, "A_swap_in": f_in, "A_rand": 0.0}.get(a, 0.18)
            rs = [{**_m(0.5), "assort": f + 0.001 * (b % 3)} for b in range(20)]
        else:
            rs = [{"extinct": False, "rate_end": 0.6, "rate_mid": 0.6, "pop": 100}] * 10
        res += [{"arm": a, "b": b, "r": r} for b, r in enumerate(rs)]
    return k.judge(json.loads(json.dumps(res)))


ALL_RESIST = tuple(a for a in k.ARMS if a.startswith("D_near") or a == "D_swap_in_99")


def test_verdicts_kinship():
    v = _judge()
    assert v["kinship"] == "NEEDED" and v["invaders"] == "MET"
    assert _judge(resist=ALL_RESIST + ("D_swap_out_99",))["kinship"] == "NOT NEEDED"
    assert _judge(resist=tuple(a for a in ALL_RESIST if a != "D_swap_in_99"))["kinship"] == "UNRESOLVED"
    assert _judge(resist=tuple(a for a in ALL_RESIST if a != "D_near_99"))["kinship"] == "INVALID"
    assert _judge(f_out=0.04)["kinship"] == "INVALID" and _judge(f_in=0.02)["kinship"] == "INVALID"
    assert _judge(M_swap_out_99=[_m(0.5)] * 20)["kinship"] == "UNRESOLVED"  # invades without taking over
    poor = [{**r, "births": 100, "fallback": 20} for r in _tr(0.5)]
    assert _judge(D_swap_out_99=poor)["kinship"] == "INVALID"  # swaps missed in a selection arm
    v = _judge(N_swap_out=[{**r, "births": 100, "fallback": 0} for r in _tr(0.2)])
    assert v["kinship"] == "INVALID"  # neutral label does not behave like a neutral mutant


def test_lifetime_censoring_affects_the_dilemma_only():
    rows = _life(1)
    rows = [{**r, "trials": [{**t, "sw_cens": True} for t in r["trials"]]} for r in rows]
    v = _judge(L_near_80=rows)
    assert v["invader_readings"]["80"]["dilemma"] == "INVALID" and v["invader_readings"]["80"]["level2"] == "MET"


def test_assortment_by_hand():
    """Two patches of two, labels 11 and 00: patch-mates always match, so the slope is 1."""
    L, hp, *_ = initial_state(P, 1)
    a, b = 2 * L + 2, 2 * L + 13
    st = {"L": L, "hp": hp, "S": np.where(hp, 5.0, 0.0), "pos": np.array([a, a + 1, b, b + 1]), "E": np.full(4, 60.0),
          "typ": np.array([1, 1, 0, 0]), "rate": np.full(4, 0.5), "sites": k.empty_sites(0, P, L)}
    o = k.sim(P, k.NEAR, st, 1, 5, sample=1)
    assert o["num"] / o["den"] == 1.0
    o = k.sim(P, k.NEAR, {**st, "typ": np.array([1, 0, 1, 0])}, 1, 5, sample=1)
    assert o["num"] / o["den"] == -1.0


def test_verdicts_invaders():
    v = _judge(resist=tuple(a for a in ALL_RESIST if a != "D_near_60"))
    assert v["invader_readings"]["60"]["reading"] == "TAKES OVER" and v["invaders"] == "NOT MET"
    assert v["invader_readings"]["90"]["level2"] == "MET" and v["invader_readings"]["90"]["dilemma"] == "YES"
    v = _judge(D_wide_70=_tr(0.0))  # control invader does not take over: not attributable to the mechanism
    assert v["invader_readings"]["70"]["level2"] == "NOT MET"
    assert _judge(D_near_80=_tr(0.0, "unresolved"))["invaders"] == "INVALID"
    assert _judge(L_near_80=_life(-1))["invader_readings"]["80"]["dilemma"] == "NO"
