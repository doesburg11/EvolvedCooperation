"""Tests for the rung-5c model: independent reference with mixed empathy masks, p = 0 / p = 1 equivalence on scripted
acts, corruption tests, frozen sampling test of the empathy mask, shared mechanics."""

import numpy as np
import pytest
from numba import njit


def _run(*a, **k):
    return M.run(*a, **k)[:4]  # (counts, audit, stats, stats_g1)

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung5a import model as M5a
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung5b_empathy import model as M5b
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung10_movement.tests.reference import \
    PartialEmpathyViews


def _vt(ref):
    VT = np.zeros((ref.n, ref.n), np.uint8)
    for (w, t), g in ref.views.items():
        VT[t, w] = 1 if g else 0
    return VT


def _m(n, idx):
    m = np.zeros(n, np.bool_)
    m[list(idx)] = True
    return m


SCRIPT = [  # donor, recipient, helped, observers, flipped, empathetic
    (0, 1, False, [2, 3, 4], [], [3]),
    (2, 0, False, [1, 3, 4, 5], [5], [1, 4]),
    (5, 3, True, [1, 2, 4], [2], [1, 2, 4]),
    (1, 0, False, [3, 5], [], []),
    (4, 2, False, [0, 1, 3, 5], [0], [0, 1, 3, 5]),
]


def test_scripted_acts_with_mixed_masks_match_reference():
    n = 6
    ref = PartialEmpathyViews(n)
    for (w, t) in ((2, 0), (4, 2), (3, 1)):
        ref.views[(w, t)] = False
    VT = _vt(ref)
    for d, r, helped, obs, fl, emp in SCRIPT:
        o, f, e = _m(n, obs), _m(n, fl), _m(n, emp)
        db, rb = VT[d].copy(), VT[r].copy()
        M.apply_act(VT, d, r, helped, o, f, False, e)
        assert M.check_act(VT, d, r, helped, o, f, False, db, rb, e) == 0
        ref.assess(d, r, helped, obs, set(fl), set(emp))
        assert np.array_equal(VT, _vt(ref)), (d, r)


@pytest.mark.parametrize("all_emp, other", [(True, M5b), (False, M5a)])
def test_endpoints_equal_earlier_rungs_on_scripted_acts(all_emp, other):
    n = 6
    rng = np.random.default_rng(4)
    VT = rng.integers(0, 2, (n, n)).astype(np.uint8)
    VT2 = VT.copy()
    for d, r, helped, obs, fl, _ in SCRIPT:
        o, f = _m(n, obs), _m(n, fl)
        e = o.copy() if all_emp else np.zeros(n, np.bool_)
        M.apply_act(VT, d, r, helped, o, f, False, e)
        other.apply_act(VT2, d, r, helped, o, f, False)
        assert np.array_equal(VT, VT2)


@pytest.mark.parametrize("corrupt", ["always_emp", "never_emp", "emp_nonobserver", "nonobserver_write"])
def test_check_act_catches_corruption(corrupt):
    n = 8
    rng = np.random.default_rng(1)
    VT = rng.integers(0, 2, (n, n)).astype(np.uint8)
    d, r, helped = 2, 5, False
    VT[r, d] = 0
    obs_l, emp_l = [0, 1, 3, 6], [0, 3]
    for w in obs_l:
        VT[r, w] = 1                              # donor and observers disagree: the two rules differ
    o, f, e = _m(n, obs_l), _m(n, []), _m(n, emp_l)
    db, rb = VT[d].copy(), VT[r].copy()
    if corrupt == "always_emp":
        M.apply_act(VT, d, r, helped, o, f, False, o.copy())
    elif corrupt == "never_emp":
        M.apply_act(VT, d, r, helped, o, f, False, np.zeros(n, np.bool_))
    else:
        M.apply_act(VT, d, r, helped, o, f, False, e)
        if corrupt == "emp_nonobserver":
            e = e.copy()
            e[4] = True
        else:
            VT[d, 4] ^= 1
    assert M.check_act(VT, d, r, helped, o, f, False, db, rb, e) > 0


@pytest.mark.parametrize("pe", [0.5, 0.25])
def test_empathy_mask_sampling_frozen(pe):
    M._seed(11)
    n, reps = 64, 20000
    obs, fl, emp = np.zeros(n, np.bool_), np.zeros(n, np.bool_), np.zeros(n, np.bool_)
    gap = M._geom(0.1)
    E, F = [], []
    for _ in range(reps):
        gap = M.draw_masks(n, 3, 40, 0.5, 0.1, gap, obs, fl, pe, emp)
        assert not (emp & ~obs).any()
        E.extend(emp[obs].tolist())
        F.extend(fl[obs].tolist())
    E, F = np.array(E, float), np.array(F, float)
    assert abs(E.mean() - pe) < 0.01
    assert abs(np.corrcoef(E, F)[0, 1]) < 0.02
    assert abs(np.corrcoef(E[:-1], E[1:])[0, 1]) < 0.02


def test_production_encounter_sanity_and_counter():
    for pe in (0.0, 0.5, 1.0):
        for arm in (M.TEST, M.SHUFFLED):
            cnt, au, st, g1 = _run(0.8, 0.5, 0.1, 0.02, 0.001, (0.1, 0.8, 0.1), arm, 5, gens=3, n=60, pe=pe)
            s = dict(zip(M.STATS, st + g1))
            assert s["check_mismatch"] == 0 and s["sanity_violations"] == 0
            share = s["empathetic_obs"] / s["observations"]
            assert abs(share - pe) < 0.02


def test_intentional_refusal_judged_by_used_view():
    n = 5
    is_disc = np.array([True, False, False, False, False])
    is_allc = np.zeros(n, np.bool_)
    VT = np.ones((n, n), np.uint8)
    VT[1, 0] = 0                                   # DISC 0 sees recipient 1 bad; observers 2, 3 see 1 good
    obs, fl, emp = _m(n, [2, 3]), _m(n, []), _m(n, [2])
    stats = np.zeros(M.NST)
    db, rb = np.empty(n, np.uint8), np.empty(n, np.uint8)
    helped, _ = M.encounter(VT, 0, 1, is_disc, is_allc, 0.1, 1.0, -1, obs, fl, 0.8, 0.1, M.TEST, stats, db, rb, emp)
    assert not helped and VT[0, 2] == 1 and VT[0, 3] == 0   # empathetic 2 excuses, own-view 3 condemns
    assert stats[28] == 1 and stats[0] == 0 and stats[1] == 0


