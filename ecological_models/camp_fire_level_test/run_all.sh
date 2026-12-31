#!/bin/bash
# The registered test: the tests first, then every stage in order (PREREG.md). A stage that stops ends the run.
set -euo pipefail
cd "$(dirname "$0")/../.."
PYTHON="$PWD/.conda/bin/python"
OUT="$HOME/simulation_results/camp_fire_level_test"
mkdir -p "$OUT"
echo "$(date '+%F %T') tests" | tee -a "$OUT/run.log"
"$PYTHON" -m pytest -q ecological_models/camp_fire_level_test/tests 2>&1 | tee -a "$OUT/run.log"
for stage in residents calibration trials_a interim trials_b dilemma long_runs judge; do
    echo "$(date '+%F %T') start $stage" | tee -a "$OUT/run.log"
    "$PYTHON" -m ecological_models.camp_fire_level_test.run_level "$stage" 2>&1 | tee -a "$OUT/run.log"
done
echo "$(date '+%F %T') finished" | tee -a "$OUT/run.log"
