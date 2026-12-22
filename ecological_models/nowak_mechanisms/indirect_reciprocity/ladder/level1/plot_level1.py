"""Figure of the indirect-reciprocity level-1 test at 320 cells (ecological_models/level1_ir/).

Reads only; runs no simulation. Not part of the registered experiment (not in run_level1.code_sha).

  A  Arises (Part A): 6 discriminators and 6 neutral marker defectors placed at random among 308 defectors, mutation
     off; mean size of the discriminator group and of the marker group at states 0, 50, 100, 200, 400 and 1,000 over all
     trials, reputations intact (T) and shuffled (X).
  B  Dilemma (Part B), shuffled arm: left, the discriminators' share at state 200 in the 20 runs that start half
     discriminators, half defectors (an extinct run counts as 1, as registered); right, the mean population over states
     501-1,000 of the 10 runs of all discriminators and the 10 of all defectors.
  C  The run with invaders arising (Part C): w(s), the mean of mean g over states s-999..s, 200 runs per arm over
     100,000 states from 6 discriminators among 314 defectors, mutation on, a D0 or Dhalf immigrant every 200 states;
     the registered floor 0.5. Drawn every 100 states.
  D  The first 5,000 states of C, mean g per state, no smoothing.

The number of runs that rose and held (Part C's registered definitions) is computed here and, when the run's
data/analysis.json exists, checked against it.

Raw input: ~/simulation_results/ir_level1/partA/*.json and partC/*.npz (not in the repository), and the committed
data/partB.json.

Usage (from the repository root):
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1.plot_level1 \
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
RAW = Path.home() / "simulation_results" / "ir_level1"
DATA = HERE / "data"
STATES_A = (0, 50, 100, 200, 400, 1000)
START_A = 6                     # group size at state 0 (README, Part A)
FLOOR = 0.5
W = 1_000
C_STATES = 100_000
EXPECT = dict(A_T=2_500, A_X=2_600, B_mix=20, B_pure=10, C=200)   # plan.json and README; a shortfall is an error
T_COL, X_COL = "#1f6fb4", "#c0504d"
T_LAB, X_LAB = "reputations intact (T)", "control: reputations shuffled (X)"


def part_a(arm):
    rows = []
    for f in sorted(glob.glob(str(RAW / "partA" / f"{arm}_*.json"))):
        d = json.loads(Path(f).read_text())
        if d["arm"] != arm:
            raise ValueError(f"{f}: arm {d['arm']}")
        rows += d["rows"]
    if len(rows) != EXPECT[f"A_{arm}"]:
        raise ValueError(f"Part A {arm}: {len(rows)} trials, expected {EXPECT[f'A_{arm}']}")
    disc = [START_A] + [np.mean([r["sizes"][str(t)][0] for r in rows]) for t in STATES_A[1:]]
    mark = [START_A] + [np.mean([r["sizes"][str(t)][1] for r in rows]) for t in STATES_A[1:]]
    r200 = sum(r["sizes"]["200"][0] for r in rows) / sum(r["sizes"]["200"][1] for r in rows)
    return np.array(disc), np.array(mark), len(rows), r200


def part_b():
    d = json.loads((DATA / "partB.json").read_text())
    share = np.array([1.0 if m["extinct"] else m["share"] for m in d["mix"]])
    pop_c = np.array([p["mean_n"] for p in d["pure"] if p["kind"] == "C"])
    pop_d = np.array([p["mean_n"] for p in d["pure"] if p["kind"] == "D"])
    if len(share) != EXPECT["B_mix"] or len(pop_c) != EXPECT["B_pure"] or len(pop_d) != EXPECT["B_pure"]:
        raise ValueError(f"Part B: {len(share)} mixed, {len(pop_c)} + {len(pop_d)} pure runs")
    return share, pop_c, pop_d


def part_c(arm):
    files = sorted(glob.glob(str(RAW / "partC" / f"{arm}_*.npz")))
    if len(files) != EXPECT["C"]:
        raise ValueError(f"Part C {arm}: {len(files)} runs, expected {EXPECT['C']}")
    return [np.load(f)["mean_g"].astype(np.float64) for f in files]


def w_of(g):
    """w(s) for s = W..C_STATES: mean of mean g over states s-999..s (mean_g[0] is state 1). NaN after extinction."""
    c = np.cumsum(np.insert(g, 0, 0.0))
    return np.arange(W, len(g) + 1), (c[W:] - c[:-W]) / W


def risen_holds(g):
    s, w = w_of(g)
    ok = ~np.isnan(w)
    risen = bool(np.any((w >= FLOOR) & ok & (s <= 5_000)))
    tail = w[s >= 5_000]
    holds = bool(np.all(tail >= FLOOR) and not np.isnan(tail).any() and np.nanmean(g[-100:]) >= FLOOR
                 and not np.isnan(g[-100:]).any())
    return risen, holds


def draw(outs):
    fig = plt.figure(figsize=(14, 10.6))
    gs = fig.add_gridspec(2, 2)
    a = fig.add_subplot(gs[0, 0])
    gb = gs[0, 1].subgridspec(1, 2, wspace=0.45)
    b1, b2 = fig.add_subplot(gb[0, 0]), fig.add_subplot(gb[0, 1])
    c = fig.add_subplot(gs[1, 0])
    d = fig.add_subplot(gs[1, 1])
    stats = {}

    # A arises
    for arm, col, lab in (("T", T_COL, T_LAB), ("X", X_COL, X_LAB)):
        disc, mark, n, r200 = part_a(arm)
        a.plot(STATES_A, disc, "o-", color=col, lw=2, label=f"discriminator group, {lab}")
        a.plot(STATES_A, mark, "s--", color=col, lw=1.2, label=f"neutral marker group, {lab}")
        stats[f"A_{arm}"] = dict(trials=n, R200=r200)
        zero = [t for t, v in zip(STATES_A, disc) if v == 0]
        if zero:                                    # a log axis cannot show 0
            a.annotate(f"0 from state {zero[0]:,} on", xy=(zero[0], 0.25), xytext=(zero[0] * 1.6, 0.32),
                       fontsize=8, color=col, arrowprops=dict(arrowstyle="->", color=col))
    a.set_yscale("log")
    a.set_ylim(0.2, 120)
    a.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g}"))
    a.set_xscale("symlog", linthresh=100)
    a.set_xticks(STATES_A, [f"{s:,}" for s in STATES_A])
    a.set_xlabel("state")
    a.set_ylabel("group size, individuals (mean over all trials)")
    a.set_title("A. Arises: 6 discriminators vs 6 neutral markers", loc="left")
    a.legend(fontsize=7.5, loc="lower left", title_fontsize=8,
             title=f"T: {stats['A_T']['trials']:,} trials, X: {stats['A_X']['trials']:,}")

    # B dilemma
    share, pop_c, pop_d = part_b()
    rng = np.random.default_rng(0)                  # horizontal jitter only
    b1.scatter(rng.uniform(-0.15, 0.15, len(share)), share, s=18, color=X_COL, alpha=0.7)
    b1.axhline(0.5, color="0.5", ls=":", lw=1)
    b1.text(0.2, 0.51, "start 0.5", fontsize=8, color="0.4", va="bottom")
    b1.set_xlim(-0.5, 0.5)
    b1.set_xticks([0], ["mixed\n(half and half)"])
    b1.set_ylim(-0.03, 1.0)
    b1.set_ylabel("discriminators' share at state 200")
    b1.set_title(f"B. Dilemma (X): in mixed groups\ndiscriminators lose ({len(share)} runs)", loc="left", fontsize=10.5)
    for k, (v, mk) in enumerate(((pop_c, "o"), (pop_d, "s"))):       # both worlds are in the shuffled arm (X)
        b2.scatter(k + rng.uniform(-0.15, 0.15, len(v)), v, s=18, color=X_COL, marker=mk, alpha=0.7)
    b2.set_xticks([0, 1], ["all\ndiscriminators", "all\ndefectors"])
    b2.set_xlim(-0.6, 1.6)
    b2.set_ylim(0, 340)
    b2.set_ylabel("mean population, states 501-1,000")
    b2.set_title(f"...while groups of them\ndo better ({len(pop_c)} + {len(pop_d)} runs)", loc="left", fontsize=10.5)
    stats["B"] = dict(mean_share=share.mean(), pop_c=pop_c.mean(), pop_d=pop_d.mean())

    # C and D
    for arm, col in (("X", X_COL), ("T", T_COL)):
        runs = part_c(arm)
        rh = [risen_holds(g) for g in runs]
        stats[f"C_{arm}"] = dict(runs=len(runs), risen=sum(r for r, _ in rh), holds=sum(h for _, h in rh),
                                 # as the registered count: extinct runs (NaN at the end) are not counted
                                 last5000_below=sum(not np.isnan(g[-1]) and g[-5000:].mean() < FLOOR for g in runs))
        for g in runs:
            s, w = w_of(g)
            c.plot(s[::100], w[::100], color=col, lw=0.5, alpha=0.35)
            d.plot(np.arange(1, 5001), g[:5000], color=col, lw=0.4, alpha=0.3)
    for x in (c, d):
        x.axhline(FLOOR, color="k", ls=":", lw=1)
        x.set_ylim(-0.02, 1.05)
        x.set_xlabel("state")
        x.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    lab_t = (f"{T_LAB}: {stats['C_T']['risen']} of {stats['C_T']['runs']} rose by state 5,000, "
             f"{stats['C_T']['holds']} of them held (strict reading: {stats['C_T']['holds'] / stats['C_T']['runs']:.0%} of all runs)")
    lab_x = f"{X_LAB}: {stats['C_X']['risen']} rose, {stats['C_X']['holds']} held"
    c.plot([], [], color=T_COL, lw=2, label=lab_t)
    c.plot([], [], color=X_COL, lw=2, label=lab_x)
    c.plot([], [], color="k", ls=":", lw=1, label=f"registered floor {FLOOR}")
    c.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1, frameon=False)
    c.set_ylabel("mean help tendency g\n(1,000-state moving average)")
    c.set_title("C. From 6 discriminators, 100,000 states, an invader arriving every 200", loc="left")
    d.set_ylabel("mean help tendency g (per state)")
    d.set_title("D. The first 5,000 states of C", loc="left")

    fig.suptitle("Indirect reciprocity, grid model at 320 cells: level 1 (reading: holds once risen), dilemma; "
                 "help assumed worth 3x its cost (not predators in PredPreyGrass)", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    for out in outs:
        fig.savefig(out, dpi=120)
    return stats


def check_against_analysis(stats):
    """Compare the counts computed here with the run's analysis.json, if it exists (prints only what it finds)."""
    p = DATA / "analysis.json"
    if not p.exists():
        print("analysis.json not found: counts not cross-checked")
        return
    a = json.loads(p.read_text())
    pa, pc = a["partA"]["arms"], a["partC"]
    checks = {"A_T R200": (stats["A_T"]["R200"], pa["T"]["R"]), "A_X R200": (stats["A_X"]["R200"], pa["X"]["R"]),
              "C risen": (stats["C_T"]["risen"], pc["risen"]), "C T holds": (stats["C_T"]["holds"], pc["holds_T"]),
              "C X holds": (stats["C_X"]["holds"], pc["holds_X"])}
    bad = {k: v for k, v in checks.items() if abs(v[0] - v[1]) > 1e-9}
    if bad:
        raise ValueError(f"figure counts differ from analysis.json: {bad}")
    print("counts match analysis.json:", {k: v[0] for k, v in checks.items()})


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    st = draw([Path(p) for p in sys.argv[1:]])
    for k, v in st.items():
        print(k, v)
    check_against_analysis(st)
