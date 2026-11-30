# handoff

Files the professor copies into place during class, one folder per lecture, each
mirroring its destination path. `l3/SPEC.md` is the reference spec that replaces the
draft written in Lecture 3; every later branch carries it at the root. The agent cannot read this folder: the PreToolUse
hook `.claude/hooks/no-handoff.sh` blocks any tool call that names it.

    cp handoff/l5/.claude/agents/fixer.md .claude/agents/
