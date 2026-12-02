"""Tests for the rung-17a runner (genes: endpoints from gene states, 80 audit columns, gene validation rules), adapted from the rung-16a runner tests. Rung 16a:
Tests for the rung-16a runner (catch size 8 in place of the per-cell cap 4 in rung 15's runner tests). Copied from the rung-9 runner tests: frozen design, validation on small real runs (variable population, extinction),
corruption tests, endpoint indexing, verdict with extinction, watcher and one attempt (as rung 8)."""

import inspect
import math
import time

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import run as R


def test_frozen_design():
    assert len(R.jobs()) == 200 and R.SEEDS == tuple(range(5600, 5700)) and R.GENS == 4000
    assert R.MEMORY is True and R.LAUNCH_MAX_CPU_H == 200.0 and R.LAM == 0.5 and R.KAPPA == 4.0
    assert (R.G_END, R.WIN) == (1000, (3001, 4000)) and (R.P_EMP, R.R_REP, R.STEP) == (0.75, 0.5, "17a2") and R.RAND_PLACE is True and R.SEEDS == tuple(range(5600, 5700)) and R.GENES is True and R.SIGMA == 0.05 and R.RO == 1 and R.FCAP == 4 and R.SHARE is True and R.FORAGE is True and R.PDEATH == 0.1 and R.CATCH == 8 and R.CELLCAP == 8
    assert R.CONDITIONS == {"main": (0.001, (0.1, 0.8, 0.1), ("test", "shuffled"))}
    assert (R.N, R.K, R.B_, R.C_, R.S_) == (2000, 10, 3.0, 1.0, 0.1) and (R.FOOD, R.FOOD_F) == (2000, 1.0)
    assert (R.STARVE, R.THETA, R.FREE_SPACE) == (True, 1.0, True)
    assert (R.SPACE, R.GRID, R.RADIUS) == (True, (50, 40), 1)
    assert (R.Q, R.O, R.E, R.A) == (0.8, 0.5, 0.1, 0.02) and (R.T_MIN, R.SH_MAX) == (80, 20)
    assert R.BENCH_SEED not in R.SEEDS and R.BUDGET_CPU_H == 320.0 and R.DATA == R.HERE / "data"
    for f in (R.run_one, R.benchmark):
        src = inspect.getsource(f)
        for kw in ("free_space=FREE_SPACE", "kappa=KAPPA", "theta=THETA", "food=FOOD", "lam=LAM", "memory=MEMORY",
                   "r=R_REP", "space=SPACE", "ro=RO", "fcap=FCAP", "share=SHARE", "forage=FORAGE", "pdeath=PDEATH", "catch=CATCH", "genes=GENES", "sigma=SIGMA", "rand_place=RAND_PLACE"):
            assert kw in src, (f, kw)
    assert "rung17a2_random_placement import model" in inspect.getsource(R.run_one)


def _small(monkeypatch, tmp_path, seeds=(4400, 4401), N=60, FOOD=64, GENS=30, G_END=10, WIN=(11, 30), GRID=(10, 6)):
    for k, v in dict(N=N, FOOD=FOOD, GENS=GENS, G_END=G_END, WIN=WIN, SEEDS=seeds, DATA=tmp_path, GRID=GRID).items():
        monkeypatch.setattr(R, k, v)
    (tmp_path / "heartbeats").mkdir(exist_ok=True)
    (tmp_path / "runs").mkdir(exist_ok=True)
    out = [R.run_one(j) for j in R.jobs()]
    rows = [o[0] for o in out]
    keys = [(r["condition"], r["arm"], r["seed"]) for r in rows]
    _GS.clear()
    _GS.update(zip(keys, [o[3] for o in out]))
    _FIN.clear()
    _FIN.update(zip(keys, [(o[4], o[5]) for o in out]))
    return rows, dict(zip(keys, [o[1] for o in out])), dict(zip(keys, [o[2] for o in out]))


_GS = {}
_FIN = {}


def _validate(rows, counts, audits, gs=None, fin=None):
    return R.validate(rows, counts, audits, _GS if gs is None else gs, _FIN if fin is None else fin)


def _rejects(rows, counts, audits):
    with pytest.raises(ValueError):
        _validate(rows, counts, audits)


