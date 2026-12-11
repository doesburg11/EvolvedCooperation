import numpy as np
import pytest

from ecological_models.altruistic_punishment import model, run
from ecological_models.altruistic_punishment.model import C, D, P, Params


def _pay(types, coop, prm, G=None):
    types = np.asarray(types, dtype=np.int8)[None, :]
    coop = np.asarray(coop, dtype=bool)[None, :]
    G = np.ones(1) if G is None else np.asarray([G], float)
    return model.payoffs(types, coop, G, prm)[0]


def test_step1_payoffs_by_hand():
    prm = Params(n=4)
    # P, P, C, D ; the C errs (defects)
    W = _pay([P, P, C, D], [True, True, False, False], prm)
    # P: 1 - c - k/n * 2 defectors (C and D)
    assert W[0] == pytest.approx(1 - 0.2 - 0.2 / 4 * 2)
    # erring C: no cost, punished by 2 punishers
    assert W[2] == pytest.approx(1 - 0.8 / 4 * 2)
    assert W[3] == pytest.approx(1 - 0.8 / 4 * 2)


def test_punisher_does_not_punish_or_pay_for_itself():
    prm = Params(n=3)
    W = _pay([P, C, C], [False, True, True], prm)  # erring punisher, no other punisher, no other defector
    assert W[0] == pytest.approx(1.0)
    assert W[1] == pytest.approx(0.8)


def test_nopun_makes_P_equal_C():
    prm = Params(n=5, p=0.0, k=0.0)
    W = _pay([P, C, D, D, P], [True, True, False, False, True], prm)
    assert W[0] == W[1] == W[4] == pytest.approx(0.8)
    assert W[2] == W[3] == pytest.approx(1.0)


def test_fixed_cost_arm():
    prm = Params(n=4, fixed_cost=True)
    W = _pay([P, C, C, C], [True, True, True, True], prm)  # no defectors, punisher still pays c
    assert W[0] == pytest.approx(1 - 0.2 - 0.2)
    assert W[1] == pytest.approx(0.8)


def test_commons_payoffs_and_calibration():
    prm = Params(n=10, commons=True)
    W = _pay([C] * 9 + [D], [True] * 9 + [False], prm, G=0.5)
    assert W[0] == pytest.approx(1 + 2 * 0.25 * 0.5)
    assert W[9] - W[0] == pytest.approx(0.2)  # lone defector gains c at the all-restraint equilibrium


def test_grass_equilibria():
    prm = Params(n=4, commons=True)
    for rate, eq in ((0.25, 0.5), (0.45, 0.1)):
        G = np.array([0.9])
        for _ in range(500):
            G = model.update_grass(G, np.array([rate]), prm)
        assert G[0] == pytest.approx(eq, abs=1e-6)


def test_conflict_loser_copies_winner_and_keeps_its_grass():
    prm = Params(n=3, N=2, eps=1.0)
    types = np.array([[P, P, P], [D, D, D]], dtype=np.int8)
    rng = np.random.default_rng(0)
    out, nf = model.conflict(types, np.ones(2), rng, prm)
    assert nf == 1
    assert (out == P).all()  # d difference 1 -> the all-P group always wins


def test_conflict_commons_odds_follow_grass():
    prm = Params(n=2, N=2, eps=1.0, commons=True)
    types = np.array([[C, C], [D, D]], dtype=np.int8)
    wins = 0
    rng = np.random.default_rng(1)
    for _ in range(4000):
        out, _ = model.conflict(types, np.array([0.5, 0.1]), rng, prm)
        wins += (out == C).all()
    assert wins / 4000 == pytest.approx(0.7, abs=0.03)


def test_imitation_is_neutral_with_equal_payoffs_and_never_copies_self():
    prm = Params(n=4, N=50, m=0.0)
    rng = np.random.default_rng(2)
    types = np.tile(np.array([C, D, P, C], dtype=np.int8), (50, 1))
    W = np.ones(types.shape)
    changed = 0
    for _ in range(200):
        new = model.imitate(types, W, rng, prm)
        changed += (new != types).sum()
    # model is one of the 3 others (never self); adopt with prob 1/2.
    # Group [C, D, P, C]: others of a different type: C 2/3, D 3/3, P 3/3, C 2/3.
    # Copying self would count as no change and push the total down.
    expected = 200 * 50 * 0.5 * (2 / 3 + 1 + 1 + 2 / 3)
    assert changed == pytest.approx(expected, rel=0.05)


