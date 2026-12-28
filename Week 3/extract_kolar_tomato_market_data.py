"""Create a separate Kolar APMC Tomato table without editing public source files."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(__file__).resolve().parent / "Tomato_Kolar_Chintamani_Dec2025_Nov2026.csv"
OUTPUT = Path(__file__).resolve().parent / "cleaned_kolar_apmc_tomato_Dec2025_Nov2026.csv"


def main() -> None:
    with SOURCE.open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))

    selected = [row for row in rows if row.get("Market") == "Kolar APMC"]
    if not selected:
        raise RuntimeError("No Kolar APMC rows found in the supplied combined table")

    with OUTPUT.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(selected[0]))
        writer.writeheader()
        writer.writerows(selected)

    print(f"Wrote {len(selected)} Kolar APMC rows to {OUTPUT}")


if __name__ == "__main__":
    main()
