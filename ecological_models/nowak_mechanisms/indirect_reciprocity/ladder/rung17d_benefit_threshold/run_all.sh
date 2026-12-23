#!/bin/bash
# Runs the registered stages of rung 17d in order (PREREGISTRATION.md). Stops at the first failing stage.
# seg3 is skipped by the runner itself if the budget check stopped the run.
set -euo pipefail
cd "$(dirname "$0")/../../../../.."
PY=./.conda/bin/python
M=ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold.run_threshold
export PYTHONPATH="$PWD" OMP_NUM_THREADS=1
$PY -m pytest -q -n 8 ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17d_benefit_threshold/tests
for st in partB seg1 look seg2 budget seg3 analyse; do echo "=== stage $st $(date)"; $PY -m $M $st; done
echo "=== done $(date)"
