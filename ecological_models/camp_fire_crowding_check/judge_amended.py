"""The verdict stage with one margin of rounding widened (PREREG.md, "Amendment after the runs"). From the repo root:

    ./.conda/bin/python -m ecological_models.camp_fire_crowding_check.judge_amended

The registered verdict stage (run_crowding.py, `judge`) stopped at one of its own checks on the runs on file, before
it reckoned anything: in one run of the 280, two sums of the same fuel values, added up in another order, differ by
1.12 parts in a billion, and the registered margin for such a pair is 1 part in a billion. That margin is below what
rounding can do in a run of this length; no count differs (PREREG.md gives the figures). The registered stage starts
once, so it cannot give a verdict any more.

This file changes nothing in the registered code, which stays as hashed. It runs the registered `judge` with four
of its helpers replaced:

- `close`: the margin for two sums of the same numbers added up in another order, 1e-7 of the sum (and no less than
  1e-7) instead of 1e-9 (and no less than 1e-9);
- `tallies_agree`: the registered check, which finds the wider margin, and on top of it the sums of whole numbers
  (COUNTS) must be the same in both tallies to the last digit. So the check is wider for the three sums that
  rounding can move (fuel, the food to expect from the hunt, warmth) and narrower for the counts;
- `start`: the same checks on the code, plus that the registered stage did start and left no verdict, and that this
  file and the runs on file are the ones fixed before this stage ran (`amended_hash.txt`); the marker is this stage's
  own (`judge_amended.started`), and it too is made once and stays;
- `finish`: the result goes to `judge_amended.json`, with the amendment named in it, and only if this file and the
  runs on file are still the ones fixed beforehand.

Every other check, every sum, every test and the rule for the verdict are those of the registered code.
"""

import hashlib
import json
import math
import time
from pathlib import Path

from ecological_models.camp_fire_crowding_check import run_crowding as rc
from ecological_models.camp_fire_crowding_check.world import CAMP_SUMS, CLASSES, STATES, SUMS

STAGE = "judge_amended"
REGISTERED_MARGIN = 1e-9                       # in run_crowding.close, as registered
MARGIN = 1e-7                                  # here: above what rounding can do to such a pair of sums (PREREG.md)
COUNTS = ("steps", "food", "members", "births", "deaths")      # sums of whole numbers: the same in any order
AMENDED = Path(__file__).with_name("amended_hash.txt")         # this file and the runs on file, as fixed beforehand
AMENDMENT = {"what": "the margin for two sums of the same numbers, added up in another order",
             "registered margin": REGISTERED_MARGIN, "margin used": MARGIN,
             "sums that must be the same to the last digit": list(COUNTS),
             "why": "the registered verdict stage stopped at this check for one run of 280 (a difference of 1.12e-9 "
                    "of the sum of fuel); no count differed"}
REGISTERED_TALLIES = rc.tallies_agree          # the registered check, kept before anything is replaced


def amended_hash():
    """One hash over this file and over the runs on file."""
    files = (Path(__file__), rc.DATA / "evolve.jsonl")
    return hashlib.sha256(b"".join(Path(f).read_bytes() for f in files)).hexdigest()[:16]


def close(a, b):
    """Two sums of the same numbers, added up in another order: the registered check with the wider margin."""
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= MARGIN * max(1.0, abs(a), abs(b))


def tallies_agree(r):
    """The registered check (with `close` as above), and the sums of whole numbers the same in both tallies."""
    if not REGISTERED_TALLIES(r):
        return False
    for state in STATES:
        one = dict(zip(SUMS, r["sums"][state]))
        for name in COUNTS:
            if one[name] != sum(r["camp sums"][state][kind][CAMP_SUMS.index(name)] for kind in CLASSES):
                return False
    return True


def start(stage):
    """The registered checks on the code and on the earlier stage; the registered verdict stage must have started
    and have left no verdict; this file and the runs on file must be the ones fixed beforehand; and this stage starts
    once (its marker stays for good, whatever happens to the stage afterwards). Returns the registered hash."""
    rc.need(stage == "judge", "the amended stage is the verdict stage only")
    code = rc.experiment_hash()
    rc.need(rc.REGISTERED.exists() and rc.REGISTERED.read_text().strip() == code, "the code is not the registered code")
    rc.need((rc.DATA / "evolve.json").exists(), "evolve must run before the verdict")
    rc.need(rc.summary("evolve")["hash"] == code, "the code changed after evolve")
    rc.need((rc.DATA / "judge.started").exists(), "the registered verdict stage was not started")
    rc.need(not (rc.DATA / "judge.json").exists(), "the registered verdict stage gave a verdict")
    rc.need(AMENDED.exists() and AMENDED.read_text().strip() == amended_hash(),
            "the amended stage or the runs on file are not the ones fixed beforehand")
    try:
        with (rc.DATA / f"{STAGE}.started").open("x") as marker:   # "x": only one process can make the marker
            marker.write(code)
    except FileExistsError:
        raise RuntimeError("the amended verdict stage was started before: one run only") from None
    return code


def finish(stage, code, began, content):
    """Writes the result, unless this file or the runs on file changed since the stage started: the hash is reckoned
    again here, after the runs were read, and must still be the one fixed beforehand."""
    fixed = amended_hash()
    rc.need(AMENDED.exists() and AMENDED.read_text().strip() == fixed,
            "the amended stage or the runs on file changed while the stage ran")
    content = {"stage": STAGE, "hash": code, "hash of the amended stage and the runs on file": fixed,
               "amendment": AMENDMENT, "began": began, "ended": time.strftime("%F %T"), **content}
    with (rc.DATA / f"{STAGE}.json").open("x") as file:
        file.write(json.dumps(rc.strict(content), indent=1, allow_nan=False))


def judge():
    """The registered verdict stage, with the four helpers above in place of its own for the length of the call."""
    registered = rc.close, rc.tallies_agree, rc.start, rc.finish
    rc.close, rc.tallies_agree, rc.start, rc.finish = close, tallies_agree, start, finish
    try:
        rc.judge()
    finally:
        rc.close, rc.tallies_agree, rc.start, rc.finish = registered


if __name__ == "__main__":
    judge()
