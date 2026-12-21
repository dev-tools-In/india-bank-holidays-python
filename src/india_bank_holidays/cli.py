from __future__ import annotations

import argparse
import io
import json
import sys
from collections.abc import Sequence
from dataclasses import asdict
from datetime import datetime
from typing import Any

from . import (
    AVAILABLE_YEARS,
    REGIONS,
    BankHoliday,
    BankHolidayDataError,
    __version__,
    add_bank_working_days,
    get_bank_holiday,
    list_bank_holidays,
    next_bank_working_day,
    resolve_region,
)
from ._dates import IST, to_date

USAGE = """
  india-bank-holidays <date|today> [--region R]     is the bank open? (all offices without --region)
  india-bank-holidays list <year> --region R [--month N] [--all]
  india-bank-holidays next <date|today> --region R  next bank working day
  india-bank-holidays add <date|today> <n> --region R
"""


class UsageError(Exception):
    pass


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="india-bank-holidays",
        usage=USAGE,
        description="Indian bank holidays per RBI regional office.",
        epilog=f"Data: RBI holiday matrix, years {AVAILABLE_YEARS[0]}-{AVAILABLE_YEARS[-1]}.",
    )
    p.add_argument("args", nargs="*", help=argparse.SUPPRESS)
    p.add_argument("-r", "--region", help="RBI office, city alias (Bombay) or state (Maharashtra, KA)")
    p.add_argument("-m", "--month", type=int, help="1-12 (list only)")
    p.add_argument("--all", action="store_true", help="include Sundays and 2nd/4th Saturdays (list only)")
    p.add_argument("--json", action="store_true", help="JSON output")
    p.add_argument("-v", "--version", action="version", version=__version__)
    return p


def _day(text: str) -> Any:
    return to_date(datetime.now(IST) if text == "today" else text)


def _int(text: str, what: str) -> int:
    try:
        return int(text)
    except ValueError:
        raise UsageError(f"{what} must be a whole number, got {text!r}") from None


def _check_all_offices(day: Any) -> tuple[dict[str, Any], str]:
    closed: list[BankHoliday] = []
    no_data: list[str] = []
    for region in REGIONS:
        try:
            holiday = get_bank_holiday(day, region)
        except BankHolidayDataError:
            if day.year not in AVAILABLE_YEARS:
                raise
            no_data.append(region)
        else:
            if holiday:
                closed.append(holiday)
    known = len(REGIONS) - len(no_data)
    if not closed:
        text = f"{day}: banks open in all {known} RBI offices" + (" with data" if no_data else "")
    elif len(closed) == len(REGIONS) and len({h.name for h in closed}) == 1:
        text = f"{day}: banks closed everywhere ({closed[0].name})"
    else:
        text = f"{day}: banks closed in {len(closed)} of {known} RBI offices" + (
            " with data" if no_data else ""
        )
        text += ":" + "".join(f"\n  {h.region:<20} {h.name}" for h in closed)
    if no_data:
        text += f"\nNo {day.year} data yet for: {', '.join(no_data)}"
    return {"date": day, "closed": [asdict(h) for h in closed], "no_data": no_data}, text


def _run(opts: argparse.Namespace) -> tuple[Any, str]:
    command, *rest = opts.args
    expected = {"list": 1, "next": 1, "add": 2}.get(command, 0)
    if len(rest) != expected:
        raise UsageError(f"{command} takes {expected} argument(s), got {len(rest)}")
    if expected and not opts.region:
        raise UsageError(f"{command} needs --region <city|state>")

    if command == "list":
        holidays = list_bank_holidays(
            _int(rest[0], "year"), opts.region, month=opts.month, include_weekends=opts.all
        )
        return [asdict(h) for h in holidays], "\n".join(
            f"{h.date}  {h.name}" for h in holidays
        ) or "No bank holidays."
    if command == "next":
        day = next_bank_working_day(_day(rest[0]), opts.region)
        return {"date": day}, str(day)
    if command == "add":
        day = add_bank_working_days(_day(rest[0]), _int(rest[1], "n"), opts.region)
        return {"date": day}, str(day)

    day = _day(command)
    if not opts.region:
        return _check_all_offices(day)
    region = resolve_region(opts.region)
    holiday = get_bank_holiday(day, region)
    data = {"date": day, "region": region, "open": holiday is None, "holiday": holiday and asdict(holiday)}
    return data, f"{day} {region}: " + (f"banks CLOSED ({holiday.name})" if holiday else "banks open")


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    opts = parser.parse_intermixed_args(argv)
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="replace")  # RBI names contain characters old consoles lack
    if not opts.args:
        parser.print_help()
        return 0
    try:
        data, text = _run(opts)
    except UsageError as e:
        print(f"india-bank-holidays: {e}\nRun with --help for usage.", file=sys.stderr)
        return 2
    except (ValueError, BankHolidayDataError) as e:
        print(f"india-bank-holidays: {e}", file=sys.stderr)
        return 1
    print(json.dumps(data, indent=2, default=str) if opts.json else text)
    return 0


def run() -> None:
    sys.exit(main())
