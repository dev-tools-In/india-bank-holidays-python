from datetime import date, datetime, timedelta, timezone

import pytest

from india_bank_holidays._dates import to_date, weekend_type


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        ("2026-03-14", "second-saturday"),
        ("2026-03-28", "fourth-saturday"),
        ("2026-03-07", None),
        ("2026-03-21", None),
        ("2026-05-30", None),
        ("2026-03-15", "sunday"),
        ("2026-03-16", None),
    ],
)
def test_weekend_type(day, expected):
    assert weekend_type(date.fromisoformat(day)) == expected


def test_aware_datetime_uses_ist_date():
    assert to_date(datetime(2026, 3, 3, 18, 29, 59, tzinfo=timezone.utc)) == date(2026, 3, 3)
    assert to_date(datetime(2026, 3, 3, 18, 30, tzinfo=timezone.utc)) == date(2026, 3, 4)
    tokyo = timezone(timedelta(hours=9))
    assert to_date(datetime(2026, 3, 4, 1, 0, tzinfo=tokyo)) == date(2026, 3, 3)


def test_date_and_naive_datetime_keep_their_calendar_date():
    assert to_date(date(2026, 3, 4)) == date(2026, 3, 4)
    result = to_date(datetime(2026, 3, 4, 23, 59))
    assert result == date(2026, 3, 4)
    assert type(result) is date


def test_iso_strings():
    assert to_date("2024-02-29") == date(2024, 2, 29)
    assert to_date(" 2026-03-04 ") == date(2026, 3, 4)


@pytest.mark.parametrize(
    "bad",
    [
        "2026-02-30",
        "2025-02-29",
        "26-3-4",
        "2026/03/04",
        "",
        "abc",
        "20260304",
        "2026-W10-3",
        "2026-03-04T10:00",
        "२०२६-०३-०४",
    ],
)
def test_bad_strings_raise_value_error(bad):
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        to_date(bad)


@pytest.mark.parametrize("bad", [42, None, 1.5])
def test_wrong_types_raise_type_error(bad):
    with pytest.raises(TypeError):
        to_date(bad)


def test_aware_datetime_past_the_last_date_raises_value_error():
    with pytest.raises(ValueError, match="out of range"):
        to_date(datetime.max.replace(tzinfo=timezone.utc))
