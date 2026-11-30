# CLAUDE.md

## Commands
- Python environment: `.venv`. The Makefile calls the venv interpreter directly, so `make <target>` needs no activation (works in PowerShell, cmd and bash). For other commands activate first: `source .venv/Scripts/activate` (Windows Git Bash), `.venv\Scripts\Activate.ps1` (PowerShell), `.venv/bin/activate` (macOS/Linux)
- `make test` — full suite; bare `pytest` fails (needs `PYTHONPATH=.`)
- `make run` — print the report
- `make seed` — create ledger.db with sample data

## Gotchas
- Money is integer cents everywhere inside `ledger/` — never floats
- `ledger/store.py` owns all SQL; don't write queries elsewhere
- Rounding is banker's (round half to even)