def test_validate_accepts_shrink_grow_and_rejects_corruption(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path, seeds=(4405, 4411), FOOD=24)
    _validate(rows, counts, audits)
    ns = np.concatenate([np.asarray(c)[:, 2] for c in counts.values()])
    assert (ns < 60).any() and len(set(ns.tolist())) > 3          # the population really varies
    au0 = np.concatenate([np.asarray(a) for a in audits.values()])
    assert (au0[:, 51] < au0[:, 50]).any()                          # budget-limited: slots stay empty
    assert au0[:, 57:60].sum() > 0 and au0[:, 63].sum() > 0         # skipped turns and moves occur
    assert all(r["check_mismatch"] == 0 for r in rows)
    for field, delta in (("coop_window", 0.01), ("observations", 1e12), ("encounters", -1), ("consult_alld", 1),
                         ("g1_allc_intends", -10), ("mutants_total", 1), ("disc_turns", 10), ("allc_intends", 10),
                         ("first_below_05", 3), ("win_mean_n", 1.0), ("min_n", 1), ("births_total", 1),
                         ("carried_pairs", 2), ("extinct_at", 5), ("skips_total", 1), ("moves_total", 1),
                         ("g1_disc_turns", 1), ("radius", 1)):
        bad = [dict(r) for r in rows]
        bad[0][field] += delta
        _rejects(bad, counts, audits)
    _rejects(rows[1:], counts, audits)
    k = next(iter(audits))
    T = len(np.asarray(audits[k]))

    def corrupt(col, row=3, delta=1, target="audit"):
        a2, c2 = dict(audits), dict(counts)
        if target == "audit":
            a2[k] = np.asarray(a2[k]).copy()
            a2[k][row, col] += delta
        else:
            c2[k] = np.asarray(c2[k]).copy()
            c2[k][row, col] += delta
        _rejects(rows, c2, a2)
    corrupt(9)                       # encounters + skips not k x n
    au_ = np.asarray(audits[k])
    gs = int(np.nonzero(au_[:, 57:60].sum(1) > 0)[0][0])
    corrupt(58, row=gs)              # skipped DISC turns changed: k x n broken
    a2 = dict(audits)
    a2[k] = au_.copy()
    a2[k][gs, 9] += 1
    c_ = int(np.argmax(a2[k][gs, 57:60])) + 57
    a2[k][gs, c_] -= 1               # an encounter in place of a skip (total kept): exposures no longer match
    _rejects(rows, counts, a2)
    rs = np.nonzero(au_[:, 58] >= R.K)[0]
    rs = rs[rs > 0]
    a2 = dict(audits)                # move one DISC skip between two transitions, encounters adjusted (totals kept)
    a2[k] = au_.copy()
    r1 = int(rs[0])
    r2 = r1 + 1 if r1 + 1 < len(au_) else r1 - 1
    a2[k][r1, 58] -= 1
    a2[k][r1, 9] += 1
    a2[k][r2, 58] += 1
    a2[k][r2, 9] -= 1
    _rejects(rows, counts, a2)
    for fld, val in (("helps", None), ("assort_coop_win", 42.0), ("isolates_win", -42.0)):
        bad = [dict(x) for x in rows]
        bad[0][fld] = bad[0]["encounters"] if val is None else val
        _rejects(bad, counts, audits)
    gb = int(np.nonzero(au_[:, 52] > 0)[0][0])
    corrupt(60, row=gb)              # placement tiers no longer sum to the births
    corrupt(63, row=gb, delta=10**6) # more moves than individuals
    corrupt(32)                      # an unfunded birth (fh row unfunded, ALLC)
    corrupt(52)                      # births column != births
    corrupt(51, delta=-1000)         # sum B below births: births beyond the budget
    corrupt(50, delta=-1)            # free slots wrong
    corrupt(47)                      # n before wrong
    corrupt(2, target="counts")      # a wrong stored n
    corrupt(56)                      # empty-slot column
    corrupt(40)                      # food not summing to F
    corrupt(46)                      # unfunded birth with a starved parent
    corrupt(48)                      # target column (non-starved count) wrong
    corrupt(10, delta=-1)            # survivor count wrong
    au = np.asarray(audits[k])
    found = False                                    # food to an absent strategy (total kept), in any run
    for kk in audits:
        cn_ = np.asarray(counts[kk])
        au_k = np.asarray(audits[kk])
        pop_ = np.c_[cn_[:-1, 1], cn_[:-1, 2] - cn_[:-1, 0] - cn_[:-1, 1], cn_[:-1, 0]]     # ALLC, DISC, ALLD
        for t in range(3):
            for u in range(3):
                hit = np.nonzero((pop_[:, t] == 0) & (au_k[:, 40 + u] > 0) & (cn_[:-1, 2] > 0))[0]
                if u != t and len(hit) and not found:
                    g0 = int(hit[0])
                    a2 = dict(audits)
                    a2[kk] = au_k.copy()
                    a2[kk][g0, 40 + t] += R.CATCH
                    a2[kk][g0, 40 + u] -= R.CATCH
                    _rejects(rows, counts, a2)
                    found = True
    assert found
    g1 = int(np.nonzero(au[:, 44] > 0)[0][0])                                # a generation with starved DISC
    a2 = dict(audits)
    a2[k] = au.copy()
    a2[k][g1, 31 + 6 + 1] = 0                                                # DISC barred 0 despite starvation
    _rejects(rows, counts, a2)
    a2 = dict(audits)
    a2[k] = au.copy()
    a2[k][3, 31 + 6 + 1] = a2[k][3, 13 + 6 + 0] + 1                          # barred above zero-birth DISC
    _rejects(rows, counts, a2)
    r = rows[0]
    act = np.asarray(counts[(r["condition"], r["arm"], r["seed"])])[:-1, 2]
    bad = [dict(x) for x in rows]
    enc_ = np.asarray(audits[(r["condition"], r["arm"], r["seed"])])[:, 9]
    bad[0]["observations"] = int((enc_ * (act - 2)).sum()) + 1                # above the encounter-based bound
    bad[0]["flips"] = 0
    _rejects(bad, counts, audits)
    c2 = dict(counts)
    c2[k] = np.asarray(c2[k]).astype(float)
    _rejects(rows, c2, audits)
    assert T == R.GENS
    # rung 17a: gene states and gene columns on a real run
    for fld, val in (("genes", False), ("sigma", 0.1), ("births_eligible_total", None), ("unable_alld_total", None)):
        bad = [dict(x) for x in rows]
        bad[0][fld] = val if val is not None else bad[0][fld] + 1
        _rejects(bad, counts, audits)
    kg = (rows[0]["condition"], rows[0]["arm"], rows[0]["seed"])
    for row_, col_, d_ in ((R.G_END, 0, 0.01), (5, 2, 0.1), (0, 1, 0.01), (7, 0, 2.0)):
        g2 = dict(_GS)
        g2[kg] = np.asarray(_GS[kg]).copy()
        g2[kg][row_, col_] += d_
        with pytest.raises(ValueError):
            _validate(rows, counts, audits, g2)
    g2 = dict(_GS)
    g2[kg] = np.asarray(_GS[kg]).astype(np.float32)[:-1]
    with pytest.raises(ValueError):
        _validate(rows, counts, audits, g2)
    akg = np.asarray(audits[kg])
    for col_, row_ in ((72, 2), (73, 2), (74, 2), (75, 2), (77, 2), (3, 2)):
        a2 = dict(audits)
        a2[kg] = akg.copy()
        a2[kg][row_, col_] += 1
        _rejects(rows, counts, a2)
    # local observation (rung 11)
    for field, val in (("ro", 0), ("obs_candidates_total", None)):
        bad = [dict(x) for x in rows]
        bad[0][field] = val if val is not None else bad[0][field] + 1
        _rejects(bad, counts, audits)
    # rung 15: the sparse fixture's first run may hold no stock at its end; the witnesses below use the run with the
    # most standing stock over its last tenth of steps
    R0 = int(np.argmax([np.asarray(audits[(x["condition"], x["arm"], x["seed"])])[-3:, 68].min() for x in rows]))
    k0 = (rows[R0]["condition"], rows[R0]["arm"], rows[R0]["seed"])
    a0 = np.asarray(audits[k0])
    assert a0.shape[1] == 80 and a0[0, 64] == 7 * a0[0, 9] and (a0[:, 65] <= a0[:, 64]).all()

    def corrupt0(fn, dtot=0):
        """Corrupt run k0's audit; dtot keeps the saved candidate total consistent so only the intended rule can fail."""
        a2 = dict(audits)
        a2[k0] = a0.copy()
        fn(a2[k0])
        bad = [dict(x) for x in rows]
        bad[R0]["obs_candidates_total"] += dtot
        assert (a2[k0] >= 0).all() and int(a2[k0][:, 64].sum()) == bad[R0]["obs_candidates_total"]
        _rejects(bad, counts, a2)
    corrupt0(lambda a: a.__setitem__((0, 64), a[0, 64] - 1), dtot=-1)          # gen-1 candidates != 7 x encounters
    corrupt0(lambda a: a.__setitem__((3, 65), a[3, 65] + 1))                    # observations != counter
    d7 = 7 * int(a0[3, 9]) + 1 - int(a0[3, 64])
    corrupt0(lambda a: a.__setitem__((3, 64), 7 * a[3, 9] + 1), dtot=d7)       # candidates above 7 x encounters
    r_ = int(np.nonzero(a0[1:, 65] > 0)[0][0]) + 1

    def move_obs(a):                                                            # sum kept, gen-1 row changed
        a[0, 65] -= 1
        a[r_, 65] += 1
    corrupt0(move_obs)
    g_ = int(np.nonzero(a0[1:, 64] > a0[1:, 65])[0][0]) + 1

    def obs_above_cand(a):                                  # sum and gen-1 row kept, all entries non-negative
        d = int(a[g_, 64] - a[g_, 65] + 1)
        a[g_, 65] += d
        for t in range(1, len(a)):
            if t == g_ or d == 0:
                continue
            take = min(d, int(a[t, 65]))
            a[t, 65] -= take
            d -= take
        assert d == 0
    corrupt0(obs_above_cand)
    # located food (rung 12): each corruption keeps the stock recurrence and every recorded total consistent, so
    # only its target rule can fail (checked by disabling rules in the Codex review)
    bad = [dict(x) for x in rows]
    bad[R0]["fcap"] = 0
    _rejects(bad, counts, audits)
    bad = [dict(x) for x in rows]
    bad[R0]["food_lost_total"] += 1
    _rejects(bad, counts, audits)
    n_act = len(a0) if rows[R0]["extinct_at"] == -1 else rows[R0]["extinct_at"]
    cn0 = np.asarray(counts[k0]).astype(np.int64)

    def food_witness(fn):
        a3 = a0.copy()
        assert fn(a3) is not False
        bad = [dict(x) for x in rows]
        bad[R0]["food_lost_total"] = int(a3[:, 66].sum())
        assert (a3 >= 0).all()
        P = np.concatenate([[0], a3[:n_act - 1, 68]])                    # recurrence intact on every active row
        assert np.array_equal(a3[:n_act, 68], P + R.FOOD - a3[:n_act, 66] - a3[:n_act, 67])
        a2 = dict(audits)
        a2[k0] = a3
        _rejects(bad, counts, a2)

    C8 = R.CATCH                              # rung 16a: food moves in whole catches

    def eaten_not_strategy(a):                # eaten +8 and all later stocks -8: only "strategy food = eaten" breaks
        g = int(np.nonzero(np.minimum.accumulate(a[:n_act, 68][::-1])[::-1] >= C8)[0][0])
        a[g, 67] += C8
        a[g:n_act, 68] -= C8
    food_witness(eaten_not_strategy)

    def lost_above_F(a):                      # lost > F; compensated through eaten (with strategy food) and, if
        mins = np.minimum.accumulate(a[:n_act, 68][::-1])[::-1]     # needed, all later stocks
        for g in range(n_act):
            d = R.FOOD + C8 - int(a[g, 66])
            from_eat = min(d, int(a[g, 67]))
            rest = d - from_eat
            if mins[g] >= rest and (a[g:n_act, 68] - rest >= a[g:n_act, 71]).all():
                a[g, 66] += d
                a[g, 67] -= from_eat
                left = from_eat
                for t in range(3):
                    take = min(left, int(a[g, 40 + t]))
                    a[g, 40 + t] -= take
                    left -= take
                assert left == 0
                a[g:n_act, 68] -= rest
                return True
        return False
    food_witness(lost_above_F)

    def stock_above_empty(a):                 # stock > 4 x empty cells; compensated through lost, then eaten and the
        for g in range(n_act):                # strategy food (sums kept), so the recurrence and other rules hold
            d = int(R.CELLCAP * (R.N - cn0[g, 2]) - a[g, 68] + C8)
            if d <= 0 or d > int(a[g, 66]) + int(a[g, 67]):
                continue
            a[g:n_act, 68] += d
            dl = min(d, int(a[g, 66]))
            a[g, 66] -= dl
            rest = d - dl
            a[g, 67] -= rest
            for t in range(3):
                take = min(rest, int(a[g, 40 + t]))
                a[g, 40 + t] -= take
                rest -= take
            assert rest == 0
            return True
        return False
    food_witness(stock_above_empty)

    def strategy_food_bound(a):               # food moved between strategies (sum kept): one strategy above 4 x count
        pop = np.c_[cn0[:-1, 1], cn0[:-1, 2] - cn0[:-1, 0] - cn0[:-1, 1], cn0[:-1, 0]]     # ALLC, DISC, ALLD
        for g in range(n_act):
            for t in range(3):
                if pop[g, t] == 0:
                    continue
                d = int(R.CELLCAP * pop[g, t] - a[g, 40 + t] + C8)
                for u in range(3):
                    if u != t and a[g, 40 + u] >= d > 0:
                        a[g, 40 + t] += d
                        a[g, 40 + u] -= d
                        return True
        return False
    food_witness(strategy_food_bound)
    # sharing (rung 13)
    for fld, val in (("share", False), ("unable_allc_total", None), ("unable_disc_total", None)):
        bad = [dict(x) for x in rows]
        bad[R0][fld] = val if val is not None else bad[R0][fld] + 1
        _rejects(bad, counts, audits)

    bad = [dict(x) for x in rows]
    bad[R0]["pdeath"] = 0.05
    _rejects(bad, counts, audits)
    # foraging (rung 14)
    for fld, val in (("forage", False), ("forage_food_total", None)):
        bad = [dict(x) for x in rows]
        bad[R0][fld] = val if val is not None else bad[R0][fld] + 1
        _rejects(bad, counts, audits)
    gpos = int(np.nonzero(a0[:n_act, 71] > 0)[0][0])
    a3 = a0.copy()
    a3[gpos, 71] = 0                                   # a positive destination-food total replaced by 0
    a2 = dict(audits)
    a2[k0] = a3
    _rejects(rows, counts, a2)                          # in range for every bound; caught by the saved total
    # unable columns changed on one row without updating the saved totals
    for col, fld in ((69, "unable_allc_total"), (70, "unable_disc_total")):
        a3 = a0.copy()
        a3[n_act - 1, col] += 1
        a2 = dict(audits)
        a2[k0] = a3
        _rejects(rows, counts, a2)
    # recurrence only: one active row's stock +1 (within the empty-cell bound), nothing else changed
    gr = int(np.nonzero(a0[:n_act, 68] + C8 <= R.CELLCAP * (R.N - cn0[:n_act, 2]))[0][0])
    a3 = a0.copy()
    a3[gr, 68] += C8
    a2 = dict(audits)
    a2[k0] = a3
    _rejects(rows, counts, a2)


