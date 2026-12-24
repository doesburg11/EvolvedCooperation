#!/bin/bash
# Runs the registered stages of rung 17f in order (PREREGISTRATION.md). Stops at the first failing stage.
# The first look (stage look, read only) is run by hand at about 19 CPU-hours; it is not part of this script.
set -euo pipefail
cd "$(dirname "$0")/../../../../.."
PY=./.conda/bin/python
M=ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17f_partial_charge.run_charge
export PYTHONPATH="$PWD" OMP_NUM_THREADS=1
$PY -m pytest -q -n 8 ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17f_partial_charge/tests
for st in partB seg2 budget seg3 analyse; do echo "=== stage $st $(date)"; $PY -m $M $st; done
echo "=== done $(date)"
