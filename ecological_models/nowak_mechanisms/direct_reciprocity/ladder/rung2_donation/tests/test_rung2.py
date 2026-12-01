"""Tests for the rung-2 runner: the only configuration change from rung 1 is temptation_payoff."""

from __future__ import annotations

import moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.utils.proof_stability_vs_invasion as proof

from ...rung1_shuffled import run as rung1
from .. import run as rung2


def _captured_configs(scenario, seed):
    """The configuration `_run_one` actually passes to the model (model construction intercepted)."""
    seen = []

    class Stop(Exception):
        pass

    class Capture:
        def __init__(self, cfg):
            seen.append(dict(cfg))
            raise Stop

    real = proof.DirectReciprocityWellMixedAsyncModel
    proof.DirectReciprocityWellMixedAsyncModel = Capture
    try:
        try:
            proof._run_one(scenario, seed)
        except Stop:
            pass
    finally:
        proof.DirectReciprocityWellMixedAsyncModel = real
    return seen[0]


def _diff(a, b):
    return {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}


def test_each_arm_differs_from_rung1_only_in_temptation():
    seed = 250
    pairs = (
        (_captured_configs(rung2.DONATION_SCENARIO, seed), _captured_configs(rung1.SCENARIO, seed)),
        (_captured_configs(rung2.P0_SCENARIO, seed), _captured_configs(rung1.P0_SCENARIO, seed)),
        (rung2.model_config(rung2.DONATION_SCENARIO, seed), rung2.model_config(rung1.SCENARIO, seed)),
    )
    for new, old in pairs:
        assert _diff(new, old) == {"temptation_payoff"}
        assert new["temptation_payoff"] == 1.5 and old["temptation_payoff"] == 1.7
        assert (new["reward_payoff"], new["punishment_payoff"], new["sucker_payoff"]) == (1.0, 0.0, -0.5)
    assert _captured_configs(rung2.P0_SCENARIO, seed)["partner_persistence_probability"] == 0.0


def test_model_config_matches_what_run_one_builds():
    for scenario in (rung2.DONATION_SCENARIO, rung2.P0_SCENARIO):
        assert rung2.model_config(scenario, 211) == _captured_configs(scenario, 211)


def test_registered_constants():
    assert rung2.SEEDS == list(range(200, 300))
    assert (rung2.TEST_PASS_MIN, rung2.CONTROL_PASS_MAX) == (80, 20)
    assert rung2.ARMS == ("test", "shuffled", "p0")
    assert rung1.SCENARIO["updates"].get("temptation_payoff") is None  # rung 1 untouched


def test_shuffled_arm_uses_donation_payoff():
    from ...rung1_shuffled.model import ShuffledMemoryAsyncModel

    model = ShuffledMemoryAsyncModel(rung2.model_config(rung2.DONATION_SCENARIO, 9201, steps=10))
    assert model._pair_payoff(0, 1) == (1.5, -0.5)
    row = rung2.run_shuffled(9201, steps=100)  # outside the registered seeds
    assert row == rung2.run_shuffled(9201, steps=100)


def _rows(test_ok, shuffled_ok):
    rows = []
    for arm, ok in (("test", test_ok), ("shuffled", shuffled_ok), ("p0", 100)):
        for k, seed in enumerate(rung2.SEEDS):
            rows.append({"arm": arm, "seed": seed, "final_mean_cooperation_rate": 0.5,
                         "final_reciprocal_strategy_frequency": 0.5, "final_ALLD_frequency": 0.5,
                         "final_threshold_success": int(k < ok)})
    return rows


def test_verdict_boundaries():
    assert rung2.verdict(_rows(80, 20))[0] is True
    assert rung2.verdict(_rows(79, 20))[0] is False
    assert rung2.verdict(_rows(80, 21))[0] is False
    assert rung2.verdict(_rows(80, 20))[1] == {"test": 80, "shuffled": 20, "p0": 100}


def test_invalid_rows_give_no_verdict():
    import math

    import pytest

    for mutate in (
        lambda r: r[150].update(final_ALLD_frequency=math.nan),
        lambda r: r[3].update(final_mean_cooperation_rate=1.2),
        lambda r: r[7].update(final_threshold_success=2),
        lambda r: r[7].update(final_threshold_success=1.9),
        lambda r: r[7].update(seed=200.9),
        lambda r: r.pop(),
        lambda r: r.append(dict(r[0])),
    ):
        rows = _rows(80, 20)
        mutate(rows)
        with pytest.raises(RuntimeError):
            rung2.verdict(rows)