def test_shared_mechanics():
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung4b import model as m4b
    assert M.mutate_detail is m4b.mutate_detail
    M._seed(3)
    seen = np.zeros(10, int)
    for _ in range(20000):
        seen[M._other(10, 2, 7)] += 1
    assert seen[2] == 0 and seen[7] == 0
    n = 20
    VT = np.zeros((n, n), np.uint8)
    M.play(np.ones(n, np.bool_), np.zeros(n, np.bool_), 0, 3.0, 1.0, 0.8, 0.5, 0.1, 0.02, M.TEST,
           np.zeros(M.NST), VT, False, 0.5, True)
    assert (VT + np.eye(n, dtype=np.uint8) == 1).all()


def test_production_encounter_matches_reference_all_types_both_arms():
    n = 7
    is_disc = np.array([True, True, False, False, True, False, True])
    is_allc = np.array([False, False, True, False, False, True, False])
    strat = ["DISC" if is_disc[t] else ("ALLC" if is_allc[t] else "ALLD") for t in range(n)]
    script = [  # donor, recipient, consult_u, fail_u, z, observers, flipped, empathetic
        (3, 0, 1.0, 1.0, -1, [1, 2, 4], [], [2]),
        (1, 3, 0.1, 1.0, 2, [0, 2, 5], [], [0, 5]),
        (0, 3, 0.1, 1.0, 4, [1, 5, 6], [5], [6]),
        (4, 1, 0.1, 1.0, 3, [0, 2, 5], [], [0, 2, 5]),
        (6, 3, 0.9, 0.0, -1, [1, 2], [], []),
        (2, 1, 1.0, 0.05, -1, [0, 3, 6], [], [3]),
        (5, 0, 1.0, 1.0, -1, [1, 4], [4], [1]),
    ]
    for arm in (M.TEST, M.SHUFFLED):
        ref = PartialEmpathyViews(n)
        for w, t in ((4, 3), (6, 3), (4, 1), (0, 3)):
            ref.views[(w, t)] = False
        VT = _vt(ref)
        stats = np.zeros(M.NST)
        db, rb = np.empty(n, np.uint8), np.empty(n, np.uint8)
        for d, r, cu, fu, z, obs, fl, emp in script:
            zz = z if (arm == M.SHUFFLED and is_disc[d] and cu < 0.8) else -1
            helped, _ = M.encounter(VT, d, r, is_disc, is_allc, cu, fu, zz, _m(n, obs), _m(n, fl), 0.8, 0.1, arm,
                                    stats, db, rb, _m(n, emp))
            _, ref_helped = ref.decide(strat[d], d, r, bool(is_disc[d] and cu < 0.8), fu < 0.1,
                                       zz if zz >= 0 else None)
            assert helped == ref_helped, (arm, d, r)
            ref.assess(d, r, ref_helped, obs, set(fl), set(emp))
            assert np.array_equal(VT, _vt(ref)), (arm, d, r)
        assert stats[0] == 0 and stats[1] == 0
        st = dict(zip(M.STATS, stats))
        for name, v in ref.counts.items():
            assert st[name] == v, (arm, name, st[name], v)


def test_check_act_catches_recipient_change():
    n = 6
    VT = np.ones((n, n), np.uint8)
    o, f, e = _m(n, [0, 3]), _m(n, []), _m(n, [0])
    db, rb = VT[2].copy(), VT[4].copy()
    M.apply_act(VT, 2, 4, False, o, f, False, e)
    VT[4, 1] ^= 1
    assert M.check_act(VT, 2, 4, False, o, f, False, db, rb, e) > 0


def test_observation_and_flip_masks_independent():
    M._seed(31)
    n, reps = 64, 20000
    obs, fl, emp = np.zeros(n, np.bool_), np.zeros(n, np.bool_), np.zeros(n, np.bool_)
    O = np.zeros((reps, n), np.bool_)
    F = []
    gap = M._geom(0.1)
    for t in range(reps):
        gap = M.draw_masks(n, 3, 40, 0.5, 0.1, gap, obs, fl, 0.5, emp)
        O[t] = obs
        F.extend(fl[obs].tolist())
    cols = [w for w in range(n) if w not in (3, 40)]
    assert not O[:, 3].any() and not O[:, 40].any()
    assert np.abs(O[:, cols].mean(0) - 0.5).max() < 0.02
    cc = np.corrcoef(O[:, cols].T.astype(float))
    assert np.abs(cc[~np.eye(len(cols), dtype=bool)]).max() < 0.04
    F = np.array(F, float)
    assert abs(F.mean() - 0.1) < 0.005 and abs(np.corrcoef(F[:-1], F[1:])[0, 1]) < 0.02


@njit
def _numba_uniforms(k):
    return np.random.random(k)              # the same numba stream the model draws from


def test_empathy_draws_after_flips_in_ascending_order():
    # o = 1 and a = 0 draw nothing for observation and flips, so the empathy bits are the first uniforms of the stream,
    # assigned to observers in ascending index order (donor 0 and recipient 1 excluded)
    n = 16
    obs, fl, emp = np.zeros(n, np.bool_), np.zeros(n, np.bool_), np.zeros(n, np.bool_)
    M._seed(5)
    M.draw_masks(n, 0, 1, 1.0, 0.0, -1, obs, fl, 0.5, emp)
    M._seed(5)
    u = _numba_uniforms(n - 2)
    assert [bool(emp[w]) for w in range(2, n)] == [bool(x < 0.5) for x in u]
    assert not emp[0] and not emp[1] and 0 < emp.sum() < n - 2


