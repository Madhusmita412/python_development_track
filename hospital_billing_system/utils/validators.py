"""
=========================================================
MediCore ERP - Input Validation
=========================================================
Reusable validation predicates shared by every form across
the app (Patients, Doctors, Employees, Billing, ...) plus the
single exception type service classes raise when a business
rule is violated. UI layers catch ValidationError and show
the message - services never format user-facing dialogs.
"""

import re
from datetime import datetime

from utils.constants import DATE_FORMAT

_EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")
_PHONE_PATTERN = re.compile(r"^\+?\d{10,13}$")
_NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,79}$")


class ValidationError(Exception):
    """Raised when input fails a business rule. UI layers catch this
    and display the message directly - it is already user-facing."""


def is_not_empty(value: str | None) -> bool:
    return bool(value and value.strip())


def is_valid_email(email: str | None) -> bool:
    return bool(email) and bool(_EMAIL_PATTERN.match(email.strip()))


def is_valid_phone(phone: str | None) -> bool:
    """Accepts 10-13 digits, optionally prefixed with '+' (e.g. +919876543210)."""
    return bool(phone) and bool(_PHONE_PATTERN.match(phone.strip()))


def is_valid_person_name(name: str | None) -> bool:
    return bool(name) and bool(_NAME_PATTERN.match(name.strip()))


def is_positive_number(value) -> bool:
    try:
        return float(value) > 0
    except (TypeError, ValueError):
        return False


def is_non_negative_number(value) -> bool:
    try:
        return float(value) >= 0
    except (TypeError, ValueError):
        return False


def is_valid_age(age) -> bool:
    try:
        return 0 <= int(age) <= 150
    except (TypeError, ValueError):
        return False


def is_valid_date(date_str: str | None, fmt: str = DATE_FORMAT) -> bool:
    if not date_str:
        return False
    try:
        datetime.strptime(date_str.strip(), fmt)
        return True
    except ValueError:
        return False


def require(condition: bool, message: str) -> None:
    """Raise ValidationError(message) when `condition` is False.

    Lets services read as a flat list of business rules instead of
    nested if/raise blocks, e.g.:

        require(is_not_empty(name), "Full name is required")
        require(is_valid_phone(phone), "Enter a valid phone number")
    """
    if not condition:
        raise ValidationError(message)


if __name__ == "__main__":
    assert is_valid_email("admin@medicore.com")
    assert not is_valid_email("not-an-email")
    assert is_valid_phone("9876543210")
    assert is_valid_phone("+919876543210")
    assert not is_valid_phone("12345")
    assert is_valid_person_name("Dr. Asha Rao")
    assert is_valid_age(45) and not is_valid_age(-1) and not is_valid_age(200)
    assert is_valid_date("2026-07-10")
    assert not is_valid_date("10-07-2026")
    try:
        require(False, "This should fail")
        raise AssertionError("require() did not raise")
    except ValidationError as exc:
        assert str(exc) == "This should fail"
    print("All validator checks passed.")