def _find_late_extinction(monkeypatch, tmp_path):
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model
    for seed in range(200, 400):
        x = model.run(R.Q, R.O, R.E, R.A, 0.001, R.MAIN, 0, seed, gens=60, n=25, pe=R.P_EMP, r=R.R_REP,
                      memory=True, lam=R.LAM, kappa=R.KAPPA, food=8, starve=True, theta=R.THETA, free_space=True, ro=R.RO, fcap=R.FCAP, share=R.SHARE, forage=R.FORAGE, pdeath=R.PDEATH, catch=R.CATCH,
                      space=True, grid=(5, 5), genes=R.GENES, sigma=R.SIGMA, rand_place=R.RAND_PLACE)[10]
        if x > 3:
            return seed, x
    raise AssertionError("no late extinction found")


def test_extinction_full_path_fails_both_endpoints(monkeypatch, tmp_path):
    seed, x = _find_late_extinction(monkeypatch, tmp_path)
    rows, counts, audits = _small(monkeypatch, tmp_path, seeds=(seed,), N=25, FOOD=8, GENS=60, G_END=x - 2,
                                  WIN=(x - 1, 60), GRID=(5, 5))
    _validate(rows, counts, audits)
    t = next(r for r in rows if r["arm"] == "test")
    assert t["extinct_at"] == x and t["coop_g500"] is not None and t["coop_window"] is None
    xs = R.extra_summaries(rows, counts, audits, _GS)                  # rung 15: terminal cleanup reported separately
    au_t = np.asarray(audits[(t["condition"], "test", t["seed"])]).astype(np.int64)
    assert xs["test"]["terminal_cleanup_total"] == int(au_t[x - 1, 55]) and 0 < au_t[x - 1, 55] < 3
    monkeypatch.setattr(R, "T_MIN", 1)
    monkeypatch.setattr(R, "SH_MAX", 1)
    _, tj, _, _ = R.verdict(rows)
    assert tj == 0                                                # extinct after G_END: still fails
    k = (t["condition"], "test", seed)
    a2 = dict(audits)
    a2[k] = np.asarray(a2[k]).copy()
    a2[k][x, 9] = 1                                               # a non-zero inactive row
    _rejects(rows, counts, a2)
    for col in (66, 67, 68):                                      # a non-zero located-food column on an inactive row
        a2 = dict(audits)
        a2[k] = np.asarray(audits[k]).copy()
        a2[k][x, col] = 1
        _rejects(rows, counts, a2)
    c2 = dict(counts)
    c2[k] = np.asarray(c2[k]).copy()
    c2[k][x + 1] = (0, 1, 5)                                      # an active state after the marker
    _rejects(rows, c2, audits)
    bad = [dict(r) for r in rows]
    next(r for r in bad if r["arm"] == "test")["extinct_at"] = -1  # marker removed
    _rejects(bad, counts, audits)


