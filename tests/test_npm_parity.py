"""Compare every office and day with the npm package. Needs Node and NPM_PACKAGE_DIR."""

import json
import os
import subprocess
from datetime import date, timedelta
from pathlib import Path

import pytest

import india_bank_holidays as ibh

PACKAGE = os.environ.get("NPM_PACKAGE_DIR")
pytestmark = pytest.mark.skipif(not PACKAGE, reason="NPM_PACKAGE_DIR not set")

SCRIPT = """
const m = await import(process.argv[1]);
const attempt = (f) => { try { return f(); } catch (e) { return e.name; } };
const out = {};
for (const r of m.REGIONS) {
  const rows = out[r] = [];
  for (let t = Date.UTC(2020, 0, 1); t <= Date.UTC(2027, 11, 31); t += 864e5) {
    const d = new Date(t).toISOString().slice(0, 10);
    const h = attempt(() => m.getBankHoliday(d, r));
    rows.push([h && h.name !== 'BankHolidayDataError' && h.type ? [h.name, h.type] : h,
      attempt(() => m.addBankWorkingDays(d, 3, r)), attempt(() => m.addBankWorkingDays(d, -3, r))]);
  }
}
console.log(JSON.stringify(out));
"""


def attempt(f, *args):
    try:
        result = f(*args)
    except ibh.BankHolidayDataError as e:
        return type(e).__name__
    if isinstance(result, ibh.BankHoliday):
        return [result.name, result.type]
    return result.isoformat() if result else None


def test_matches_npm():
    url = Path(PACKAGE, "src", "index.js").resolve().as_uri()
    r = subprocess.run(
        ["node", "--input-type=module", "-e", SCRIPT, url], capture_output=True, encoding="utf-8", check=True
    )
    expected = json.loads(r.stdout)
    assert list(expected) == list(ibh.REGIONS)
    for region, rows in expected.items():
        assert len(rows) == 2922
        for i, row in enumerate(rows):
            d = date(2020, 1, 1) + timedelta(days=i)
            actual = [
                attempt(ibh.get_bank_holiday, d, region),
                attempt(ibh.add_bank_working_days, d, 3, region),
                attempt(ibh.add_bank_working_days, d, -3, region),
            ]
            assert actual == row, (region, d)
