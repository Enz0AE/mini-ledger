---
name: char-test
description: Use when adding tests to untested or legacy code — pins current behavior with characterization tests before any refactor or bug fix
---

# Characterization tests

1. Run the code on representative inputs; record the **actual** outputs.
2. Write tests asserting those outputs — even ones that look wrong. A pinned
   wrong behavior is documentation; changing it becomes a visible, reviewed decision.
3. Only then refactor or fix. The pins catch unintended behavior drift.

In this repo the natural target is `ledger/report.py` (untested; see issue #1).
Pin `totals_by_category` on entries that include a refund before touching the bug.
