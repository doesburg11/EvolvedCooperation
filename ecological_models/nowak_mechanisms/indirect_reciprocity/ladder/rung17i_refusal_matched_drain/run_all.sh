#!/bin/bash
# Runs the registered stages of rung 17i in order (PREREGISTRATION.md). Stops at the first failing stage
# (the interim stage exits non-zero if the registered kill rule applies).
set -euo pipefail
cd "$(dirname "$0")/../../../../.."
PY=./.conda/bin/python
M=ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17i_refusal_matched_drain.run_refusal
export PYTHONPATH="$PWD" OMP_NUM_THREADS=1
$PY -m pytest -q -n 8 ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17i_refusal_matched_drain/tests
for st in seg1 interim seg2 analyse; do echo "=== stage $st $(date)"; $PY -m $M $st; done
echo "=== done $(date)"