def test_endpoint_indexing():
    c = np.zeros((4001, 3), np.int64)
    c[:, 2] = 100
    c[:, 0] = 50                                                  # share 0.5 everywhere
    c[1000, 0] = 10                                               # state 1,000: 0.9
    c[3001:4001, 0] = 0                                           # window 3,001-4,000: 1.0
    g, w, _ = R.endpoints(c)
    assert g == 0.9 and w == 1.0
    c[3000, 0] = 100
    assert R.endpoints(c)[1] == 1.0                               # state 3,000 outside the window
    c[4000, 2] = 0
    assert R.endpoints(c)[1] is None                              # an empty state in the window: undefined


def test_verdict_rules():
    def rows_for(test, sh, ext=()):
        rr = [dict(condition="main", arm="test", seed=s, coop_g500=a, coop_window=b, check_mismatch=0,
                   sanity_violations=0, extinct_at=(3500 if i in ext else -1))
              for i, (s, (a, b)) in enumerate(zip(R.SEEDS, test))]
        rr += [dict(condition="main", arm="shuffled", seed=s, coop_g500=a, coop_window=b, check_mismatch=0,
                    sanity_violations=0, extinct_at=-1) for s, (a, b) in zip(R.SEEDS, sh)]
        return rr
    good, bad = (0.9, 0.9), (0.01, 0.01)
    assert R.verdict(rows_for([good] * 80 + [bad] * 20, [bad] * 100))[0] == "MET"
    assert R.verdict(rows_for([good] * 79 + [bad] * 21, [bad] * 100))[0] == "NOT MET"
    assert R.verdict(rows_for([good] * 100, [good] * 21 + [bad] * 79))[0] == "NOT MET"
    assert R.verdict(rows_for([good] * 80 + [bad] * 20, [bad] * 100, ext=(0,)))[0] == "NOT MET"
    assert R.verdict(rows_for([good] * 80 + [(None, None)] * 20, [(None, None)] * 100))[0] == "MET"


