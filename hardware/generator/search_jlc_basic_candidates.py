from __future__ import annotations

import sys

sys.path.insert(0, r"C:\acc\rp2350\tmp\easyeda2kicad")
from easyeda2kicad.easyeda.easyeda_api import EasyedaApi


QUERIES = [
    ("27 ohm 0402 resistor", "0402"),
    ("5.1k 0402 resistor", "0402"),
    ("15k 0402 resistor", "0402"),
    ("6.8k 0402 resistor", "0402"),
    ("4.7k 0402 resistor", "0402"),
    ("33k 0402 resistor", "0402"),
    ("1.1 ohm 0805 resistor", "0805"),
    ("1.2 ohm 0805 resistor", "0805"),
    ("15pF 1206 capacitor", "1206"),
    ("4.7uF 1206 capacitor", "1206"),
    ("10uF 1206 capacitor", "1206"),
    ("220uF 1206 capacitor", "1206"),
    ("MAX3232 SOIC-16", "SOIC"),
    ("SN74LVC541 SOIC-20", "SOIC"),
    ("NCP1117 3.3 SOT-223", "SOT-223"),
    ("SS34 SMA", "SMA"),
    ("SMBJ5.0A SMB", "SMB"),
    ("3.3uH inductor", ""),
    ("10uH inductor", ""),
    ("22uH inductor", ""),
    ("0402WGF27R0TCE", "0402"),
    ("0402WGF6801TCE", "0402"),
    ("15pF 50V 0402 capacitor", "0402"),
    ("CL05C150JB5NNNC", "0402"),
    ("220uF 6.3V 1206 capacitor", "1206"),
    ("MAX3232ESE", "SOIC"),
    ("SN74LVC541ADWR", "SOIC"),
    ("NCP1117ST33T3G", "SOT-223"),
    ("SMBJ5.0A", "SMB"),
    ("USB4105 USB-C", ""),
    ("TL3342 switch", ""),
    ("3296W potentiometer", ""),
    ("12MHz crystal 3225", ""),
    ("27 ohm 0805 resistor", "0805"),
    ("6.8k 0805 resistor", "0805"),
]


def main() -> None:
    api = EasyedaApi(use_cache=False)
    for query, package in QUERIES:
        result = api.search_jlcpcb_components(
            query,
            page_size=30,
            part_type="base",
        )
        items = [
            item
            for item in result.get("results", [])
            if not package or package.lower() in item["package"].lower()
        ][:8]
        print(f"\n=== {query} [{package or 'any package'}]")
        if not items:
            print("NO BASIC MATCH")
            continue
        for item in items:
            print(
                f"{item['lcsc']:10} stock={item['stock']:>9} "
                f"{item['package']:18} {item['brand']:22} "
                f"{item['model']} {item['name']}"
            )


if __name__ == "__main__":
    main()
