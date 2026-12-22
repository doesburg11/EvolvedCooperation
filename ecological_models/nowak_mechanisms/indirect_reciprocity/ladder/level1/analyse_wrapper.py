"""Runs the registered analysis (run_level1.analyse) unchanged, except that the summary is written with numpy scalars
converted to Python types. Reason: the registered run's analyse stage stopped at json.dumps on a numpy bool (2026-12-22),
after all simulation stages had finished; editing run_level1.py would change the experiment hash and invalidate the
saved outputs. Only the JSON writing is replaced; every measure, criterion and verdict is computed by the registered
code.
    PYTHONPATH=. ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1.analyse_wrapper
"""

import json
import os

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import run_level1 as RL


def _conv(o):
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    raise TypeError(type(o))


def _save_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, default=_conv))
    os.replace(tmp, path)


if __name__ == "__main__":
    RL._save_json = _save_json
    RL.main("analyse")