def test_imitation_from_other_groups_only_when_m1():
    prm = Params(n=2, N=2, m=1.0)
    types = np.array([[C, C], [D, D]], dtype=np.int8)
    W = np.array([[1.0, 1.0], [1e9, 1e9]])
    new = model.imitate(types, W, np.random.default_rng(3), prm)
    assert (new[0] == D).all()  # group 0 copies the far richer group 1
    assert (new[1] == D).all()  # group 1 almost never adopts


def test_mutation_rate_and_targets():
    prm = Params(n=100, N=100, mu=0.1)
    types = np.full((100, 100), P, dtype=np.int8)
    out = model.mutate(types, np.random.default_rng(4), prm)
    frac = (out != P).mean()
    assert frac == pytest.approx(0.1, abs=0.01)
    assert set(np.unique(out)) <= {C, D, P}
    assert abs((out == C).sum() - (out == D).sum()) < 0.1 * (out != P).sum()


def test_simulate_reproducible_and_shapes():
    prm = Params(n=4, N=8, periods=50)
    a, b = model.simulate(prm, 7), model.simulate(prm, 7)
    assert a["coop"] == b["coop"] and np.array_equal(a["series"], b["series"])
    assert a["series"].shape == (5, 4)
    assert a["fC"] + a["fP"] + a["fD"] == pytest.approx(1.0)


def test_starts():
    assert (model.initial_types(Params(n=3, start="common")) == P).all()
    t = model.initial_types(Params(n=3))
    assert (t[0] == P).all() and (t[1:] == D).all()
    assert (model.initial_types(Params(n=3, start="allD")) == D).all()


def test_task_cells_and_arm_params_match_prereg():
    t1 = run.step1_tasks()
    assert len(t1) == 260 and len({(c, s) for c, _, s in t1}) == 260
    assert {c for c, _, _ in t1} == {f"{a}_n{n}" for a in ("PUN", "NOPUN") for n in (4, 8, 16, 32, 64, 128)} | {"FIX_n32"}
    cells = run.step2_cells()
    assert len(cells) == 18 and len(set(cells)) == 18
    t2 = run.step2_tasks()
    assert len(t2) == 360 and len({(c, s) for c, _, s in t2}) == 360
    prm = {c: p for c, p, _ in t2}
    assert prm["P2_common_n32"].p == 0.8 and prm["P2_common_n32"].commons
    assert prm["X2_common_n32"].p == 0.0 and prm["X2_common_n32"].k == 0.0
    assert prm["Z2_common_n32"].coin_conflict and prm["Z2_common_n32"].p == 0.8
    n2 = prm["N2_foothold_n32"]
    assert n2.aD == n2.aC and n2.p == n2.k == 0.0 and n2.coin_conflict and n2.start == "foothold"


def test_neutral_arm_has_equal_payoffs():
    prm = run.step2_params("N2", "common", 6)
    W = _pay([C, D, P, P, D, C], [True, False, True, False, False, True], prm, G=0.37)
    assert np.allclose(W, W[0])


def _s1(values):
    rows = []
    for c, v in values.items():
        rows += [{"cell": c, "coop": v, "fP": 0.5} for _ in range(20)]
    return rows


def test_judge_step1_r1_margin_and_r2():
    base = {"NOPUN_n4": 0.6, "NOPUN_n32": 0.1, "NOPUN_n64": 0.1, "NOPUN_n128": 0.1, "PUN_n32": 0.8, "PUN_n64": 0.7}
    v = run.judge_step1(_s1(base))
    assert v["R1"] and v["R2"] and v["verdict"] == "REPLICATED"
    assert not run.judge_step1(_s1({**base, "NOPUN_n4": 0.15}))["R1"]  # margin 0.05 < 0.1
    assert not run.judge_step1(_s1({**base, "NOPUN_n64": 0.31}))["R1"]
    assert not run.judge_step1(_s1({**base, "PUN_n64": 0.39}))["R2"]  # < 0.3 above NOPUN


