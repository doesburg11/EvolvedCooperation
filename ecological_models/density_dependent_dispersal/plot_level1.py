"""Figure of the Kanwal & Gardner level-1 test at 1,000 breeders, primary cell (n = 2, c = 0.8).

Reads the raw output of `run_level1_test.py` (~/simulation_results/kg_level1/, not in the repository) and draws four
panels. It only reads; it runs no simulation. Registration and verdict: ../level1_kg/README.md and RESULTS.md.

  A  Arises (Part A): one rare helper founder and one neutral marker founder per trial, in residents without helping;
     mean number of breeders descended from each founder, generations 0-100, all trials of the T and X arms.
  B  Dilemma (Part B): X arm (juveniles shuffled across patches), helpers start at half of all breeders, mutation off;
     helper share per generation in the 10 runs, with the group benefit written in (it follows from the survival rule).
  C  Arises and lasts with invaders arising (Part C): mean helping z, 1,000-generation trailing moving average (the
     registered smoothing), 20 runs per arm over 200,000 generations from no helping, with the authors' mutation and
     a D0 or Dhalf immigrant every 200 generations; the registered floor (0.24) drawn in.
  D  The first 5,000 generations of C, per generation, no smoothing.

Usage:
    ./.conda/bin/python -m ecological_models.density_dependent_dispersal.plot_level1 OUT.png [OUT2.png ...]
"""

from __future__ import annotations

import glob
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mticker  # noqa: E402
import numpy as np  # noqa: E402

RAW = Path.home() / "simulation_results" / "kg_level1"
N = 2
Z_H = 0.384                 # Part A / Part B helper value at n = 2 (README, Part A)
FLOOR = 0.24                # registered Part C floor at n = 2 (run_level1_test.Z_FLOOR)
SMOOTH = 1_000              # registered smoothing window of Part C
EXPECT = dict(A_T=64_000, A_X=61_000, B=10, C=20)    # registered run's counts (RESULTS.md); a shortfall is an error
# per cell: helper value z_h, registered Part C floor, and the registered run's counts (RESULTS.md)
CELLS = {2: dict(z_h=0.384, floor=0.24, expect=EXPECT),
         5: dict(z_h=0.306, floor=0.20, expect=dict(A_T=32_000, A_X=52_000, B=10, C=20))}
T_COL, X_COL = "#1f6fb4", "#c0504d"
T_LAB = "patch-mates related (T)"
X_LAB = "control: juveniles shuffled (X)"


def _files(pattern):
    files = sorted(glob.glob(str(RAW / pattern)))
    if not files:
        raise FileNotFoundError(RAW / pattern)
    return files


def part_a(arm, nb=N):
    """Mean helper- and marker-descended breeders per generation (0..100) over all trials of the arm (nb per patch)."""
    exp = CELLS[nb]["expect"]
    I = M = 0.0
    n = 0
    for f in _files(f"partA/n{nb}_c0.8_{arm}_H/chunk*.npz"):
        d = np.load(f)
        I = I + d["I"].astype(float).sum(0)
        M = M + d["M"].astype(float).sum(0)
        n += d["I"].shape[0]
    if n != exp[f"A_{arm}"]:
        raise ValueError(f"Part A n{nb} {arm}: {n} trials, expected {exp[f'A_{arm}']}")
    return I / n, M / n, n


def part_b(nb=N):
    sh = np.array([np.load(f)["share"] for f in _files(f"partB/n{nb}_seed7*.npz")])
    if len(sh) != CELLS[nb]["expect"]["B"]:
        raise ValueError(f"Part B n{nb}: {len(sh)} runs, expected {CELLS[nb]['expect']['B']}")
    return sh


def part_c(arm, nb=N):
    """Per-generation mean z of each run (generations 1..200,000), segments concatenated in order."""
    runs = []
    for sd in sorted(glob.glob(str(RAW / f"partC/n{nb}_c0.8_{arm}/seed*"))):
        segs = sorted(glob.glob(sd + "/seg*.npz"))
        z = np.concatenate([np.load(s)["z"] for s in segs])
        if len(segs) != 20 or len(z) != 200_000:
            raise ValueError(f"{sd}: {len(segs)} segments, {len(z)} generations")
        runs.append(z)
    if len(runs) != CELLS[nb]["expect"]["C"]:
        raise ValueError(f"Part C n{nb} {arm}: {len(runs)} runs, expected {CELLS[nb]['expect']['C']}")
    return runs


def trailing_mean(z, w=SMOOTH):
    """Mean of generations g-w+1..g, for g = w..len(z) (returned with those generation numbers)."""
    c = np.cumsum(np.insert(z, 0, 0.0))
    return np.arange(w, len(z) + 1), (c[w:] - c[:-w]) / w


