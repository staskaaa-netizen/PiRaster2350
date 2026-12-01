from __future__ import annotations

import sys

sys.path.insert(0, r"C:\acc\rp2350\tmp\easyeda2kicad")
from easyeda2kicad.easyeda.easyeda_api import EasyedaApi


QUERIES = [
    ("27 ohm 0402 resistor", "0402"),
    ("6.8k 0402 resistor", "0402"),
    ("1.1 ohm 0805 resistor", "0805"),
    ("1.2 ohm 0805 resistor", "0805"),
    ("220uF 1206 capacitor", "1206"),
    ("MAX3232ESE", "SOIC"),
    ("SN74LVC541ADWR", "SOIC"),
    ("NCP1117ST33T3G", "SOT-223"),
    ("SMBJ5.0A", "SMB"),
    ("USB4105", ""),
    ("TL3342", ""),
    ("3296W", ""),
    ("3.3uH inductor", ""),
    ("10uH inductor 1.3A", ""),
    ("22uH inductor 0.9A", ""),
    ("220uF 10V 1206 capacitor", "1206"),
    ("220uF 16V 1206 capacitor", "1206"),
    ("15pF 0805 capacitor", "0805"),
    ("3296W-103", ""),
    ("2A 1206 resettable fuse", "1206"),
    ("3.3uH 2016 inductor", ""),
    ("22uH 1210 inductor", ""),
    ("10uH 1210 inductor", ""),
    ("BZT52C20 SOD-123", "SOD-123"),
    ("BZT52C5V6 SOD-123", "SOD-123"),
    ("270k 0402 resistor", "0402"),
    ("140k 0402 resistor", "0402"),
    ("36k 0402 resistor", "0402"),
]


def main() -> None:
    api = EasyedaApi(use_cache=False)
    for query, package in QUERIES:
        result = api.search_jlcpcb_components(query, page_size=30)
        items = [
            item
            for item in result.get("results", [])
            if not package or package.lower() in item["package"].lower()
        ][:12]
        print(f"\n=== {query} [{package or 'any package'}]")
        if not items:
            print("NO MATCH")
            continue
        for item in items:
            print(
                f"{item['lcsc']:10} {item['type']:8} stock={item['stock']:>9} "
                f"{item['package']:18} {item['brand']:22} "
                f"{item['model']} {item['name']}"
            )


if __name__ == "__main__":
    main()