def _s2(spec):
    """spec: cell -> list of (fD, fD_end, fP, fP_end) per seed (len 20)."""
    rows = []
    for c, per_seed in spec.items():
        for s, (fD, fDe, fP, fPe) in enumerate(per_seed):
            rows.append({"cell": c, "seed": s, "fD": fD, "fD_end": fDe, "fP": fP, "fP_end": fPe,
                         "fC": 1 - fD - fP, "coop": 1 - fD, "grass": 0.4})
    return rows


def test_judge_step2_met_joint_counting_and_neutral_reference():
    good, bad = (0.1, 0.1, 0.6, 0.6), (0.6, 0.6, 0.1, 0.1)
    neutral = [(1 / 3, 1 / 3, 1 / 3, 1 / 3)] * 20
    spec = {"N2_common_n32": neutral, "N2_foothold_n32": neutral,
            "P2_common_n32": [good] * 20, "X2_common_n32": [bad] * 20,
            "P2_foothold_n32": [good] * 20, "X2_foothold_n32": [good] * 6 + [bad] * 14}
    v = run.judge_step2(_s2(spec))
    assert v["level2"]["verdict"] == "MET"
    assert v["level1_foothold"]["verdict"] == "NOT MET"  # control 6/20 > 5
    # 15 seeds keep D out, 15 keep P, but only 10 both -> fails (a)
    disjoint = [good] * 10 + [(0.1, 0.1, 0.1, 0.1)] * 5 + [(0.6, 0.6, 0.6, 0.6)] * 5
    assert run.judge_step2(_s2({**spec, "P2_common_n32": disjoint}))["level2"]["a_P2_out_and_punish"] == 10
    # late collapse: long-run fine, end window not
    late = [(0.1, 0.5, 0.6, 0.6)] * 20
    assert run.judge_step2(_s2({**spec, "P2_common_n32": late}))["level2"]["verdict"] == "NOT MET"
    # D = 0.3 is below 0.5 but not 0.1 below the neutral 1/3 -> not kept out
    drift = [(0.3, 0.3, 0.6, 0.6)] * 20
    assert run.judge_step2(_s2({**spec, "P2_common_n32": drift}))["level2"]["a_P2_out_and_punish"] == 0
    # control also keeps D out -> neutral wording
    v3 = run.judge_step2(_s2({**spec, "X2_common_n32": [good] * 20}))
    assert v3["level2"]["verdict"].startswith("NOT MET under this screen")


def test_step2_refuses_without_replicated_step1(tmp_path):
    with pytest.raises(SystemExit):
        run.main(["step2", "--out", str(tmp_path / "o1")])
    vf = tmp_path / "v.json"
    vf.write_text('{"verdict": "NOT REPLICATED"}')
    with pytest.raises(SystemExit):
        run.main(["step2", "--out", str(tmp_path / "o2"), "--step1-verdict", str(vf)])


def test_end_window_reported():
    r = model.simulate(Params(n=4, N=8, periods=100), 1)
    assert 0 <= r["fD_end"] <= 1 and 0 <= r["fP_end"] <= 1


def test_conflict_does_not_touch_grass_and_handles_many_pairs():
    prm = Params(n=2, N=6, eps=1.0, commons=True)
    types = np.array([[C, C], [D, D], [P, P], [D, D], [C, D], [P, D]], dtype=np.int8)
    G = np.array([0.9, 0.1, 0.5, 0.2, 0.3, 0.7])
    G0 = G.copy()
    out, nf = model.conflict(types, G, np.random.default_rng(5), prm)
    assert nf == 3 and np.array_equal(G, G0)
    rows = {tuple(r) for r in out}
    assert rows <= {tuple(r) for r in types}  # every group is an original group's copy


