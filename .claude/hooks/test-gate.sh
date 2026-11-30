#!/bin/bash
# Stop-hook test gate: the agent may not declare "done" while the suite is red.
# Exit 0  -> allow the stop.
# Exit 2  -> block the stop; stderr is fed back to the agent as the reason.
cd "$(dirname "$0")/../.." || exit 0

# Call the venv interpreter directly (Windows: Scripts/python.exe, macOS/Linux: bin/python).
if [ -x .venv/Scripts/python.exe ]; then PY=.venv/Scripts/python.exe
elif [ -x .venv/bin/python ]; then PY=.venv/bin/python
else PY=python
fi

LOG="${TMPDIR:-${TEMP:-/tmp}}/mini-ledger-test-gate.log"
if PYTHONPATH=. "$PY" -m pytest -q > "$LOG" 2>&1; then
  exit 0
else
  echo "Test gate: the suite is failing — fix it before finishing:" >&2
  tail -5 "$LOG" >&2
  exit 2
fi
