import time

import pytest

from india_bank_holidays import REGIONS, RegionError, resolve_region


def test_regions():
    assert len(REGIONS) == 34
    assert isinstance(REGIONS, tuple)
    assert list(REGIONS) == sorted(REGIONS)


@pytest.mark.parametrize(
    ("name", "office"),
    [
        ("Mumbai", "Mumbai"),
        ("Bangalore", "Bengaluru"),
        ("  new   delhi ", "New Delhi"),
        ("Delhi", "New Delhi"),
        ("Maharashtra", "Mumbai"),
        ("MH", "Mumbai"),
        ("tamil nadu", "Chennai"),
        ("Trivandrum", "Thiruvananthapuram"),
        ("Navi Mumbai", "Belapur"),
        ("TG", "Hyderabad"),
        ("UT", "Dehradun"),
    ],
)
def test_resolve_region(name, office):
    assert resolve_region(name) == office


def test_typo_gives_suggestions():
    with pytest.raises(RegionError, match="Did you mean: Mumbai") as e:
        resolve_region("Mumbay")
    assert e.value.suggestions[0] == "Mumbai"
    assert isinstance(e.value, ValueError)


@pytest.mark.parametrize("name", ["Jammu and Kashmir", "Jammu & Kashmir", "JK"])
def test_ambiguous_state_asks_for_an_office(name):
    with pytest.raises(RegionError, match="more than one") as e:
        resolve_region(name)
    assert e.value.suggestions == ["Jammu", "Srinagar"]


@pytest.mark.parametrize("name", ["Punjab", "Haryana", "Gotham City"])
def test_places_without_an_office_are_rejected(name):
    with pytest.raises(RegionError):
        resolve_region(name)


def test_non_string():
    with pytest.raises(TypeError):
        resolve_region(None)


@pytest.mark.parametrize("name", ["", "XX", "PB", "Pune", "Punjab"])
def test_no_suggestion_for_an_unrelated_name(name):
    with pytest.raises(RegionError) as e:
        resolve_region(name)
    assert e.value.suggestions == []


def test_very_long_name_is_rejected_quickly():
    start = time.perf_counter()
    with pytest.raises(RegionError):
        resolve_region("x" * 100_000)
    assert time.perf_counter() - start < 1
