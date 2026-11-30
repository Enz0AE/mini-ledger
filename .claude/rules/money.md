---
paths:
  - "ledger/money*.py"
  - "tests/test_money*.py"
---

- Amounts are integer cents; convert at the CLI/API boundary only
- Rounding: banker's rounding (round half to even), via `decimal.ROUND_HALF_EVEN`
- Never introduce floats into money math — `Decimal` or int cents only
