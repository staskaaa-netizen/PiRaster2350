from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "lib" / "PiRaster.kicad_sym"

PINS = [
    ("1", "RC3", "output"),
    ("2", "RD6", "output"),
    ("3", "RC4", "output"),
    ("4", "GND", "power_in"),
    ("5", "RC5", "output"),
    ("6", "RC6", "output"),
    ("7", "RD0", "output"),
    ("8", "LVDS_GND", "power_in"),
    ("9", "RA-", "input"),
    ("10", "RA+", "input"),
    ("11", "RB-", "input"),
    ("12", "RB+", "input"),
    ("13", "LVDS_VCC", "power_in"),
    ("14", "LVDS_GND", "power_in"),
    ("15", "RC-", "input"),
    ("16", "RC+", "input"),
    ("17", "RCLK-", "input"),
    ("18", "RCLK+", "input"),
    ("19", "RD-", "no_connect"),
    ("20", "RD+", "no_connect"),
    ("21", "LVDS_GND", "power_in"),
    ("22", "PLL_GND", "power_in"),
    ("23", "PLL_VCC", "power_in"),
    ("24", "PLL_GND", "power_in"),
    ("25", "/PDWN", "input"),
    ("26", "CLKOUT", "output"),
    ("27", "RA0", "output"),
    ("28", "GND", "power_in"),
    ("29", "RA1", "output"),
    ("30", "RA2", "output"),
    ("31", "VCC", "power_in"),
    ("32", "RA3", "output"),
    ("33", "RA4", "output"),
    ("34", "RD1", "output"),
    ("35", "RA5", "output"),
    ("36", "GND", "power_in"),
    ("37", "RA6", "output"),
    ("38", "RB0", "output"),
    ("39", "RB1", "output"),
    ("40", "VCC", "power_in"),
    ("41", "RD2", "output"),
    ("42", "RD3", "output"),
    ("43", "RB2", "output"),
    ("44", "GND", "power_in"),
    ("45", "RB3", "output"),
    ("46", "RB4", "output"),
    ("47", "RB5", "output"),
    ("48", "VCC", "power_in"),
    ("49", "RD4", "output"),
    ("50", "RD5", "output"),
    ("51", "RB6", "output"),
    ("52", "GND", "power_in"),
    ("53", "RC0", "output"),
    ("54", "RC1", "output"),
    ("55", "RC2", "output"),
    ("56", "VCC", "power_in"),
]


def effect_block(indent: str) -> str:
    return (
        f"{indent}(effects\n"
        f"{indent}\t(font\n"
        f"{indent}\t\t(size 1.27 1.27)\n"
        f"{indent}\t)\n"
        f"{indent})"
    )


def property_block(name: str, value: str, x: float, y: float, hide: bool = False) -> str:
    hidden = "\n\t\t\t(hide yes)" if hide else ""
    return (
        f'\t\t(property "{name}" "{value}"\n'
        f"\t\t\t(at {x} {y} 0)\n"
        f"\t\t\t(show_name no)\n"
        f"\t\t\t(do_not_autoplace no){hidden}\n"
        f"{effect_block(chr(9) * 3)}\n"
        f"\t\t)"
    )


def pin_block(number: str, name: str, electrical_type: str, x: float, y: float, angle: int) -> str:
    return (
        f"\t\t\t(pin {electrical_type} line\n"
        f"\t\t\t\t(at {x:.2f} {y:.2f} {angle})\n"
        f"\t\t\t\t(length 5.08)\n"
        f'\t\t\t\t(name "{name}"\n'
        f"{effect_block(chr(9) * 5)}\n"
        f"\t\t\t\t)\n"
        f'\t\t\t\t(number "{number}"\n'
        f"{effect_block(chr(9) * 5)}\n"
        f"\t\t\t\t)\n"
        f"\t\t\t)"
    )


def generate() -> None:
    left = PINS[:28]
    right = PINS[28:]
    pin_blocks = []
    for index, pin in enumerate(left):
        pin_blocks.append(pin_block(*pin, -20.32, 34.29 - index * 2.54, 0))
    for index, pin in enumerate(right):
        pin_blocks.append(pin_block(*pin, 20.32, 34.29 - index * 2.54, 180))

    text = f'''(kicad_symbol_lib
\t(version 20251024)
\t(generator "kicad_symbol_editor")
\t(generator_version "10.0")
\t(symbol "THC63LVDF84C"
\t\t(pin_names
\t\t\t(offset 1.016)
\t\t)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(in_pos_files yes)
\t\t(duplicate_pin_numbers_are_jumpers no)
{property_block("Reference", "U", 0, 38.1)}
{property_block("Value", "THC63LVDF84C", 0, -40.64)}
{property_block("Footprint", "", 0, 38.1, True)}
{property_block("Datasheet", "https://www.thine.co.jp/files/topics/3778_ext_03_0.pdf", 0, 35.56, True)}
{property_block("Description", "LVDS receiver supporting three-lane RGB666; falling-edge CLKOUT", 0, 33.02, True)}
\t\t(symbol "THC63LVDF84C_0_1"
\t\t\t(rectangle
\t\t\t\t(start -15.24 38.1)
\t\t\t\t(end 15.24 -38.1)
\t\t\t\t(stroke
\t\t\t\t\t(width 0.254)
\t\t\t\t\t(type default)
\t\t\t\t)
\t\t\t\t(fill
\t\t\t\t\t(type background)
\t\t\t\t)
\t\t\t)
\t\t)
\t\t(symbol "THC63LVDF84C_1_1"
{chr(10).join(pin_blocks)}
\t\t)
\t\t(embedded_fonts no)
\t)
)
'''
    LIBRARY.parent.mkdir(parents=True, exist_ok=True)
    LIBRARY.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    generate()
