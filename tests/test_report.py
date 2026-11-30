from ledger.report import totals_by_category
from ledger.store import Entry


def test_charge_and_matching_refund_total_zero():
    entries = [
        Entry(1, "2026-07-08", "gear", 19999, "charge"),
        Entry(2, "2026-07-09", "gear", 19999, "refund"),
    ]
    assert totals_by_category(entries) == {"gear": 0}
