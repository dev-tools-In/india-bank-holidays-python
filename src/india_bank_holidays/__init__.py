"""Indian bank holidays per RBI regional office, with bank working-day math."""

from importlib.metadata import version as _version

from ._core import (
    BankHoliday,
    BankHolidayType,
    add_bank_working_days,
    count_bank_working_days,
    get_bank_holiday,
    is_bank_holiday,
    is_bank_working_day,
    list_bank_holidays,
    next_bank_working_day,
    previous_bank_working_day,
)
from ._data import AVAILABLE_YEARS, BankHolidayDataError
from ._dates import DateInput
from ._regions import REGIONS, RegionError, resolve_region

__version__ = _version("india-bank-holidays")

__all__ = [
    "AVAILABLE_YEARS",
    "REGIONS",
    "BankHoliday",
    "BankHolidayDataError",
    "BankHolidayType",
    "DateInput",
    "RegionError",
    "add_bank_working_days",
    "count_bank_working_days",
    "get_bank_holiday",
    "is_bank_holiday",
    "is_bank_working_day",
    "list_bank_holidays",
    "next_bank_working_day",
    "previous_bank_working_day",
    "resolve_region",
]
