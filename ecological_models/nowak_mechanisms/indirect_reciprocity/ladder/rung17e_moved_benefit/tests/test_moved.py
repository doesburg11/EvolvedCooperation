"""Tests for rung 17e's model copy (model.py) and run_block (moved_run.py)."""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as RD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit import moved_run as MR

REPO = Path(__file__).resolve().parents[6]
SHORT, BLK = 3000, 1000


def _same(a, b):
    assert a["next_block"] == b["next_block"] and a["extinct_at"] == b["extinct_at"]
    np.testing.assert_array_equal(a["mean_g"], b["mean_g"])
    np.testing.assert_array_equal(a["rows"], b["rows"])
    np.testing.assert_array_equal(a["imm"], b["imm"])
    if a["state"] is None:
        assert b["state"] is None
    else:
        for x, y in zip(a["state"], b["state"]):
            np.testing.assert_array_equal(np.asarray(x), np.asarray(y))


def test_off_reproduces_rung17c_block0_whole_checkpoint():
    """moved False: block 0 of T seed 2000 equals rung 17c's own run_block (whole checkpoint) and the saved file."""
    a = MR.run_block("T", 2000, MR.new_run(), False)
    b = E.run_block("T", 2000, E.new_run())
    _same(a, b)
    assert a["mv"].sum() == 0.0
    saved = np.load(Path.home() / "simulation_results" / "ir_rung17c" / "T_2000.npz")
    np.testing.assert_array_equal(a["mean_g"][:E.BLOCK], saved["mean_g"][:E.BLOCK])


def test_off_reproduces_rung17d_part2_reference_block0():
    """moved False from rung 17d's Part 2 start 0 with seed 4000: block 0 equals rung 17d's saved run at b / c = 3."""
    run = MR.run_block("T", 4000, RD._p2_start(0), False)
    saved = np.load(Path.home() / "simulation_results" / "ir_rung17d" / "p2_b3_0.npz")
    np.testing.assert_array_equal(run["mean_g"][:E.BLOCK], saved["mean_g"][:E.BLOCK])
    np.testing.assert_array_equal(run["rows"], saved["rows"][:len(run["rows"])])
    np.testing.assert_array_equal(run["imm"], saved["imm"][:len(run["imm"])])


def test_moved_changes_the_run_and_charges():
    a = MR.run_block("T", 11, MR.new_run(SHORT), False, block=BLK, states=SHORT)
    src = MR.run_block("T", 2001, MR.new_run(SHORT), False, block=BLK, states=SHORT)
    b = MR.run_block("T", 11, MR.new_run(SHORT), True, block=BLK, states=SHORT)
    assert b["mv"][0] >= 0.0
    # from an established start, acts of help are common: charges are made and (almost) all paid
    c = MR.continuation(RD._p2_start(0)["state"], SHORT)
    MR.run_block("T", 4000, c, True, block=BLK, states=SHORT)
    assert c["mv"][4] > 1000 and c["mv"][0] > 0
    assert abs(c["mv"][0] - (c["mv"][1] + c["mv"][2] + c["mv"][3])) < 1e-6 * c["mv"][0]
    assert c["mv"][0] == pytest.approx(c["mv"][4] * (MR.B3 - 1.0) / 10)       # due = acts x (b - c) / k, k = 10
    o = MR.continuation(RD._p2_start(0)["state"], SHORT)
    MR.run_block("T", 4000, o, False, block=BLK, states=SHORT)
    assert not np.array_equal(o["rows"][:, 9], c["rows"][:, 9]) or not np.array_equal(o["mean_g"], c["mean_g"])
    assert not np.array_equal(a["mean_g"], b["mean_g"]) or a["mv"].sum() == 0.0
    assert src["mv"].sum() == 0.0


def _collect(store, i, j, d, genes=True, G=None):
    n = len(store)
    store = np.asarray(store, np.float64).copy()
    net = np.zeros(n)
    mv = np.zeros(M.NMV)
    G = np.ones(n) if G is None else np.asarray(G, np.float64)
    unpaid = M.collect(i, j, d, store, net, 10, G, genes, mv, np.zeros(n, np.int64))
    return store, net, mv, unpaid


