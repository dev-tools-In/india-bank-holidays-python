from __future__ import annotations

import json
from functools import cache
from importlib.resources import files
from typing import NamedTuple

_DATA = files(__package__) / "data"

AVAILABLE_YEARS: tuple[int, ...] = tuple(
    sorted(int(f.name[:-5]) for f in _DATA.iterdir() if f.name.endswith(".json"))
)
"""Years with bundled RBI data, ascending."""


class BankHolidayDataError(LookupError):
    """No RBI data is bundled for the year, or for the office in that year."""

    def __init__(self, message: str, year: int) -> None:
        super().__init__(message, year)
        self.message = message
        self.year = year

    def __str__(self) -> str:
        return self.message


class Holiday(NamedTuple):
    name: str
    ni_act: frozenset[str]
    closing: frozenset[str]


class YearData(NamedTuple):
    regions: frozenset[str]
    holidays: dict[str, Holiday]


@cache
def _load(year: int) -> YearData:
    raw = json.loads((_DATA / f"{year}.json").read_text(encoding="utf-8"))
    holidays = {
        day: Holiday(h["name"], frozenset(h.get("ni", ())), frozenset(h.get("close", ())))
        for day, h in raw["holidays"].items()
    }
    # RBI's matrix is empty for some offices in some years. That is missing data, not a year without holidays.
    listed = frozenset[str]().union(*(h.ni_act | h.closing for h in holidays.values()))
    return YearData(listed.intersection(raw["regions"]), holidays)


def no_year_data(year: int) -> BankHolidayDataError:
    return BankHolidayDataError(
        f"No RBI bank holiday data for {year} (available: {AVAILABLE_YEARS[0]}-{AVAILABLE_YEARS[-1]}). "
        "Upgrade india-bank-holidays, or check https://www.rbi.org.in/Scripts/HolidayMatrixDisplay.aspx",
        year,
    )


def year_data(year: int, region: str) -> YearData:
    if year not in AVAILABLE_YEARS:
        raise no_year_data(year)
    data = _load(year)
    if region not in data.regions:
        raise BankHolidayDataError(f"No {year} RBI holiday list for {region} in this version", year)
    return data