def test_finite_payoff_bias_in_imitation():
    prm = Params(n=2, N=2, m=0.0)
    types = np.array([[C, D], [C, C]], dtype=np.int8)
    W = np.array([[1.0, 3.0], [1.0, 1.0]])
    adopt0 = 0
    rng = np.random.default_rng(6)
    for _ in range(20000):
        adopt0 += model.imitate(types, W, rng, prm)[0, 0] == D
    assert adopt0 / 20000 == pytest.approx(0.75, abs=0.01)


# ---- step 3: births at an energy threshold ----

def test_step2_replays_committed_run():
    import csv
    from pathlib import Path
    rows = list(csv.DictReader(open(Path(model.__file__).parent / "data/step2/runs.csv")))
    row = next(r for r in rows if r["cell"] == "P2_common_n8" and r["seed"] == "3")
    res = model.simulate(run.step2_params("P2", "common", 8), 3)
    assert res["fD"] == pytest.approx(float(row["fD"]), abs=1e-12)
    assert res["fP_end"] == pytest.approx(float(row["fP_end"]), abs=1e-12)


def test_birth_pays_B_and_replaces_another_group_member():
    prm = Params(n=3, N=2, births=True, commons=True, m=0.0, mu_b=0.0)
    types = np.array([[D, C, C], [P, P, P]], dtype=np.int8)
    E = np.array([[2.7, 0.4, 0.5], [1.0, 1.0, 1.0]])
    t2, E2, nb = model.reproduce(types, E, np.random.default_rng(0), prm)
    assert nb == 1
    assert E2[0, 0] == pytest.approx(0.2)  # parent paid B = 2.5
    assert (t2[0] == D).sum() == 2 and t2[0, 0] == D  # one of the two others replaced
    replaced = int(np.argmax(t2[0, 1:] == D)) + 1
    assert E2[0, replaced] == 0.0
    assert np.array_equal(t2[1], types[1]) and np.array_equal(E2[1], E[1])
    assert np.array_equal(types[0], [D, C, C])  # input not modified


def test_no_birth_below_threshold():
    prm = Params(n=3, N=2, births=True, commons=True)
    types = np.array([[D, C, C], [P, P, P]], dtype=np.int8)
    E = np.full((2, 3), 2.49)
    t2, E2, nb = model.reproduce(types, E, np.random.default_rng(0), prm)
    assert nb == 0 and np.array_equal(t2, types) and np.array_equal(E2, E)


def test_dispersal_goes_to_another_group_and_mutation_rate():
    prm = Params(n=4, N=50, births=True, commons=True, m=1.0, mu_b=0.0)
    types = np.full((50, 4), C, dtype=np.int8)
    types[0] = D
    E = np.zeros((50, 4))
    E[0] = 3.0
    t2, _, nb = model.reproduce(types, E, np.random.default_rng(1), prm)
    assert nb == 4 and (t2[0] == D).all() and 1 <= (t2[1:] == D).sum() <= 4
    prm = Params(n=100, N=100, births=True, commons=True, m=0.0, mu_b=0.2)
    types = np.full((100, 100), P, dtype=np.int8)
    E = np.zeros((100, 100))
    E[:, 0] = 3.0  # one parent per group, so no offspring is overwritten... except by chance never (1 birth/group)
    t2, _, nb = model.reproduce(types, E, np.random.default_rng(2), prm)
    assert nb == 100
    mutants = (t2 != P).sum()
    assert 8 <= mutants <= 34  # Binomial(100, 0.2)
    assert set(np.unique(t2)) <= {C, D, P}


def test_births_group_size_constant_and_energy_bounded():
    prm = run.step3_params("P3", "common", 8)
    prm = Params(**{**prm.as_dict(), "N": 16, "periods": 200})
    res = model.simulate(prm, 5)
    assert res["fC"] + res["fP"] + res["fD"] == pytest.approx(1.0)
    assert 0.3 < res["birth_rate"] < 0.7
    assert model.simulate(prm, 5)["fD"] == res["fD"]  # reproducible