def test_overlap_accounting_in_real_runs():
    cnt, au, st, g1 = _run(0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1), M.TEST, 4, gens=8, n=60, pe=0.75, r=0.5)
    pre_c, pre_d, pre_a, m_c, m_d, m_a, c_d, d_c, a_c, enc, s_c, s_d, s_a = au.T.astype(np.int64)
    assert (pre_c + pre_d + pre_a == 30).all() and (s_c + s_d + s_a == 30).all()
    prev_a, prev_c = cnt[:-1, 0], cnt[:-1, 1]
    assert (s_a <= prev_a).all() and (s_c <= prev_c).all() and (s_d <= 60 - prev_a - prev_c).all()
    assert np.array_equal(s_a + pre_a - m_a + (m_c - c_d) + (m_d - d_c), cnt[1:, 0])
    assert np.array_equal(s_c + pre_c - m_c + d_c + a_c, cnt[1:, 1])


@njit
def _draws(n_alld, n_allc, n, n_surv, reps, seed):
    np.random.seed(seed)
    out = np.zeros((reps, 3), np.int64)
    for t in range(reps):
        sa, sc, sd = M.draw_survivors(n_alld, n_allc, n, n_surv)       # the production function
        out[t, 0], out[t, 1], out[t, 2] = sa, sc, sd
    return out


def test_survivor_sampling_frozen():
    out = _draws(200, 300, 1000, 500, 20000, 13).astype(float)
    n, k = 1000, 500
    for col, K_ in ((0, 200), (1, 300), (2, 500)):
        mean = k * K_ / n
        var = k * (K_ / n) * (1 - K_ / n) * (n - k) / (n - 1)
        assert abs(out[:, col].mean() - mean) < 1.0
        assert abs(out[:, col].var() / var - 1) < 0.1
    # exact joint distribution: population 2 ALLD, 2 ALLC, 2 DISC, 3 survivors
    from itertools import product
    from math import comb
    small = _draws(2, 2, 6, 3, 60000, 17)
    for a, c in product(range(3), range(3)):
        d = 3 - a - c
        if d < 0 or d > 2:
            continue
        p = comb(2, a) * comb(2, c) * comb(2, d) / comb(6, 3)
        f = np.mean((small[:, 0] == a) & (small[:, 1] == c))
        assert abs(f - p) < 0.01, (a, c, f, p)


def test_survivor_guards():
    assert tuple(_draws(10, 0, 10, 4, 1, 1)[0]) == (4, 0, 0)          # all ALLD
    assert tuple(_draws(0, 10, 10, 4, 1, 1)[0]) == (0, 4, 0)          # all ALLC (remainder)
    assert tuple(_draws(0, 0, 10, 4, 1, 1)[0]) == (0, 0, 4)           # all DISC
    assert tuple(_draws(3, 7, 10, 0, 1, 1)[0]) == (0, 0, 0)           # no survivors
    o = _draws(3, 7, 10, 5, 200, 2)
    assert (o[:, 2] == 0).all() and (o.sum(1) == 5).all()             # no DISC: ALLC takes the remainder


def test_mutation_on_offspring_only():
    cnt, au, _, _ = _run(0.8, 0.5, 0.1, 0.02, 0.999, (0.1, 0.8, 0.1), M.TEST, 6, gens=5, n=60, pe=0.75, r=0.5)
    pre = au[:, 0:3].sum(1)
    mut = au[:, 3:6].sum(1)
    assert (pre == 30).all() and (mut <= pre).all() and (mut >= 25).all()   # nearly all 30 offspring mutate
    assert (au[:, 10:13].sum(1) == 30).all()                                # 30 survivors, never counted as mutants


def test_survivors_blind_to_payoff():
    # identical strategy counts, very different payoff structure (b): survivor counts have the same distribution
    a = _run(0.8, 0.5, 0.1, 0.02, 0.0, (0.3, 0.5, 0.2), M.TEST, 21, gens=1, n=200, pe=0.75, r=0.5, b=3.0)[1]
    b = _run(0.8, 0.5, 0.1, 0.02, 0.0, (0.3, 0.5, 0.2), M.TEST, 21, gens=1, n=200, pe=0.75, r=0.5, b=0.5)[1]
    assert np.array_equal(a[0, 10:], b[0, 10:])       # same seed, survivors drawn before payoff-dependent draws


@njit
def _select_many(b_sz, s_cnt, reps, seed):
    np.random.seed(seed)
    out = np.zeros((reps, s_cnt), np.int64)
    for t in range(reps):
        out[t] = M.select_survivors(np.arange(b_sz), s_cnt)
    return out


def test_survivor_identity_sampling_frozen():
    out = _select_many(8, 3, 20000, 23)
    assert all(len(set(r)) == 3 for r in out[:200])
    freq = np.bincount(out.ravel(), minlength=8) / len(out)
    assert np.abs(freq - 3 / 8).max() < 0.01
    from itertools import combinations
    sets = [frozenset(r) for r in out]
    for pair in combinations(range(8), 2):
        f = np.mean([set(pair) <= s for s in sets])
        assert abs(f - 3 / 28) < 0.01, pair
    assert (_select_many(5, 0, 3, 1).shape == (3, 0))
    assert (_select_many(5, 5, 3, 1) == np.arange(5)).all()             # full block: ascending, no draws


@njit
def _remap_with_draws(VT, VT_new, old_na, old_nc, new_na, new_nc, sa, sc, sd, stats, seed):
    np.random.seed(seed)
    return M.remap(VT, VT_new, old_na, old_nc, new_na, new_nc, sa, sc, sd, stats, np.zeros(VT.shape[0]),
                   np.zeros(VT.shape[0]), np.zeros(VT.shape[0], np.bool_))


@njit
def _chosen(old_na, old_nc, n, sa, sc, sd, seed):
    np.random.seed(seed)
    a = M.select_survivors(np.arange(0, old_na), sa)
    c = M.select_survivors(np.arange(old_na, old_na + old_nc), sc)
    d = M.select_survivors(np.arange(old_na + old_nc, n), sd)
    return a, c, d


