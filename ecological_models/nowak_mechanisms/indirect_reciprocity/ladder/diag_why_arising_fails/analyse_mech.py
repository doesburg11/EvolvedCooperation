"""Analysis of set "mech" (measure_copy.py): the registered statistics and predictions m1-m6, from
data/measure_copy.json. Writes data/measure_copy_analysis.json."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data"
SLOPE_KEYS = ("lost_fed", "births_fed", "kept_fed", "kept_unfed", "starved_unfed", "net_fed", "net_all", "recv_surv",
              "replaced_surv", "gained_fed")


def ms(v):
    v = np.asarray([x for x in v if x is not None and np.isfinite(x)], float)
    if len(v) < 2:
        return dict(mean=None, se=None, n=int(len(v)))
    return dict(mean=float(v.mean()), se=float(v.std(ddof=1) / np.sqrt(len(v))), n=int(len(v)))


def seed_slope(m, k):
    num, den = m["slope"][k]
    return num / den if den > 0 else None


def pooled_slope(ms_, k):
    num = sum(m["slope"][k][0] for m in ms_)
    den = sum(m["slope"][k][1] for m in ms_)
    return num / den if den > 0 else None


def beyond(d, z):
    return d["mean"] is not None and d["mean"] > z * d["se"]


def below(d, z):
    return d["mean"] is not None and d["mean"] < -z * d["se"]


def probe_arm(rows):
    ok = [r for r in rows if r.get("extinct_in") is None and "excluded" not in r]
    v = [r["var_start"] for r in ok]
    m_ = [r["mech"] for r in ok]
    ch = dict(birth=ms([m["d_birth"] / x for m, x in zip(m_, v)]), copy=ms([m["d_copy"] / x for m, x in zip(m_, v)]),
              **{f"split_{k}": ms([m["d_split"][k] / x for m, x in zip(m_, v)]) for k in m_[0]["d_split"]},
              ambiguous=ms([m["d_ambiguous"] / x for m, x in zip(m_, v)]),
              grad=ms([r["grad"] for r in ok]))
    sl = {k: ms([seed_slope(m, k) for m in m_]) for k in SLOPE_KEYS}
    tot = {k: int(sum(m[k] for m in m_)) for k in ("states", "cap_bound", "fed", "fed_lost", "fed_gained", "alive",
                                                    "copies", "copies_by_newborn", "unmatched_n", "ambiguous_n",
                                                    "fed_funded_below_aff")}
    sum_copy = float(sum(m["d_copy"] / x for m, x in zip(m_, v)))
    sum_lost = float(sum(m["d_split"]["lost_src"] / x for m, x in zip(m_, v)))
    return dict(seeds=len(ok), channels=ch, slopes=sl, pooled_slopes={k: pooled_slope(m_, k) for k in SLOPE_KEYS},
                totals=tot, sum_copy=sum_copy, sum_lost_src=sum_lost,
                lost_share_of_copy=sum_lost / sum_copy if sum_copy != 0 else None)


def emerge_phase(res, ph):
    m_ = [r["mech"]["phases"][ph] for r in res]
    m_ = [m for m in m_ if m["states"] > 0]
    if not m_:
        return dict(seeds=0)
    sl = {k: ms([seed_slope(m, k) for m in m_]) for k in SLOPE_KEYS}
    tot = {k: int(sum(m[k] for m in m_)) for k in ("states", "states_var", "cap_bound", "fed", "fed_lost", "alive",
                                                    "copies", "copies_by_newborn", "unmatched_n", "ambiguous_n")}
    return dict(seeds=len(m_), slopes=sl, pooled_slopes={k: pooled_slope(m_, k) for k in SLOPE_KEYS}, totals=tot,
                copy=ms([m["d_copy"] for m in m_]), birth=ms([m["d_birth"] for m in m_]),
                split={k: float(sum(m["d_split"][k] for m in m_)) for k in m_[0]["d_split"]},
                sum_copy=float(sum(m["d_copy"] for m in m_)))


def main():
    d = json.loads((DATA / "measure_copy.json").read_text())
    gate = d["gate"]
    arms = {a: probe_arm([r for r in d["probe"] if r["arm"] == a]) for a in ("T", "X")}
    phases = {ph: emerge_phase(d["emerge"], ph) for ph in ("rare", "rising", "common")}
    X, R = arms["X"], phases["rare"]
    cap_e = sum(p["totals"]["cap_bound"] for p in phases.values() if p.get("seeds"))
    st_e = sum(p["totals"]["states"] for p in phases.values() if p.get("seeds"))
    pred = dict(
        m1=below(X["channels"]["birth"], 2) and beyond(X["channels"]["copy"], 2),
        m2=beyond(X["slopes"]["lost_fed"], 3),
        m3=beyond(X["slopes"]["kept_fed"], 3),
        m4=X["sum_copy"] > 0 and X["sum_lost_src"] > 0.5 * X["sum_copy"],
        m5=all(a["totals"]["cap_bound"] < 0.01 * a["totals"]["states"] for a in arms.values()) and cap_e < 0.01 * st_e,
        m6=(R.get("seeds", 0) > 1 and beyond(R["slopes"]["lost_fed"], 3) and beyond(R["slopes"]["kept_fed"], 3)
            and beyond(R["copy"], 2)))
    if not gate["passed"]:
        pred = {k: None for k in pred}
    out = dict(gate=gate, probe=arms, emerge=phases, emerge_cap_bound=cap_e, emerge_states=st_e, predictions=pred)
    (DATA / "measure_copy_analysis.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(gate))
    for a, v in arms.items():
        c = v["channels"]
        print(a, "seeds", v["seeds"], "grad", c["grad"], "birth", c["birth"], "copy", c["copy"])
        print("  split", {k: round(c[k]["mean"], 2) for k in c if k.startswith("split_")}, "amb", round(c["ambiguous"]["mean"], 2),
              "lost share", v["lost_share_of_copy"])
        print("  slopes", {k: (round(s["mean"], 3), round(s["se"], 3)) for k, s in v["slopes"].items() if s["mean"] is not None})
        print("  totals", v["totals"])
    for ph, v in phases.items():
        if v.get("seeds"):
            print(ph, "seeds", v["seeds"], "copy", v["copy"], "birth", v["birth"], "split", v["split"])
            print("  slopes", {k: (round(s["mean"], 3), round(s["se"], 3)) for k, s in v["slopes"].items() if s["mean"] is not None})
            print("  totals", v["totals"])
    print("predictions", pred)


if __name__ == "__main__":
    main()
