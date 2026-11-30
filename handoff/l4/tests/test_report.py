from ledger.report import totals_by_category
from ledger.store import add_entry, all_entries, connect


def test_refund_cancels_its_charge():
    conn = connect(":memory:")
    add_entry(conn, "2026-07-08", "gear", 19999, "charge")
    add_entry(conn, "2026-07-09", "gear", 19999, "refund")
    assert totals_by_category(all_entries(conn))["gear"] == 0