@pytest.mark.parametrize("case", [
    (12, 3, 4, 2, 1, 3, 3, 5),     # n, old ALLD, old ALLC, survivors ALLD/ALLC/DISC, new ALLD, new ALLC
    (12, 0, 5, 0, 2, 4, 1, 6),     # empty old ALLD block
    (10, 2, 3, 2, 3, 0, 4, 4),     # all of ALLD and ALLC survive, no DISC survivors
    (10, 4, 0, 0, 0, 5, 2, 0),     # no ALLD survivors, empty ALLC block
])
def test_remap_matches_reference(case):
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung10_movement.tests.remap_reference import \
        remap_reference
    n, na, nc, sa, sc, sd, nna, nnc = case
    rng = np.random.default_rng(3)
    VT = rng.integers(0, 2, (n, n)).astype(np.uint8)       # asymmetric views
    np.fill_diagonal(VT, 0)
    old = VT.copy()
    VT_new = np.empty_like(VT)
    stats = np.zeros(M.NST)
    bad = _remap_with_draws(VT, VT_new, na, nc, nna, nnc, sa, sc, sd, stats, 41)
    assert bad == 0
    a, c, d = _chosen(na, nc, n, sa, sc, sd, 41)
    ref = remap_reference(old.tolist(), na, nc, nna, nnc, (list(a), list(c), list(d)))
    assert np.array_equal(VT, np.array(ref, np.uint8))
    S = sa + sc + sd
    assert stats[29] == S * (S - 1) and stats[33] + stats[34] + stats[35] == stats[29]


def _good_inputs():
    n = 8
    rng = np.random.default_rng(5)
    VT = rng.integers(0, 2, (n, n)).astype(np.uint8)
    np.fill_diagonal(VT, 0)
    old_lo = np.array([0, 2, 5, 8])
    new_lo = np.array([0, 3, 6, 8])
    cnts = np.array([1, 2, 1])
    surv_old = np.array([1, 2, 4, 6])
    surv_type = np.array([0, 1, 1, 2])
    surv_new = np.array([0, 3, 4, 6])
    VT_new = np.ones((n, n), np.uint8)
    np.fill_diagonal(VT_new, 0)
    for u in range(4):
        for v in range(4):
            if u != v:
                VT_new[surv_new[u], surv_new[v]] = VT[surv_old[u], surv_old[v]]
    return VT, VT_new, surv_old, surv_new, surv_type, old_lo, new_lo, cnts


@pytest.mark.parametrize("corrupt", ["altered", "newborn_carried", "transposed", "wrong_block", "duplicate",
                                     "wrong_count", "survivor_in_newborn_slot", "diagonal", "new_out_of_range"])
def test_check_remap_catches_corruption(corrupt):
    VT, VT_new, so, sn, st, lo, nl, cn = _good_inputs()
    assert M.check_remap(VT, VT_new, so, sn, st, lo, nl, cn) == 0
    if corrupt == "altered":
        VT_new[sn[0], sn[1]] ^= 1
    elif corrupt == "newborn_carried":
        VT_new[1, sn[1]] = 0                       # new index 1 is a newborn: its views must start good
    elif corrupt == "transposed":
        VT[so[0], so[1]], VT[so[1], so[0]] = 1, 0
        VT_new[sn[0], sn[1]], VT_new[sn[1], sn[0]] = 0, 1
    elif corrupt == "wrong_block":
        so = so.copy()
        so[0] = 3                                  # old index 3 is in the ALLC block, not ALLD
    elif corrupt == "duplicate":
        so = so.copy()
        so[2] = so[1]
    elif corrupt == "wrong_count":
        cn = cn.copy()
        cn[1] = 1
    elif corrupt == "survivor_in_newborn_slot":
        sn = sn.copy()
        sn[0] = 1                                  # ALLD block [0, 3) has 1 survivor: slot 1 is a newborn's
    elif corrupt == "diagonal":
        VT_new[2, 2] = 1
    else:
        sn = sn.copy()
        sn[3] = 9
    assert M.check_remap(VT, VT_new, so, sn, st, lo, nl, cn) > 0


def test_memory_on_runs_and_carries():
    cnt, au, st, g1 = _run(0.8, 0.5, 0.1, 0.02, 0.001, (0.1, 0.8, 0.1), M.TEST, 4, gens=5, n=60, pe=0.75, r=0.5,
                            memory=True, every=2)
    s = dict(zip(M.STATS, st))
    assert s["check_mismatch"] == 0 and s["sanity_violations"] == 0
    assert s["carried_pairs"] == 5 * 30 * 29 and g1[29] == 0
    assert 0 < s["carried_good_disc"] <= s["carried_pairs_disc"]


@njit
def _oracle_select(lo, hi, s_cnt, seed):
    # the registered algorithm written out independently of select_survivors
    np.random.seed(seed)
    idx = list(range(lo, hi))
    b_sz = hi - lo
    if 0 < s_cnt < b_sz:
        for i in range(s_cnt):
            j = i + np.random.randint(0, b_sz - i)
            idx[i], idx[j] = idx[j], idx[i]
    return np.array(idx[:s_cnt], np.int64), np.random.random()


@njit
def _prod_select(lo, hi, s_cnt, seed):
    np.random.seed(seed)
    out = M.select_survivors(np.arange(lo, hi), s_cnt)
    return out, np.random.random()


def test_select_matches_independent_oracle_and_stream_state():
    for lo, hi, s_cnt, seed in ((0, 8, 3, 1), (5, 17, 7, 2), (3, 4, 1, 3), (0, 6, 0, 4), (2, 9, 7, 5)):
        a, ua = _oracle_select(lo, hi, s_cnt, seed)
        b, ub = _prod_select(lo, hi, s_cnt, seed)
        assert np.array_equal(a, b) and ua == ub      # same choices and the stream left at the same point
    _, u0 = _prod_select(0, 6, 0, 9)                  # no survivors: no draw
    _, u1 = _prod_select(0, 6, 6, 9)                  # whole block: no draw
    np.random.seed(9)
    assert u0 == u1


