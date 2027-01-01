import numpy as np

from ecological_models.conformist_punishment import run as R


def cells(m, r, rx, ref=0.334):
    mk = lambda d, p: [dict.fromkeys(R.KEYS, 0.0) | dict(fD=d, fD_end=d, fP=p, fP_end=p) for _ in range(60)]  # noqa: E731
    return dict(M=mk(m, 0.5), R=mk(r, 0.5), RX=mk(rx, 0.1), N=mk(ref, 0.33))


def jobs(i, m, cens=0, si=1, sm=100, k=20):
    return [dict(j=x, counts=dict(I=i, M=m, lost=100 - i - m - cens, censored=cens), sizes=[[si, sm]] * 3) for x in range(k)]


def test_part_a():
    a = R.judge_a(cells(0.10, 0.22, 0.7))
    assert a["held"] == "PASSED" and a["copying_adds"]
    assert R.judge_a(cells(0.24, 0.22, 0.7))["held"] == "FAILED"
    assert not R.judge_a(cells(0.20, 0.22, 0.7))["copying_adds"]
    assert R.judge_a(cells(0.10, 0.22, 0.7, ref=0.5))["held"] == "INVALID"
    c = cells(0.10, 0.22, 0.05)
    for r in c["RX"]:
        r["fP"] = r["fP_end"] = 0.5
    assert R.judge_a(c)["held"] == "FAILED"  # the control holds too


def test_part_b_and_label():
    out, over = R.judge_combo(jobs(0, 1), 0), R.judge_combo(jobs(5, 1, si=300), 0)
    assert R.part(out, "kept_out") == "PASSED" and R.part(out, "takes_over") == "FAILED"
    assert R.part(over, "takes_over") == "PASSED" and R.part(over, "kept_out") == "FAILED"
    assert R.part(R.judge_combo(jobs(0, 1, cens=5), 0), "kept_out") == "INCONCLUSIVE"
    assert R.part(R.judge_combo(jobs(0, 1, k=6), 0), "kept_out") == "INCONCLUSIVE"  # 6 marker fixations
    a = R.judge_a(cells(0.10, 0.22, 0.7))
    b = dict(M_D=out, M_H=out, M_C=out, RX_D=over, RX_H=over, R_D=out, R_H=over)
    a["keeps"]["R"] = 60
    assert R.verdict(a, b)["label"].startswith("level 2") and R.verdict(a, b)["label_credited_to_majority_copying"]
    assert not R.verdict(a, {**b, "R_H": out})["label_credited_to_majority_copying"]  # random copying does as well
    few = R.judge_combo(jobs(0, 1, k=6), 0)
    assert R.verdict(a, {**b, "R_H": few})["label_credited_to_majority_copying"] is None
    assert R.cheating_matters(jobs(0, 1), jobs(0, 1, si=50))["yes"] and not R.cheating_matters(jobs(0, 1), jobs(0, 1))["yes"]
    assert R.verdict(a, {**b, "RX_H": out})["lasts"] == "FAILED"
    assert R.verdict(R.judge_a(cells(0.24, 0.24, 0.7)), b)["label"] == "no level from this test"
    assert R.judge_combo([dict(j=0, counts=dict(I=0, M=0, lost=100, censored=0), sizes=[[0, 0]] * 3)] * 5, 0)["kept_out"] is False


def test_bootstrap_carries_the_spread_between_residents():
    same = [dict(j=j, sizes=[[10, 100]] * 3) for j in range(2000)]
    differ = [dict(j=j, sizes=[[20 if j % 20 < 10 else 0, 100]] * 3) for j in range(2000)]
    x, y = (R.resample(z, 0) for z in (same, differ))
    assert np.std(x[:, 1, 0] / x[:, 1, 1]) < 1e-9
    assert abs(np.std(y[:, 1, 0] / y[:, 1, 1]) - 0.1 / np.sqrt(20)) < 0.002


def test_newcomer_comparison_ignores_job_order_and_pairs_residents():
    g = np.random.default_rng(0)
    x = [dict(j=j, sizes=[[int(g.integers(1, 9)) * (1 + 9 * (j % 20 < 10)), 100]] * 3) for j in range(200)]
    y = [dict(j=j, sizes=[[v[0] * 2, v[1]] for v in r["sizes"]]) for j, r in enumerate(x)]
    assert R.cheating_matters(x, y) == R.cheating_matters(x[::-1], y[::-1])
    lo, hi = R.cheating_matters(x, y)["ci95"]
    assert 0.4 < lo < 0.5 < hi < 0.6  # residents differ tenfold; drawn together, that spread drops out


def test_residents_used_equally_and_seeds_do_not_overlap():
    assert all(k // R.JOB % R.RESIDENTS == 0 for *_, k in R.COMBOS)
    assert max(k for *_, k in R.COMBOS) < 1_000_000 and R.SEEDS <= 1000 and 1000 * len(R.CELLS) < 900_000
    assert all(k % R.JOB == 0 for *_, k in R.COMBOS)
