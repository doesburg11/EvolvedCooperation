import numpy as np

from ecological_models.conformity_after_cooperation import run as R


def series(cheat, copiers=0.5, n=60):
    row = [(1 - cheat) / 2, cheat / 2, (1 - cheat) / 2, cheat / 2, 0.5, copiers]
    return [np.tile(row, (100, 1)) for _ in range(n)]


def cells(m=0.02, r=0.38, rx=0.55, ref=0.5):
    return {c: series(dict(M=m, R=r, RX=rx, N=ref).get(c, 0.4)) for c in R.CELLS}


def combo(i, m, si, cens=0, k=20):
    jobs = [dict(j=x, counts=dict(I=i, M=m, lost=100 - i - m - cens, censored=cens), sizes=[[si, 100]] * 3) for x in range(k)]
    return R.judge_combo(jobs, 0)


UP, DOWN = combo(5, 1, 300), combo(0, 1, 1)


def trials(**kw):
    t = {R.name(c): DOWN for c in range(len(R.COMBOS))} | dict(arises_P_P=UP, lasts_RX_D=UP, lasts_RX_H=UP)
    return t | kw


def test_holds_looks_at_every_late_window():
    x = series(0.1, n=1)[0]
    assert R.holds(x, 0.25)
    x[:50, 1] = 1  # before period 10,000: does not matter
    assert R.holds(x, 0.25)
    x[70, 1] = 0.3
    assert not R.holds(x, 0.25)


def test_long_runs():
    assert R.judge_long(cells())["part"] == "PASSED" and R.judge_long(cells())["majority_copying_needed"]
    assert R.judge_long(cells(m=0.3))["part"] == "FAILED" and R.judge_long(cells(rx=0.1))["part"] == "FAILED"
    assert R.judge_long(cells(ref=0.7))["part"] == "INCONCLUSIVE"
    assert R.judge_long(cells(r=0.03))["majority_copying_needed"] is False
    assert R.judge_long(cells(m=0.3, r=0.45))["majority_copying_needed"] is None  # M itself does not hold


def test_states():
    assert R.state(UP, "up") == R.state(DOWN, "down") == "PASSED"
    assert R.state(DOWN, "up") == R.state(UP, "down") == R.state(combo(1, 1, 100), "down") == "FAILED"
    assert R.state(combo(0, 1, 1, cens=5), "down") == R.state(combo(0, 1, 1, k=5), "down") == "INCONCLUSIVE"


def test_labels():
    ok = R.judge_long(cells())
    assert R.verdict(ok, trials())["label"] == "level 1, dilemma"
    assert R.verdict(R.judge_long(cells(m=0.3)), trials())["label"].startswith("levels 2 and 3")
    assert R.verdict(ok, trials(lasts_M_H=UP))["label"].startswith("level 3")
    assert R.verdict(ok, trials(arises_P_P=DOWN))["label"].startswith("level 2")
    assert R.verdict(ok, trials(arises_RX_P=UP, lasts_RX_D=DOWN))["label"] == "no level"


def test_order():
    x = series(0.9, 0.0, 1)[0]
    x[20:, 1], x[20:, 3] = 0.1, 0.1
    x[40:, 5] = 0.8
    assert R.order(x, 0.5) == "cooperation"
    x[10:, 5] = 0.8
    assert R.order(x, 0.5) == "copiers"
    assert R.order(series(0.9, 0.0, 1)[0], 0.5) == "neither"


def test_registered_seeds_do_not_overlap():
    long = [1_000_000 + 1000 * i + s for i in range(len(R.CELLS)) for s in range(R.SEEDS)] + [1_900_000 + s for s in range(R.RESIDENTS)]
    assert len(set(long)) == len(long) and max(x[3] for x in R.COMBOS) <= 1_000_000


def test_judge_uses_one_cluster_in_part_2_and_ignores_the_order_of_jobs():
    g = np.random.default_rng(0)
    jobs = [dict(j=j, counts=dict(I=0, M=1, lost=99, censored=0), sizes=g.integers(50, 150, (3, 2)).tolist()) for j in range(40)]
    a, b = R.judge(jobs, 0), R.judge(jobs[::-1], 0)
    assert a == b and "kept_out" not in a
    width = lambda x: np.subtract(*x["growth"][200]["ci95"][::-1])  # noqa: E731
    assert width(a) < width(R.judge_combo(jobs, 0))