def draw(outs):
    fig, ax = plt.subplots(2, 2, figsize=(14, 9.5))
    a, b, c, d = ax[0, 0], ax[0, 1], ax[1, 0], ax[1, 1]
    stats = {}

    # A: arises
    for arm, col, lab in (("T", T_COL, T_LAB), ("X", X_COL, X_LAB)):
        I, M, n = part_a(arm)
        g = np.arange(len(I))
        a.plot(g, I, color=col, lw=2, label=f"helper lineage, {lab}")
        a.plot(g, M, color=col, lw=1.2, ls="--", label=f"neutral marker, {lab}")
        stats[f"A_{arm}"] = dict(trials=n, ratio_g50=I[50] / M[50])
    a.set_yscale("log")
    a.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g}"))
    a.set_xlabel("generation")
    a.set_ylabel("breeders descended from the founder\n(mean over all trials)")
    a.set_title("A. Arises: one rare helper vs one neutral marker", loc="left")
    a.legend(fontsize=8, loc="upper left", title_fontsize=8,
             title=f"T: {stats['A_T']['trials']:,} trials, X: {stats['A_X']['trials']:,}")

    # B: dilemma
    sh = part_b()
    gb = np.arange(sh.shape[1])
    for s in sh:
        b.plot(gb, s, color=X_COL, lw=0.8, alpha=0.5)
    b.plot(gb, sh.mean(0), color=X_COL, lw=2.2, label=f"mean of {len(sh)} runs")
    b.axhline(0.5, color="0.5", ls=":", lw=1)
    surv = 0.5 + 0.5 * (1 - Z_H) * Z_H
    b.text(0.97, 0.95, "Group benefit (from the survival rule):\n"
           f"a patch of helpers survives at {surv:.3f},\na patch of non-helpers at 0.500",
           transform=b.transAxes, ha="right", va="top", fontsize=8.5,
           bbox=dict(boxstyle="round", fc="white", ec="0.7"))
    b.set_ylim(0, 0.6)
    b.set_xlabel("generation")
    b.set_ylabel("helper share of all breeders")
    b.set_title("B. Dilemma: in mixed groups helpers lose ground (X arm)", loc="left")
    b.legend(fontsize=8, loc="lower left")
    stats["B"] = dict(runs=len(sh), mean_g100=sh[:, -1].mean())

    # C: arises and lasts while invaders arise
    zT, zX = part_c("T"), part_c("X")
    for zs, col, lab in ((zX, X_COL, X_LAB), (zT, T_COL, T_LAB)):
        for z in zs:
            g, s = trailing_mean(z)
            c.plot(g, s, color=col, lw=0.6, alpha=0.45)
        c.plot([], [], color=col, lw=2, label=f"{lab}, {len(zs)} runs")
    c.axhline(FLOOR, color="k", ls=":", lw=1, label=f"registered floor {FLOOR}")
    c.set_ylim(0, 0.5)
    c.set_xlabel("generation")
    c.set_ylabel(f"mean helping z\n({SMOOTH:,}-generation moving average)")
    c.set_title("C. From no helping, 200,000 generations, a defector arriving every 200", loc="left")
    c.legend(fontsize=8, loc="center right")
    stats["C"] = dict(T_last=[trailing_mean(z)[1][-1] for z in zT], X_last=[trailing_mean(z)[1][-1] for z in zX],
                      T_min_after_5000=min(trailing_mean(z)[1][5000 - SMOOTH:].min() for z in zT))

    # D: start of C, no smoothing
    for zs, col in ((zX, X_COL), (zT, T_COL)):
        for z in zs:
            d.plot(np.arange(1, 5001), z[:5000], color=col, lw=0.5, alpha=0.4)
    d.axhline(FLOOR, color="k", ls=":", lw=1)
    d.set_ylim(0, 0.5)
    d.set_xlabel("generation")
    d.set_ylabel("mean helping z (per generation)")
    d.set_title("D. The first 5,000 generations of C", loc="left")

    for x in (c, d):
        x.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    fig.suptitle("Kanwal & Gardner island model, 1,000 breeders, 2 per patch, dispersal cost 0.8: "
                 "level 1, dilemma (not predators in PredPreyGrass)", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    for out in outs:
        fig.savefig(out, dpi=120)
    return stats


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    st = draw([Path(p) for p in sys.argv[1:]])
    print(f"A: helper/marker breeders at generation 50 (ratio of means), T {st['A_T']['ratio_g50']:.2f}, "
          f"X {st['A_X']['ratio_g50']:.2f}")
    print(f"B: mean helper share at generation 100 {st['B']['mean_g100']:.3f} ({st['B']['runs']} runs)")
    print("C: last moving average T", np.round(st["C"]["T_last"], 2), "X", np.round(st["C"]["X_last"], 2))
    print(f"C: lowest moving average in T after generation 5,000: {st['C']['T_min_after_5000']:.3f}")