def test_collect_full_partial_and_empty():
    M._seed(1)
    s0 = [5.0, 5.0, 0.1, 0.05, 0.0]
    store, net, mv, unpaid = _collect(s0, 0, 1, 0.12, G=[1, 1, 1, 0, 0])
    assert unpaid == 0.0 and store[0] == 5.0 and store[1] == 5.0           # helper and receiver never pay
    assert (store >= 0).all() and np.sum(s0) - store.sum() == pytest.approx(0.12)
    # 0.1 + 0.05 + 0 = 0.15 < 0.2: partial, rest unpaid
    store, net, mv, unpaid = _collect(s0, 0, 1, 0.2)
    assert unpaid == pytest.approx(0.05) and mv[1] == pytest.approx(0.05) and mv[0] == pytest.approx(0.2)
    np.testing.assert_allclose(net, -10 * (np.asarray(s0) - store))         # net falls by k x paid
    # empty pool (n = 2): all unpaid, no draws
    store, net, mv, unpaid = _collect([1.0, 1.0], 0, 1, 0.2)
    assert unpaid == pytest.approx(0.2) and (store == 1.0).all()
    # payer classes: g >= 0.5 and g < 0.5
    store, net, mv, unpaid = _collect([1, 1, 1, 0], 0, 1, 0.2, G=[0, 0, 0.7, 0.2])
    assert mv[2] == pytest.approx(0.2) and mv[3] == 0.0 and mv[5] == 1


def test_collect_is_uniform_over_bystanders():
    """Each bystander is the (first and only) payer equally often when all can pay."""
    M._seed(3)
    hits = np.zeros(6)
    for _ in range(6000):
        store, _, _, _ = _collect([9.0] * 6, 2, 4, 0.2)
        hits[np.flatnonzero(store < 9.0)] += 1
    assert hits[2] == 0 and hits[4] == 0
    assert (np.abs(hits[[0, 1, 3, 5]] / 6000 - 0.25) < 0.03).all()


def test_collect_fallback_order_after_many_rejections():
    """Only one candidate has store: it is found, also via the fallback path (large n, few candidates left)."""
    M._seed(5)
    n = 40
    s0 = np.zeros(n)
    s0[17] = 1.0
    store, net, mv, unpaid = _collect(s0, 0, 1, 0.2)
    assert unpaid == 0.0 and store[17] == pytest.approx(0.8)


def test_moved_needs_share():
    k = MR.kw(2, True)
    k["share"], k["catch"] = False, 0
    with pytest.raises(ValueError, match="moved needs"):
        M.run_sp(MR.R17.Q, MR.R17.O, MR.R17.E, MR.R17.A, 0.0, (0.0, 0.0, 1.0), 0, 1, MR.GRID, **k)


def test_moved_pure_worlds_run():
    c = MR.run_pure("C", 8020, True, states=600)
    d = MR.run_pure("D", 8030, True, states=600)
    assert not c["extinct"] and not d["extinct"]
    assert c["due"] > 0 and c["unpaid"] <= 0.01 * c["due"] and d["due"] == 0.0
    m = MR.run_mixed(8000, True, states=200)
    assert "due" in m and "unpaid" in m and m["unpaid"] <= m["due"]


_CHILD = """
import sys, numpy as np
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit import moved_run as MR
d = np.load(sys.argv[1]); run = MR.from_arrays(d)
while run["next_block"] < 3 and run["extinct_at"] < 0:
    MR.run_block(sys.argv[3], int(sys.argv[4]), run, True, block=1000, states=3000)
np.savez(sys.argv[2], **MR.to_arrays(run))
"""


@pytest.mark.parametrize("arm,cont", [("T", False), ("X", False), ("T", True)])
def test_fresh_process_restart_moved(tmp_path, arm, cont):
    def start():
        if not cont:
            return MR.new_run(SHORT)
        return MR.continuation(RD._p2_start(1)["state"], SHORT)

    whole = start()
    for _ in range(3):
        MR.run_block(arm, 4321, whole, True, block=BLK, states=SHORT)
    part = MR.run_block(arm, 4321, start(), True, block=BLK, states=SHORT)
    p0, p1 = tmp_path / "a.npz", tmp_path / "b.npz"
    np.savez(p0, **MR.to_arrays(part))
    subprocess.run([sys.executable, "-c", _CHILD, str(p0), str(p1), arm, "4321"], cwd=REPO, check=True,
                   env={"PYTHONPATH": str(REPO), "PATH": "/usr/bin:/bin", "OMP_NUM_THREADS": "1"})
    _same(whole, MR.from_arrays(np.load(p1)))
