"""Post-hoc within-patch analysis: the id-tracking replay matches the registered simulator and keeps every birth."""
import numpy as np

from ecological_models.restrained_grazing.analysis.within_patch import _run_ids, one_burnin
from ecological_models.restrained_grazing.model import Params, initial_state, run_state


def _both(prm, seed, steps):
    L, hp, S0, pos0, E0, typ0 = initial_state(prm, seed)
    rates = np.array([prm.rate_restrained, prm.rate_unrestrained])
    ids = _run_ids(L, hp, S0.copy(), pos0.copy(), E0.copy(), typ0.copy(), prm.r, prm.K, rates, prm.metabolic,
                   prm.fertility, prm.birth_energy, prm.random_placement, steps, seed, 0.0, -1)
    ref = run_state(prm, L, hp, S0.copy(), pos0.copy(), E0.copy(), typ0.copy(), seed, steps)
    return pos0, ids, ref


def test_replay_matches_registered_simulator():
    prm = Params(w=4, g=5)
    pos0, (counts, *_), ref = _both(prm, 7, 1500)
    assert np.array_equal(counts, ref[0])


def test_every_birth_of_initial_foragers_is_stored():
    # Codex-reproduced case: an over-grazer in wide patches (burn-in 0, trial 7) has 12 births by step 1,000;
    # the first version kept only 8 birth times and undercounted it.
    rows = one_burnin(("D_W_near", 0))
    focal = rows[7]["focal"]
    assert focal[1000][1] == 12
    assert max(r["focal"][1000][1] for r in rows) > 8
