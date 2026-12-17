"""Compare the saved runs with the curves of the paper's own figures (2026-12-17).

Not registered, and no new runs: it only reads data/main, data/engine_amended and the digitised
curves (digitise_paper_figures.py). It asks how fast the traits rise in the paper and here.

    ./.conda/bin/python -m pair_bonding.gavrilets2012.check_against_paper

Writes data/check_against_paper.json and prints it.
"""

import csv
import json

import numpy as np

from pair_bonding.gavrilets2012 import config as C
from pair_bonding.gavrilets2012.analyze import DATA, engine_params, load

PANELS = dict(zip("ABCD", C.MAIN_ARMS))                  # arms A to D are the panels of Figure 1
PRINTED = {"A": (0.01, 0.08), "B": (0.80, 0.85), "C": (0.01, 0.07), "D": (0.65, 0.70)}   # p, f
F_LEVELS = (0.25, 0.50, 0.65)
S3_LEVELS = (0.2, 0.5, 0.8)


def first_above(t, v, level):
    """First recorded generation at which v is above level, or None."""
    above = np.asarray(v) > level
    return int(np.asarray(t)[np.argmax(above)]) if above.any() else None


def paper_curves():
    with open(DATA / "paper_fig1_curves.csv") as fh:
        rows = list(csv.DictReader(fh))
    out = {}
    for panel, arm in PANELS.items():
        sel = [r for r in rows if r["panel"] == panel]
        N = C.MAIN_ARMS[arm]["N"]
        out[panel] = dict(t=np.array([int(r["t"]) for r in sel]),
                          f=np.array([float(r["f"]) for r in sel]),
                          p_rank=np.array([[float(r[f"p_rank{k}"]) for k in range(1, N + 1)]
                                           for r in sel]))
    return out


def describe(t, f, p_rank):
    levels = {f"f_above_{v}": first_above(t, f, v) for v in F_LEVELS}
    start, end = levels["f_above_0.25"], levels["f_above_0.65"]
    return dict(final_p=round(float(p_rank[-1].mean()), 3), final_f=round(float(f[-1]), 3),
                ranks_above_half_at_end=int((p_rank[-1] > 0.5).sum()), **levels,
                f_from_025_to_065=None if end is None else end - start)


def figure1():
    paper = paper_curves()
    out = {}
    for panel, arm in PANELS.items():
        runs = [load("main", arm, s, dict(C.MAIN_BASE, **C.MAIN_ARMS[arm])) for s in C.MAIN_SEEDS]
        out[panel] = dict(
            paper=describe(**paper[panel]),
            here=[dict(seed=s, **describe(r["t"], r["f"], r["p_rank"]))
                  for s, r in zip(C.MAIN_SEEDS, runs)])
    return out


def figure_s3a():
    """Low start, gamma = 0.8. The paper's p is worked out from its average fertility
    w = 2 (1.02) (1 + p)^3, which is close as long as the males are much alike."""
    t, w = np.loadtxt(DATA / "paper_figS3a_curve.csv", delimiter=",", skiprows=1).T
    p = (w / 2.04) ** (1 / 3) - 1
    out = dict(paper=dict(start_p=round(float(p[0]), 3),
                          **{f"p_above_{v}": first_above(t, p, v) for v in S3_LEVELS}), here=[])
    for s in C.ENGINE_SEEDS:
        r = load("engine_amended", "S3_gamma08_pinit0.2", s,
                 engine_params("engine_amended", "S3_gamma08", 0.2))
        q = r["B"] ** (1 / 3) - 1                        # worked out in the same way
        out["here"].append(dict(seed=s, start_p=round(float(q[0]), 3),
                                **{f"p_above_{v}": first_above(r["t"], q, v) for v in S3_LEVELS}))
    return out


if __name__ == "__main__":
    result = dict(figure1=figure1(), figure_S3a=figure_s3a())
    (DATA / "check_against_paper.json").write_text(json.dumps(result, indent=1) + "\n")
    for name, part in list(result["figure1"].items()) + [("S3a", result["figure_S3a"])]:
        print(name, "paper", part["paper"])
        for r in part["here"]:
            print("   ", r)