def test_remap_zero_survivors_and_exact_counters():
    n = 10
    rng = np.random.default_rng(8)
    VT = rng.integers(0, 2, (n, n)).astype(np.uint8)
    np.fill_diagonal(VT, 0)
    VT_new = np.empty_like(VT)
    stats = np.zeros(M.NST)
    assert _remap_with_draws(VT.copy(), VT_new, 3, 3, 4, 2, 0, 0, 0, stats, 1) == 0
    assert stats[29] == 0 and (stats[30:36] == 0).all()
    # exact per-target counters against the reference
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung10_movement.tests.remap_reference import \
        remap_reference
    old = VT.copy()
    stats = np.zeros(M.NST)
    work = VT.copy()
    assert _remap_with_draws(work, VT_new, 3, 3, 4, 2, 2, 1, 2, stats, 7) == 0
    a, c, d = _chosen(3, 3, n, 2, 1, 2, 7)
    ref = np.array(remap_reference(old.tolist(), 3, 3, 4, 2, (list(a), list(c), list(d))), np.uint8)
    news = {"alld": [0, 1], "allc": [4], "disc": [6, 7]}
    allnew = news["alld"] + news["allc"] + news["disc"]
    for name, i_good, i_pairs in (("allc", 30, 33), ("disc", 31, 34), ("alld", 32, 35)):
        good = sum(int(ref[t, w]) for t in news[name] for w in allnew if w != t)
        assert stats[i_good] == good and stats[i_pairs] == len(news[name]) * 4


def test_play_without_reset_keeps_views():
    n = 12
    rng = np.random.default_rng(2)
    VT = rng.integers(0, 2, (n, n)).astype(np.uint8)
    np.fill_diagonal(VT, 0)
    before = VT.copy()
    is_disc = np.ones(n, np.bool_)
    is_allc = np.zeros(n, np.bool_)
    M.play(is_disc, is_allc, 0, 3.0, 1.0, 0.8, 0.5, 0.1, 0.02, M.TEST, np.zeros(M.NST), VT, False, 0.75, False)
    assert np.array_equal(VT, before)                     # k = 0: no encounters, and no reset
    M.play(is_disc, is_allc, 0, 3.0, 1.0, 0.8, 0.5, 0.1, 0.02, M.TEST, np.zeros(M.NST), VT, False, 0.75, True)
    assert (VT + np.eye(n, dtype=np.uint8) == 1).all()   # reset path


def test_check_remap_out_of_range_without_bounds_errors():
    # the pure-Python version (bounds-checked) must not index out of range either
    VT, VT_new, so, sn, st, lo, nl, cn = _good_inputs()
    for arr, val in ((sn, 9), (sn, -1), (so, 99), (st, 3)):
        a = arr.copy()
        a[0] = val
        args = [VT, VT_new, so, sn, st, lo, nl, cn]
        args[{id(sn): 3, id(so): 2, id(st): 4}[id(arr)]] = a
        assert M.check_remap.py_func(*args) > 0
        assert M.check_remap(*args) > 0


@njit
def _next_uniform():
    return np.random.random()


@njit
def _remap_energy(VT, VT_new, old_na, old_nc, new_na, new_nc, sa, sc, sd, stats, Erep, Ecar, seed):
    np.random.seed(seed)
    return M.remap(VT, VT_new, old_na, old_nc, new_na, new_nc, sa, sc, sd, stats, Erep, Ecar, np.zeros(VT.shape[0], np.bool_))


def test_energy_transfer_matches_reference():
    n, na, nc, sa, sc, sd, nna, nnc = 12, 3, 4, 2, 1, 3, 3, 5
    VT = np.ones((n, n), np.uint8)
    np.fill_diagonal(VT, 0)
    Erep = np.linspace(-1.5, 2.5, n)
    Ecar = np.full(n, 99.0)
    stats = np.zeros(M.NST)
    assert _remap_energy(VT, np.empty_like(VT), na, nc, nna, nnc, sa, sc, sd, stats, Erep, Ecar, 41) == 0
    a, c, d = _chosen(na, nc, n, sa, sc, sd, 41)
    expect = np.zeros(n)
    for blk_lo, lst in ((0, a), (nna, c), (nna + nnc, d)):
        for u, t in enumerate(lst):
            expect[blk_lo + u] = Erep[t]                     # survivors keep their reproduction energy
    assert np.array_equal(Ecar, expect)                       # newborns 0


def test_energy_update_reference_and_bound_worst_case():
    # independent scripted reference of E_g = net_g / k + lam * E_(g-1), including a survivor paying c every time
    k, lam, c = 10, 0.5, 1.0
    net_seq = [np.array([-10.0, 5.0, 0.0]), np.array([-10.0, -3.0, 7.0]), np.array([-10.0, 2.0, -1.0])]
    E = np.zeros(3)
    for net in net_seq:
        Erep = net / k + lam * E
        assert M.check_energy(net, k, lam, E, Erep, c) == 0
        ref = [net[i] / k + lam * E[i] for i in range(3)]
        assert np.allclose(Erep, ref, atol=0, rtol=0)
        E = Erep
    worst = 0.0
    for _ in range(200):                                  # payoff exactly -c every generation, always surviving
        worst = -c + lam * worst
    assert worst >= -c / (1 - lam) - 1e-9
    assert M.check_energy(np.array([-10.0]), k, lam, np.array([-2.0]), np.array([-2.0]), c) == 0


@pytest.mark.parametrize("corrupt", ["wrong_lambda", "nan", "below_bound"])
def test_check_energy_catches_corruption(corrupt):
    k, lam, c = 10, 0.5, 1.0
    net, Ecar = np.array([4.0, -6.0]), np.array([1.0, -1.0])
    Erep = net / k + lam * Ecar
    if corrupt == "wrong_lambda":
        Erep = net / k + 0.6 * Ecar
    elif corrupt == "nan":
        Erep = Erep.copy(); Erep[0] = np.nan
    else:
        Ecar = np.array([1.0, -5.0]); Erep = net / k + lam * Ecar     # -3.1 < -2
    assert M.check_energy(net, k, lam, Ecar, Erep, c) > 0


@pytest.mark.parametrize("corrupt", ["survivor_reset", "newborn_carried", "wrong_mapping"])
def test_check_energy_transfer_catches_corruption(corrupt):
    Erep_old = np.array([0.5, -1.0, 2.0, 0.25, 1.5, -0.5])
    surv_old, surv_new = np.array([1, 4, 5]), np.array([0, 3, 4])
    Ecar = np.zeros(6)
    Ecar[surv_new] = Erep_old[surv_old]
    assert M.check_energy_transfer(Erep_old, Ecar, surv_old, surv_new) == 0
    if corrupt == "survivor_reset":
        Ecar[3] = 0.0
    elif corrupt == "newborn_carried":
        Ecar[1] = Erep_old[0]
    else:
        Ecar[0], Ecar[3] = Ecar[3], Ecar[0]
    assert M.check_energy_transfer(Erep_old, Ecar, surv_old, surv_new) > 0


