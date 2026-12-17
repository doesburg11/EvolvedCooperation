"""Read the curves of Gavrilets (2012), Figure 1 and Supplementary Figure S3a, from the PDF.

The figures are vector drawings, so the curves can be read exactly up to the axis scaling. The PDF
is not in this repository; the author's copy, with the supplement, was at
https://lgross.utk.edu/~gavrila/papers/mono.pdf (read 2026-12-08). Needs poppler's `pdftocairo`.

    ./.conda/bin/python -m pair_bonding.gavrilets2012.digitise_paper_figures path/to/mono.pdf

Writes data/paper_fig1_curves.csv and data/paper_figS3a_curve.csv. Used by check_against_paper.py.
"""

import re
import subprocess
import sys
from pathlib import Path

import numpy as np

DATA = Path(__file__).parent / "data"
STEP = 500              # generations between the stored points of Figure 1

# Axis boxes in PDF points (left, right) or (top, bottom), read from the drawn frames.
# The p and f axes run from 0 to 1.
FIG1 = {
    "A": dict(x=(63.95, 292.18), p=(62.03, 104.64), f=(128.25, 170.86), N=8, T=260_000),
    "B": dict(x=(315.48, 543.25), p=(62.42, 104.95), f=(128.50, 171.03), N=8, T=250_000),
    "C": dict(x=(62.16, 290.39), p=(268.86, 311.47), f=(335.08, 377.69), N=16, T=145_000),
    "D": dict(x=(313.95, 545.01), p=(266.51, 309.65), f=(333.55, 376.69), N=16, T=145_000),
}
FIGS3A = dict(x=(153.14, 299.51), w=(146.59, 194.93), w_lim=(2.0, 14.0), T=4000)
FIG1_PAGE, FIGS3_PAGE = 4, 15


def svg_paths(pdf, page):
    """(stroke colour, x, y) of every drawn path on a page, in page coordinates."""
    svg = subprocess.run(["pdftocairo", "-svg", "-f", str(page), "-l", str(page), str(pdf), "-"],
                         check=True, capture_output=True, text=True).stdout
    for m in re.finditer(r"<path ([^>]*)/>", svg):
        attrs = " " + m.group(1)
        d = re.search(r' d="([^"]*)"', attrs).group(1)
        colour = re.search(r'stroke="rgb\(([^)]*)\)"', attrs)
        matrix = re.search(r"matrix\(([^)]*)\)", attrs)
        if colour is None or matrix is None:
            continue
        a = [float(v) for v in matrix.group(1).split(",")]
        xy = np.array([float(v) for v in re.findall(r"-?\d+\.?\d*", d)])
        yield colour.group(1), a[0] * xy[0::2] + a[4], a[3] * xy[1::2] + a[5]


def scale(v, box, lim):
    return (v - box[0]) / (box[1] - box[0]) * (lim[1] - lim[0]) + lim[0]


def on_grid(x, y, grid):
    """Average points at the same rounded generation, then interpolate on the grid."""
    t, where = np.unique(np.round(x), return_inverse=True)
    return np.interp(grid, t, np.bincount(where, y) / np.bincount(where))


def figure1(pdf):
    curves = [c for c in svg_paths(pdf, FIG1_PAGE) if len(c[1]) > 500]
    rows, i = [], 0
    for panel, q in FIG1.items():
        N = q["N"]
        block, i = curves[i:i + N + 2], i + N + 2      # N ranks (top rank first), f, fitness
        if block[N][0] != "100%, 0%, 0%":
            raise ValueError(f"panel {panel}: faithfulness curve not where expected")
        grid = np.arange(0, q["T"] + 1, STEP)
        read = lambda c, box: on_grid(scale(c[1], q["x"], (0, q["T"])),
                                      scale(c[2], box[::-1], (0, 1)), grid)
        p = np.array([read(c, q["p"]) for c in block[:N]])[::-1]     # rank 1 = weakest
        f = read(block[N], q["f"])
        for k, t in enumerate(grid):
            rows.append([panel, str(t), f"{f[k]:.3f}", f"{p[:, k].mean():.3f}"]
                        + [f"{v:.3f}" for v in p[:, k]] + [""] * (16 - N))
    if i != len(curves):
        raise ValueError(f"{len(curves)} curves found, {i} used")
    head = ["panel", "t", "f", "p_mean"] + [f"p_rank{r}" for r in range(1, 17)]
    (DATA / "paper_fig1_curves.csv").write_text("\n".join(",".join(r) for r in [head] + rows) + "\n")


def figure_s3a(pdf):
    """Average fertility w in Figure S3a (gamma = 0.8, low start), every 10 generations."""
    (x0, x1), (y0, y1) = FIGS3A["x"], FIGS3A["w"]
    parts = [(x, y) for colour, x, y in svg_paths(pdf, FIGS3_PAGE)
             if colour == "0%, 0%, 100%" and x.min() > x0 - 1 and x.max() < x1 + 1
             and y.min() > y0 - 1 and y.max() < y1 + 1]
    x = np.concatenate([p[0] for p in parts])
    y = np.concatenate([p[1] for p in parts])
    grid = np.arange(0, FIGS3A["T"] + 1, 10)
    w = on_grid(scale(x, FIGS3A["x"], (0, FIGS3A["T"])),
                scale(y, FIGS3A["w"][::-1], FIGS3A["w_lim"]), grid)
    (DATA / "paper_figS3a_curve.csv").write_text(
        "t,w\n" + "".join(f"{t},{v:.3f}\n" for t, v in zip(grid, w)))


if __name__ == "__main__":
    figure1(sys.argv[1])
    figure_s3a(sys.argv[1])