def test_summaries_run(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path, seeds=(4401, 4402), FOOD=24, GENS=110, WIN=(11, 110))
    d = R.describe(rows)
    x = R.extra_summaries(rows, counts, audits, _GS)
    assert d["main_test"]["runs"] == 2 and x["test"]["unfunded_births_alld"] == 0
    assert 0 <= x["test"]["empty_share_of_capacity"] <= 1 and x["test"]["generations_budget_limited"] > 0
    assert 0 <= x["test"]["skipped_turn_share"] <= 1 and abs(sum(x["test"]["placement_tier_shares_r1_r2_any"]) - 1) < 1e-9
    assert x["test"]["assort_coop_focal_window"] is not None
    for arm in ("test", "shuffled"):                         # rung 15's summaries, recomputed exactly
        rr = [r for r in rows if r["arm"] == arm]
        act = [np.asarray(audits[(r["condition"], arm, r["seed"])]).astype(np.int64) for r in rr]
        act = [a_[a_[:, 47] > 0] for a_ in act]
        nt = sum(int(a_[:, 47].sum()) for a_ in act)
        births = sum(int(a_[:, 52].sum()) for a_ in act)
        assert x[arm]["turnover_births_per_individual_step"] == births / nt
        assert x[arm]["replacement_time_proxy"] == 1.0 / (births / nt)
        assert x[arm]["background_deaths_per_individual_step"] == sum(int((a_[:, 48] - a_[:, 49]).sum()) for a_ in act) / nt
        assert x[arm]["starvation_deaths_per_individual_step"] == sum(int(a_[:, 43:46].sum()) for a_ in act) / nt
        assert x[arm]["steps_more_than_half_starving"] == sum(int((2 * a_[:, 43:46].sum(1) > a_[:, 47]).sum()) for a_ in act)
        assert x[arm]["cumulative_births_per_capacity"] == births / (R.N * len(rr))
        assert x[arm]["terminal_cleanup_total"] == 0                    # no extinction in this fixture
        assert x[arm]["background_deaths_per_individual_step"] > 0
    for arm in ("test", "shuffled"):                         # exact changed summaries (rung 11)
        act = [np.asarray(audits[(r["condition"], arm, r["seed"])]).astype(np.int64) for r in rows if r["arm"] == arm]
        act = [a_[a_[:, 47] > 0] for a_ in act]
        enc = sum(int(a_[:, 9].sum()) for a_ in act)
        assert x[arm]["candidates_per_encounter"] == sum(int(a_[:, 64].sum()) for a_ in act) / enc
        assert x[arm]["observers_per_encounter"] == sum(int(a_[:, 65].sum()) for a_ in act) / enc
        assert x[arm]["observers_per_encounter"] < x[arm]["candidates_per_encounter"] <= 7
        mv = sum(int(a_[:, 63].sum()) for a_ in act)
        assert x[arm]["moves_per_individual"] == mv / sum(int(a_[:, 55].sum()) for a_ in act)
        assert any((a_[:, 54] != a_[:, 55]).any() for a_ in act)     # columns differ, so a column-54 bug would fail
        rows_ = sum(len(a_) for a_ in act)
        assert x[arm]["food_lost_share"] == sum(int(a_[:, 66].sum()) for a_ in act) / (R.FOOD * rows_)
        assert x[arm]["food_eaten_share"] == sum(int(a_[:, 67].sum()) for a_ in act) / (R.FOOD * rows_)
        assert x[arm]["mean_standing_stock"] == float(np.mean(np.concatenate([a_[:, 68] for a_ in act])))
        assert x[arm]["food_lost_share"] != x[arm]["food_eaten_share"]


def test_one_attempt(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "DATA", tmp_path)
    monkeypatch.setattr(R, "git_state", lambda: ("abc", True))
    (tmp_path / "rung17a2.attempt").write_text("x")
    with pytest.raises(SystemExit):
        R.main()


_REAL_RUN_ONE = R.run_one


def _flaky(job):
    if job[2] == 4401 and job[1] == "shuffled":
        raise RuntimeError("boom")
    return _REAL_RUN_ONE(job)


def _bad(job):
    raise ValueError("stored-view check failed")


def _sleep_after_heartbeat(job):
    hb = R._hb_path(job)
    hb.write_text("0 0.0\n")
    time.sleep(30)
    return _REAL_RUN_ONE(job)


def _sleep_without_heartbeat(job):
    time.sleep(30)
    return _REAL_RUN_ONE(job)


def _stage(monkeypatch, tmp_path, run_one=None, budget=None, stall=None):
    if stall is not None:
        monkeypatch.setattr(R, "STALL_S", stall)
    monkeypatch.setattr(R, "POLL_S", 0.5)
    for k, v in dict(N=40, FOOD=40, GENS=20, G_END=5, WIN=(11, 20), SEEDS=(4400, 4401), DATA=tmp_path, WORKERS=2, GRID=(8, 5)).items():
        monkeypatch.setattr(R, k, v)
    monkeypatch.setattr(R, "git_state", lambda: ("abc", True))
    monkeypatch.setattr(R, "benchmark", lambda: (1.0, 0.0))
    if run_one is not None:
        monkeypatch.setattr(R, "run_one", run_one)
    if budget is not None:
        monkeypatch.setattr(R, "BUDGET_CPU_H", budget)
    return R.main()


