from __future__ import annotations

import datetime as dt
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import timedelta
from typing import Literal

from ._data import no_year_data, year_data
from ._dates import DateInput, to_date, weekend_type
from ._regions import resolve_region

BankHolidayType = Literal["ni-act", "closing-of-accounts", "sunday", "second-saturday", "fourth-saturday"]

_WEEKEND_NAMES = {
    "sunday": "Sunday",
    "second-saturday": "Second Saturday",
    "fourth-saturday": "Fourth Saturday",
}
_DAY = timedelta(days=1)


@dataclass(frozen=True)
class BankHoliday:
    """A day on which banks are closed.

    ``name`` is RBI's description, which may list festivals of several states, or the weekend rule.
    """

    date: dt.date
    region: str
    name: str
    type: BankHolidayType


def _lookup(d: dt.date, region: str) -> BankHoliday | None:
    holiday = year_data(d.year, region).holidays.get(d.isoformat())
    if holiday:
        if region in holiday.ni_act:
            return BankHoliday(d, region, holiday.name, "ni-act")
        if region in holiday.closing:
            return BankHoliday(d, region, holiday.name, "closing-of-accounts")
    weekend = weekend_type(d)
    return BankHoliday(d, region, _WEEKEND_NAMES[weekend], weekend) if weekend else None


def _step(d: dt.date, region: str, step: timedelta) -> dt.date:
    # Ends at the latest where the data does: _lookup raises for a year without data.
    try:
        d += step
    except OverflowError:  # the first or last date Python knows
        raise no_year_data(d.year) from None
    while _lookup(d, region):
        d += step
    return d


def _days(start: dt.date, end: dt.date) -> Iterator[dt.date]:
    return (start + timedelta(days=i) for i in range((end - start).days + 1))


def _require_int(name: str, value: object) -> None:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} must be an integer, got {value!r}")


def get_bank_holiday(date: DateInput, region: str) -> BankHoliday | None:
    """Why banks in ``region`` are closed on ``date``, or None if they are open."""
    return _lookup(to_date(date), resolve_region(region))


def is_bank_holiday(date: DateInput, region: str) -> bool:
    """True if banks in ``region`` are closed on ``date``, weekends included."""
    return get_bank_holiday(date, region) is not None


def is_bank_working_day(date: DateInput, region: str) -> bool:
    """True if banks in ``region`` are open on ``date``."""
    return get_bank_holiday(date, region) is None


def next_bank_working_day(date: DateInput, region: str) -> dt.date:
    """First bank working day strictly after ``date``."""
    return _step(to_date(date), resolve_region(region), _DAY)


def previous_bank_working_day(date: DateInput, region: str) -> dt.date:
    """Last bank working day strictly before ``date``."""
    return _step(to_date(date), resolve_region(region), -_DAY)


def add_bank_working_days(date: DateInput, n: int, region: str) -> dt.date:
    """Move ``n`` bank working days from ``date``; negative ``n`` moves back.

    ``n = 0`` returns ``date`` if banks are open, otherwise the next working day.
    """
    _require_int("n", n)
    d, office = to_date(date), resolve_region(region)
    if n == 0:
        return _step(d, office, _DAY) if _lookup(d, office) else d
    for _ in range(abs(n)):
        d = _step(d, office, _DAY if n > 0 else -_DAY)
    return d


def count_bank_working_days(start: DateInput, end: DateInput, region: str) -> int:
    """Bank working days between two dates, counting both ends. Order does not matter."""
    office = resolve_region(region)
    first, last = sorted((to_date(start), to_date(end)))
    return sum(_lookup(d, office) is None for d in _days(first, last))


def list_bank_holidays(
    year: int, region: str, *, month: int | None = None, include_weekends: bool = False
) -> list[BankHoliday]:
    """Bank holidays for ``region`` in ``year``, sorted by date.

    Sundays and 2nd/4th Saturdays are left out unless ``include_weekends`` is true.
    """
    _require_int("year", year)
    if month is not None:
        _require_int("month", month)
        if not 1 <= month <= 12:
            raise ValueError(f"month must be 1-12, got {month}")
    office = resolve_region(region)
    year_data(year, office)
    days = _days(dt.date(year, 1, 1), dt.date(year, 12, 31))
    found = (_lookup(d, office) for d in days if month in (None, d.month))
    return [h for h in found if h and (include_weekends or h.type in ("ni-act", "closing-of-accounts"))]
