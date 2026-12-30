# india-bank-holidays

[![PyPI](https://img.shields.io/pypi/v/india-bank-holidays.svg)](https://pypi.org/project/india-bank-holidays/)
[![CI](https://github.com/dev-tools-In/india-bank-holidays-python/actions/workflows/ci.yml/badge.svg)](https://github.com/dev-tools-In/india-bank-holidays-python/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://github.com/dev-tools-In/india-bank-holidays-python/blob/main/LICENSE)

Indian **bank holidays per RBI regional office**, plus **bank working-day math**, for Python.
Zero dependencies, works offline, fully typed. The data comes from the
[Reserve Bank of India holiday matrix](https://www.rbi.org.in/Scripts/HolidayMatrixDisplay.aspx).

Use it where money moves on a date: EMI and auto-debit schedules, salary runs, cheque clearing,
settlement estimates and loan due dates.

```python
from india_bank_holidays import add_bank_working_days, is_bank_holiday, next_bank_working_day

is_bank_holiday("2026-03-03", "Mumbai")  # True (Holi)
is_bank_holiday("2026-03-04", "Mumbai")  # False (but True in Agartala)
is_bank_holiday("2026-03-14", "Chennai")  # True (second Saturday)
next_bank_working_day("2026-03-30", "Mumbai")  # date(2026, 4, 2)
add_bank_working_days("2026-03-30", 2, "Bombay")  # date(2026, 4, 4)
```

## Why

Bank holidays in India are not national. RBI publishes a separate list for each of its 34 regional
offices. Banks also close every Sunday, on the **2nd and 4th Saturday**, and in most offices on 1 April
for the yearly closing of accounts. General holiday libraries do not model these bank closures, so payment
code built on them can schedule debits on days when banks are shut.

## Install

```sh
pip install india-bank-holidays
```

Python 3.10 or newer.

## API

Dates can be a `date`, a `datetime` or a `"YYYY-MM-DD"` string. A timezone-aware `datetime` is read as its
calendar date in India (IST); a naive one keeps its own date. Returned dates are `datetime.date`.

`region` is an RBI office, a common city alias (Bombay, Bangalore, Delhi), or a state or UT name or code
(`"Maharashtra"`, `"KA"`).

| Function | Returns |
| --- | --- |
| `get_bank_holiday(date, region)` | a `BankHoliday` if banks are closed, else `None` |
| `is_bank_holiday(date, region)` | `bool` |
| `is_bank_working_day(date, region)` | `bool` |
| `next_bank_working_day(date, region)` | first working day strictly after `date` |
| `previous_bank_working_day(date, region)` | last working day strictly before `date` |
| `add_bank_working_days(date, n, region)` | moves `n` working days; negative goes back; `0` gives `date` if open, else the next working day |
| `count_bank_working_days(start, end, region)` | working days between two dates, counting both ends |
| `list_bank_holidays(year, region, *, month=None, include_weekends=False)` | sorted list of `BankHoliday` |
| `resolve_region(name)` | the RBI office name |
| `REGIONS`, `AVAILABLE_YEARS` | tuples of the 34 offices and the years with data |

`BankHoliday` has `date`, `region`, `name` and `type`. `type` is `"ni-act"` (the RBI list),
`"closing-of-accounts"`, `"sunday"`, `"second-saturday"` or `"fourth-saturday"`. `name` is RBI's description,
which joins the festivals of different states when they fall on the same day.

### Errors, never a silent "open"

- `BankHolidayDataError` (a `LookupError`, with `.year`): no data for that year, or for that office in that year.
- `RegionError` (a `ValueError`, with `.suggestions`): unknown region, or a state with more than one office
  such as Jammu and Kashmir.
- `ValueError` for an impossible or malformed date string or a month outside 1 to 12, `TypeError` for a wrong type.

## Data coverage

2020 to 2027. **2027 is partial:** RBI had not listed holidays for Belapur, Bhopal, Chandigarh
and Srinagar when the data was fetched, so 2027 lookups there raise
`BankHolidayDataError`. Upgrade the package to get newer data.

RBI's matrix has no holidays for Itanagar, Kohima and Vijayawada in 2020 to 2022. Lookups for those offices and
years raise `BankHolidayDataError` too.

Punjab, Haryana, Puducherry, Ladakh, Lakshadweep, the Andaman and Nicobar Islands, and Dadra and Nagar Haveli
and Daman and Diu have no RBI office in the matrix. They are not mapped, because a neighbouring office's list
can be wrong for them. Pick an office explicitly.

RBI and state governments can change holidays at short notice. Confirm critical dates with your bank.

## Command line

```sh
india-bank-holidays today --region Mumbai
india-bank-holidays 2026-11-10                        # which offices are closed that day
india-bank-holidays list 2026 --region KA --month 11
india-bank-holidays next today --region Delhi
india-bank-holidays add 2026-03-30 2 --region Mumbai
```

Add `--json` for JSON output.

## JavaScript

The same data and API are on npm as
[india-bank-holidays](https://www.npmjs.com/package/india-bank-holidays).

## License

MIT

## Support

If this package saves you time, you can support its development:

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/vjymisal0)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/vjymisal0)
