from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
from typing import Literal

DateInput = date | datetime | str
WeekendType = Literal["sunday", "second-saturday", "fourth-saturday"]

IST = timezone(timedelta(hours=5, minutes=30), "IST")

# date.fromisoformat accepts more formats from Python 3.11 on, so check the shape first.
_ISO = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def to_date(value: DateInput) -> date:
    """Normalise a date input. Aware datetimes become their calendar date in India."""
    if isinstance(value, datetime):
        try:
            return value.astimezone(IST).date() if value.tzinfo else value.date()
        except OverflowError:
            raise ValueError(f"Date out of range in India's time zone: {value!r}") from None
    if isinstance(value, date):
        return value
    if not isinstance(value, str):
        raise TypeError(f"Expected a date, a datetime or a YYYY-MM-DD string, got {type(value).__name__}")
    text = value.strip()
    if _ISO.fullmatch(text):
        try:
            return date.fromisoformat(text)
        except ValueError:
            pass
    raise ValueError(f"Invalid date {value!r}: expected a real calendar date as YYYY-MM-DD")


def weekend_type(d: date) -> WeekendType | None:
    """Weekly bank closures: every Sunday, and the 2nd and 4th Saturday of each month."""
    if d.weekday() == 6:
        return "sunday"
    if d.weekday() == 5:
        nth = (d.day + 6) // 7
        if nth == 2:
            return "second-saturday"
        if nth == 4:
            return "fourth-saturday"
    return None
