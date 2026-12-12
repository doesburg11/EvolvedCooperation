import math

from ecological_models.restrained_grazing.run import (
    DIFF_CELLS,
    TABLE2,
    TABLE3,
    cell_class,
    judge,
    seed_class,
    seed_of,
    tasks,
)


def res(arm, w, g, s, freq=None, extinct=False, R=True, U=True):
    return {"arm": arm, "w": w, "g": g, "seed": s, "extinct": extinct,
            "final_freq": math.nan if extinct else freq, "R_alive_end": R and not extinct,
            "U_alive_end": U and not extinct}


def test_tables_counts_match_prereg():
    flat2 = [v for row in TABLE2 for v in row]
    flat3 = [v for row in TABLE3 for v in row]
    assert (flat2.count(1), flat2.count(0), flat2.count(None)) == (23, 61, 16)
    assert (flat3.count(1), flat3.count(0), flat3.count(None)) == (16, 68, 16)
    assert all(TABLE2[w - 1][g - 1] == 1 and TABLE3[w - 1][g - 1] == 0 for w, g in DIFF_CELLS)
    assert sum(1 for w in range(10) for g in range(10) if TABLE2[w][g] != TABLE3[w][g]) == 7


def test_seed_and_cell_classes():
    assert seed_class(res("T2", 1, 1, 0, 0.95)) == "high"
    assert seed_class(res("T2", 1, 1, 0, 0.94)) == "intermediate"
    assert seed_class(res("T2", 1, 1, 0, 0.05)) == "low"
    assert seed_class(res("T2", 1, 1, 0, 0.3, R=False)) == "low"  # restrained gone, unrestrained alive
    assert seed_class(res("T2", 1, 1, 0, extinct=True)) == "extinct"
    assert cell_class(["high"] * 6 + ["extinct"] * 4) == "fixed"
    assert cell_class(["high"] * 5 + ["extinct"] * 5) == "extinct"
    assert cell_class(["high"] * 5 + ["low"] * 5) == "mixed"
    assert cell_class(["low"] * 6 + ["high"] * 4) == "lost"


def test_tasks_and_seeds_unique():
    ts = tasks()
    assert len(ts) == 100 * (20 + 20) + 60
    seeds = {seed_of(a, 0 if a.startswith("U") else (w - 1) * 10 + g - 1, s) for a, w, g, s, _ in ts}
    assert len(seeds) == len(ts)


def _synthetic(t2_from=TABLE2, t3_from=TABLE3, uni_low=20):
    out = []
    for arm, table in (("T2", t2_from), ("T3", t3_from)):
        for w in range(1, 11):
            for g in range(1, 11):
                v = table[w - 1][g - 1]
                for s in range(10):
                    if v is None:
                        out.append(res(arm, w, g, s, extinct=True))
                    else:
                        out.append(res(arm, w, g, s, 1.0 if v == 1 else 0.0, U=(v != 1)))
    for v in ("V2", "V3"):
        for w in range(1, 11):
            for g in range(1, 11):
                for s in range(5):
                    out.append(res(f"{v}_R", w, g, s, 1.0, U=False))
                    out.append(res(f"{v}_D", w, g, s, 0.0, R=False, extinct=(s < 3)))
    for s in range(20):
        out.append(res("U_mixed", 1, 0, s, 0.0 if s < uni_low else 0.5))
        out.append(res("U_R", 1, 0, s, 1.0, U=False))
        out.append(res("U_D", 1, 0, s, 0.0, R=False))
    return out


def test_judge_perfect_source_replicates():
    v = judge(_synthetic())
    assert v["verdict"] == "REPLICATED", v["criteria"]
    assert v["reported"]["fixed_cells"] == {"T2": 23, "T3": 16}
    assert len(v["reported"]["pure_D_flags"]) == 23 + 16  # every fixed cell flagged: D extinct in 3/5


def test_judge_needs_dispersal_effect():
    v = judge(_synthetic(t3_from=TABLE2))  # random placement no different from local
    assert v["criteria"]["C7"]["met"] is False and v["verdict"] == "NOT REPLICATED"


def test_judge_uniform_world_bar():
    v = judge(_synthetic(uni_low=14))
    assert v["criteria"]["C1"]["met"] is False


def _flip_fixed_cells(table, k):
    """Copy of table with the first k source-fixed cells turned into lost cells."""
    t = [row[:] for row in table]
    n = 0
    for w in range(10):
        for g in range(10):
            if t[w][g] == 1 and n < k:
                t[w][g] = 0
                n += 1
    return t


def test_c3_boundary():
    assert judge(_synthetic(t2_from=_flip_fixed_cells(TABLE2, 7)))["criteria"]["C3"]["met"] is True  # 16 of 23
    assert judge(_synthetic(t2_from=_flip_fixed_cells(TABLE2, 8)))["criteria"]["C3"]["met"] is False  # 15


def test_c1_counts_non_extinct_denominator():
    out = _synthetic()
    uni = [r for r in out if r["arm"] == "U_mixed"]
    for r in uni[:3]:  # 3 extinct, 17 low: 17 >= 0.9 * 17 and >= 15
        r.update(extinct=True, final_freq=math.nan, R_alive_end=False, U_alive_end=False)
    assert judge(out)["criteria"]["C1"]["met"] is True
    for r in uni[3:6]:  # 6 extinct, 14 low: fails the overall 15
        r.update(extinct=True, final_freq=math.nan, R_alive_end=False, U_alive_end=False)
    assert judge(out)["criteria"]["C1"]["met"] is False


def test_true_fixation_reported_separately():
    out = _synthetic()
    for r in out:
        if r["arm"] == "T2" and (r["w"], r["g"]) == (3, 3):
            r["U_alive_end"] = True  # high window frequency, unrestrained still alive
    v = judge(out)
    c = v["cells"]["T2_w3_g3"]
    assert c["class"] == "fixed" and c["true_fixation"] == 0
