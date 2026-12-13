import json

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_decisions_per_life import run as d


@pytest.mark.parametrize("grades,want", [
    ("hhhhhhhh", "no threshold"), ("hhhbffff", "threshold"), ("hhhhhhhf", "threshold"), ("hhfhffff", "unclear"), ("bhhhffff", "unclear"),
    ("hhhhbbbb", "unclear"), ("hfffffff", "threshold"), ("hhffffbf", "unclear")])
def test_threshold(grades, want):
    assert d.threshold([{"h": "holds", "f": "fails", "b": "between"}[g] for g in grades]) == want


def fake(kept_at):
    rows = []
    for o, k in d.values():
        for a, n in d.RUNS.items():
            for i in range(n):
                g = 0.99 if a == "test" and i < kept_at(o, k) else 0.1
                rows.append({"o": o, "k": k, "arm": a, "seed": d.SEED0 + i, "g_early": g, "g_late": g, "b_late": 0.0, "n_late": 2000.0,
                             "reports_per_birth": 400 * o, "decisions_per_birth": 7.0 * k, "unable": 0.0})
    return rows


def test_judge():
    v = d.judge(fake(lambda o, k: 20 if o >= 0.02 and k > 1 else 4))
    json.dumps(v)
    assert v["seen"] == "threshold" and v["place"]["holds_at"]["o"] == 0.02 and v["place"]["fails_at"]["o"] == 0.01
    assert v["fewer_acts"] == "helping is sensitive to fewer, larger acts" and v["controls_ok"]
    v = d.judge(fake(lambda o, k: 16))
    assert v["seen"] == "no threshold" and v["fewer_acts"].startswith("helping also holds")
    assert d.judge(fake(lambda o, k: 10 if k == 2 else 16))["fewer_acts"] == "unclear"
    x = fake(lambda o, k: 20 if o >= 0.02 else 0)
    for r in x:
        if r["arm"] == "shuffled" and r["o"] == 0.1 and r["seed"] < d.SEED0 + 3:
            r["g_early"] = r["g_late"] = 0.9
    v = d.judge(x)
    assert v["seen"].startswith("invalid") and v["place"] is None and v["fewer_acts"].startswith("helping also holds")
    with pytest.raises(ValueError):
        d.judge(fake(lambda o, k: 16)[:-1])


def test_extinct_is_not_kept():
    assert not d.kept({"g_early": None, "g_late": None}) and not d.kept({"g_early": 0.9, "g_late": None})


def test_observation_changes_only_what_is_seen():
    """Short runs of the real model: reports fall with o, acts per step and the exchange per step do not."""
    few, many = (d.simulate(o, 10, "test", 1, gens=4) for o in (0.01, 0.5))
    assert few[13][:, 1].sum() < 0.05 * many[13][:, 1].sum()
    assert few[17][0].tolist() == many[17][0].tolist() and np.array_equal(few[0][0], many[0][0])
    one = d.simulate(0.5, 1, "test", 1, gens=1)
    assert one[3][2] == pytest.approx(many[3][2] / 10, rel=0.02)  # a tenth of the decisions in the first step