def test_lam_positive_chunk_invariance_and_dynamics_change():
    args = (0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1), M.TEST, 9)
    a = M.run(*args, gens=12, n=60, pe=0.75, r=0.5, memory=True, lam=0.5, every=2)
    b = M.run(*args, gens=12, n=60, pe=0.75, r=0.5, memory=True, lam=0.5, every=5)
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]) and np.array_equal(a[4], b[4])
    za = M.run(*args, gens=30, n=200, pe=0.75, r=0.5, memory=True, lam=0.5, s=0.4)
    zz = M.run(*args, gens=30, n=200, pe=0.75, r=0.5, memory=True, lam=0.0, s=0.4)
    assert not np.array_equal(za[0], zz[0])                 # energy weights change the dynamics
    one = M.run(*args, gens=1, n=60, pe=0.75, r=0.5, memory=True, lam=0.5)
    one0 = M.run(*args, gens=1, n=60, pe=0.75, r=0.5, memory=True, lam=0.0)
    assert np.allclose(one[4], one0[4])                     # generation 1: incoming energy 0, so Erep = net / k


def test_parameter_guard():
    for bad_lam in (float("nan"), float("inf"), -0.1):
        with pytest.raises(ValueError):
            M.run(0.8, 0.5, 0.1, 0.02, 0.0, (0.1, 0.8, 0.1), M.TEST, 3, gens=1, n=20, lam=bad_lam, memory=True)
    with pytest.raises(ValueError):                         # exact boundary s c / (1 - lam) = 1
        M.run(0.8, 0.5, 0.1, 0.02, 0.0, (0.1, 0.8, 0.1), M.TEST, 3, gens=1, n=20, lam=0.5, memory=True, s=0.5)
    with pytest.raises(ValueError):
        M.run(0.8, 0.5, 0.1, 0.02, 0.0, (0.1, 0.8, 0.1), M.TEST, 3, gens=1, n=20, lam=1.0, memory=True)
    with pytest.raises(ValueError):
        M.run(0.8, 0.5, 0.1, 0.02, 0.0, (0.1, 0.8, 0.1), M.TEST, 3, gens=1, n=20, lam=0.5, memory=False)
    with pytest.raises(ValueError):
        M.run(0.8, 0.5, 0.1, 0.02, 0.0, (0.1, 0.8, 0.1), M.TEST, 3, gens=1, n=20, lam=0.5, memory=True, s=0.6)


WEIGHTS = np.array([1.05, 0.92, 1.30, 1.11, 0.88, 1.20, 0.97, 1.02, 1.15, 0.90,      # 10 ALLD
                    1.25, 1.18, 0.95, 1.40, 1.08, 1.33, 1.01, 0.99,                # 8 ALLC
                    1.22, 1.10, 1.36, 0.93, 1.28, 1.05, 1.17, 1.09, 1.31, 0.96, 1.24, 1.14])   # 12 DISC


@njit
def _new_draws(f, n_rep, reps, seed, na, nc):
    np.random.seed(seed)
    out = np.zeros((reps, 3), np.int64)
    births = np.zeros(f.shape[0], np.int64)
    for t in range(reps):
        M.draw_parents(f, n_rep, births)
        out[t, 0] = births[:na].sum()
        out[t, 1] = births[na:na + nc].sum()
        out[t, 2] = n_rep - out[t, 0] - out[t, 1]
    return out


@njit
def _old_draws(f, n_rep, reps, seed, na, nc):
    np.random.seed(seed)
    out = np.zeros((reps, 3), np.int64)
    for t in range(reps):
        a = np.random.binomial(n_rep, f[:na].sum() / f.sum())
        c = 0
        if nc > 0 and a < n_rep:
            fc = f[na:na + nc].sum()
            fd = f[na + nc:].sum()
            c = np.random.binomial(n_rep - a, fc / (fc + fd))
        out[t, 0], out[t, 1], out[t, 2] = a, c, n_rep - a - c
    return out


def test_parent_draw_equivalent_to_rung6c_frozen():
    p = np.array([WEIGHTS[:10].sum(), WEIGHTS[10:18].sum(), WEIGHTS[18:].sum()]) / WEIGHTS.sum()
    n_rep = 1000
    mean = n_rep * p
    cov = n_rep * (np.diag(p) - np.outer(p, p))
    for draws in (_new_draws(WEIGHTS, n_rep, 20000, 31, 10, 8), _old_draws(WEIGHTS, n_rep, 20000, 31, 10, 8)):
        d = draws.astype(float)
        assert np.all(np.abs(d.mean(0) / mean - 1) < 0.005)
        assert np.all(np.abs(np.diag(np.cov(d.T)) / np.diag(cov) - 1) < 0.05)
        cv = np.cov(d.T)
        for i, j in ((0, 1), (0, 2), (1, 2)):
            assert abs(cv[i, j] / cov[i, j] - 1) < 0.05


def test_parent_draw_single_and_absent_strategy():
    one = _new_draws(WEIGHTS[:5], 100, 50, 3, 5, 0)
    assert (one[:, 0] == 100).all()
    absent = _new_draws(WEIGHTS[:12], 200, 2000, 4, 0, 4)     # no ALLD block
    assert (absent[:, 0] == 0).all() and (absent.sum(1) == 200).all()
    p_c = WEIGHTS[:4].sum() / WEIGHTS[:12].sum()
    assert abs(absent[:, 1].mean() / (200 * p_c) - 1) < 0.01


@njit
def _scripted(f, n_rep, seed):
    np.random.seed(seed)
    births = np.zeros(f.shape[0], np.int64)
    M.draw_parents(f, n_rep, births)
    nxt = np.random.random()
    np.random.seed(seed)
    us = np.random.random(n_rep)
    nxt2 = np.random.random()
    return births, us, nxt, nxt2


def test_parent_draw_exact_small_case_and_stream():
    f = np.array([1.0, 3.0, 2.0, 2.0])                         # cumulative 1, 4, 6, 8
    births, us, nxt, nxt2 = _scripted(f, 50, 7)
    ref = np.zeros(4, np.int64)
    cum = np.cumsum(f)
    for u in us:
        x = u * cum[-1]
        ref[int(np.argmax(cum > x))] += 1                       # first index with cum strictly greater
    assert np.array_equal(births, ref)
    assert nxt == nxt2                                          # exactly n_rep uniforms were drawn


