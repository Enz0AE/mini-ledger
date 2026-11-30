"""Report totals by category. Refunds subtract from their category total."""
from collections import defaultdict

from ledger.money import from_cents
from ledger.store import Entry


def totals_by_category(entries: list[Entry]) -> dict[str, int]:
    """Sum entries into per-category totals, in cents."""
    totals: dict[str, int] = defaultdict(int)
    for entry in entries:
        sign = -1 if entry.kind == "refund" else 1
        totals[entry.category] += sign * entry.cents
    return dict(totals)


def render(totals: dict[str, int]) -> str:
    lines = ["category        total", "-" * 21]
    for category in sorted(totals):
        lines.append(f"{category:<15} {from_cents(totals[category]):>6}")
    grand = sum(totals.values())
    lines.append("-" * 21)
    lines.append(f"{'TOTAL':<15} {from_cents(grand):>6}")
    return "\n".join(lines)