def test_stage_completes_and_keeps_per_run_files(monkeypatch, tmp_path):
    res = _stage(monkeypatch, tmp_path)
    assert res["verdict"] in ("MET", "NOT MET") and len(list((tmp_path / "runs").glob("*.npz"))) == 4


def test_failing_run_stops_with_no_verdict_and_keeps_outputs(monkeypatch, tmp_path):
    res = _stage(monkeypatch, tmp_path, run_one=_flaky)
    assert res["verdict"].startswith("NO VERDICT (stopped") and "boom" in res["verdict"]
    assert (tmp_path / "rung17a2_summary.json").exists() and len(list((tmp_path / "runs").glob("*.npz"))) >= 1


STOCK_MSG = "stock check failed (stock changed during the transition)"
LOCATED_MSG = "located-food check failed"
CATCH_MSG = "located-food check failed (catches)"
SHARING_MSG = "sharing check failed"
SHARING_COUNT_MSG = "sharing check failed (unable counters differ from the execution failures)"


def _boom_stock(job):
    raise ValueError(STOCK_MSG)


def _boom_located(job):
    raise ValueError(LOCATED_MSG)


def _boom_catch(job):
    raise ValueError(CATCH_MSG)


def _boom_sharing(job):
    raise ValueError(SHARING_MSG)


def _boom_sharing_count(job):
    raise ValueError(SHARING_COUNT_MSG)


def test_model_food_check_messages_are_invalidating(monkeypatch, tmp_path):
    import re
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model
    src = open(model.__file__).read()
    msgs = [m for m in re.findall(r'raise ValueError\("([^"]*)"\)', src)
            if ("stock" in m or "located" in m or "sharing" in m) and "needs" not in m]
    assert set(msgs) == {STOCK_MSG, LOCATED_MSG, CATCH_MSG, SHARING_MSG, SHARING_COUNT_MSG}
    for i, fn in enumerate((_boom_stock, _boom_located, _boom_catch, _boom_sharing, _boom_sharing_count)):
        d = tmp_path / f"s{i}"
        d.mkdir()
        res = _stage(monkeypatch, d, run_one=fn)
        assert res["verdict"].startswith("INVALID"), res["verdict"]


def test_check_failure_is_invalid(monkeypatch, tmp_path):
    res = _stage(monkeypatch, tmp_path, run_one=_bad)
    assert res["verdict"].startswith("INVALID") and "check failed" in res["verdict"]


def test_budget_stop(monkeypatch, tmp_path):
    res = _stage(monkeypatch, tmp_path, budget=1e-9)
    assert res["verdict"].startswith("NO VERDICT (stopped: stage passed")


def test_stale_heartbeat_stops(monkeypatch, tmp_path):
    t0 = time.time()
    res = _stage(monkeypatch, tmp_path, run_one=_sleep_after_heartbeat, stall=2.0)
    assert res["verdict"].startswith("NO VERDICT (stopped") and "heartbeat" in res["verdict"]
    assert time.time() - t0 < 25 and (tmp_path / "rung17a2_summary.json").exists()


def test_no_first_heartbeat_stops(monkeypatch, tmp_path):
    t0 = time.time()
    res = _stage(monkeypatch, tmp_path, run_one=_sleep_without_heartbeat, stall=2.0)
    assert res["verdict"].startswith("NO VERDICT (stopped") and "no progress" in res["verdict"]
    assert time.time() - t0 < 25


def test_watcher_exception_stops_and_writes_summary(monkeypatch, tmp_path):
    calls = {"n": 0}
    real_wait = R.wait

    def bad_wait(*a, **k):
        calls["n"] += 1
        if calls["n"] > 1:
            raise RuntimeError("watcher broke")
        return real_wait(*a, **k)

    monkeypatch.setattr(R, "wait", bad_wait)
    res = _stage(monkeypatch, tmp_path)
    assert res["verdict"].startswith("NO VERDICT (stopped: watcher interrupted")
    assert (tmp_path / "rung17a2_summary.json").exists()




def test_refuses_non_fork(monkeypatch):
    import multiprocessing
    monkeypatch.setattr(multiprocessing, "get_start_method", lambda: "spawn")
    with pytest.raises(SystemExit, match="forked"):
        R.main()




def test_launch_gate(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "DATA", tmp_path)
    monkeypatch.setattr(R, "git_state", lambda: ("abc", True))
    monkeypatch.setattr(R, "benchmark", lambda: (1.0, 200.5))
    with pytest.raises(SystemExit, match="not launched"):
        R.main()
    assert not (tmp_path / "rung17a2.attempt").exists()




def test_check_unable_each_rule_isolated():
    """Synthetic inputs: every clause of rung 17a's unable-help rules fails on its own."""
    pv_c, pv_d, pv_a = np.array([3, 2]), np.array([5, 4]), np.array([2, 2])
    sk_c, sk_d, sk_a = np.array([0, 10]), np.array([0, 0]), np.array([0, 0])
    un_c, un_d, un_a = np.array([2, 1]), np.array([3, 2]), np.array([1, 0])
    intended = np.array([10, 10])
    base = {"unable_allc_total": 3, "unable_disc_total": 5, "unable_alld_total": 1, "exec_fail": 100,
            "g1_exec_fail": 100}
    args = lambda uc, ud, ua, it: (uc, ud, ua, pv_c, pv_d, pv_a, sk_c, sk_d, sk_a, it)
    R.check_unable("k", base, *args(un_c, un_d, un_a, intended))

    def rej(r=None, uc=un_c, ud=un_d, ua=un_a, it=intended):
        with pytest.raises(ValueError):
            R.check_unable("k", dict(base, **(r or {})), *args(uc, ud, ua, it))
    rej(uc=np.array([2, 11]), r={"unable_allc_total": 13}, it=np.array([10, 30]))   # ALLC lineage above turns
    rej(ud=np.array([3, 41]), r={"unable_disc_total": 44}, it=np.array([10, 50]))   # DISC lineage above turns
    rej(ua=np.array([1, 21]), r={"unable_alld_total": 22}, it=np.array([10, 30]))   # ALLD lineage above turns
    rej(r={"unable_allc_total": 4})                                                 # saved totals differ
    rej(r={"unable_disc_total": 6})
    rej(r={"unable_alld_total": 2})
    rej(it=np.array([5, 10]))                                                       # above intended helps (6 > 5)
    rej(r={"exec_fail": 8})                                                         # run above failures (9)
    rej(r={"g1_exec_fail": 5})                                                      # generation 1 above failures (6)