def test_cdf_zero_weight_never_chosen():
    # with "first cumulative weight strictly greater than u * total", a zero-weight individual is never a parent
    f = np.array([0.0, 1.0, 0.0, 2.0, 0.0])
    births, _, _, _ = _scripted(f, 5000, 11)
    assert births[0] == 0 and births[2] == 0 and births[4] == 0 and births.sum() == 5000
    assert abs(births[3] / 5000 - 2 / 3) < 0.03


@njit
def _tail_order(seed, n_alld, n_allc, n, n_rep, f):
    # the generation's tail: survivor counts, then the n_rep parent uniforms, then mutation, then the next draw
    np.random.seed(seed)
    births = np.zeros(n, np.int64)
    sa, sc, sd = M.draw_survivors(n_alld, n_allc, n, n - n_rep)
    M.draw_parents(f, n_rep, births)
    m = M.mutate_detail(10, 10, 10, 0.3)
    a = np.random.random()
    np.random.seed(seed)
    sa2, sc2, sd2 = M.draw_survivors(n_alld, n_allc, n, n - n_rep)
    _ = np.random.random(n_rep)                                  # exactly n_rep uniforms
    m2 = M.mutate_detail(10, 10, 10, 0.3)
    b = np.random.random()
    return (sa, sc, sd) == (sa2, sc2, sd2), m[3] == m2[3], a == b


def test_draw_order_survivors_parents_mutation():
    same_surv, same_mut, same_next = _tail_order(5, 20, 30, 100, 50, np.linspace(0.8, 1.2, 100))
    assert same_surv and same_mut and same_next


def test_check_births_catches_corruption():
    births = np.array([2, 0, 1, 3, 0, 4], np.int64)             # blocks: ALLD [0, 2), ALLC [2, 4), DISC [4, 6)
    assert M.check_births(births, 2, 2, 10, 2, 4, 4) == 0
    moved = births.copy(); moved[0] -= 1; moved[3] += 1          # a birth moved to another strategy
    assert M.check_births(moved, 2, 2, 10, 2, 4, 4) > 0
    missing = births.copy(); missing[5] -= 1
    assert M.check_births(missing, 2, 2, 10, 2, 4, 4) > 0


def test_births_histogram_in_runs():
    cnt, au, st, g1, esum, bh, _fh, _fd, _sv = M.run(0.8, 0.5, 0.1, 0.02, 0.001, (0.1, 0.8, 0.1), M.TEST, 5, gens=6, n=80, pe=0.75,
                                      r=0.5, memory=True, lam=0.5)
    pre_c, pre_d, pre_a = au[:, 0], au[:, 1], au[:, 2]
    for g in range(6):
        pa, pc = cnt[g, 0], cnt[g, 1]
        pops = (pc, 80 - pa - pc, pa)
        offs = (pre_c[g], pre_d[g], pre_a[g])
        for ti in range(3):
            assert bh[g, ti, :5].sum() == pops[ti]
            low = bh[g, ti, 1] + 2 * bh[g, ti, 2] + 3 * bh[g, ti, 3] + 4 * bh[g, ti, 4]
            assert low <= offs[ti] and (bh[g, ti, 4] > 0 or low == offs[ti])
    assert st[0] == 0 and (au[:, 0:3].sum(1) == 40).all()


@njit
def _next():
    return np.random.random()


def test_kappa0_equals_rung6d1():
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6d1_parents import model as M1
    for arm in (M.TEST, M.SHUFFLED):
        for every in (2, 3):
            a = M1.run(0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1), arm, 9, gens=7, n=60, pe=0.75, r=0.5, every=every,
                       memory=True, lam=0.5)
            ua = _next()
            b = M.run(0.8, 0.5, 0.1, 0.02, 0.01, (0.1, 0.8, 0.1), arm, 9, gens=7, n=60, pe=0.75, r=0.5, every=every,
                      memory=True, lam=0.5, kappa=0.0)
            ub = _next()
            for x, y in zip(a, b[:6]):
                assert np.array_equal(x, y)
            assert ua == ub and (b[6][:, 1:, :] == 0).all()


def _ref_budget_draw(f, budget, us):
    """Plain-Python reference of the budgeted draw given the uniforms."""
    n = len(f)
    rem = list(budget)
    w = [f[i] if rem[i] > 0 else 0.0 for i in range(n)]
    births, funded, unf = [0] * n, [0] * n, 0
    for u in us:
        tot = sum(w)
        if tot > 0:
            x, acc, idx = u * tot, 0.0, None
            for i in range(n):
                acc += w[i]
                if acc > x:
                    idx = i
                    break
            if idx is None or w[idx] == 0.0:
                idx = max(i for i in range(n) if w[i] > 0)
            births[idx] += 1; funded[idx] += 1; rem[idx] -= 1
            if rem[idx] == 0:
                w[idx] = 0.0
        else:
            x, acc, idx = u * sum(f), 0.0, n - 1
            for i in range(n):
                acc += f[i]
                if acc > x:
                    idx = i
                    break
            births[idx] += 1; unf += 1
    return births, funded, unf


@njit
def _prod_budget(f, n_rep, budget, seed):
    np.random.seed(seed)
    births = np.zeros(f.shape[0], np.int64)
    funded = np.zeros(f.shape[0], np.int64)
    unf = M.draw_parents_budget(f, n_rep, budget, births, funded)
    nxt = np.random.random()
    np.random.seed(seed)
    us = np.random.random(n_rep)
    nxt2 = np.random.random()
    return births, funded, unf, us, nxt == nxt2


@pytest.mark.parametrize("budget, n_rep", [([2, 0, 1, 3, 1], 4), ([1, 1, 0, 0, 1], 6), ([0, 0, 0, 0, 0], 3),
                                           ([5, 5, 5, 5, 5], 10)])
