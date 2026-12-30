from __future__ import annotations

REGIONS: tuple[str, ...] = (
    "Agartala",
    "Ahmedabad",
    "Aizawl",
    "Belapur",
    "Bengaluru",
    "Bhopal",
    "Bhubaneswar",
    "Chandigarh",
    "Chennai",
    "Dehradun",
    "Gangtok",
    "Guwahati",
    "Hyderabad",
    "Imphal",
    "Itanagar",
    "Jaipur",
    "Jammu",
    "Kanpur",
    "Kochi",
    "Kohima",
    "Kolkata",
    "Lucknow",
    "Mumbai",
    "Nagpur",
    "New Delhi",
    "Panaji",
    "Patna",
    "Raipur",
    "Ranchi",
    "Shillong",
    "Shimla",
    "Srinagar",
    "Thiruvananthapuram",
    "Vijayawada",
)
"""The 34 RBI regional offices, spelled as RBI spells them."""

_ALIASES = {
    "bombay": "Mumbai",
    "bangalore": "Bengaluru",
    "bengalore": "Bengaluru",
    "delhi": "New Delhi",
    "new-delhi": "New Delhi",
    "calcutta": "Kolkata",
    "madras": "Chennai",
    "trivandrum": "Thiruvananthapuram",
    "cochin": "Kochi",
    "ernakulam": "Kochi",
    "navi mumbai": "Belapur",
    "cbd belapur": "Belapur",
    "panjim": "Panaji",
    "gauhati": "Guwahati",
    "bhubaneshwar": "Bhubaneswar",
    "secunderabad": "Hyderabad",
}

# States and UTs with an RBI office inside them; the capital's office where there are several.
# States without an office are left out on purpose: a neighbouring office's list can be wrong for them.
_STATES = {
    "andhra pradesh": ("AP", "Vijayawada"),
    "arunachal pradesh": ("AR", "Itanagar"),
    "assam": ("AS", "Guwahati"),
    "bihar": ("BR", "Patna"),
    "chandigarh": ("CH", "Chandigarh"),
    "chhattisgarh": ("CG", "Raipur"),
    "goa": ("GA", "Panaji"),
    "gujarat": ("GJ", "Ahmedabad"),
    "himachal pradesh": ("HP", "Shimla"),
    "jharkhand": ("JH", "Ranchi"),
    "karnataka": ("KA", "Bengaluru"),
    "kerala": ("KL", "Thiruvananthapuram"),
    "madhya pradesh": ("MP", "Bhopal"),
    "maharashtra": ("MH", "Mumbai"),
    "manipur": ("MN", "Imphal"),
    "meghalaya": ("ML", "Shillong"),
    "mizoram": ("MZ", "Aizawl"),
    "nagaland": ("NL", "Kohima"),
    "odisha": ("OD", "Bhubaneswar"),
    "orissa": ("OR", "Bhubaneswar"),
    "rajasthan": ("RJ", "Jaipur"),
    "sikkim": ("SK", "Gangtok"),
    "tamil nadu": ("TN", "Chennai"),
    "telangana": ("TS", "Hyderabad"),
    "tripura": ("TR", "Agartala"),
    "uttar pradesh": ("UP", "Lucknow"),
    "uttarakhand": ("UK", "Dehradun"),
    "west bengal": ("WB", "Kolkata"),
    "nct of delhi": ("DL", "New Delhi"),
}

_EXTRA_CODES = {"ct": "Raipur", "tg": "Hyderabad", "ut": "Dehradun"}

# Places with more than one office: the caller must pick.
_AMBIGUOUS = dict.fromkeys(("jammu and kashmir", "jammu & kashmir", "jk"), ("Jammu", "Srinagar"))

_LOOKUP = {
    **{r.lower(): r for r in REGIONS},
    **_ALIASES,
    **{name: office for name, (_, office) in _STATES.items()},
    **{code.lower(): office for code, office in _STATES.values()},
    **_EXTRA_CODES,
}


class RegionError(ValueError):
    """The region is unknown, or covers more than one RBI office."""

    def __init__(self, message: str, suggestions: list[str]) -> None:
        super().__init__(message, suggestions)
        self.message = message
        self.suggestions = suggestions

    def __str__(self) -> str:
        return self.message


def _distance(a: str, b: str) -> int:
    """Levenshtein distance."""
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        previous, row = row, [i]
        for j, y in enumerate(b, 1):
            row.append(min(previous[j] + 1, row[-1] + 1, previous[j - 1] + (x != y)))
    return row[-1]


def _suggest(key: str) -> list[str]:
    # About one typo per three letters, so short names do not match unrelated offices.
    limit = min(3, len(key) // 3)
    # The distance is at least the difference in length, so very long names are never compared.
    names = [n for n in _LOOKUP if len(n) > 2 and abs(len(n) - len(key)) <= limit]
    scored = sorted(((_distance(key, n), _LOOKUP[n]) for n in names), key=lambda pair: pair[0])
    return list(dict.fromkeys(office for d, office in scored if d <= limit))[:3]


def resolve_region(name: str) -> str:
    """Resolve an RBI office, a city alias, or a state/UT name or code to an RBI office."""
    if not isinstance(name, str):
        raise TypeError(f"Region must be a string, got {type(name).__name__}")
    key = " ".join(name.lower().split())
    if key in _LOOKUP:
        return _LOOKUP[key]
    if key in _AMBIGUOUS:
        offices = list(_AMBIGUOUS[key])
        raise RegionError(
            f"{name!r} has more than one RBI office; pass one of: {', '.join(offices)}", offices
        )
    suggestions = _suggest(key)
    hint = f" Did you mean: {', '.join(suggestions)}?" if suggestions else ""
    raise RegionError(
        f"Unknown region {name!r}. Use an RBI office, a city alias or a state.{hint}", suggestions
    )
