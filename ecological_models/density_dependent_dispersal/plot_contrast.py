"""Contrast figure: the Kanwal & Gardner tests at 1,000 breeders with two and with five breeders per patch.

Reads only; runs no simulation. One row per cell (n = 2, the primary cell, labelled level 1; n = 5, the secondary cell,
not level 1), four columns:

  1  Arises (level-1 test, Part A): mean breeders descended from one helper founder and one marker founder.
  2  Dilemma (level-1 test, Part B): helper share in the 10 runs with juveniles shuffled, helpers starting at half.
  3  The run with invaders arising (level-1 test, Part C): 1,000-generation moving average of mean z, 20 runs per arm,
     with the cell's registered floor.
  4  Lasts (lasts test, second attempt, R2; ../level2_lasts_kg/RESULTS.md): invader-descended over marker-descended
     breeders (sums over all T trials) per generation, for D0 and Dhalf, against the neutral value 1. The registered
     growth R at generation 50 with its 95% bootstrap interval and the fixation counts come from the committed
     data/lasts_r2/verdict.json; the plotted ratio at generation 50 is checked against R there.

Raw input: ~/simulation_results/kg_level1/ and ~/simulation_results/kg_lasts_r2/ (not in the repository).

Usage:
    ./.conda/bin/python -m ecological_models.density_dependent_dispersal.plot_contrast OUT.png [OUT2.png ...]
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

from ecological_models.density_dependent_dispersal import plot_level1 as P  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW_R2 = Path.home() / "simulation_results" / "kg_lasts_r2" / "part2"
VERDICT_R2 = HERE / "data" / "lasts_r2" / "verdict.json"
INV = (("D0", "unconditional defector (D0)", "#7a1f1f"), ("Dhalf", "half-helper (Dhalf)", "#e08a2c"))
ROW_LAB = {2: "2 breeders per patch: level 1, dilemma", 5: "5 breeders per patch: not level 1"}


def lasts_ratio(nb, inv, arm="T"):
    """Sum of invader-descended over sum of marker-descended breeders per generation 0..100, all trials, and the count."""
    I = M = 0.0
    n = 0
    files = sorted(glob.glob(str(RAW_R2 / f"n{nb}_c0.8_{arm}_{inv}" / "chunk*.npz")))
    if not files:
        raise FileNotFoundError(RAW_R2 / f"n{nb}_c0.8_{arm}_{inv}")
    for f in files:
        d = np.load(f)
        I = I + d["I"].astype(float).sum(0)
        M = M + d["M"].astype(float).sum(0)
        n += d["I"].shape[0]
    return I / M, n


def draw(outs):
    ver = json.loads(VERDICT_R2.read_text())["cells"]
    fig, ax = plt.subplots(2, 4, figsize=(20, 9))
    stats = {}
    for row, nb in enumerate((2, 5)):
        cell = P.CELLS[nb]
        a, b, c, d = ax[row]

        # 1 arises
        for arm, col, lab in (("T", P.T_COL, "related (T)"), ("X", P.X_COL, "shuffled (X)")):
            I, M, n = P.part_a(arm, nb)
            a.plot(np.arange(len(I)), I, color=col, lw=2, label=f"helper, {lab}")
            a.plot(np.arange(len(M)), M, color=col, lw=1.1, ls="--", label=f"marker, {lab}")
            stats[f"A_n{nb}_{arm}"] = I[50] / M[50]
        a.set_yscale("log")
        a.set_ylim(0.3, 50)
        a.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g}"))
        a.set_ylabel(f"{ROW_LAB[nb]}\n\nbreeders descended from the founder", fontsize=10)
        a.legend(fontsize=7.5, loc="upper left")

        # 2 dilemma
        sh = P.part_b(nb)
        for s in sh:
            b.plot(np.arange(len(s)), s, color=P.X_COL, lw=0.8, alpha=0.5)
        b.plot(np.arange(sh.shape[1]), sh.mean(0), color=P.X_COL, lw=2.2, label=f"mean of {len(sh)} runs (X)")
        surv = 0.5 + 0.5 * (1 - cell["z_h"]) * cell["z_h"]
        b.text(0.97, 0.95, f"helper patch survives at {surv:.3f},\nnon-helper patch at 0.500 (rule)",
               transform=b.transAxes, ha="right", va="top", fontsize=8, bbox=dict(boxstyle="round", fc="white", ec="0.7"))
        b.set_ylim(0, 0.6)
        b.set_ylabel("helper share of all breeders")
        b.legend(fontsize=7.5, loc="lower left")
        stats[f"B_n{nb}"] = sh[:, -1].mean()

        # 3 long run
        for arm, col in (("X", P.X_COL), ("T", P.T_COL)):
            zs = P.part_c(arm, nb)
            for z in zs:
                g, s = P.trailing_mean(z)
                c.plot(g, s, color=col, lw=0.6, alpha=0.45)
            stats[f"C_n{nb}_{arm}_min5000"] = min(P.trailing_mean(z)[1][5000 - P.SMOOTH:].min() for z in zs)
        c.axhline(cell["floor"], color="k", ls=":", lw=1)
        c.text(199_000, cell["floor"] + 0.008, f"registered floor {cell['floor']}", ha="right", fontsize=8)
        c.set_ylim(0, 0.5)
        c.set_ylabel("mean helping z (1,000-gen. average)")
        c.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v / 1000)}k" if v else "0"))

        # 4 lasts (R2, T arm)
        d.axhline(1.0, color="0.4", ls="--", lw=1, label="neutral marker (ratio 1)")
        lines = []
        for inv, lab, col in INV:
            r, n = lasts_ratio(nb, inv)
            v = ver[f"n{nb}_c0.8_{inv}"]
            if n != v["T"]["trials"]:
                raise ValueError(f"lasts n{nb} {inv}: {n} trials, verdict {v['T']['trials']}")
            if abs(r[50] - v["T"]["R50"]) > 1e-9:
                raise ValueError(f"lasts n{nb} {inv}: ratio at 50 {r[50]} differs from verdict R50 {v['T']['R50']}")
            d.plot(np.arange(len(r)), r, color=col, lw=2, label=lab)
            d.errorbar([50], [v["T"]["R50"]], yerr=[[v["T"]["R50"] - v["T"]["R50_lo"]], [v["T"]["R50_hi"] - v["T"]["R50"]]],
                       fmt="o", color=col, ms=5, capsize=4)
            ok = "passed" if v["verdict"] == "passed" else "FAILED (a)"
            lines.append(f"{inv}: R50 {v['T']['R50']:.2f} [{v['T']['R50_lo']:.2f}-{v['T']['R50_hi']:.2f}]\n"
                         f"   fixed {v['T']['fI']}/{v['T']['fM']}, {ok}")
            stats[f"L_n{nb}_{inv}"] = (r[50], v["verdict"])
        d.text(0.03, 0.04, "\n".join(lines), transform=d.transAxes, fontsize=7.8, va="bottom",
               bbox=dict(boxstyle="round", fc="white", ec="0.7"))
        d.set_ylim(0, 1.35)
        d.set_ylabel("invader / marker breeders (T)")
        d.legend(fontsize=7.5, loc="upper right")

        for x in (a, b, d):
            x.set_xlabel("generation")
        c.set_xlabel("generation")

    titles = ("Arises: one rare helper vs one marker", "Dilemma: shuffled, helpers start at half",
              "From no helping, defectors arriving (200,000 gen.)", "Lasts: rare invader in evolved helpers")
    for k, t in enumerate(titles):
        ax[0, k].set_title(t, fontsize=11)
    fig.suptitle("Kanwal & Gardner island model, 1,000 breeders, dispersal cost 0.8: two against five breeders per patch "
                 "(columns 1-3: blue patch-mates related, red juveniles shuffled; column 4: its own key)", fontsize=12.5)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    for out in outs:
        fig.savefig(out, dpi=110)
    return stats


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for k, v in draw([Path(p) for p in sys.argv[1:]]).items():
        print(k, v)
