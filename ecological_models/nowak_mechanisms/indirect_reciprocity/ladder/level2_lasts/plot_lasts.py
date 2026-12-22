"""Figure of the indirect-reciprocity lasts test at 320 cells (level 2) and of the dilemma measure behind its mark.

Reads only; runs no simulation. Not part of the registered experiment (not in run_lasts.code_sha, and not in the files
the level-1 runner hashes). Results and verdict: ecological_models/level2_lasts_ir/RESULTS.md.

  A  Intact reputations (T): one invader founder and one neutral marker founder per trial, placed in a resident
     population of discriminators, mutation off. Mean lineage size (individuals) at states 0, 50, 100, 200 and 400 for
     D0 (unconditional defectors) and Dhalf (half-helpers), each with its own markers. All 12,700 trials per invader.
  B  The same with reputations shuffled (X), 16,400 trials per invader.
  C  Fixations of invader and marker lineages over all trials (the registered fixation test).
  D  The dilemma measure behind the mark (rung 17a2, re-grade of 2026-12-19): share of individuals descended from the
     discriminator founders, late window (states 3,001-4,000), 100 runs with reputations intact and 100 shuffled,
     from 80% discriminators, 10% unconditional cooperators and 10% unconditional defectors, help genes evolving.
     The group benefit (help worth b / c = 3 to the receiver) is assumed by the model, not produced by the ecology.

ALLC (unconditional cooperators) is a partial test in RESULTS.md and is not drawn.

Raw input: ~/simulation_results/ir_lasts/part2/*.json (not in the repository) and the committed
../rung17a2_random_placement/results.json.

Usage (from the repository root):
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level2_lasts.plot_lasts \
        OUT.png [OUT2.png ...]
"""

from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mticker  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW = Path.home() / "simulation_results" / "ir_lasts" / "part2"
R17A2 = HERE.parent / "rung17a2_random_placement" / "results.json"
STATES = (0, 50, 100, 200, 400)
EXPECT = dict(T=12_700, X=16_400)       # trials per invader in the registered run (RESULTS.md); a shortfall is an error
INV = (("D0", "unconditional defector (D0)", "#c0504d"), ("Dhalf", "half-helper (Dhalf)", "#e08a2c"))
MARK_LS = "--"


def part2(arm, inv):
    """Per-trial rows of one combination, all job files."""
    rows = []
    files = sorted(glob.glob(str(RAW / f"{arm}_{inv}_*.json")))
    if not files:
        raise FileNotFoundError(RAW / f"{arm}_{inv}_*.json")
    for f in files:
        d = json.loads(Path(f).read_text())
        if d["arm"] != arm or d["inv"] != inv:
            raise ValueError(f"{f}: arm {d['arm']}, inv {d['inv']}")
        rows += d["rows"]
    if len(rows) != EXPECT[arm]:
        raise ValueError(f"{arm} {inv}: {len(rows)} trials, expected {EXPECT[arm]}")
    bad = [r["outcome"] for r in rows if r["outcome"] in ("censored", "extinct")]
    if bad:
        raise ValueError(f"{arm} {inv}: {len(bad)} censored or extinct trials")
    return rows


def lineage_means(rows):
    """Mean invader and marker lineage sizes at STATES (both founders are one individual at state 0)."""
    inv = [1.0] + [np.mean([r["sizes"][str(t)][0] for r in rows]) for t in STATES[1:]]
    mark = [1.0] + [np.mean([r["sizes"][str(t)][1] for r in rows]) for t in STATES[1:]]
    return np.array(inv), np.array(mark)


def fixations(rows):
    out = [r["outcome"] for r in rows]
    return out.count("inv_fix"), out.count("mark_fix")


