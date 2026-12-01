"""Reusable input validation helpers for the College Management System."""

import re
from datetime import datetime


def is_valid_name(name):
    """Return True when name contains letters and normal name separators."""
    if not isinstance(name, str) or not name.strip():
        return False
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z .'-]*", name.strip()))


def is_valid_email(email):
    """Perform a practical basic email-format check."""
    if not isinstance(email, str):
        return False
    return bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email.strip()))


def is_valid_age(age):
    """Accept positive whole-number ages."""
    return isinstance(age, int) and not isinstance(age, bool) and age > 0


def is_valid_date(date_text):
    """Accept real calendar dates in YYYY-MM-DD format."""
    if not isinstance(date_text, str):
        return False
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def normalize_attendance_status(status):
    """Return normalized Present/Absent, or None for invalid input."""
    if not isinstance(status, str):
        return None
    normalized = status.strip().capitalize()
    return normalized if normalized in {"Present", "Absent"} else None
