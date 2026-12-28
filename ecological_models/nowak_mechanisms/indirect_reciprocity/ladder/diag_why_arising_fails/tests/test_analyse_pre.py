"""analyse_pre.py: reading bands and the probe gate."""
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import analyse_pre as AP


def test_reading_bands():
    assert AP.reading((10, 1e-6, True), (3, 1e-8, True)).startswith("establishment by richer-neighbour copying was strongly")
    assert AP.reading((10, 1e-6, True), (25, 0.04, True)).startswith("route b persisted")
    assert AP.reading((12, 0.001, True), (20, 0.03, True)) == "reduced in both arms"
    assert AP.reading((12, 0.001, True), (20, 0.2, True)) == "mixed or not shown to be reduced"
    assert AP.band(10, 0.009) == "strongly reduced" and AP.band(25, 0.001) == "persisted"
    assert AP.band(20, 0.02) == "reduced" and AP.band(24, 0.2) == "not shown to be reduced"


def test_gate_probe():
    seeds = {a: AP.expected_seeds(AP.COPYX, a, 3) for a in "TX"}
    old = [dict(world=AP.COPYX, arm=a, seed=seeds[a][i], grad=float(i)) for a in "TX" for i in range(3)]
    old.append(dict(world="other", arm="T", seed=7, grad=0.0))
    assert AP.gate_probe(old[:6] + [dict(world="new", arm="T", seed=9, grad=5.0)], old, n=3)["equal"]
    assert not AP.gate_probe(old[:5] + [dict(old[5], grad=2.5)], old, n=3)["equal"]
    assert not AP.gate_probe(old[:5], old, n=3)["equal"]                 # incomplete rerun
    assert not AP.gate_probe(old[:5], old[:5], n=3)["equal"]             # identically incomplete
    assert not AP.gate_probe(old[:6] + [old[0]], old, n=3)["equal"]      # duplicate row
    wrong = old[:5] + [dict(old[5], seed=1)]                             # an unexpected seed in place of one expected
    assert not AP.gate_probe(wrong, wrong, n=3)["equal"]
    assert not AP.gate_probe([], [], n=3)["equal"]
