#!/bin/bash
# Runs the registered stages in order (ecological_models/level1_ir/README.md). Stops at the first failing stage;
# after a budget stop at the interim check, a2 is skipped and the analysis reports Part A as inconclusive.
set -euo pipefail
cd "$(dirname "$0")/../../../../.."
PY=./.conda/bin/python
M=ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1.run_level1
export PYTHONPATH="$PWD" OMP_NUM_THREADS=1
$PY -m pytest -q -n 8 ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level1/tests
for st in 0 a1 interim; do echo "=== stage $st $(date)"; $PY -m $M $st; done
D=ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level1/data
if $PY -c "import json,sys; sys.exit(0 if json.load(open('$D/interim.json'))['budget_stop'] else 1)"; then
  echo "=== budget stop: a2 skipped"
else
  echo "=== stage a2 $(date)"; $PY -m $M a2
fi
for st in B C analyse; do echo "=== stage $st $(date)"; $PY -m $M $st; done
echo "=== done $(date)"
