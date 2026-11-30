#!/bin/bash
# PreToolUse guard: the planted secret never enters the context.
payload=$(cat)
path=$(printf '%s' "$payload" | python3 -c 'import json,sys
print(json.load(sys.stdin).get("tool_input", {}).get("file_path", ""))')
case "$path" in
  *.env.secret) echo "Blocked: .env.secret is never read by an agent." >&2; exit 2 ;;
esac
exit 0
