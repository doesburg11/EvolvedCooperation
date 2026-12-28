import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import measure_copy as MC
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import model_swap as MS
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import probe as P

L, R17, E = P.L, P.R17, P.E


def _run(gens, seed):
    return MS.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, E.START, 1, seed, E.GRID, return_state=True,
                     **P.kw_17c_copy(gens, 1.0, False))


def _same(a, b):
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        return np.array_equal(np.asarray(a), np.asarray(b), equal_nan=True)
    if isinstance(a, (tuple, list)):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    return a == b


def test_wrapped_run_is_identical():
    ref = _run(300, 11)
    MC.install()
    MC.ACC.clear()
    MC.ACC.update(MC.new_acc())
    try:
        got = _run(300, 11)
    finally:
        MC.uninstall()
    assert _same(ref, got)
    assert MS.generation_sp is MC.ORIG["generation_sp"] and MS.run_sp is MC.ORIG["run_sp"]
    a = MC.ACC
    assert a["states"] == 300 and a["food_bad"] == 0
    assert a["copies"] <= int(np.asarray(got[26])[:, 1].sum())
    assert abs(sum(a["d_split"].values()) - a["d_copy"]) < 1e-9


def test_probe_job_identical_and_burnin_not_recorded():
    a = (MC.PROBE_WORLD, "X", 0)
    ref = P.job(a)
    got = MC.job_probe(a)
    m = got.pop("mech")
    assert ref == got
    assert m["states"] == P.PROBE                     # only the probe states, not the burn-in
    assert m["states_var"] > 0 and m["fed"] > 0
    assert abs(sum(m["d_split"].values()) - m["d_copy"]) < 1e-9
    total = m["d_birth"] + m["d_copy"]
    assert abs(total - (ref["mean_g_every_chunk"][-1] - ref["g_start"])) < 1e-9


def test_add_slope():
    acc = MC.new_acc()
    x = np.array([0.0, 1.0, 2.0, 3.0])
    MC.add_slope(acc, "lost_fed", x, 2.0 * x + 1.0)
    num, den = acc["slope"]["lost_fed"]
    assert abs(num / den - 2.0) < 1e-12
    MC.add_slope(acc, "kept_fed", np.ones(3), np.arange(3.0))   # no variance: skipped
    assert acc["slope"]["kept_fed"] == [0.0, 0.0]


def test_emerge_phase_accounting():
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES
    states = 400
    run = dict(state=None, next_block=0, extinct_at=-1, mean_g=np.full(states, np.nan, np.float32), n=[],
               attempts=0, copies=0, ind_states=0)
    MC.install()
    MC.ACC.clear()
    MC.ACC["phases"] = {nm: MC.new_acc() for _, _, nm in ES.PHASES}
    try:
        ES.run_block("X", 2000, run, 1.0, block=states, states=states, imit=(1.0, False))
    finally:
        MC.uninstall()
    ph = MC.ACC["phases"]
    assert sum(p["states"] for p in ph.values()) == states
    assert sum(p["unmatched_n"] for p in ph.values()) == 0
    assert sum(p["food_bad"] for p in ph.values()) == 0
