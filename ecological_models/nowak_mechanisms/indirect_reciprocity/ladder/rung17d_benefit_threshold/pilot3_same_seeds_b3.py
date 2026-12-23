"""Third pilot (disclosed in PREREGISTRATION.md): the pilot seeds 9000-9009 at b = 3, T arm, 160,000 states, so that
the arising-from-none pilot at lower b has a same-seed reference. Writes data/pilot3.json.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold.pilot3_same_seeds_b3
"""
import json
from concurrent.futures import ProcessPoolExecutor

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import pilot_threshold as P

if __name__ == "__main__":
    with ProcessPoolExecutor(10) as ex:
        runs = list(ex.map(P.job, [3.0] * 10, ["T"] * 10, P.PILOT_SEEDS))
    for r in runs:
        print(r["seed"], "rise", r["s_rise"], "E", r["s_E"], "w_end", r["w_end"], flush=True)
    (P.DATA / "pilot3.json").write_text(json.dumps(dict(states=P.PILOT_STATES, runs=runs),
                                                   default=lambda o: o.item() if hasattr(o, "item") else str(o), indent=1))
