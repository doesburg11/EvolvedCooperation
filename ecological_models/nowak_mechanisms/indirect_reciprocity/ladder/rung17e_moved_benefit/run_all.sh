#!/bin/bash
# Runs the registered stages of rung 17e in order (PREREGISTRATION.md). Stops at the first failing stage.
# seg2, budget and seg3 do nothing if Part B's check failed; seg3 is skipped by the runner if the budget check stopped it.
set -euo pipefail
cd "$(dirname "$0")/../../../../.."
PY=./.conda/bin/python
M=ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit.run_moved
export PYTHONPATH="$PWD" OMP_NUM_THREADS=1
$PY -m pytest -q -n 8 ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17e_moved_benefit/tests
for st in partB seg2 budget seg3 analyse; do echo "=== stage $st $(date)"; $PY -m $M $st; done
echo "=== done $(date)"
