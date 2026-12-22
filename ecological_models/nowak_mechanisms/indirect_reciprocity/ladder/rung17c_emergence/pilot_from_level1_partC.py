"""Pilot for rung 17c (disclosed in PREREGISTRATION.md): rise, establishment, hold and cost statistics of the
level-1 test's Part C output (~/simulation_results/ir_level1/partC, seeds 1000-1199 per arm, experiment hash
06c919103f196149). Reads only; runs no simulation.
Run from the repo root:
    ./.conda/bin/python ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17c_emergence/pilot_from_level1_partC.py
"""
from pathlib import Path

import numpy as np

RAW = Path.home() / "simulation_results" / "ir_level1" / "partC"
HASH = "06c919103f196149"
SEEDS = range(1000, 1200)
FLOOR, EST = 0.5, 0.9


def w_of(g, w=1000):
    """w(s) for s = 1000 .. len(g): mean of mean g over states s - 999 .. s (index s - 1000)."""
    cs = np.concatenate(([0.0], np.cumsum(g)))
    return (cs[w:] - cs[:-w]) / w


def main():
    for arm in "TX":
        files = [RAW / f"{arm}_{s}.npz" for s in SEEDS]
        assert all(f.exists() for f in files), "missing Part C files"
        ext = early = 0
        late, late_fell, late_zero_before = [], 0, 0
        est_s, fell_after_est, final25k = [], 0, 0
        cpu = {"all": [], "est": [], "early": [], "never": []}
        at60 = dict(first_rise=0, above=0, est=0)
        for f in files:
            d = np.load(f)
            assert str(d["code_sha"]) == HASH, f"{f.name}: other code"
            g = d["mean_g"].astype(float)
            c = float(d["cpu_s"])
            cpu["all"].append(c)
            if int(d["extinct_at"]) >= 0 or np.isnan(g).any():
                ext += 1
                continue
            w = w_of(g)
            s = np.arange(1000, len(g) + 1)
            up = np.flatnonzero(w >= FLOOR)
            i9 = np.flatnonzero(w >= EST)
            if not len(up):
                cpu["never"].append(c)
            elif s[up[0]] <= 5000:
                early += 1
                cpu["early"].append(c)
            else:
                late.append(s[up[0]])
                late_fell += bool((w[up[0]:] < FLOOR).any())
                late_zero_before += bool((g[: s[up[0]]] == 0).any())
                if s[up[0]] <= 60_000:
                    at60["first_rise"] += 1
                if w[60_000 - 1000] >= FLOOR:
                    at60["above"] += 1
                if len(i9) and s[i9[0]] <= 60_000:
                    at60["est"] += 1
            if len(i9):
                est_s.append(s[i9[0]])
                cpu["est"].append(c)
                fell_after_est += bool((w[i9[0]:] < FLOOR).any())
            final25k += bool((w[-25_000:] >= FLOOR).all())
        print(f"{arm}: runs {len(files)}, extinct {ext}, risen by 5,000 {early}, risen later {len(late)} "
              f"(fell back {late_fell}, mean g exactly 0 at some state before the rise {late_zero_before}), "
              f"established (w >= 0.9) {len(est_s)} (fell below 0.5 afterwards {fell_after_est}), "
              f"w >= 0.5 over the last 25,000 states {final25k}")
        if late:
            print("   first rise of late risers, 10/25/50/75/90%:", np.percentile(late, [10, 25, 50, 75, 90]).round(-2))
        not_early = 200 - ext - early
        if arm == "T":
            print(f"   of the {not_early} runs not risen by 5,000, at state 60,000: first rise {at60['first_rise']}, "
                  f"w >= 0.5 then {at60['above']}, established {at60['est']}")
            late_est = [x for x in est_s if x > 5000]
            print("   of those, established by state:",
                  {t: sum(x <= t for x in late_est) for t in range(10_000, 100_001, 10_000)})
        print("   CPU s per 100,000-state run, mean:", {k: round(float(np.mean(v))) for k, v in cpu.items() if v})


if __name__ == "__main__":
    main()
