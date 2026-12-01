from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, r"C:\acc\rp2350\tmp\easyeda2kicad")
from easyeda2kicad.easyeda.easyeda_api import EasyedaApi

sys.stdout.reconfigure(encoding="utf-8")

PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "JLC_AUDIT.csv"

CODES = [
    # Current Plan C assignments and critical devices.
    "C102618",
    "C264086",
    "C8598",
    "C19726",
    "C2107",
    "C2105",
    "C2119",
    "C728888",
    "C90321",
    "C412252",
    "C1882517",
    "C883598",
    "C2856838",
    "C6186",
    # uCNC Basic groups.
    "C49678",
    "C28323",
    "C12891",
    "C6120016",
    "C412437",
    "C53133594",
    "C2128",
    "C2297",
    "C9391",
    "C9392",
    "C111196",
    "C5613",
    "C133793",
    "C60900",
    "C2682058",
    "C8013",
    "C115450",
    "C1858393",
    "C4153828",
    "C69601",
    "C149504",
    "C17414",
    "C17560",
    "C17633",
    "C70076",
    "C17948",
    "C20197",
    "C29718",
    "C12008",
    "C12018",
    "C1017",
    # 0402 candidates carried by existing local JLC BOMs.
    "C17168",
    "C25744",
    "C25741",
    "C25105",
    "C1525",
    "C307331",
    "C15525",
    "C11702",
    "C1548",
    "C485339",
    "C25905",
    "C25756",
    "C25900",
    "C25779",
    "C25890",
    "C25764",
    "C43676",
    "C25765",
    "C25879",
    "C4109",
    "C48641776",
    "C84256",
    "C23733",
    "C2918453",
    "C720477",
    "C52923",
]


def main() -> None:
    api = EasyedaApi(use_cache=False)
    rows = []
    for code in CODES:
        result = api.search_jlcpcb_components(code, page_size=10)
        item = next(
            (entry for entry in result.get("results", []) if entry["lcsc"] == code),
            None,
        )
        rows.append(
            {
                "LCSC": code,
                "Class": item["type"] if item else "NOT FOUND",
                "Stock": item["stock"] if item else "",
                "Model": item["model"] if item else "",
                "Package": item["package"] if item else "",
                "Value": item["name"] if item else "",
                "Description": item["description"] if item else "",
            }
        )

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(
            f"{row['LCSC']:10} {row['Class']:12} "
            f"stock={row['Stock']!s:>9} {row['Package']:12} "
            f"{row['Model']} {row['Value']}"
        )
    print(f"Saved {OUTPUT}")


if __name__ == "__main__":
    main()
