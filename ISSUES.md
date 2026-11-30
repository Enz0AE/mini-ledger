# Open issues

## #1 — Report totals are wrong when a refund is involved

**Reported:** 2026-07-10
**Where:** `ledger/report.py`, `totals_by_category`

Seed the sample data and print the report:

```bash
make seed
make run
```

`gear` shows `399.98`. The sample contains one `199.99` charge and one `199.99`
refund for that category, so the correct total is `0.00`.

Every entry is summed with the same sign regardless of its `kind`. A `refund`
should reduce the category total, not add to it.

**Acceptance:** a category with one charge and one matching refund totals zero,
and `make test` stays green.

---

## #2 — No test coverage on `ledger/report.py`

`ledger/report.py` has no tests at all, which is why #1 shipped. Pin the current
behaviour before changing it.
