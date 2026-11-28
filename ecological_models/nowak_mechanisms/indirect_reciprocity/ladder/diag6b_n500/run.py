"""Diagnostic D6 (diag6b_n500/PREREGISTRATION.md): rung 6b's registered runner and model, unchanged, at N = 500.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag6b_n500.run

Sets rung 6b's runner globals (N, SEEDS, DATA, STEP) for the call (forked workers inherit them), runs its benchmark
gate, watcher, validation and legacy verdict, restores the globals, then applies this diagnostic's frozen test.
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
SETTINGS = dict(N=500, SEEDS=tuple(range(3900, 4000)), DATA=HERE / "data", STEP="D6")
REF_PASS, ALPHA, SH_MAX = 82, 0.05, 20          # rung 6b's registered result (commit 2013f5a)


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
    return float(fisher_exact([[x, 100 - x], [REF_PASS, 100 - REF_PASS]], alternative="less")[1])


def diagnostic_verdict(res):
    """Registered precedence: validity -> control -> Fisher."""
    legacy = res.get("verdict")
    if legacy not in ("MET", "NOT MET"):
        return "NO VERDICT", None
    if res["shuffled_g500"] > SH_MAX or res["shuffled_window"] > SH_MAX:
        return "UNINTERPRETABLE (shuffled control above 20/100)", None
    p = fisher_p(res["test_joint"])
    if p < ALPHA:
        return "LOWER PASS RATE AT N = 500 (consistent with increased demographic or reputation noise)", p
    return "NOT SHOWN", p


def main():
    if multiprocessing.get_start_method() != "fork":
        raise SystemExit("workers must be forked so they inherit the settings")
    SETTINGS["DATA"].mkdir(exist_ok=True)
    with configured() as mod:
        res = mod.main()
    v, p = diagnostic_verdict(res)
    out = {"diagnostic_verdict": v, "fisher_p_one_sided": p, "test_joint": res.get("test_joint"),
           "reference_pass": REF_PASS, "shuffled_g500": res.get("shuffled_g500"),
           "shuffled_window": res.get("shuffled_window"), "legacy_runner_verdict": res.get("verdict")}
    (SETTINGS["DATA"] / "diagnostic_summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1), flush=True)
    return out


if __name__ == "__main__":
    main()
