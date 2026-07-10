"""
=========================================================
MediCore ERP - Display Formatters
=========================================================
Turns raw stored values (ISO date strings, floats, digit-only
phone numbers) into the human-readable strings the UI shows,
and back again where a round-trip is needed (e.g. expiry-alert
day counts). Nothing here touches the database or Tkinter.
"""

from datetime import date, datetime

from utils.constants import (
    CURRENCY_SYMBOL,
    DATE_FORMAT,
    DATETIME_FORMAT,
    DISPLAY_DATE_FORMAT,
    DISPLAY_DATETIME_FORMAT,
)


# =========================================================
# Currency
# =========================================================


def _indian_digit_grouping(integer_part: str) -> str:
    """Group digits the Indian way: last 3, then pairs (e.g. 1,23,45,678)."""
    if len(integer_part) <= 3:
        return integer_part

    last_three = integer_part[-3:]
    remaining = integer_part[:-3]

    groups = []
    while len(remaining) > 2:
        groups.insert(0, remaining[-2:])
        remaining = remaining[:-2]
    if remaining:
        groups.insert(0, remaining)

    return ",".join(groups) + "," + last_three


def format_currency(amount: float | int | None, symbol: str = CURRENCY_SYMBOL) -> str:
    """e.g. format_currency(1234567.5) -> '₹12,34,567.50'"""
    value = float(amount or 0)
    sign = "-" if value < 0 else ""
    integer_part, _, decimal_part = f"{abs(value):.2f}".partition(".")
    return f"{sign}{symbol}{_indian_digit_grouping(integer_part)}.{decimal_part}"


def format_percent(value: float | int | None) -> str:
    return f"{float(value or 0):.2f}%"


# =========================================================
# Dates
# =========================================================


def _coerce_date(value: str | date | datetime) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return datetime.strptime(value, DATE_FORMAT).date()


def format_date(value: str | date | datetime | None) -> str:
    """Stored ISO date ('2026-07-10') -> display date ('10 Jul 2026')."""
    if not value:
        return "-"
    return _coerce_date(value).strftime(DISPLAY_DATE_FORMAT)


def format_datetime(value: str | datetime | None) -> str:
    """Stored '2026-07-10 14:30:00' -> display '10 Jul 2026, 02:30 PM'."""
    if not value:
        return "-"
    if isinstance(value, str):
        value = datetime.strptime(value, DATETIME_FORMAT)
    return value.strftime(DISPLAY_DATETIME_FORMAT)


def today_str() -> str:
    """Today's date as an ISO string, ready to store in a DATE column."""
    return date.today().strftime(DATE_FORMAT)


def now_str() -> str:
    """Current timestamp as an ISO string, ready to store in a DATETIME column."""
    return datetime.now().strftime(DATETIME_FORMAT)


def days_until(target_date: str | date) -> int:
    """Days remaining until `target_date` (negative if already past).
    Used for medicine expiry alerts and appointment countdowns."""
    return (_coerce_date(target_date) - date.today()).days


# =========================================================
# Phone
# =========================================================


def format_phone(phone: str | None) -> str:
    """e.g. '9876543210' -> '98765 43210' (Indian mobile grouping)."""
    if not phone:
        return "-"
    digits = phone.strip().lstrip("+")
    if digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]
    if len(digits) == 10:
        return f"{digits[:5]} {digits[5:]}"
    return phone


if __name__ == "__main__":
    assert format_currency(1234567.5) == "₹12,34,567.50"
    assert format_currency(0) == "₹0.00"
    assert format_currency(-500) == "-₹500.00"
    assert format_percent(5) == "5.00%"
    assert format_date("2026-07-10") == "10 Jul 2026"
    assert format_datetime("2026-07-10 14:30:00") == "10 Jul 2026, 02:30 PM"
    assert format_phone("9876543210") == "98765 43210"
    assert format_phone("+919876543210") == "98765 43210"
    assert days_until(today_str()) == 0
    print("All formatter checks passed.")
