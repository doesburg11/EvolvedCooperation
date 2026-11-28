"""Rung 6b at N = 2,000 (rung6b_n2000/PREREGISTRATION.md): rung 6b's registered runner and model, unchanged.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6b_n2000.run

Sets rung 6b's runner globals (N, SEEDS, DATA, STEP and the two CPU limits) for the call (forked workers inherit
them), runs its benchmark gate, watcher, validation and verdict (question 1, the ladder rule), restores the globals,
then applies question 2 (one-sided Fisher against rung 6b's 82/100).
"""

from __future__ import annotations

import importlib
import json
import multiprocessing
from contextlib import contextmanager
from pathlib import Path

from scipy.stats import fisher_exact

HERE = Path(__file__).resolve().parent
PKG = "ecological_models.nowak_mechanisms.indirect_reciprocity.ladder"
SETTINGS = dict(N=2000, SEEDS=tuple(range(4100, 4200)), DATA=HERE / "data", STEP="6b-N2000",
                LAUNCH_MAX_CPU_H=200.0, BUDGET_CPU_H=320.0)
REF_PASS, ALPHA, SH_MAX = 82, 0.05, 20          # rung 6b (code 0a29cac, results 2013f5a)


@contextmanager
def configured(extra=None):
    mod = importlib.import_module(f"{PKG}.rung6b_memory.run")
    names = dict(SETTINGS, **(extra or {}))
    saved = {k: getattr(mod, k) for k in names}
    try:
        for k, v in names.items():
            setattr(mod, k, v)
        yield mod
    finally:
        for k, v in saved.items():
            setattr(mod, k, v)


def fisher_p(x):
    return float(fisher_exact([[x, 100 - x], [REF_PASS, 100 - REF_PASS]], alternative="greater")[1])


def verdicts(res):
    """Registered precedence: validity -> control -> questions."""
    legacy = res.get("verdict")
    if legacy not in ("MET", "NOT MET"):
        return "NO VERDICT", "NO VERDICT", None
    q1 = legacy                                   # rung 5a's rule, as computed by rung 6b's runner
    if res["shuffled_g500"] > SH_MAX or res["shuffled_window"] > SH_MAX:
        return q1, "UNINTERPRETABLE (shuffled control above 20/100)", None
    p = fisher_p(res["test_joint"])
    return q1, ("HIGHER PASS RATE AT N = 2,000" if p < ALPHA else "NOT SHOWN"), p


def main():
    if multiprocessing.get_start_method() != "fork":
        raise SystemExit("workers must be forked so they inherit the settings")
    SETTINGS["DATA"].mkdir(exist_ok=True)
    with configured() as mod:
        res = mod.main()
    q1, q2, p = verdicts(res)
    out = {"q1_ladder_criterion": q1, "q2_comparison": q2, "fisher_p_one_sided_greater": p,
           "test_joint": res.get("test_joint"), "reference_pass": REF_PASS, "shuffled_g500": res.get("shuffled_g500"),
           "shuffled_window": res.get("shuffled_window"), "runner_verdict": res.get("verdict")}
    (SETTINGS["DATA"] / "summary_n2000.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1), flush=True)
    return out


if __name__ == "__main__":
    main()