def test_check_genes_audit_rules(monkeypatch):
    """Synthetic gene states and columns: each clause of check_genes_audit fails on its own."""
    monkeypatch.setattr(R, "GENS", 3)
    monkeypatch.setattr(R, "N", 10)
    gs = np.array([[0.9, 0.1, 0.8, 0.1, 0.1, 0.0], [0.9, 0.1, 0.8, 0.1, 0.1, 0.0], [0.85, 0.05, 0.8, 0.0, 0.1, 0.1],
                   [0.85, 0.05, 0.8, 0.0, 0.1, 0.1]])
    gh = np.array([[1, 3, 4, 2, 0, 8, 7, 1], [0, 2, 5, 3, 0, 7, 6, 1], [2, 4, 6, 1, 0, 9, 8, 1]])
    births, enc = np.array([3, 2, 4]), np.array([10, 10, 10])
    r = {"condition": "main", "mutants_total": 3, "mutants_max_gen": 2, "births_eligible_total": 9, "helps": 21,
         "exec_fail": 3, "g1_helps": 7, "g1_exec_fail": 1}
    call = lambda r_=r, gs_=gs, gh_=gh, b_=births, n_act=3, term=False, c=(15, 6, 4, 2): R.check_genes_audit(
        "k", r_, gs_, gh_, b_, n_act, term, enc, *c)
    call()

    def rej(**kw):
        with pytest.raises(ValueError):
            call(**kw)
    g2 = gs.copy(); g2[2, 0] = 1.2
    rej(gs_=g2)                                                     # gene state above 1
    g2 = gs.copy(); g2[2, 2] = 0.7
    rej(gs_=g2)                                                     # class shares not summing to 1
    g2 = gs.copy(); g2[0, 0] = 0.8
    rej(gs_=g2)                                                     # row 0 not the start
    g2 = gs.copy(); g2[3] = np.nan
    rej(gs_=g2)                                                     # NaN on a live state
    rej(gs_=gs.astype(np.float32).astype(np.int64))                 # wrong type
    h2 = gh.copy(); h2[0, 0] = 4
    rej(gh_=h2, r_=dict(r, mutants_total=6, mutants_max_gen=4))     # mutants above eligible births
    h2 = gh.copy(); h2[1, 1] = 3
    rej(gh_=h2, r_=dict(r, births_eligible_total=10))               # eligible births != births
    h2 = gh.copy(); h2[0, 5] = 9
    rej(gh_=h2)                                                     # intended + refusals != encounters
    h2 = gh.copy(); h2[1, 6] += 1; h2[1, 7] -= 1
    rej(gh_=h2)                                                     # a row's helps changed: total differs
    h2 = gh.copy(); h2[1, 6] += 1; h2[2, 6] -= 1
    rej(gh_=h2)                                                     # helps + failures + refusals != encounters
    rej(r_=dict(r, helps=22))                                       # help total differs from the counter
    rej(r_=dict(r, g1_exec_fail=2))                                 # generation-1 failures differ
    h2 = gh.copy(); h2[0, 2] = 11
    rej(gh_=h2, c=(22, 6, 11, 2))                                   # consultations above encounters
    rej(c=(16, 6, 4, 2))                                            # consultation total differs from the counter
    rej(c=(15, 7, 4, 2))                                            # refusal total differs
    rej(c=(15, 6, 5, 2))                                            # generation-1 consultations differ
    rej(r_=dict(r, mutants_total=4))
    rej(r_=dict(r, births_eligible_total=8))
    # extinct at state 3: states 3.. NaN, terminal row without gene draws
    g3 = gs.copy(); g3[3] = np.nan
    h3 = gh.copy(); h3[2, 0] = 0; h3[2, 1] = 0
    r3 = dict(r, mutants_total=1, mutants_max_gen=1, births_eligible_total=5)
    call(r_=r3, gs_=g3, gh_=h3, term=True)
    h4 = h3.copy(); h4[2, 1] = 1
    rej(r_=dict(r3, births_eligible_total=6), gs_=g3, gh_=h4, term=True)   # gene draws at the extinct transition
    rej(r_=r3, gs_=gs, gh_=h3, term=True)                                  # live value after extinction


def test_check_forage_column_rules():
    fg = np.array([8, 0, 8])
    mv = np.array([2, 0, 2])
    stock = np.array([16, 8, 8])
    base = {"forage_food_total": 16}
    R.check_forage_column("k", base, fg, mv, stock)

    def rej(fg_=fg, mv_=mv, st_=stock, r=None):
        with pytest.raises(ValueError):
            R.check_forage_column("k", dict(base, **(r or {})), fg_, mv_, st_)
    rej(fg_=np.array([24, 0, 0]), st_=np.array([24, 8, 8]), r={"forage_food_total": 24})   # 24 > 8 x 2
    rej(st_=np.array([0, 8, 8]))                                        # 8 > standing stock 0
    rej(fg_=np.array([8, 8, 0]), st_=np.array([16, 8, 8]))              # food without moves (row 1; implied by
    # fg <= 8 x moves with non-negative columns, kept as an explicit message)
    rej(r={"forage_food_total": 24})                                    # saved total differs

def test_check_survival_rules():
    u = (np.array([3, 0]), np.array([2, 1]), np.array([5, 4]))
    s_ = (np.array([3, 0]), np.array([1, 1]), np.array([4, 2]))
    R.check_survival("k", np.array([10, 5]), *u, *s_)

    def rej(fT=np.array([10, 5]), su=s_):
        with pytest.raises(ValueError):
            R.check_survival("k", fT, *u, *su)
    rej(fT=np.array([10, 6]))                                            # target column is not U
    rej(su=(np.array([4, 0]), np.array([1, 1]), np.array([4, 2])))       # ALLD survivors above non-starved
    rej(su=(np.array([3, 0]), np.array([3, 1]), np.array([4, 2])))       # ALLC
    rej(su=(np.array([3, 0]), np.array([1, 1]), np.array([4, 5])))       # DISC
    R.check_survival("k", np.array([10, 5]), *u, np.array([0, 0]), np.array([0, 0]), np.array([0, 0]))  # no target


