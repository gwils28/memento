"""Build the packaged life expectancy table from the raw INSEE workbook.

Source: Insee, "Espérances de vie", detailed data of the 2022 demographic report,
https://www.insee.fr/fr/statistiques/6686513 (file fe_dod_esperances_vie.xlsx,
whole of France). The workbook is saved in the "strict" OOXML flavour that openpyxl
cannot read, hence the small reader below. Standard library only.

Usage: python scripts/build_insee_table.py
"""

from __future__ import annotations

import hashlib
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "fe_dod_esperances_vie.xlsx"
OUT = ROOT / "src" / "memento" / "data" / "insee_life_expectancy.json"
URL = "https://www.insee.fr/fr/statistiques/fichier/6686513/fe_dod_esperances_vie.xlsx"
PAGE = "https://www.insee.fr/fr/statistiques/6686513"
SHA256 = "cf22e9d50398b7a8d40e53033d42cbd1d9514ef925838024c8ffac0cc1b8f8a7"
SHEETS = {"female": "Espvie-F", "male": "Espvie-H"}
MAX_AGE = 100


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _column_number(ref: str) -> int:
    letters = re.match(r"[A-Z]+", ref).group()
    number = 0
    for letter in letters:
        number = number * 26 + ord(letter) - ord("A") + 1
    return number


def read_sheets(path: Path) -> dict[str, list[dict[int, str]]]:
    """Return {sheet name: [row as {column number: raw value}]}."""
    with zipfile.ZipFile(path) as archive:
        shared = [
            "".join(node.text or "" for node in item.iter() if _local(node.tag) == "t")
            for item in ET.fromstring(archive.read("xl/sharedStrings.xml"))
        ]
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        names = [node.get("name") for node in workbook.iter() if _local(node.tag) == "sheet"]
        sheets = {}
        for position, name in enumerate(names, start=1):
            rows = []
            sheet = ET.fromstring(archive.read(f"xl/worksheets/sheet{position}.xml"))
            for row in (node for node in sheet.iter() if _local(node.tag) == "row"):
                cells = {}
                for cell in row:
                    value = next((v.text for v in cell if _local(v.tag) == "v"), None)
                    if value is not None and cell.get("t") == "s":
                        value = shared[int(value)]
                    if value is not None:
                        cells[_column_number(cell.get("r"))] = value
                rows.append(cells)
            sheets[name] = rows
    return sheets


def latest_year_row(rows: list[dict[int, str]]) -> tuple[int, list[float]]:
    """Return (year, life expectancy at ages 0..100) for the most recent year."""
    header = next(row for row in rows if row.get(1) == "Année")
    if header.get(2) != "0 an" or header.get(MAX_AGE + 2) != f"{MAX_AGE} ans":
        raise ValueError("unexpected age columns in the INSEE workbook")
    yearly = [row for row in rows if re.fullmatch(r"\d{4}", row.get(1, ""))]
    last = max(yearly, key=lambda row: int(row[1]))
    values = [round(float(last[column]), 2) for column in range(2, MAX_AGE + 3)]
    return int(last[1]), values


def main() -> None:
    if not RAW.exists():
        RAW.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request) as response:  # noqa: S310
            RAW.write_bytes(response.read())
    digest = hashlib.sha256(RAW.read_bytes()).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"checksum mismatch for {RAW.name}: {digest}")

    sheets = read_sheets(RAW)
    table: dict[str, object] = {}
    years = set()
    for key, sheet in SHEETS.items():
        year, values = latest_year_row(sheets[sheet])
        years.add(year)
        table[key] = values
    if len(years) != 1:
        raise SystemExit(f"sheets disagree on the latest year: {years}")

    payload = {
        "source": {
            "publisher": "Insee",
            "title": "Espérances de vie, bilan démographique 2022",
            "page": PAGE,
            "file": URL,
            "sha256": SHA256,
            "scope": "France (whole country, Mayotte included)",
            "note": "Period life expectancy at each age; provisional for the last three years.",
        },
        "year": years.pop(),
        "max_age": MAX_AGE,
        **table,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({payload['year']})")


if __name__ == "__main__":
    main()
