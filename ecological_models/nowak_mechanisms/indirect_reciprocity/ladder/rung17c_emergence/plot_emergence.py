"""Figure of rung 17c (emergence of helping by reputation from no helping at all, 320 cells).

Reads only; runs no simulation. Not part of the registered experiment (not in run_emergence.code_sha).

  A  w(s), the mean of mean g over states s-999..s, for all 200 runs per arm over 600,000 states, drawn every 1,000
     states; the registered floor 0.5, the establishment level 0.9 and the establishment deadline 450,000.
  B  Share of runs in which helping has been established (w >= 0.9) by state s, per arm; the deadline marked.
  C  How the 200 runs per arm ended, by the registered definitions.

The counts are computed here from the raw mean g series and checked against data/analysis.json (an error if they
differ).

Raw input: ~/simulation_results/ir_rung17c/{T,X}_<seed>.npz (not in the repository).

Usage (from the repository root):
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence.plot_emergence \
        OUT.png [OUT2.png ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mticker  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW = Path.home() / "simulation_results" / "ir_rung17c"
SEEDS = range(2000, 2200)
STATES = 600_000
W = 1_000
FLOOR, EST, DEADLINE = 0.5, 0.9, 450_000
STEP = 1_000                       # drawing resolution of panel A
T_COL, X_COL = "#1f6fb4", "#c0504d"
T_LAB, X_LAB = "reputations intact (T)", "control: reputations shuffled (X)"


def load(arm):
    out = []
    for seed in SEEDS:
        d = np.load(RAW / f"{arm}_{seed}.npz")
        g = np.asarray(d["mean_g"], np.float64)
        if len(g) != STATES or np.isnan(g).any() or int(d["extinct_at"]) >= 0:
            raise ValueError(f"{arm}_{seed}: incomplete or extinct run")
        c = np.concatenate([[0.0], np.cumsum(g)])
        w = (c[W:] - c[:-W]) / W           # w[i] is w(s) for s = W + i - 1 + 1 ... index i <-> state W + i
        out.append(dict(seed=seed, g=g, w=w))
    return out


def measures(r):
    """Registered definitions (PREREGISTRATION.md, Measures): w(s) for s = 1,000 .. 600,000."""
    w = r["w"]
    s = np.arange(W, W + len(w))
    est = np.flatnonzero(w >= EST)
    s_E = int(s[est[0]]) if len(est) else None
    unbroken = s_E is not None and bool((w[est[0]:] >= FLOOR).all())
    last100 = float(r["g"][-100:].mean())
    last5000 = float(r["g"][-5000:].mean())
    hold = s_E is not None and s_E <= DEADLINE and unbroken and last100 >= FLOOR
    if hold:
        outcome = "hold"
    elif s_E is None:
        outcome = "never"
    elif s_E > DEADLINE:
        outcome = "late"
    else:
        outcome = "fell"
    return dict(s_E=s_E, hold=hold, outcome=outcome, below=last5000 < FLOOR)


def check(T, X):
    a = json.loads((HERE / "data" / "analysis.json").read_text())
    got = dict(holds_T=sum(m["hold"] for m in T), holds_X=sum(m["hold"] for m in X),
               below_X=sum(m["below"] for m in X), established_T=sum(m["s_E"] is not None for m in T))
    want = dict(holds_T=a["criteria"]["holds_T"], holds_X=a["criteria"]["holds_X"],
                below_X=a["criteria"]["below_X"], established_T=a["established_T"])
    if got != want:
        raise ValueError(f"counts differ from analysis.json: {got} vs {want}")
    for m, r in zip(T, a["runs"]["T"]):
        if m["s_E"] != r["s_E"]:
            raise ValueError(f"seed {r['seed']}: s_E {m['s_E']} vs {r['s_E']}")
    return got


def draw(runs, meas, outs):
    fig = plt.figure(figsize=(14, 9.6))
    gs = fig.add_gridspec(2, 2, height_ratios=(1.15, 1))
    a = fig.add_subplot(gs[0, :])
    b = fig.add_subplot(gs[1, 0])
    c = fig.add_subplot(gs[1, 1])
    k = np.arange(STEP - W, len(runs["T"][0]["w"]), STEP)       # states 1,000, 2,000, ..., 600,000
    xs = (k + W) / 1000
    for arm, col, z in (("X", X_COL, 2), ("T", T_COL, 3)):
        for r, m in zip(runs[arm], meas[arm]):
            lw, al, cc = 0.6, 0.22, col
            if arm == "T" and m["outcome"] == "fell":
                lw, al, cc = 1.4, 0.95, "#222222"
            a.plot(xs, r["w"][k], color=cc, lw=lw, alpha=al, zorder=z + (2 if cc == "#222222" else 0))
    a.axhline(FLOOR, color="0.35", ls=":", lw=1.2)
    a.axhline(EST, color="0.35", ls="--", lw=0.9)
    a.axvline(DEADLINE / 1000, color="0.35", ls="-.", lw=0.9)
    a.text(DEADLINE / 1000 - 3, 0.945, "establishment\ndeadline 450,000", fontsize=9, color="0.25", ha="right", va="top",
           bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
    a.text(3, FLOOR + 0.015, "floor 0.5", fontsize=9, color="0.25")
    a.text(3, EST + 0.015, "established 0.9", fontsize=9, color="0.25")
    a.plot([], [], color=T_COL, lw=1.5, label=T_LAB + ", 200 runs")
    a.plot([], [], color=X_COL, lw=1.5, label=X_LAB + ", 200 runs")
    a.plot([], [], color="#222222", lw=1.5, label="the 2 T runs that were established and then fell")
    a.set_xlim(0, STATES / 1000)
    a.set_ylim(-0.02, 1.02)
    a.set_xlabel("state (thousands)")
    a.set_ylabel("helping: mean help tendency g,\n1,000-state moving average")
    a.set_title("A  Every run, from 320 defectors\n    with no helping at all", loc="left", fontsize=11)
    a.legend(loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=3, fontsize=8.5, frameon=False, borderaxespad=0.2)

    grid = np.arange(0, STATES + 1, 1000)
    for arm, col, lab in (("T", T_COL, T_LAB), ("X", X_COL, X_LAB)):
        sE = np.array([m["s_E"] for m in meas[arm] if m["s_E"] is not None])
        share = np.array([(sE <= s).sum() for s in grid]) / len(meas[arm])
        b.plot(grid / 1000, share * 100, color=col, lw=2, label=lab)
    b.axvline(DEADLINE / 1000, color="0.35", ls="-.", lw=0.9)
    nT = sum(m["s_E"] is not None and m["s_E"] <= DEADLINE for m in meas["T"])
    b.annotate(f"{nT} of 200 by 450,000", xy=(DEADLINE / 1000, nT / 2), xytext=(245, 92),
               fontsize=9, arrowprops=dict(arrowstyle="->", color="0.3"))
    b.set_xlim(0, STATES / 1000)
    b.set_ylim(0, 100)
    b.yaxis.set_major_formatter(mticker.PercentFormatter())
    b.set_xlabel("state (thousands)")
    b.set_ylabel("runs in which helping is established")
    b.set_title("B  When helping became established (w ≥ 0.9)", loc="left", fontsize=11)
    b.legend(loc="center right", fontsize=9)

    cats = [("hold", "held: established by\n450,000, unbroken to the end"),
            ("fell", "established, then fell"), ("late", "established after 450,000"), ("never", "never established")]
    counts = [sum(m["outcome"] == key for m in meas["T"]) for key, _ in cats]
    y = np.arange(len(cats))[::-1]
    c.barh(y + 0.18, counts, height=0.34, color=T_COL, label=T_LAB)
    xc = [sum(m["outcome"] == key for m in meas["X"]) for key, _ in cats]
    c.barh(y - 0.18, xc, height=0.34, color=X_COL, label=X_LAB)
    for yy, n1, n2 in zip(y, counts, xc):
        c.text(n1 + 2, yy + 0.18, str(n1), va="center", fontsize=9)
        c.text(n2 + 2, yy - 0.18, str(n2), va="center", fontsize=9)
    c.axvline(160, color=T_COL, ls=":", lw=1.2)
    c.text(162, y[0] + 0.48, "bar 160", fontsize=8.5, color=T_COL)
    c.set_yticks(y)
    c.set_yticklabels([lab for _, lab in cats], fontsize=9)
    c.set_xlim(0, 225)
    c.set_xlabel("runs (of 200)")
    c.set_title("C  How the runs ended (registered definitions)", loc="left", fontsize=11)
    c.legend(loc="center right", fontsize=9)

    fig.suptitle("Indirect reciprocity, grid model at 320 cells: helping by reputation arising from none "
                 "(rung 17c, passed); help assumed worth 3× its cost", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.965))
    for out in outs:
        fig.savefig(out, dpi=120)


def main(outs):
    runs = {arm: load(arm) for arm in ("T", "X")}
    meas = {arm: [measures(r) for r in runs[arm]] for arm in runs}
    print(check(meas["T"], meas["X"]))
    draw(runs, meas, outs)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
