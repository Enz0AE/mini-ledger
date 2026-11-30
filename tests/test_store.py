from ledger.store import add_entry, all_entries, connect


def make_conn():
    return connect(":memory:")


def test_add_and_read_back():
    conn = make_conn()
    add_entry(conn, "2026-07-01", "groceries", 8410)
    entries = all_entries(conn)
    assert len(entries) == 1
    assert entries[0].category == "groceries"
    assert entries[0].cents == 8410
    assert entries[0].kind == "charge"


def test_refund_kind_is_stored():
    conn = make_conn()
    add_entry(conn, "2026-07-09", "gear", 19999, kind="refund")
    assert all_entries(conn)[0].kind == "refund"


def test_entries_ordered_by_day():
    conn = make_conn()
    add_entry(conn, "2026-07-05", "b", 1)
    add_entry(conn, "2026-07-01", "a", 2)
    days = [e.day for e in all_entries(conn)]
    assert days == sorted(days)
