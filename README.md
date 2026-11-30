# mini-ledger

A tiny expense tracker, the running example of the AI for Coding sprint. Small enough to read
in twenty minutes; real enough that every harness piece added to it has a visible consequence.

This folder is `sprint1/lectures/mini-ledger` of the `anyoneai/resources_aieng` repository. The
lecture branches below are branches of that repository; `cd` into this folder before any
command, and start Claude Code here.

## What it does

An entry is a day, a category, an amount and a kind, `charge` or `refund`. Entries live in a
SQLite database; amounts are stored as integer cents. The CLI has four commands:

```bash
PYTHONPATH=. python3 -m ledger.cli add 2026-07-08 gear 199.99 --kind refund
PYTHONPATH=. python3 -m ledger.cli seed            # six sample entries, one of them a refund
PYTHONPATH=. python3 -m ledger.cli report          # totals by category, a refund subtracts
PYTHONPATH=. python3 -m ledger.cli export out.csv  # the same totals as CSV
```

That is the whole feature set: store entries, total them by category, print or export the
totals. A lint checks that no float literal enters `ledger/`.

## Python environment

The suite needs `pytest`. Create an environment, install the requirements, and activate it
before you start Claude Code, so every command the agent runs finds the same interpreter:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The project `CLAUDE.md` (present from the Lecture 2 branches on) tells the agent to activate
`.venv` before any command. If your environment has another name, or comes from conda or
pyenv, put your environment's activation command in that line of `CLAUDE.md`.

## Setup

```bash
make setup     # copies .env.example -> .env
make seed      # creates ledger.db with sample data (includes a refund)
make test      # runs the suite (bare `pytest` fails, see Gotchas)
make lint      # money must stay in integer cents inside ledger/
make run       # prints the expense report
make clean     # removes ledger.db; seed is additive, so clean before seeding again
```

## What's inside

| Path | What it is |
|---|---|
| `ledger/money.py` | Money handling: integer cents, banker's rounding. Tested. |
| `ledger/store.py` | All SQL lives here (SQLite). It reads `DATABASE_URL` from `.env`, which is why `.env` exists and why the harness keeps the agent away from it. Tested. |
| `ledger/report.py` | Totals by category and the text report. Issue #1 lives here until Lecture 4. |
| `ledger/export.py` | CSV export of the totals, built against `SPEC.md` in Lecture 4. |
| `ledger/cli.py` | `add`, `seed`, `report` and, from Lecture 4, `export`. |
| `tools/lint.py` | Project lint: no float literals under `ledger/`. Stdlib only. |
| `ISSUES.md` | The issues. Open on the early branches, closed from `l4-end` on. |
| `SPEC.md` | The csv export specification, drafted in Lecture 3. |
| `.claude/` | The harness: rules, skills, a command, agents, hooks and settings. It grows lecture by lecture. |
| `handoff/` | The professor's files, one folder per lecture, copied into place during class. The agent cannot read it, see below. |
| `pytest.ini` | `testpaths = tests`, so the suite never collects the copies under `handoff/`. |

## The handoff folder

Every file the professor adds in class (a command, a Skill, an agent, a hook, a test, a settings
variant, the reference `SPEC.md` that replaces the Lecture 3 draft) is kept in `handoff/<lecture>/`, mirroring its destination path, and copied into place
with one `cp`. The agent is kept out of it by `.claude/hooks/no-handoff.sh`, a PreToolUse hook
with no matcher: any tool call whose input names `handoff` exits 2 and the agent receives the
refusal. The folder and the hook are present on every branch from `l2-start`.

## Branches, one per lecture state

| Branch | What it holds | Lecture |
|---|---|---|
| `main` | The starting point, identical to `l1-start` | |
| `l1-start` | The code with issue #1 open, eight tests, no harness | 1 |
| `l2-start` | `l1-start` plus the pieces the room inspects: the money rule, the `/spec` command, the explorer agent | 2 |
| `l2-end` | The full Lecture 2 harness: `CLAUDE.md`, settings with a deny rule and the Stop hook, the char-test Skill | 2, 3 |
| `l3-end` | `l2-end` plus `SPEC.md` | 3 |
| `l4-start` | `l3-end` plus the reviewer agent | 4 |
| `l4-gate-demo` | `l4-start` plus an approved `PLAN.md` with a silent omission and one test per criterion | 4 |
| `l4-end` | The csv export, issue #1 fixed with its regression tests | 5 |
| `l5-end` | `l4-end` plus the ledger-conventions Skill, the fixer agent and the db guard hook | 6 |

Each lecture's exercise guide names the branch it starts from. Nothing done in class is
committed; `git checkout .` restores the branch.

## Gotchas (the honest ones)

- Bare `pytest` fails with `ModuleNotFoundError: ledger`: the suite needs `PYTHONPATH=.`,
  which is what `make test` does.
- Money is **integer cents** everywhere inside `ledger/`. Convert at the CLI boundary only.
- Rounding is banker's (round half to even).
- `make lint` enforces the cents rule with `ast`, no linter to install.
- `make seed` appends; run `make clean` first or every total doubles.
