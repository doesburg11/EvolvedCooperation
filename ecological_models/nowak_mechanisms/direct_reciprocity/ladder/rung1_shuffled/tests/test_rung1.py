"""Tests for the rung-1 shuffled-memory control."""

from __future__ import annotations

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.config.direct_reciprocity_well_mixed_async_config import (
    config as async_config,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_async_model import (
    DirectReciprocityWellMixedAsyncModel,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    DEFECT,
    STRATEGY_IDS,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.utils.proof_stability_vs_invasion import (
    SCENARIOS,
)

from ..model import NO_RECORD, ShuffledMemoryAsyncModel

SCENARIO = next(s for s in SCENARIOS if s["scenario"] == "coop_majority_no_allc")


def _cfg(seed: int = 3, **extra) -> dict:
    cfg = dict(async_config)
    cfg.update(SCENARIO["updates"])
    cfg.update({"random_seed": seed, "write_log": False, **extra})
    return cfg


class _TruePartner(ShuffledMemoryAsyncModel):
    """Redirect switched to the true partner: must reproduce the base class."""

    def _record_source(self, actor: int, partner: int) -> int:
        return partner


def test_true_partner_redirect_reproduces_base_class():
    for seed, extra in ((3, {}), (4, {"partner_persistence_probability": 0.0}),
                        (5, {"action_error_probability": 0.05})):
        base = DirectReciprocityWellMixedAsyncModel(_cfg(seed, **extra))
        sub = _TruePartner(_cfg(seed, **extra))
        for _ in range(400):
            hb = base.step()
            hs = sub.step()
            assert hb == hs
        assert np.array_equal(base.strategy, sub.strategy)
        assert np.array_equal(base.last_action, sub.last_action)
        assert np.array_equal(base.last_payoff, sub.last_payoff)


def test_met_mirrors_memory_and_pairs():
    model = ShuffledMemoryAsyncModel(_cfg(7))
    assert not model.met.any()
    for _ in range(300):
        model.step()
        assert np.array_equal(model.met, model.met.T)
        assert not model.met.diagonal().any()
    # Every pair that played in the last step is marked met (unless one site was just replaced).
    # A record that differs from the default implies the pair met.
    non_default = (model.last_action != COOPERATE) | (model.last_payoff != float(model.cfg["wsls_aspiration_payoff"]))
    assert not (non_default & ~model.met).any()


def test_met_cleared_on_reset():
    model = ShuffledMemoryAsyncModel(_cfg(8))
    for _ in range(50):
        model.step()
    model.met[5, :] = True
    model.met[:, 5] = True
    model.met[5, 5] = False
    model._reset_death_site_memory(5)
    assert not model.met[5].any() and not model.met[:, 5].any()


def test_redirect_excludes_partner_and_uses_snapshot():
    model = ShuffledMemoryAsyncModel(_cfg(9))
    model._met_snapshot = np.zeros_like(model.met)
    assert model._record_source(0, 1) == NO_RECORD
    model._met_snapshot[0, 1] = True
    assert model._record_source(0, 1) == NO_RECORD  # only the current partner
    model._met_snapshot[0, [4, 9]] = True
    draws = {model._record_source(0, 1) for _ in range(200)}
    assert draws == {4, 9}
    model.met[0, 17] = True  # live matrix, not the snapshot
    assert 17 not in {model._record_source(0, 1) for _ in range(200)}


def test_reads_follow_the_redirected_record():
    model = ShuffledMemoryAsyncModel(_cfg(10))
    a, j, x = 0, 1, 2
    model._met_snapshot = np.zeros_like(model.met)
    model._met_snapshot[a, [j, x]] = True
    action = np.full_like(model.last_action, COOPERATE)
    payoff = np.full_like(model.last_payoff, 1.0)
    action[x, a] = DEFECT  # what x did to a
    model.strategy[a] = STRATEGY_IDS["TFT"]
    assert model._choose_action(a, j, action, payoff) == DEFECT
    action[x, a] = COOPERATE
    action[j, a] = DEFECT  # the true partner's record is ignored
    assert model._choose_action(a, j, action, payoff) == COOPERATE
    # WSLS: own action toward x and own payoff with x
    model.strategy[a] = STRATEGY_IDS["WSLS"]
    action[a, x] = COOPERATE
    payoff[a, x] = -0.5  # sucker: below aspiration, so switch to D
    assert model._choose_action(a, j, action, payoff) == DEFECT
    payoff[a, x] = 1.0
    assert model._choose_action(a, j, action, payoff) == COOPERATE
    # Default when no other met partner: cooperate
    model._met_snapshot[a, x] = False
    action[j, a] = DEFECT
    model.strategy[a] = STRATEGY_IDS["TFT"]
    assert model._choose_action(a, j, action, payoff) == COOPERATE


def test_shuffle_stream_leaves_main_stream_untouched():
    # ALLD/ALLC-only population: no reciprocal reads, so main-stream draws are identical to the base.
    extra = {"initial_strategy_frequencies": {"ALLD": 0.5, "ALLC": 0.5, "TFT": 0, "GTFT": 0, "WSLS": 0}}
    base = DirectReciprocityWellMixedAsyncModel(_cfg(11, **extra))
    sub = ShuffledMemoryAsyncModel(_cfg(11, **extra))
    for _ in range(200):
        assert base.step() == sub.step()


def test_short_control_run_is_deterministic():
    from ..run import run_shuffled

    a = run_shuffled(123, steps=200)
    b = run_shuffled(123, steps=200)
    assert a == b
    assert 0.0 <= a["default_read_fraction"] <= 1.0
