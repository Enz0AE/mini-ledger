"""Money handling. Amounts are integer cents everywhere inside ledger/.

Convert to and from decimal strings only at the boundary (CLI, API).
Rounding is banker's rounding (round half to even).
"""
from decimal import Decimal, ROUND_HALF_EVEN


def to_cents(amount: str | float | Decimal) -> int:
    """Parse a decimal amount ("12.34") into integer cents (1234)."""
    quantized = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return int(quantized * 100)


def from_cents(cents: int) -> str:
    """Format integer cents as a decimal string: 1234 -> "12.34"."""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}{cents // 100}.{cents % 100:02d}"


def apply_rate(cents: int, rate: Decimal) -> int:
    """Convert an amount by an FX rate, staying in integer cents."""
    converted = (Decimal(cents) * rate).quantize(Decimal("1"), rounding=ROUND_HALF_EVEN)
    return int(converted)
