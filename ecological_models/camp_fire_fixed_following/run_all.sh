#!/bin/bash
# The registered test: the tests first, then every stage in order (PREREG.md). A stage that stops ends the run.
set -euo pipefail
cd "$(dirname "$0")/../.."
PYTHON="$PWD/.conda/bin/python"
mkdir -p ecological_models/camp_fire_fixed_following/data
LOG="ecological_models/camp_fire_fixed_following/data/run.log"
echo "$(date '+%F %T') tests" | tee -a "$LOG"
"$PYTHON" -m pytest -q ecological_models/camp_fire_fixed_following/tests 2>&1 | tee -a "$LOG"
for stage in evolve judge; do
    echo "$(date '+%F %T') start $stage" | tee -a "$LOG"
    "$PYTHON" -m ecological_models.camp_fire_fixed_following.run_fixed "$stage" 2>&1 | tee -a "$LOG"
done
echo "$(date '+%F %T') finished" | tee -a "$LOG"
