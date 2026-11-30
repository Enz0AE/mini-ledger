.PHONY: setup test lint run seed clean

# Cross-platform: works from PowerShell/cmd (Windows) and bash/zsh (macOS/Linux).
# Uses the project's .venv interpreter directly, so no activation is needed; falls back
# to whatever `python` is on PATH when .venv does not exist. Override with `make PYTHON=...`.
# Relative path on purpose: $(wildcard) breaks on absolute paths with spaces ("Anyone AI").
ifeq ($(OS),Windows_NT)
  VENV_PY := .venv/Scripts/python.exe
else
  VENV_PY := .venv/bin/python
endif

ifneq ($(wildcard $(VENV_PY)),)
  PYTHON ?= "$(VENV_PY)"
else
  PYTHON ?= python
endif

# make sets this in the environment itself, so no shell-specific `VAR=x cmd` syntax is needed.
export PYTHONPATH := .

setup:
	@$(PYTHON) -c "import os, shutil; os.path.exists('.env') or shutil.copy('.env.example', '.env'); print('.env ready')"

test:
	$(PYTHON) -m pytest -q

lint:
	$(PYTHON) tools/lint.py

run:
	$(PYTHON) -m ledger.cli report

seed:
	$(PYTHON) -m ledger.cli seed

clean:
	$(PYTHON) -c "import os; os.path.exists('ledger.db') and os.remove('ledger.db')"