def draw(outs):
    fig, ax = plt.subplots(2, 2, figsize=(14, 9.5))
    a, b, c, d = ax[0, 0], ax[0, 1], ax[1, 0], ax[1, 1]
    stats = {}

    data = {(arm, inv): part2(arm, inv) for arm in ("T", "X") for inv, _, _ in INV}

    # A and B: lineage growth
    for x, arm, title in ((a, "T", "A. Reputations intact (T): invaders disappear"),
                          (b, "X", "B. Control, reputations shuffled (X): invaders spread")):
        for inv, lab, col in INV:
            rows = data[(arm, inv)]
            I, M = lineage_means(rows)
            x.plot(STATES, I, "o-", color=col, lw=2, label=f"{lab} lineage")
            x.plot(STATES, M, "s" + MARK_LS, color=col, lw=1.2, alpha=0.8, label=f"neutral marker beside {inv}")
            stats[f"R200_{arm}_{inv}"] = I[STATES.index(200)] / M[STATES.index(200)]
        x.set_xticks(STATES)
        x.set_xlabel("state (generation of the model)")
        x.set_ylabel("lineage size, individuals (mean over all trials)")
        x.set_title(title, loc="left")
        x.legend(fontsize=8, loc="upper left",
                 title=f"{EXPECT[arm]:,} trials per invader; grid of 320 cells", title_fontsize=8)
    a.set_ylim(0, max(a.get_ylim()[1], 2.5))

    # C: fixations
    labels, fi, fm = [], [], []
    for arm in ("T", "X"):
        for inv, _, _ in INV:
            f_i, f_m = fixations(data[(arm, inv)])
            labels.append(f"{arm}, {inv}")
            fi.append(f_i)
            fm.append(f_m)
            stats[f"fix_{arm}_{inv}"] = (f_i, f_m)
    xs = np.arange(len(labels))
    w = 0.38
    # log scale: a zero count gets no bar, only its label
    c.bar(xs - w / 2, [v if v > 0 else np.nan for v in fi], w, color="#c0504d", label="invader lineage fixed")
    c.bar(xs + w / 2, [v if v > 0 else np.nan for v in fm], w, color="0.55", label="neutral marker lineage fixed")
    for off, vals in ((-w / 2, fi), (w / 2, fm)):
        for x0, v in zip(xs + off, vals):
            c.text(x0, max(v, 0.55) * 1.15, f"{v:,}", ha="center", va="bottom", fontsize=8.5)
    c.set_yscale("log")
    c.set_ylim(0.5, 3e4)
    c.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:,.0f}" if v >= 1 else ""))
    c.set_xticks(xs, labels)
    c.set_xlim(-0.6, len(labels) - 0.4)       # NaN (zero) bars do not count in the automatic limits
    c.axvline(1.5, color="0.7", lw=1)
    c.set_ylabel("fixations over all trials")
    c.set_title("C. Fixations: invader against neutral marker", loc="left")
    c.legend(fontsize=8, loc="upper left")

    # D: dilemma measure from rung 17a2
    r = json.loads(R17A2.read_text())
    per = r["reported_5b"]["per_run"]
    rng = np.random.default_rng(0)        # horizontal jitter only
    for k, (arm, lab, col) in enumerate((("test", "reputations\nintact", "#1f6fb4"),
                                         ("shuffled", "reputations\nshuffled", "#c0504d"))):
        v = np.array([p["lineage_DISC_window"] for p in per if p["arm"] == arm])
        if len(v) != 100:
            raise ValueError(f"rung 17a2 {arm}: {len(v)} runs")
        d.scatter(k + rng.uniform(-0.15, 0.15, len(v)), v, s=14, color=col, alpha=0.6)
        g = r["reported"]["main_" + arm]["mean_win_mean_g"]
        d.text(k, 1.08, f"{len(v)} runs\nmean help tendency g = {g:.4f}", ha="center", va="bottom", fontsize=8.5)
        stats[f"D_{arm}"] = (float(v.mean()), float(g))
    d.axhline(0.8, color="0.6", ls=":", lw=1)
    d.text(1.48, 0.81, "start: 80%", ha="right", va="bottom", fontsize=8, color="0.4")
    d.set_xticks([0, 1], ["reputations\nintact", "reputations\nshuffled"])
    d.set_xlim(-0.6, 1.6)
    d.set_ylim(-0.05, 1.32)
    d.set_ylabel("share descended from discriminator founders\n(states 3,001-4,000)")
    d.set_title("D. Dilemma (rung 17a2): without reputations defectors win", loc="left")
    d.text(0.5, 0.42, "Group benefit assumed by the model:\nhelp is worth 3 times its cost",
           ha="center", va="center", fontsize=8.5, bbox=dict(boxstyle="round", fc="white", ec="0.7"))

    fig.suptitle("Indirect reciprocity, grid model at 320 cells: level 2 (lasts), dilemma; "
                 "help assumed worth 3x its cost (not predators in PredPreyGrass)", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    for out in outs:
        fig.savefig(out, dpi=120)
    return stats


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for k, v in draw([Path(p) for p in sys.argv[1:]]).items():
        print(k, v)
