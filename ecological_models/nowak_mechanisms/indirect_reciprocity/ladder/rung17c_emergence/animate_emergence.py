"""Animation of rung 17c (helping by reputation arising from no helping at all) for one seed, reputations intact (T)
next to reputations shuffled (X). Not part of the registered test and outside its experiment hash.

The run is replayed with the registered procedure (emergence.run_block: same all-defector start, mutation, block
reseeding, an immigrant every 200 states), in steps of 200 states, which draws the same random numbers as the
registered run. Before drawing, the replayed mean g is checked against the run's saved checkpoint
(~/simulation_results/ir_rung17c/<arm>_<seed>.npz), so the animation shows that run.

Each frame (one per 400 states by default, drawn after that state's immigrant has arrived): the 20 x 16 grid (each square a cell;
empty cells light grey; an individual's colour is its help gene g, light blue g = 0 to dark blue g = 1), and below,
mean g and population over time for both arms.

From the repo root:
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence.animate_emergence \
        [--seed 2086] [--states 32000] [--every 400] [--fps 8] [--still 26000]
Seed 2086 is one of the fastest rises among the 177 runs that held (smoothed mean g from below 0.1 to above 0.9 in
about 24,000 states; the fastest took about 22,500), and the earliest of those.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                     # noqa: E402
import numpy as np                                                   # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter         # noqa: E402
from matplotlib.colors import LinearSegmentedColormap                # noqa: E402

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E  # noqa: E402

V, L, M, R17 = E.V, E.L, E.M, E.R17
W_, H_ = E.GRID
STEP = E.IMM_EVERY                                  # states per model call (200)
RAW = Path.home() / "simulation_results" / "ir_rung17c"
OUT = Path(__file__).resolve().parent

SURFACE, INK, INK2, GRIDLINE, EMPTY = "#ffffff", "#191919", "#666666", "#e7e7e7", "#efefef"
BLUE_T, ORANGE_X = "#257de0", "#f47230"            # as in ../level1/animate_level1.py
G_CMAP = LinearSegmentedColormap.from_list("g", ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"])


def cells_of(st):
    _, _, _, _, pos, _, _, G, _ = st
    cells = np.full(W_ * H_, np.nan)
    cells[pos] = G
    return cells.reshape(H_, W_)


def replay(arm, seed, states):
    """emergence.run_block's loop, one 200-state step per model call, keeping the grid after every step.
    Returns frames [(state, cells)], mean g per state and population per state."""
    assert states % STEP == 0 and states < E.STATES
    mean_g, pop, frames = np.full(states, np.nan), np.zeros(states, int), []
    state, t = None, 0
    frames.append((0, cells_of(L.state_of(_start_only(arm, seed)))))   # before the run: this call reseeds
    while t < states:
        j = t // E.BLOCK
        first = t % E.BLOCK == 0
        if first:
            rng = E.imm_rng(seed, j)
        if state is None:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, E.START, V._arm(arm), E.block_seed(seed, j), E.GRID,
                           return_state=True, **L._kw(STEP))
        else:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, None, V._arm(arm), E.block_seed(seed, j), E.GRID,
                           return_state=True, init=state, reseed=first, **L._kw(STEP))
        if out[10] >= 0:
            raise RuntimeError("extinct")
        c, gs = np.asarray(out[0]), np.asarray(out[22])
        mean_g[t:t + STEP] = gs[1:, 0]
        pop[t:t + STEP] = c[1:, 2]
        t += STEP
        st = L.state_of(out)
        k = t // E.IMM_EVERY - 1
        if k == 0:
            st = (0, 0) + st[2:]
        st, _ = V.immigrate(st, "D0" if k % 2 == 0 else "Dhalf", rng)
        frames.append((t, cells_of(st)))
        state = st
    saved = np.load(RAW / f"{arm}_{seed}.npz")["mean_g"][:states]
    if not np.allclose(saved, mean_g.astype(np.float32), atol=1e-6):
        raise RuntimeError(f"replay of {arm} {seed} differs from the registered run")
    return frames, mean_g, pop


def _start_only(arm, seed):
    """The state-0 population (all defectors), from a separate zero-length call that draws nothing for the run."""
    return M.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, E.START, V._arm(arm), E.block_seed(seed, 0), E.GRID,
                    return_state=True, **L._kw(0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=2086)
    ap.add_argument("--states", type=int, default=32_000)
    ap.add_argument("--every", type=int, default=400, help="states per frame, a multiple of 200")
    ap.add_argument("--fps", type=int, default=8)
    ap.add_argument("--name", default="emergence_animation")
    ap.add_argument("--still", type=int, default=26_000, help="state shown in the still PNG")
    a = ap.parse_args()
    if a.every % STEP:
        sys.exit("--every must be a multiple of 200")
    runs = {arm: replay(arm, a.seed, a.states) for arm in ("T", "X")}
    for arm in runs:                                 # keep every a.every-th state's frame
        fr, g, n = runs[arm]
        runs[arm] = ([f for f in fr if f[0] % a.every == 0], g, n)
    print("replay matches the registered runs")

    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.edgecolor": GRIDLINE})
    fig = plt.figure(figsize=(9.6, 7.2), facecolor=SURFACE)
    gs = fig.add_gridspec(3, 2, height_ratios=[3.2, 1.2, 1.2], hspace=0.45, wspace=0.12,
                          left=0.08, right=0.97, top=0.86, bottom=0.08)
    title = fig.suptitle("", x=0.08, ha="left", fontsize=10.5, color=INK)
    names = {"T": "Reputations intact", "X": "Reputations shuffled (control)"}
    imgs = {}
    for j, arm in enumerate(("T", "X")):
        ax = fig.add_subplot(gs[0, j])
        ax.set_facecolor(EMPTY)
        im = ax.imshow(np.full((H_, W_), np.nan), cmap=G_CMAP, vmin=0, vmax=1, interpolation="nearest")
        im.cmap.set_bad(EMPTY)
        imgs[arm] = im
        ax.set_xticks(np.arange(-0.5, W_, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, H_, 1), minor=True)
        ax.grid(which="minor", color=SURFACE, linewidth=1.5)
        ax.tick_params(which="both", length=0, labelbottom=False, labelleft=False)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_title(names[arm], loc="left", color=BLUE_T if arm == "T" else ORANGE_X, fontsize=11)
    cb = fig.colorbar(imgs["T"], ax=[fig.axes[0], fig.axes[1]], orientation="horizontal", fraction=0.035, pad=0.02,
                      aspect=50)
    cb.set_label("help gene g of an individual (0: never helps, 1: helps those seen as good); grey: empty cell",
                 color=INK2, fontsize=8.5)
    cb.outline.set_visible(False)

    t_axis = np.arange(1, a.states + 1) / 1000
    cursors = []
    for row, (key, label, ylim) in enumerate((("g", "mean help gene g", (0, 1.05)), ("n", "population", (0, 340)))):
        ax = fig.add_subplot(gs[1 + row, :])
        for arm, col in (("T", BLUE_T), ("X", ORANGE_X)):
            y = runs[arm][1] if key == "g" else runs[arm][2]
            ax.plot(t_axis, y, color=col, lw=0.8, alpha=0.9, label=names[arm])
        ax.set_ylim(*ylim)
        ax.set_xlim(0, a.states / 1000)
        ax.set_ylabel(label)
        ax.grid(axis="y", color=GRIDLINE, lw=0.8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        cursors.append(ax.axvline(0, color=INK2, lw=1))
        if row == 1:
            ax.set_xlabel("state (thousands)")
        else:
            ax.tick_params(labelbottom=False)
            ax.legend(loc="upper left", frameon=False, fontsize=9)

    nfr = len(runs["T"][0])

    def draw(i):
        for arm in ("T", "X"):
            t, cells = runs[arm][0][i]
            imgs[arm].set_data(cells)
        for c in cursors:
            c.set_xdata([t / 1000, t / 1000])
        title.set_text(f"Helping by reputation arising from none, 320-cell grid, seed {a.seed}, state {t:,}\n"
                       "Start: 320 defectors, nobody helps. Mutation on; every 200 states an immigrant arrives,\n"
                       f"alternately a defector and a half-helper. One frame per {a.every} states.")
        return list(imgs.values()) + cursors + [title]

    anim = FuncAnimation(fig, draw, frames=nfr, interval=1000 / a.fps, blit=False)
    gif = OUT / f"{a.name}.gif"
    anim.save(gif, writer=PillowWriter(fps=a.fps), dpi=72)
    draw(min(nfr - 1, a.still // a.every))
    fig.savefig(OUT / f"{a.name}_still.png", dpi=110, facecolor=SURFACE)
    print("wrote", gif, f"({gif.stat().st_size / 1e6:.1f} MB, {nfr} frames)")


if __name__ == "__main__":
    main()
