#!/usr/bin/env bash
# The full kpnorm green gate (CLAUDE.md). Used by CI and by hand: bash eval/green_gate.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
echo "== engine tests";   "$PY" tests/test_engine.py | tail -3
echo "== BIS sentence tests"; "$PY" tests/test_bis.py | tail -3
echo "== context tests";  "$PY" rules/kp_context.py rules/kp_context.yaml
echo "== rule audit";     "$PY" eval/audit_rules.py rules/kp_rules_*.yaml | tail -1
echo "== metrics gate (idempotency, no-op events, second-pass apply events, offsets)"; "$PY" eval/metrics.py tests/cv_ne.txt --top 5
echo "== CV output unchanged"
"$PY" engine/kpnorm.py tests/cv_ne.txt 2>/dev/null | cmp - tests/cv_out.txt
echo "GREEN GATE: pass"
