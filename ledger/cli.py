"""mini-ledger CLI: add expenses, seed sample data, print the report."""
import argparse

from ledger.money import to_cents
from ledger.report import render, totals_by_category
from ledger.store import add_entry, all_entries, connect

_SAMPLE = [
    ("2026-07-01", "groceries", "84.10", "charge"),
    ("2026-07-03", "transport", "12.00", "charge"),
    ("2026-07-05", "groceries", "23.55", "charge"),
    ("2026-07-08", "gear", "199.99", "charge"),
    ("2026-07-09", "gear", "199.99", "refund"),   # returned it — see issue #1
    ("2026-07-12", "transport", "12.00", "charge"),
]


def main() -> None:
    parser = argparse.ArgumentParser(prog="ledger")
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="add an entry")
    add_p.add_argument("day")
    add_p.add_argument("category")
    add_p.add_argument("amount")
    add_p.add_argument("--kind", choices=["charge", "refund"], default="charge")

    sub.add_parser("seed", help="create ledger.db with sample data")
    sub.add_parser("report", help="print totals by category")

    args = parser.parse_args()
    conn = connect()

    if args.command == "add":
        add_entry(conn, args.day, args.category, to_cents(args.amount), args.kind)
        print("added")
    elif args.command == "seed":
        for day, category, amount, kind in _SAMPLE:
            add_entry(conn, day, category, to_cents(amount), kind)
        print(f"seeded {len(_SAMPLE)} entries")
    elif args.command == "report":
        print(render(totals_by_category(all_entries(conn))))


if __name__ == "__main__":
    main()
