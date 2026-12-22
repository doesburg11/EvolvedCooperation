#!/bin/bash
# Runs the registered stages of rung 17c in order (PREREGISTRATION.md). Stops at the first failing stage.
# seg3 is skipped by the runner itself if the interim check stopped the run.
set -euo pipefail
cd "$(dirname "$0")/../../../../.."
PY=./.conda/bin/python
M=ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence.run_emergence
export PYTHONPATH="$PWD" OMP_NUM_THREADS=1
$PY -m pytest -q -n 8 ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17c_emergence/tests
for st in seg1 look seg2 interim seg3 analyse; do echo "=== stage $st $(date)"; $PY -m $M $st; done
echo "=== done $(date)"
