"""Tests of the comparison with the paper's figures."""

import numpy as np

from pair_bonding.gavrilets2012 import config as C
from pair_bonding.gavrilets2012.check_against_paper import PANELS, PRINTED, first_above, paper_curves


def test_first_above():
    assert first_above([0, 10, 20, 30], [0.1, 0.3, 0.2, 0.6], 0.25) == 10
    assert first_above([0, 10], [0.1, 0.2], 0.25) is None


def test_digitised_curves_end_at_the_values_printed_in_the_paper():
    """The end values printed above each panel are an independent check of the axis scaling."""
    for panel, q in paper_curves().items():
        arm = C.MAIN_ARMS[PANELS[panel]]
        assert q["t"][0] == 0 and q["t"][-1] == arm["generations"]
        assert q["p_rank"].shape == (len(q["t"]), arm["N"])
        p, f = PRINTED[panel]
        assert abs(q["p_rank"][-1].mean() - p) < 0.02 and abs(q["f"][-1] - f) < 0.025


def test_digitised_ranks_run_from_weakest_to_strongest():
    for panel in "BD":
        p = paper_curves()[panel]["p_rank"][-1]
        half = len(p) // 2
        assert p[:half].min() > 0.9 and p[-1] < 0.35
        assert np.all(p >= 0) and np.all(p <= 1.01)
