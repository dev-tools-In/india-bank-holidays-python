"""Convert the npm package's RBI data modules to the JSON files bundled here.

Usage: python scripts/sync_data.py <path to a checkout of vjymisal0/india-bank-holidays>
"""

import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "india_bank_holidays" / "data"


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    files = [
        f for f in sorted(Path(sys.argv[1], "src", "data").glob("*.js")) if re.fullmatch(r"\d{4}", f.stem)
    ]
    if not files:
        sys.exit("No src/data/<year>.js files found")
    for file in files:
        _, _, body = file.read_text(encoding="utf-8").partition("export default ")
        data = json.loads(body.strip().removesuffix(";"))
        if not data["regions"] or not data["holidays"]:
            sys.exit(f"{file.name} has no holidays")
        text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
        (OUT / f"{file.stem}.json").write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {file.stem}.json: {len(data['regions'])} offices, {len(data['holidays'])} dates")


if __name__ == "__main__":
    main()