def test_check_located_food_each_clause():
    N, F = R.N, R.FOOD
    pv_c, pv_d, pv_a = np.array([3, 3]), np.array([40, 40]), np.array([2, 2])
    pv_n = pv_c + pv_d + pv_a
    fd = np.array([[8, 48, 0], [8, 56, 8]])
    f_eat = fd.sum(1)
    f_lost = np.array([8, 16])
    f_stock = np.array([F - 8 - f_eat[0], 0])
    f_stock[1] = f_stock[0] + F - 16 - f_eat[1]
    R.check_located_food("k", f_lost, f_eat, f_stock, fd, pv_n, pv_c, pv_d, pv_a)

    def rej(**kw):
        args = dict(f_lost=f_lost, f_eat=f_eat, f_stock=f_stock, fd=fd, pv_n=pv_n, pv_c=pv_c, pv_d=pv_d, pv_a=pv_a)
        args.update(kw)
        with pytest.raises(ValueError):
            R.check_located_food("k", *args.values())
    rej(pv_c=np.array([0, 3]), pv_n=np.array([42, 45]))                 # ALLC food 8 > 8 x 0
    rej(pv_d=np.array([5, 40]), pv_n=np.array([10, 45]))                # DISC food 48 > 8 x 5
    rej(pv_a=np.array([2, 0]), pv_n=np.array([45, 43]))                 # ALLD food 8 > 8 x 0
    fd2 = fd.copy(); fd2[0, 0] += 8
    rej(fd=fd2)                                                         # strategy food does not sum to eaten
    rej(f_lost=np.array([F + 8, 16]), f_stock=f_stock - F)              # lost above F (recurrence kept)
    st2 = f_stock.copy(); st2[1] += 8
    rej(f_stock=st2)                                                    # recurrence
    rej(pv_n=np.array([N, 45]))                                         # stock above 8 x empty cells (0 empty)
    fd3 = fd.copy(); fd3[1, 1] -= 4; fd3[1, 2] += 4
    rej(fd=fd3)                                                         # strategy split not in whole catches
    rej(f_lost=f_lost + np.array([4, 0]), f_stock=f_stock - 4)          # lost and stock not in whole catches


def test_forage_column_whole_catches():
    R.check_forage_column("k", {"forage_food_total": 16}, np.array([8, 8]), np.array([1, 2]), np.array([8, 16]))
    with pytest.raises(ValueError):                                     # not whole catches (bounds kept)
        R.check_forage_column("k", {"forage_food_total": 16}, np.array([4, 12]), np.array([1, 2]), np.array([8, 16]))
    with pytest.raises(ValueError):                                     # above 8 x moves
        R.check_forage_column("k", {"forage_food_total": 24}, np.array([16, 8]), np.array([1, 2]), np.array([16, 16]))


def test_gene_check_messages_are_invalidating():
    """Every failure raised by the rung-17a gene code is classified INVALID by the watcher's rule."""
    import re
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model
    src = open(model.__file__).read()
    msgs = {m for m in re.findall(r'raise ValueError\("([^"]*)"\)', src)
            if any(w in m for w in ("decision", "gene", "label", "generalized")) and "need" not in m}
    assert msgs == {"decision check failed", "gene check failed", "generalized standing sanity rule violated",
                    "label mutation check failed (labels are founder lineages)"}
    for m in msgs:
        assert "check failed" in m or "sanity rule violated" in m


def test_gene_endpoint_indexing():
    gs = np.full((4001, 6), 0.5)
    gs[1000, 0] = 0.9                                             # state 1,000
    gs[3001:4001, 0] = 1.0                                        # window 3,001-4,000
    g, w, _ = R.gene_endpoints(gs)
    assert g == 0.9 and w == 1.0
    gs[3000, 0] = 0.0
    assert R.gene_endpoints(gs)[1] == 1.0                         # state 3,000 outside the window
    gs[4000, 0] = np.nan
    assert R.gene_endpoints(gs)[1] is None                        # an extinct state in the window: undefined
    gs[1000, 0] = np.nan
    assert R.gene_endpoints(gs)[0] is None


def test_gene_summaries_are_validated(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path, seeds=(4405, 4408), FOOD=24)
    _validate(rows, counts, audits)
    for fld, val in (("win_mean_b", 99.0), ("win_share_disc", -10.0), ("win_mean_g", None)):
        bad = [dict(x) for x in rows]
        bad[0][fld] = val if val is not None else bad[0][fld] + 1e-6
        _rejects(bad, counts, audits)
    bad = [dict(x) for x in rows]
    bad[0]["final_b_deciles"] = [99.0] * 9
    _rejects(bad, counts, audits)
    k = (rows[0]["condition"], rows[0]["arm"], rows[0]["seed"])
    f2 = dict(_FIN)
    G, B = _FIN[k]
    B2 = np.asarray(B).copy()
    B2[0] = 1.5
    f2[k] = (G, B2)
    with pytest.raises(ValueError):
        _validate(rows, counts, audits, fin=f2)
    f2[k] = (np.asarray(G)[:-1], B)
    with pytest.raises(ValueError):
        _validate(rows, counts, audits, fin=f2)
    with pytest.raises(ValueError):
        R.validate(rows, counts, audits, _GS)                     # final genes missing


def test_validate_rejects_missing_or_false_rand_place(monkeypatch, tmp_path):
    rows, counts, audits = _small(monkeypatch, tmp_path, seeds=(4405, 4411), FOOD=24)
    _validate(rows, counts, audits)
    for val in (False, None, "True"):
        bad = [dict(r) for r in rows]
        if val is None:
            del bad[0]["rand_place"]
        else:
            bad[0]["rand_place"] = val
        _rejects(bad, counts, audits)
