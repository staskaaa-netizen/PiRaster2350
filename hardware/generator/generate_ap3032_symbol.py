from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LIBRARY = ROOT / "lib" / "PiRaster.kicad_sym"
SANITIZED_LIBRARY = ROOT / "lib" / "sanitized" / "PiRaster.kicad_sym"

PINS = [
    ("1", "SW", "passive", 10.16, 2.54, 180),
    ("2", "GND", "power_in", 0, -7.62, 90),
    ("3", "FB", "input", 10.16, -2.54, 180),
    ("4", "CTRL", "input", -10.16, -2.54, 0),
    ("5", "OV", "passive", 10.16, 5.08, 180),
    ("6", "VIN", "power_in", -10.16, 2.54, 0),
]


def effects(indent: str) -> str:
    return (
        f"{indent}(effects\n"
        f"{indent}\t(font\n"
        f"{indent}\t\t(size 1.27 1.27)\n"
        f"{indent}\t)\n"
        f"{indent})"
    )


def pin(number: str, name: str, kind: str, x: float, y: float, angle: int) -> str:
    return (
        "\t\t\t(pin "
        + kind
        + " line\n"
        f"\t\t\t\t(at {x:.2f} {y:.2f} {angle})\n"
        "\t\t\t\t(length 2.54)\n"
        f'\t\t\t\t(name "{name}"\n{effects(chr(9) * 5)}\n\t\t\t\t)\n'
        f'\t\t\t\t(number "{number}"\n{effects(chr(9) * 5)}\n\t\t\t\t)\n'
        "\t\t\t)"
    )


def main() -> None:
    text = LIBRARY.read_text(encoding="utf-8")
    if '\t(symbol "AP3032KTR-G1"' in text:
        SANITIZED_LIBRARY.write_text(text, encoding="utf-8")
        return
    symbol = f'''
\t(symbol "AP3032KTR-G1"
\t\t(pin_names
\t\t\t(offset 1.016)
\t\t)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(in_pos_files yes)
\t\t(duplicate_pin_numbers_are_jumpers no)
\t\t(property "Reference" "U"
\t\t\t(at -7.62 8.89 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Value" "AP3032KTR-G1"
\t\t\t(at 0 8.89 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Footprint" "Package_TO_SOT_SMD:SOT-23-6"
\t\t\t(at 0 -9 0)
\t\t\t(hide yes)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Datasheet" "https://www.diodes.com/assets/Datasheets/AP3032.pdf"
\t\t\t(at 0 0 0)
\t\t\t(hide yes)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Description" "1 MHz constant-current WLED boost, 2.7-9 V input"
\t\t\t(at 0 -11 0)
\t\t\t(hide yes)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(symbol "AP3032KTR-G1_0_1"
\t\t\t(rectangle
\t\t\t\t(start -7.62 7.62)
\t\t\t\t(end 7.62 -5.08)
\t\t\t\t(stroke (width 0.254) (type default))
\t\t\t\t(fill (type background))
\t\t\t)
\t\t)
\t\t(symbol "AP3032KTR-G1_1_1"
{chr(10).join(pin(*item) for item in PINS)}
\t\t)
\t\t(embedded_fonts no)
\t)
'''
    insert_at = text.rfind("\n)")
    if insert_at < 0:
        raise RuntimeError("Invalid PiRaster symbol library")
    updated = text[:insert_at] + symbol + text[insert_at:]
    LIBRARY.write_text(updated, encoding="utf-8")
    SANITIZED_LIBRARY.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
