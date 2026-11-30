---
name: ledger-conventions
description: Use when editing or testing mini-ledger code: money rules, rounding, tests.
---

# House rules for `ledger/`

- **Money is integer cents.** Never a float, never a `Decimal` in storage. Convert
  at the boundary only, through `money.to_cents` / `money.from_cents`.
- **Rounding is banker's** (round half to even). `money.py` already does this;
  do not reimplement rounding anywhere else.
- **All SQL lives in `store.py`.** A query written in `report.py`, `cli.py` or a
  test is a rule violation even when it works.
- **Run `make test`, never bare `pytest`.** Bare pytest fails: the suite needs
  `PYTHONPATH=.`.

When a change would break one of these, say so and propose the compliant version
instead of writing the violation.
