#!/bin/bash
# Runs the registered stages in order (README: How to run). Stops at the first failing stage; after a budget stop at
# the interim check, stage 2b is skipped and the analysis reports the first half (verdicts inconclusive).
set -euo pipefail
cd "$(dirname "$0")/../../../../.."
PY=./.conda/bin/python
M=ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level2_lasts.run_lasts
export PYTHONPATH="$PWD" OMP_NUM_THREADS=1
$PY -m pytest -q -n 8 ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level2_lasts/tests
for st in burnin 0 2a interim; do echo "=== stage $st $(date)"; $PY -m $M $st; done
D=ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level2_lasts/data
if $PY -c "import json,sys; sys.exit(0 if json.load(open('$D/interim.json'))['budget_stop'] else 1)"; then
  echo "=== budget stop: 2b skipped"
else
  echo "=== stage 2b $(date)"; $PY -m $M 2b
fi
echo "=== stage analyse $(date)"; $PY -m $M analyse
echo "=== done $(date)"
