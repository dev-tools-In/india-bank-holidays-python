# Changelog

## 1.1.1

- Added 2027 bank holidays for Belapur, Bhopal, Chandigarh and Srinagar. 2027 now covers all 34 RBI offices.
- Updated 2027 holiday names to match RBI's current list.

## 1.1.0

This version raises an error in one case that used to give a wrong answer.

- Fixed Itanagar, Kohima and Vijayawada reporting banks open on every weekday holiday in 2020 to 2022. RBI's
  matrix has no holidays for them in those years, so lookups now raise `BankHolidayDataError`. The bundled data
  has not changed.
- `next_bank_working_day`, `previous_bank_working_day` and `add_bank_working_days` now raise
  `BankHolidayDataError` at the first and last date that Python supports. They raised `OverflowError`, and the
  command printed a traceback.
- A timezone-aware `datetime` that falls outside Python's date range in India now raises `ValueError`, not
  `OverflowError`.
- `RegionError` no longer suggests unrelated offices, such as Patna for `Pune` or Panaji for `Punjab`.
- A very long region name is now rejected at once. A name of 100,000 characters took about 14 seconds.

## 1.0.1

- Added the 23 December 2026 holiday that RBI now lists for Chandigarh and Kohima.
- Added 2027 bank holidays for Mumbai, Nagpur and Jammu. Belapur, Bhopal, Chandigarh and Srinagar are still
  not listed by RBI.
- Updated 2027 holiday names to match RBI's current list.

## 1.0.0

- First release: RBI bank holidays per regional office for 2020 to 2027, working-day math, region aliases and a CLI.
- 2027 has no data yet for Mumbai, Belapur, Nagpur, Bhopal, Chandigarh, Jammu and Srinagar.
