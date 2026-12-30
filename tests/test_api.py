from datetime import date, datetime, timezone

import pytest

from india_bank_holidays import (
    AVAILABLE_YEARS,
    REGIONS,
    BankHoliday,
    BankHolidayDataError,
    RegionError,
    add_bank_working_days,
    count_bank_working_days,
    get_bank_holiday,
    is_bank_holiday,
    is_bank_working_day,
    list_bank_holidays,
    next_bank_working_day,
    previous_bank_working_day,
)

PENDING_2027 = ["Belapur", "Bhopal", "Chandigarh", "Srinagar"]


def test_available_years():
    assert AVAILABLE_YEARS == (2020, 2021, 2022, 2023, 2024, 2025, 2026, 2027)


def test_weekend_rules():
    assert get_bank_holiday("2026-03-14", "Mumbai") == BankHoliday(
        date=date(2026, 3, 14), region="Mumbai", name="Second Saturday", type="second-saturday"
    )
    assert get_bank_holiday("2026-03-28", "Mumbai").type == "fourth-saturday"
    assert get_bank_holiday("2026-03-29", "Mumbai").type == "sunday"
    assert get_bank_holiday("2026-03-07", "Mumbai") is None


def test_holidays_differ_by_office():
    holi = get_bank_holiday("2026-03-03", "Mumbai")
    assert holi.type == "ni-act"
    assert "Holi" in holi.name
    assert not is_bank_holiday("2026-03-04", "Mumbai")
    assert is_bank_holiday("2026-03-04", "Agartala")
    assert get_bank_holiday("2026-04-01", "Mumbai").type == "closing-of-accounts"
    assert get_bank_holiday("2026-03-21", "Mumbai").type == "ni-act"  # third Saturday


def test_aliases_and_input_types():
    assert is_bank_holiday(date(2026, 3, 3), "Bombay")
    assert get_bank_holiday("2026-03-03", "MH").region == "Mumbai"
    assert is_bank_holiday(datetime(2026, 3, 2, 20, tzinfo=timezone.utc), "Mumbai")  # 01:30 IST next day
    with pytest.raises(RegionError):
        is_bank_holiday("2026-03-03", "Gotham")


def test_working_day_is_the_inverse():
    assert is_bank_working_day("2026-03-02", "Mumbai")
    assert not is_bank_working_day("2026-03-03", "Mumbai")


def test_next_and_previous():
    assert next_bank_working_day("2026-03-30", "Mumbai") == date(2026, 4, 2)
    assert next_bank_working_day("2026-03-21", "Mumbai") == date(2026, 3, 23)
    assert previous_bank_working_day("2026-04-02", "Mumbai") == date(2026, 3, 30)


def test_add():
    assert add_bank_working_days("2026-03-30", 2, "Mumbai") == date(2026, 4, 4)
    assert add_bank_working_days("2026-03-02", 0, "Mumbai") == date(2026, 3, 2)
    assert add_bank_working_days("2026-03-03", 0, "Mumbai") == date(2026, 3, 4)
    assert add_bank_working_days("2026-04-02", -1, "Mumbai") == date(2026, 3, 30)


@pytest.mark.parametrize("n", [1.5, "2", True, None])
def test_add_rejects_non_integers(n):
    with pytest.raises(TypeError):
        add_bank_working_days("2026-03-02", n, "Mumbai")


def test_count_includes_both_ends_in_any_order():
    assert count_bank_working_days("2026-03-01", "2026-03-31", "Mumbai") == 19
    assert count_bank_working_days("2026-03-31", "2026-03-01", "Mumbai") == 19
    assert count_bank_working_days("2026-03-02", "2026-03-02", "Mumbai") == 1


def test_list():
    march = list_bank_holidays(2026, "Mumbai", month=3)
    assert [h.date.day for h in march] == [3, 19, 21, 26, 31]
    everything = list_bank_holidays(2026, "Mumbai", month=3, include_weekends=True)
    assert len(everything) == 12
    assert everything == sorted(everything, key=lambda h: h.date)
    assert len(list_bank_holidays(2026, "Mumbai")) == 22
    assert list_bank_holidays(2026, "Mumbai", month=12)[-1].date == date(2026, 12, 25)


@pytest.mark.parametrize("month", [0, 13])
def test_list_rejects_bad_month(month):
    with pytest.raises(ValueError):
        list_bank_holidays(2026, "Mumbai", month=month)


def test_list_rejects_wrong_types():
    with pytest.raises(TypeError):
        list_bank_holidays("2026", "Mumbai")
    with pytest.raises(TypeError):
        list_bank_holidays(2026, "Mumbai", month=True)


def test_missing_year_raises():
    for call in (
        lambda: is_bank_holiday("2019-12-31", "Mumbai"),
        lambda: is_bank_holiday("2028-01-02", "Kolkata"),  # a Sunday still raises
        lambda: list_bank_holidays(2028, "Kolkata"),
        lambda: next_bank_working_day("2027-12-31", "Kolkata"),
        lambda: count_bank_working_days("2027-12-01", "2028-01-31", "Kolkata"),
        lambda: is_bank_holiday(date.max, "Kolkata"),
    ):
        with pytest.raises(BankHolidayDataError):
            call()
    with pytest.raises(BankHolidayDataError) as e:
        is_bank_holiday("2028-01-04", "Kolkata")
    assert e.value.year == 2028


@pytest.mark.parametrize("office", PENDING_2027)
def test_2027_offices_not_yet_published_raise(office):
    with pytest.raises(BankHolidayDataError, match=office):
        is_bank_holiday("2027-01-26", office)


def test_2026_12_23_is_a_holiday_in_two_offices():
    assert [r for r in REGIONS if is_bank_holiday("2026-12-23", r)] == ["Chandigarh", "Kohima"]


def test_2027_published_offices():
    for office in ("Kolkata", "Mumbai", "Nagpur", "Jammu"):
        assert is_bank_holiday("2027-01-26", office)
    assert next_bank_working_day("2026-12-31", "Kolkata") == date(2027, 1, 2)
    assert next_bank_working_day("2026-12-31", "New Delhi") == date(2027, 1, 1)


@pytest.mark.parametrize("year", [2020, 2021, 2022])
@pytest.mark.parametrize("office", ["Itanagar", "Kohima", "Vijayawada"])
def test_office_without_any_listed_holiday_raises(year, office):
    # RBI's matrix is empty for them in these years, so "open" on 26 January would be wrong.
    for call in (
        lambda: is_bank_holiday(f"{year}-01-26", office),
        lambda: list_bank_holidays(year, office),
    ):
        with pytest.raises(BankHolidayDataError, match=office) as e:
            call()
        assert e.value.year == year
    assert is_bank_holiday("2023-01-26", office)


@pytest.mark.parametrize(
    "call",
    [
        lambda: next_bank_working_day(date.max, "Mumbai"),
        lambda: add_bank_working_days("9999-12-31", 1, "Mumbai"),
        lambda: previous_bank_working_day(date.min, "Mumbai"),
    ],
)
def test_first_and_last_date_python_knows_raise_data_error(call):
    with pytest.raises(BankHolidayDataError):
        call()
