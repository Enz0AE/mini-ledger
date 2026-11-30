from decimal import Decimal

from ledger.money import apply_rate, from_cents, to_cents


def test_to_cents_basic():
    assert to_cents("12.34") == 1234
    assert to_cents("0.01") == 1
    assert to_cents("100") == 10000


def test_bankers_rounding_half_to_even():
    assert to_cents("0.125") == 12   # half rounds to even (2)
    assert to_cents("0.135") == 14   # half rounds to even (4)


def test_from_cents_formats():
    assert from_cents(1234) == "12.34"
    assert from_cents(5) == "0.05"
    assert from_cents(-250) == "-2.50"


def test_round_trip():
    assert from_cents(to_cents("7.20")) == "7.20"


def test_apply_rate_stays_integer():
    assert apply_rate(1000, Decimal("0.91")) == 910
