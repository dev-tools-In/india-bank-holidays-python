import io
import json
import subprocess
import sys

import pytest

from india_bank_holidays import __version__
from india_bank_holidays.cli import main


@pytest.fixture
def cli(capsys):
    def call(*args):
        code = main(list(args))
        out = capsys.readouterr()
        return code, out.out, out.err

    return call


def test_date_with_region(cli):
    code, out, _ = cli("2026-03-14", "--region", "Mumbai", "--json")
    data = json.loads(out)
    assert code == 0
    assert data["open"] is False
    assert data["holiday"]["type"] == "second-saturday"
    assert data["holiday"]["date"] == "2026-03-14"
    assert cli("2026-03-02", "-r", "Bombay")[1] == "2026-03-02 Mumbai: banks open\n"


def test_date_without_region(cli):
    data = json.loads(cli("2026-03-04", "--json")[1])
    closed = [h["region"] for h in data["closed"]]
    assert "Agartala" in closed
    assert "Mumbai" not in closed
    assert data["no_data"] == []
    assert "closed everywhere (Sunday)" in cli("2026-03-15")[1]


def test_date_without_region_reports_offices_with_no_data(cli):
    code, out, _ = cli("2027-01-01", "--json")
    data = json.loads(out)
    assert code == 0
    assert sorted(data["no_data"]) == ["Belapur", "Bhopal", "Chandigarh", "Srinagar"]
    text = cli("2027-01-03")[1]
    assert "everywhere" not in text
    assert "No 2027 data yet for: Belapur" in text


def test_date_without_region_fails_when_year_is_missing(cli):
    code, out, err = cli("2028-01-03")
    assert code == 1
    assert out == ""
    assert "2028" in err


def test_list_next_add(cli):
    assert "2026-03-03" in cli("list", "2026", "--region", "Mumbai", "--month", "3")[1]
    assert cli("--region", "Mumbai", "next", "2026-03-30")[1] == "2026-04-02\n"
    assert cli("add", "2026-03-30", "2", "--region", "Mumbai")[1] == "2026-04-04\n"
    assert cli("add", "2026-04-02", "-1", "--region", "Mumbai")[1] == "2026-03-30\n"


def test_errors(cli):
    code, _, err = cli("2026-03-02", "--region", "Gotham")
    assert code == 1
    assert "Unknown region" in err
    code, _, err = cli("next", "2026-03-02")
    assert code == 2
    assert "--region" in err
    assert cli("list", "abc", "--region", "Mumbai")[0] == 2
    assert cli("add", "2026-03-02", "x", "--region", "Mumbai")[0] == 2
    assert cli("2026-03-02", "extra", "--region", "Mumbai")[0] == 2
    assert cli("2026-13-01", "--region", "Mumbai")[0] == 1


def test_legacy_console_encoding(monkeypatch):
    stream = io.TextIOWrapper(io.BytesIO(), encoding="ascii")
    monkeypatch.setattr(sys, "stdout", stream)
    assert main(["2026-01-01", "--region", "Chennai"]) == 0


def test_module_entry_point():
    r = subprocess.run(
        [sys.executable, "-m", "india_bank_holidays", "--version"], capture_output=True, text=True
    )
    assert r.stdout.strip() == __version__


def test_last_date_python_knows_is_a_clear_error(cli):
    code, out, err = cli("next", "9999-12-31", "--region", "Mumbai")
    assert (code, out) == (1, "")
    assert "No RBI bank holiday data for 9999" in err
