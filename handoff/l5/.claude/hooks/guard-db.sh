#!/bin/bash
# PreToolUse guard: refuse commands that would destroy a ledger database.
# stdin is the event JSON; exit 2 blocks the call and hands stderr to the agent.
payload=$(cat)
command=$(printf '%s' "$payload" | python3 -c 'import json,sys
print(json.load(sys.stdin).get("tool_input",{}).get("command",""))')

pattern='\brm\b[^|;]*\.db|DROP[[:space:]]+TABLE'
pattern="$pattern|DELETE[[:space:]]+FROM[[:space:]]+entries"
if printf '%s' "$command" | grep -Eq "$pattern"; then
  echo "Blocked: that command destroys ledger data." >&2
  echo "Use 'make clean' for the local db, or write a migration." >&2
  exit 2
fi
exit 0