def test_births_selection_direction_without_punishment():
    # no punishment, no conflict, no mutation, no dispersal: over-grazers out-reproduce restrainers in a mixed group
    prm = Params(n=40, N=4, births=True, commons=True, p=0.0, k=0.0, eps=0.0, mu_b=0.0, m=0.0, e=0.0,
                 periods=300, start="common")
    rng = np.random.default_rng(3)
    types = np.full((4, 40), C, dtype=np.int8)
    types[:, :20] = D
    G = np.ones(4)
    E = rng.random(types.shape) * prm.B
    for _ in range(300):
        coop = types != D
        W = model.payoffs(types, coop, G, prm)
        G = model.update_grass(G, model.grazing_rate(coop, prm), prm)
        types, E, _ = model.reproduce(types, E + W, rng, prm)
    assert (types == D).mean() > 0.8


def test_step3_cells_tasks_and_streams():
    cells = run.step3_cells()
    assert len(cells) == 20 and len(set(cells)) == 20
    t3 = run.step3_tasks()
    assert len(t3) == 400 and len({s for _, _, s in t3}) == 400  # every run its own stream
    prm = {c: p for c, p, _ in t3}
    assert all(p.births and p.commons for p in prm.values())
    assert prm["P3_common_n32"].p == 0.8 and prm["P3_common_n32"].m == 0.01 and prm["P3_common_n32"].B == 2.5
    assert prm["X3_common_n32"].p == 0.0 and prm["X3_common_n32"].k == 0.0
    n3 = prm["N3_foothold_n32"]
    assert n3.aD == n3.aC and n3.p == 0.0 and n3.coin_conflict
    assert prm["P3_common_n32_m05"].m == 0.05 and prm["Z3_common_n32"].coin_conflict


def test_judge_step3_verdicts_and_validity():
    good, bad = (0.1, 0.1, 0.6, 0.6), (0.6, 0.6, 0.1, 0.1)
    neutral = [(1 / 3, 1 / 3, 1 / 3, 1 / 3)] * 20
    spec = {"N3_common_n32": neutral, "N3_foothold_n32": neutral,
            "P3_common_n32": [good] * 20, "X3_common_n32": [bad] * 20,
            "P3_foothold_n32": [good] * 14 + [bad] * 6, "X3_foothold_n32": [bad] * 20}
    rows = _s2(spec)
    for r in rows:
        r["birth_rate"] = 0.5
    v = run.judge_step2(rows, tag="3")
    assert v["level2"]["verdict"] == "MET" and v["level1_foothold"]["verdict"] == "NOT MET"
    assert v["V1_neutral_D_in_0.30_0.37"] and v["V2_in_0.35_0.65"]
    assert v["fD_P3_minus_X3_common"]["mean"] == pytest.approx(-0.5)
    rows_bad = _s2({**spec, "N3_common_n32": [(0.5, 0.5, 0.25, 0.25)] * 20})
    for r in rows_bad:
        r["birth_rate"] = 0.9
    v = run.judge_step2(rows_bad, tag="3")
    assert v["level2"]["verdict"].startswith("INVALID") and not v["V2_in_0.35_0.65"]


def test_simultaneous_births_parent_replaced_and_last_writer_wins():
    # n = 2: each parent's only possible target is the other, so both are replaced by the other's offspring
    prm = Params(n=2, N=2, births=True, commons=True, m=0.0, mu_b=0.0)
    types = np.array([[D, P], [C, C]], dtype=np.int8)
    E = np.array([[2.6, 3.0], [0.1, 0.2]])
    t2, E2, nb = model.reproduce(types, E, np.random.default_rng(0), prm)
    assert nb == 2
    assert list(t2[0]) == [P, D]  # child types come from the state before any replacement
    assert list(E2[0]) == [0.0, 0.0]  # both places now hold newborns
    assert np.array_equal(t2[1], types[1]) and np.array_equal(E2[1], E[1])


def test_shared_target_keeps_exactly_one_offspring():
    # n = 3, slots 0 and 1 give birth; whenever both draw slot 2, it holds one of the two child types
    prm = Params(n=3, N=2, births=True, commons=True, m=0.0, mu_b=0.0)
    types = np.array([[D, P, C], [C, C, C]], dtype=np.int8)
    seen = set()
    rng = np.random.default_rng(4)
    for _ in range(300):
        E = np.array([[2.6, 2.6, 0.3], [0.0, 0.0, 0.0]])
        t2, E2, nb = model.reproduce(types, E, rng, prm)
        assert nb == 2 and (t2 != C).sum() >= 2 - 1
        if t2[0, 0] == D and t2[0, 1] == P:  # neither parent replaced: both targeted slot 2
            seen.add(int(t2[0, 2]))
            assert E2[0, 2] == 0.0 and E2[0, 0] == pytest.approx(0.1)
    assert seen == {D, P}  # random order decides which offspring keeps the place


