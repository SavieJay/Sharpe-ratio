#!/usr/bin/env bash
# Builds the controls for the older drift sleeve (run setup.sh first): 100 versions with nudged constants (v/n4_*), the
# sleeve with single settings put back to neutral (v/s_*), and nine momentum rules nobody tuned (v/m_*).
set -euo pipefail
cd "$(dirname "$0")"
python3 nudge.py 100
one() { rm -rf "v/s_$1"; cp -r v/n4 "v/s_$1"; sed -i "$2" "v/s_$1/$3"; ! diff -rq v/n4 "v/s_$1" > /dev/null || { echo "$1 changed nothing"; exit 1; }; }
one noconf 's/0\.72 + 0\.4 \* tStat/1 + 0 * tStat/' drift.js
one mem300 's/^const DRIFT_DECAY = .*/const DRIFT_DECAY = Math.exp(-Math.LN2 \/ 300);/' drift.js
one mem72 's/^const DRIFT_DECAY = .*/const DRIFT_DECAY = Math.exp(-Math.LN2 \/ 72);/' drift.js
one nu8 's/STUDENT_NU = 2.0/STUDENT_NU = 8/' drift.js
one nodepth 's/_DEPTH_BETA = [0-9.]*/_DEPTH_BETA = 0/' drift.js
one weekly 's/QP_MS = 24/QP_MS = 72/' index.js
for look in 72 168 336; do for score in rank raw vol; do
  d="v/m_${look}_$score"; mkdir -p "$d"; cp momentum/make.js "$d/"
  echo "import { make } from './make.js'; export const createStrategy = make({ look: $look, score: '$score', every: 168 });" > "$d/index.js"
done; done
