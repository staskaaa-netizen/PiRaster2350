from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(
    r"C:\Users\s.zachazevski\AppData\Local\Programs\KiCad\10.0\share\kicad\symbols"
)
DESTINATION = ROOT / "lib" / "sanitized"

LIBRARIES = [
    "Device",
    "Connector",
    "Connector_Generic",
    "74xx",
    "Interface_UART",
    "Driver_LED",
    "Regulator_Linear",
    "Regulator_Switching",
    "Amplifier_Operational",
    "Memory_Flash",
    "Switch",
    "Jumper",
    "Transistor_BJT",
    "MCU_RaspberryPi",
    "Mechanical",
    "power",
]


def remove_private_properties(text: str) -> str:
    marker = "(property private "
    while True:
        start = text.find(marker)
        if start < 0:
            return text
        depth = 0
        in_string = False
        escaped = False
        end = None
        for offset in range(start, len(text)):
            char = text[offset]
            if in_string:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    in_string = False
                continue
            if char == '"':
                in_string = True
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    end = offset + 1
                    while end < len(text) and text[end] in " \t\r\n":
                        end += 1
                    break
        if end is None:
            raise RuntimeError("Unbalanced property block")
        text = text[:start] + text[end:]


def main() -> None:
    DESTINATION.mkdir(parents=True, exist_ok=True)
    for library in LIBRARIES:
        source = SOURCE / f"{library}.kicad_sym"
        destination = DESTINATION / source.name
        text = source.read_text(encoding="utf-8")
        destination.write_text(remove_private_properties(text), encoding="utf-8")
    shutil.copy2(ROOT / "lib" / "PiRaster.kicad_sym", DESTINATION / "PiRaster.kicad_sym")
    print(f"Sanitized {len(LIBRARIES)} KiCad symbol libraries")


if __name__ == "__main__":
    main()