def test_conflict_in_births_copies_types_and_energy_not_grass():
    prm = Params(n=3, N=2, births=True, commons=True, eps=1.0)
    types = np.array([[P, C, P], [D, D, D]], dtype=np.int8)
    E = np.array([[0.1, 0.2, 0.3], [1.1, 1.2, 1.3]])
    G = np.array([1.0, 0.0])  # group 0 wins with probability 1
    G0 = G.copy()
    nf = model.conflict_births(types, E, G, np.random.default_rng(0), prm)
    assert nf == 1
    assert np.array_equal(types[1], [P, C, P]) and np.array_equal(types[0], [P, C, P])
    assert np.array_equal(E[1], [0.1, 0.2, 0.3]) and np.array_equal(E[0], [0.1, 0.2, 0.3])
    assert np.array_equal(G, G0)


def test_energy_never_negative_and_below_two_thresholds():
    prm = Params(n=8, N=16, births=True, commons=True, periods=1)
    rng = np.random.default_rng(9)
    types = model.initial_types(Params(n=8, N=16, start="common"))
    G = np.ones(16)
    E = rng.random(types.shape) * prm.B
    for _ in range(300):
        coop = (types != D) & (rng.random(types.shape) >= prm.e)
        W = model.payoffs(types, coop, G, prm)
        G = model.update_grass(G, model.grazing_rate(coop, prm), prm)
        types, E, _ = model.reproduce(types, E + W, rng, prm)
        assert E.min() >= 0.0 and E.max() < prm.B  # at most one birth per period is ever due


def test_judge_step3_unpaired_bootstrap_v2_alone_and_gate(tmp_path):
    neutral = [(1 / 3, 1 / 3, 1 / 3, 1 / 3)] * 20
    pv = [(0.10 + 0.01 * i, 0.1, 0.6, 0.6) for i in range(20)]  # heterogeneous
    xv = [(0.51 + 0.01 * i, 0.7, 0.1, 0.1) for i in range(20)]  # same spread, same order by index
    spec = {"N3_common_n32": neutral, "N3_foothold_n32": neutral, "P3_common_n32": pv, "X3_common_n32": xv,
            "P3_foothold_n32": pv, "X3_foothold_n32": xv}
    rows = _s2(spec)
    for r in rows:
        r["birth_rate"] = 0.9  # V2 fails alone
    v = run.judge_step2(rows, tag="3")
    assert v["V1_neutral_D_in_0.30_0.37"] and not v["V2_in_0.35_0.65"]
    assert not v["level2"]["verdict"].startswith("INVALID")  # V2 does not void the verdict
    d = v["fD_P3_minus_X3_common"]
    assert d["mean"] == pytest.approx(-0.41)
    # paired by index every difference is -0.41, so a paired bootstrap would give a zero-width interval
    assert 0.04 < d["ci95"][1] - d["ci95"][0] < 0.10
    # V1 failing only in the end window
    rows2 = _s2({**spec, "N3_common_n32": [(1 / 3, 0.5, 1 / 3, 0.25)] * 20})
    for r in rows2:
        r["birth_rate"] = 0.5
    v2 = run.judge_step2(rows2, tag="3")
    assert v2["level2"]["verdict"].startswith("INVALID") and v2["level1_foothold"]["verdict"] == "INVALID"
    vf = tmp_path / "v.json"
    vf.write_text('{"verdict": "NOT REPLICATED"}')
    with pytest.raises(SystemExit):
        run.main(["step3", "--out", str(tmp_path / "o"), "--step1-verdict", str(vf)])
    with pytest.raises(SystemExit):
        run.main(["step3", "--out", str(tmp_path / "o2")])
