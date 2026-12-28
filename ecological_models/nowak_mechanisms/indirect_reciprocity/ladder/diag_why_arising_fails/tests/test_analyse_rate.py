import json

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import analyse_rate as AR
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES


def test_pair_and_overall_reading():
    assert AR.pair_reading(True, 8, 0, 0.0078) == "difference persisted"
    assert AR.pair_reading(True, 7, 0, 0.0156) == "no difference shown"
    assert AR.pair_reading(False, 30, 0, 1e-9) is None
    assert AR.pair_reading(True, 35, 80, 1e-9) == "reversed"
    assert AR.reading("no difference shown", "reversed") == "split: low-rate pair no difference shown, high-rate pair reversed"
    assert AR.p_kind((0.4, 0.6), (0.1, 0.2), 0.15) == "interpolated"
    assert AR.p_kind((0.4, 0.6), (0.1, 0.2), 0.25) == "extrapolated"
    assert AR.p_kind((0.4, 0.6), (0.1, 0.2), 0.5) == "clipped"
    d, nd = "difference persisted", "no difference shown"
    assert AR.reading(d, d).startswith("at similar whole-run copy rates the old signal")
    assert AR.reading(nd, nd).startswith("at similar whole-run copy rates no difference")
    assert AR.reading(nd, d) == "split: low-rate pair no difference shown, high-rate pair difference persisted"
    assert AR.reading(None, d).startswith("incomplete: only the high-rate pair matched")
    assert AR.reading(None, None) == "incomplete: neither pair matched"


def row(arm, seed, est, copies, phase=None, p=None, sig=None):
    r = dict(arm=arm, seed=seed, established=1000 if est else None, first_rise=None, extinct_at=-1, pswap=1.0,
             standing="T", imit_neutral=False, copies=copies, attempts=copies + 5, ind_states=100)
    if phase:
        r["phase"] = phase
    ip = ES.rate_arm(arm)
    r["imit_p"], r["imit_sig"] = (ip[0], ip[2]) if ip else (p, sig)
    return r


def write(path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


def build(tmp_path, monkeypatch, e_rates=(4, 6), p_rates=(10, 14)):
    monkeypatch.setattr(ES, "DATA", tmp_path)
    write(tmp_path / "emerge_swap_copy.jsonl", [row("E1", s, i < 35, 13, p=1.0, sig="post") for i, s in enumerate(ES.SEEDS)])
    write(tmp_path / "emerge_swap_pre.jsonl", [row("P0.25", s, False, 5, p=0.25, sig="pre") for s in ES.SEEDS]
          + [row("P1", s, i < 13, 23, p=1.0, sig="pre") for i, s in enumerate(ES.SEEDS)])
    cal, chosen = [], {}
    for sig, rr in (("E", e_rates), ("P", p_rates)):
        for p, c in zip(ES.CAL_P[sig], rr):
            cal += [row(f"{sig}@{p}", s, False, c, phase="calibration") for s in ES.CAL_SEEDS]
        rates = tuple(c / 100 for c in rr)
        target = ES.pooled_rate(AR.stored(*ES.RATE_TARGET_FROM[sig]))
        chosen[sig] = dict(p=ES.choose_p(ES.CAL_P[sig], rates, target), cal_rates=rates, target=target)
    test = ([row(f"E@{chosen['E']['p']}", s, i < 20, 5, phase="test") for i, s in enumerate(ES.SEEDS)]
            + [row(f"P@{chosen['P']['p']}", s, i < 3, 13, phase="test") for i, s in enumerate(ES.SEEDS)])
    write(tmp_path / "emerge_swap_rate.jsonl", cal + [dict(arm="chosen", phase="chosen", chosen=chosen)] + test)
    return chosen


def test_end_to_end_with_p_equal_to_calibration_p(tmp_path, monkeypatch):
    chosen = build(tmp_path, monkeypatch, e_rates=(4, 5))       # target 0.05 -> p* = 0.5, a calibration p
    assert chosen["E"]["p"] == 0.5
    AR.main()
    res = json.loads((tmp_path / "emerge_swap_rate_analysis.json").read_text())
    assert res["valid"] and res["matched"] == {"E": True, "P": True}
    assert res["established"]["E_test"] == 20 and res["established"]["P_test"] == 3
    assert res["reading"].startswith("at similar whole-run copy rates the old signal")
    assert res["calibration"]["E@0.5"]["rate"] == 0.05


def test_invalid_comparator_and_chosen(tmp_path, monkeypatch):
    build(tmp_path, monkeypatch)
    rows = [json.loads(x) for x in (tmp_path / "emerge_swap_pre.jsonl").read_text().splitlines()]
    rows[0]["established"] = 1000                                # P0.25 no longer 0 of 200
    write(tmp_path / "emerge_swap_pre.jsonl", rows)
    AR.main()
    res = json.loads((tmp_path / "emerge_swap_rate_analysis.json").read_text())
    assert not res["valid"]
    build(tmp_path, monkeypatch)
    lines = [json.loads(x) for x in (tmp_path / "emerge_swap_rate.jsonl").read_text().splitlines()]
    lines[80]["chosen"]["E"]["cal_rates"] = [0.0, 1.0]
    write(tmp_path / "emerge_swap_rate.jsonl", lines)
    AR.main()
    res = json.loads((tmp_path / "emerge_swap_rate_analysis.json").read_text())
    assert not res["valid"] and res["invalid_because"] == "chosen p E"
