"""Animation of the indirect-reciprocity grid (level-1 test, Part C) for one seed, reputations intact (T) next to
reputations shuffled (X). Not part of the registered test and outside its experiment hash.

The run is replayed one state at a time with Part C's exact procedure (level1.run_level1: same start, mutation,
immigrants every 200 states); before drawing, the replayed mean g is checked against the registered run's saved
output (~/simulation_results/ir_level1/partC/<arm>_<seed>.npz), so the animation shows that run.

Each frame: the 20 x 16 grid (each square a cell; empty cells light grey; an individual's colour is its help gene g,
light blue g = 0 to dark blue g = 1; individuals descended from D0 or Dhalf immigrants are ringed; a frame at an
immigration state is drawn after the arrival), and below, mean g
and population over time for both arms.

From the repo root:
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1.animate_level1 \
        [--seed 1005] [--states 50] [--every 1] [--fps 4] [--name grid_animation] [--still 25]
Seed 1005 rose (one of 30 of 200); seed 1123 is a typical failed start (all 6 discriminators died in the first
state, as in most runs whose helping never rose):
    ... animate_level1 --seed 1123 --name grid_animation_failed --still 0
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                     # noqa: E402
import numpy as np                                                   # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter         # noqa: E402
from matplotlib.colors import LinearSegmentedColormap                # noqa: E402

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import level1 as V   # noqa: E402

M, L, R17 = V.M, V.L, V.R17
W_, H_ = V.GRID
RAW = Path.home() / "simulation_results" / "ir_level1" / "partC"
OUT = Path(__file__).resolve().parents[4] / "level1_ir"

SURFACE, INK, INK2, GRIDLINE, EMPTY = "#ffffff", "#191919", "#666666", "#e7e7e7", "#efefef"
BLUE_T, ORANGE_X = "#257de0", "#f47230"            # categorical slots 1 and 2 (validated defaults)
G_CMAP = LinearSegmentedColormap.from_list("g", ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"])


def replay(arm, seed, states, every):
    """Part C's run, one state per model call. Returns frames [(state, g per cell (NaN empty), immigrant-lineage
    mask per cell)], mean g per state and population per state."""
    rng = np.random.default_rng(seed + 3_000_017)
    state, k, t = None, 0, 0
    mean_g, pop, frames = [], [], []

    def snap(st, tt):
        na, nc, _, _, pos, _, _, G, _ = st
        cells = np.full(W_ * H_, np.nan)
        ring = np.zeros(W_ * H_, bool)
        cells[pos] = G
        if k > 0:                                    # after the first immigration, blocks ALLD and ALLC = immigrants
            ring[pos[: na + nc]] = True
        frames.append((tt, cells.reshape(H_, W_), ring.reshape(H_, W_)))

    out0 = M.run_sp(R17.Q, R17.O, R17.E, R17.A, V.MU, V.START_C, V._arm(arm), seed, V.GRID, return_state=True,
                    **L._kw(0))                      # the start (state 0); a separate call, reseeded, draws nothing more
    snap(L.state_of(out0), 0)
    while t < states:
        if state is None:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, V.MU, V.START_C, V._arm(arm), seed, V.GRID,
                           return_state=True, **L._kw(1))
            st0 = L.state_of(out)
        else:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, V.MU, None, V._arm(arm), seed, V.GRID, return_state=True,
                           init=state, reseed=False, **L._kw(1))
        if out[10] >= 0:
            raise RuntimeError("extinct")
        mean_g.append(float(np.asarray(out[22])[1, 0]))
        pop.append(int(np.asarray(out[0])[1, 2]))
        t += 1
        st = L.state_of(out)
        if t % V.IMM_EVERY == 0 and t < V.C_STATES:
            if k == 0:
                st = (0, 0) + st[2:]
            st, _ = V.immigrate(st, "D0" if k % 2 == 0 else "Dhalf", rng)
            k += 1
        if t % every == 0:
            snap(st, t)                              # drawn after an arrival, so every immigrant is seen
        state = st
    saved = np.load(RAW / f"{arm}_{seed}.npz")["mean_g"][:states].astype(float)
    if not np.allclose(saved, np.array(mean_g, np.float32), atol=1e-6):
        raise RuntimeError(f"replay of {arm} {seed} differs from the registered run")
    return frames, np.array(mean_g), np.array(pop)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1005)
    ap.add_argument("--states", type=int, default=50)
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--fps", type=int, default=4)
    ap.add_argument("--name", default="grid_animation", help="output file stem in ecological_models/level1_ir/")
    ap.add_argument("--still", type=int, default=25, help="state shown in the still PNG")
    a = ap.parse_args()
    runs = {arm: replay(arm, a.seed, a.states, a.every) for arm in ("T", "X")}
    print("replay matches the registered runs")

    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.edgecolor": GRIDLINE})
    fig = plt.figure(figsize=(9.6, 7.2), facecolor=SURFACE)
    gs = fig.add_gridspec(3, 2, height_ratios=[3.2, 1.2, 1.2], hspace=0.45, wspace=0.12,
                          left=0.07, right=0.97, top=0.86, bottom=0.08)
    title = fig.suptitle("", x=0.07, ha="left", fontsize=12, color=INK)
    names = {"T": "Reputations intact", "X": "Reputations shuffled (control)"}
    imgs, rings = {}, {}
    for j, arm in enumerate(("T", "X")):
        ax = fig.add_subplot(gs[0, j])
        ax.set_facecolor(EMPTY)
        im = ax.imshow(np.full((H_, W_), np.nan), cmap=G_CMAP, vmin=0, vmax=1, interpolation="nearest")
        im.cmap.set_bad(EMPTY)
        imgs[arm] = im
        rings[arm] = ax.scatter([], [], s=70, facecolors="none", edgecolors=INK, linewidths=1.8)
        ax.set_xticks(np.arange(-0.5, W_, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, H_, 1), minor=True)
        ax.grid(which="minor", color=SURFACE, linewidth=1.5)
        ax.tick_params(which="both", length=0, labelbottom=False, labelleft=False)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(names[arm], loc="left", color=BLUE_T if arm == "T" else ORANGE_X, fontsize=11)
    cb = fig.colorbar(imgs["T"], ax=[fig.axes[0], fig.axes[1]], orientation="horizontal", fraction=0.035, pad=0.02,
                      aspect=50)
    imm_txt = "; ring: descended from an immigrant (defector or half-helper)" if a.states > V.IMM_EVERY else ""
    cb.set_label("help gene g of an individual (0: never helps, 1: helps those seen as good); grey: empty cell"
                 + imm_txt, color=INK2, fontsize=8.5)
    cb.outline.set_visible(False)

    t_axis = np.arange(1, a.states + 1)
    cursors = []
    for row, (key, label, ylim) in enumerate((("g", "mean help gene g", (0, 1.05)),
                                              ("n", "population", (0, 340)))):
        ax = fig.add_subplot(gs[1 + row, :])
        for arm, col in (("T", BLUE_T), ("X", ORANGE_X)):
            y = runs[arm][1] if key == "g" else runs[arm][2]
            ax.plot(t_axis, y, color=col, lw=2, label=names[arm])
        ax.set_ylim(*ylim)
        ax.set_xlim(0, a.states)
        ax.set_ylabel(label)
        ax.grid(axis="y", color=GRIDLINE, lw=0.8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        cursors.append(ax.axvline(0, color=INK2, lw=1))
        if row == 1:
            ax.set_xlabel("state (time step)")
        else:
            ax.tick_params(labelbottom=False)
            ax.legend(loc="upper left", frameon=False, fontsize=9)

    nfr = len(runs["T"][0])

    def draw(i):
        for arm in ("T", "X"):
            t, cells, ring = runs[arm][0][i]
            imgs[arm].set_data(cells)
            yy, xx = np.nonzero(ring)
            rings[arm].set_offsets(np.c_[xx, yy] if len(xx) else np.zeros((0, 2)))
        for c in cursors:
            c.set_xdata([t, t])
        title.set_text(f"Indirect reciprocity on a 320-cell grid, seed {a.seed}, state {t:,}\n"
                       f"Start: 6 discriminators among 314 defectors, no stored food."
                       + ("\nEvery 200 states an immigrant arrives, alternately a defector and a half-helper."
                          if a.states > V.IMM_EVERY else ""))
        return list(imgs.values()) + list(rings.values()) + cursors + [title]

    title.set_fontsize(10.5)
    anim = FuncAnimation(fig, draw, frames=nfr, interval=1000 / a.fps, blit=False)
    OUT.mkdir(parents=True, exist_ok=True)
    gif = OUT / f"{a.name}.gif"
    anim.save(gif, writer=PillowWriter(fps=a.fps), dpi=72)
    draw(min(nfr - 1, a.still // a.every))
    fig.savefig(OUT / f"{a.name}_still.png", dpi=110, facecolor=SURFACE)
    print("wrote", gif, f"({gif.stat().st_size / 1e6:.1f} MB, {nfr} frames)")


if __name__ == "__main__":
    main()