def test_budget_draw_matches_reference(budget, n_rep):
    f = np.array([1.2, 0.9, 1.1, 1.3, 0.8])
    b = np.array(budget, np.int64)
    births, funded, unf, us, one_each = _prod_budget(f, n_rep, b, 13)
    rb, rf, ru = _ref_budget_draw(list(f), budget, list(us))
    assert list(births) == rb and list(funded) == rf and unf == ru and one_each
    assert unf == max(0, n_rep - sum(budget)) and funded.sum() == min(n_rep, sum(budget))
    assert (funded <= b).all()


@pytest.mark.parametrize("corrupt", ["over_budget", "wrong_deduction", "unfunded_with_budget"])
def test_check_budget_catches_corruption(corrupt):
    budget = np.array([2, 0, 1], np.int64)
    funded = np.array([1, 0, 1], np.int64)
    Erep = np.array([2.5, 0.4, 1.7])
    Epost = Erep - 1.0 * funded
    unf = 0
    assert M.check_budget(budget, funded, 2, unf, Erep, Epost, 1.0) == 0
    if corrupt == "over_budget":
        funded = np.array([1, 1, 0], np.int64); Epost = Erep - funded
    elif corrupt == "wrong_deduction":
        Epost = Epost.copy(); Epost[0] += 0.5
    else:
        funded = np.array([1, 0, 0], np.int64); Epost = Erep - funded; unf = 1
    assert M.check_budget(budget, funded, 2, unf, Erep, Epost, 1.0) > 0


def test_kappa_run_accounting_and_bound():
    cnt, au, st, g1, esum, bh, fh, _fd, _sv = M.run(0.8, 0.5, 0.1, 0.02, 0.001, (0.1, 0.8, 0.1), M.TEST, 5, gens=12, n=100,
                                          pe=0.75, r=0.5, memory=True, lam=0.5, kappa=1.0)
    assert st[0] == 0
    off = au[:, 0:3]                                          # pre-mutation offspring ALLC, DISC, ALLD
    assert np.array_equal(fh[:, 0, :] + fh[:, 1, :], off)
    assert (fh[:, 2, :].sum(1) <= 100).all() and fh[:, 2, :].sum() > 0      # some individuals barred
    s = M.run(0.8, 0.5, 0.1, 0.02, 0.001, (0.1, 0.8, 0.1), M.SHUFFLED, 5, gens=12, n=100, pe=0.75, r=0.5,
              memory=True, lam=0.5, kappa=1.0)
    assert s[2][0] == 0


def test_kappa_guard():
    for bad in (-1.0, float("nan")):
        with pytest.raises(ValueError):
            M.run(0.8, 0.5, 0.1, 0.02, 0.0, (0.1, 0.8, 0.1), M.TEST, 3, gens=1, n=20, lam=0.5, memory=True, kappa=bad)
    with pytest.raises(ValueError):
        M.run(0.8, 0.5, 0.1, 0.02, 0.0, (0.1, 0.8, 0.1), M.TEST, 3, gens=1, n=20, kappa=1.0, memory=False)


def test_docstrings_kept():
    assert M.generation.py_func.__doc__ and M.chunk.py_func.__doc__


def test_ineligible_never_funded_parents():
    f = np.array([1.0, 5.0, 1.0, 5.0, 1.0])
    b = np.array([3, 0, 2, 0, 4], np.int64)                    # heavy individuals 1 and 3 have no budget
    births, funded, unf, _, _ = _prod_budget(f, 9, b, 21)
    assert funded[1] == 0 and funded[3] == 0 and unf == 0 and (funded <= b).all()


def test_generation1_precost_energy_independent_of_kappa():
    a = M.run(0.8, 0.5, 0.1, 0.02, 0.001, (0.1, 0.8, 0.1), M.TEST, 5, gens=1, n=80, pe=0.75, r=0.5, memory=True,
              lam=0.5, kappa=0.0)
    b = M.run(0.8, 0.5, 0.1, 0.02, 0.001, (0.1, 0.8, 0.1), M.TEST, 5, gens=1, n=80, pe=0.75, r=0.5, memory=True,
              lam=0.5, kappa=1.0)
    assert np.allclose(a[4], b[4])                              # esum is pre-cost


def test_remap_carries_post_cost_energy():
    # one generation through chunk, then read the arrays: survivors carry Erep - kappa * funded, newborns 0
    n, gens = 80, 1
    M._seed(5)
    stats, stats_g1 = np.zeros(M.NST), np.zeros(M.NST)
    counts = np.empty((gens + 1, 2), np.int64)
    audit = np.zeros((gens, 13), np.int64)
    counts[0] = 8, 8
    VT, VT_new = np.ones((n, n), np.uint8), np.ones((n, n), np.uint8)
    Ecar, Erep, esum = np.zeros(n), np.zeros(n), np.zeros(3)
    births = np.zeros(n, np.int64)
    bhist = np.zeros((gens, 3, 6), np.int64)
    Epost, budget, funded = np.zeros(n), np.zeros(n, np.int64), np.zeros(n, np.int64)
    fhist = np.zeros((gens, 3, 3), np.int64)
    M.chunk(8, 8, 0, 1, counts, audit, n, M.K, M.B, M.C, 0.8, 0.5, 0.1, 0.02, M.S, 0.001, M.TEST, stats, stats_g1,
            VT, 0.75, 40, True, VT_new, 0.5, Ecar, Erep, esum, births, bhist, 1.0, (Epost, budget, funded, fhist, np.zeros(n, np.int64), 0, np.zeros((1, 3), np.int64), np.zeros(n, np.bool_), 1.0, False, np.zeros((1, 4), np.int64)))
    assert np.allclose(Epost, Erep - funded)
    assert (funded > 0).any() and (Epost < Erep).any()
    post = sorted(Epost.tolist())
    carried = [v for v in Ecar.tolist() if v != 0.0]
    assert 30 <= len(carried) <= 40                              # 40 survivors carry energy (a few may carry 0)
    assert all(any(abs(v - p) < 1e-12 for p in post) for v in carried)
    deducted = [Epost[i] for i in range(n) if funded[i] > 0
                and all(abs(Epost[i] - e) > 1e-12 for e in Erep.tolist())]
    assert any(any(abs(v - d) < 1e-12 for d in deducted) for v in carried)   # a funded survivor carries Erep - kappa
    assert int((Ecar == 0.0).sum()) >= 40                       # the 40 newborns
