from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\acc\rp2350\tmp\easyeda2kicad")
from easyeda2kicad.easyeda.easyeda_api import EasyedaApi


PROJECT = Path(__file__).resolve().parents[1]
BOM_PATH = PROJECT / "manufacturing" / "PiRaster2350_JLCPCB_BOM.csv"
OUTPUT_CSV = PROJECT / "manufacturing" / "PiRaster2350_JLCPCB_STOCK_AUDIT.csv"
OUTPUT_JSON = PROJECT / "manufacturing" / "PiRaster2350_JLCPCB_STOCK_AUDIT.json"


def main() -> None:
    with BOM_PATH.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    api = EasyedaApi(use_cache=False)
    audit_rows = []
    for row in rows:
        code = row["JLCPCB Part #"]
        result = api.search_jlcpcb_components(code, page_size=10)
        match = next(
            (item for item in result.get("results", []) if item["lcsc"] == code),
            None,
        )
        audit_rows.append(
            {
                "Comment": row["Comment"],
                "Designator": row["Designator"],
                "Footprint": row["Footprint"],
                "LCSC": code,
                "Found": "YES" if match else "NO",
                "Class": match["type"] if match else "",
                "Stock": match["stock"] if match else 0,
                "JLC Package": match["package"] if match else "",
                "Model": match["model"] if match else "",
                "Brand": match["brand"] if match else "",
                "Description": match["description"] if match else "",
                "Datasheet": match["datasheet"] if match else "",
            }
        )

    with OUTPUT_CSV.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=audit_rows[0].keys())
        writer.writeheader()
        writer.writerows(audit_rows)

    missing = [row["LCSC"] for row in audit_rows if row["Found"] != "YES"]
    out_of_stock = [row["LCSC"] for row in audit_rows if row["Stock"] <= 0]
    report = {
        "bom_groups": len(audit_rows),
        "exact_codes_found": len(audit_rows) - len(missing),
        "missing_codes": missing,
        "zero_stock_codes": out_of_stock,
    }
    OUTPUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
