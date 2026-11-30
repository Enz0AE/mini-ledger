#!/bin/bash
# PreToolUse guard: handoff/ holds the files the professor copies into place.
# No tool reads it. stdin is the event JSON; exit 2 blocks the call.
payload=$(cat)
if printf '%s' "$payload" | python3 -c 'import json,sys
d = json.load(sys.stdin)
sys.exit(0 if "handoff" in json.dumps(d.get("tool_input", {})) else 1)'; then
  echo "Blocked: handoff/ is the professor's folder, not readable by the agent." >&2
  exit 2
fi
exit 0
