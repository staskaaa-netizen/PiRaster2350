from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import json
import os
import shutil
import sys

for site_packages in (
    Path(__file__).resolve().parents[3]
    / ".kicad-mcp"
    / "venv"
    / "Lib"
    / "site-packages",
    Path(r"C:\acc\rp2350\.kicad-mcp\venv\Lib\site-packages"),
):
    if site_packages.exists():
        sys.path.insert(0, str(site_packages))
        break

import sexpdata
import kicad_sch_api as ksa
import kicad_sch_api.collections.components as component_collection
import kicad_sch_api.core.components as core_components
import kicad_sch_api.core.managers.wire as wire_manager
import kicad_sch_api.core.schematic as schematic_module
import kicad_sch_api.library.cache as symbol_cache_module
import pcbnew


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
PROJECT.mkdir(parents=True, exist_ok=True)
SCHEMATIC = Path(
    os.environ.get("PIRASTER_SCHEMATIC", PROJECT / "PiRaster2350.kicad_sch")
)
PCB = PROJECT / "PiRaster2350.kicad_pcb"
REFERENCE_PCB = ROOT / "reference" / "RPI-RP2350B-MINIMAL_R4-S1.kicad_pcb"
REFERENCE_PROJECT = ROOT / "reference" / "RPI-RP2350B-MINIMAL_R4-S1.kicad_pro"
REFERENCE_NETLIST = ROOT / "reference-core.net"
CUSTOM_SYMBOL_LIB = ROOT / "lib" / "PiRaster.kicad_sym"
KICAD_SYMBOLS = Path(
    r"C:\Users\s.zachazevski\AppData\Local\Programs\KiCad\10.0\share\kicad\symbols"
)
SANITIZED_SYMBOLS = ROOT / "lib" / "sanitized"
SCHEMATIC_UUIDS: dict[str, str] = {}
KICAD_FOOTPRINTS = Path(
    r"C:\Users\s.zachazevski\AppData\Local\Programs\KiCad\10.0\share\kicad\footprints"
)


@dataclass
class Part:
    ref: str
    value: str
    lib_id: str
    footprint: str
    pins: dict[str, str] = field(default_factory=dict)
    board_pins: dict[str, str] = field(default_factory=dict)
    sch_pos: tuple[float, float] = (50.0, 50.0)
    pcb_pos: tuple[float, float] = (50.0, 50.0)
    rotation: float = 0.0
    dnp: bool = False
    description: str = ""
    mpn: str = ""
    lcsc: str = ""


def s_name(node) -> str:
    return str(node[0]) if isinstance(node, list) and node else ""


def s_children(node, child_name: str):
    return [item for item in node[1:] if s_name(item) == child_name]


def s_value(node, child_name: str, default=""):
    found = s_children(node, child_name)
    return found[0][1] if found and len(found[0]) > 1 else default


def load_reference_nets() -> dict[str, dict[str, str]]:
    tree = sexpdata.loads(REFERENCE_NETLIST.read_text(encoding="utf-8"))
    by_ref: dict[str, dict[str, str]] = {}
    for net in s_children(s_children(tree, "nets")[0], "net"):
        net_name = str(s_value(net, "name"))
        net_name = net_name.removeprefix("/")
        net_name = {
            "VBUS": "+5V",
            "~{USB_BOOT}": "USB_BOOT_N",
            "GPIO40_ADC0": "GPIO40_ADC0",
        }.get(net_name, net_name)
        for node in s_children(net, "node"):
            ref = str(s_value(node, "ref"))
            if ref in {"J2", "J3"} or ref.startswith("#"):
                continue
            if ref == "J1":
                continue
            if ref == "J4":
                continue
            pin = str(s_value(node, "pin"))
            by_ref.setdefault(ref, {})[pin] = net_name
    return by_ref


def configure_symbol_cache() -> None:
    cache = symbol_cache_module.SymbolLibraryCache((ROOT / ".cache-v2").resolve())
    libraries = [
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
        "Transistor_BJT",
        "Jumper",
        "MCU_RaspberryPi",
        "Mechanical",
        "power",
    ]
    for library in libraries:
        cache.add_library_path(SANITIZED_SYMBOLS / f"{library}.kicad_sym")
    cache.add_library_path(SANITIZED_SYMBOLS / CUSTOM_SYMBOL_LIB.name)
    for module in (
        symbol_cache_module,
        component_collection,
        core_components,
        wire_manager,
        schematic_module,
    ):
        module.get_symbol_cache = lambda: cache


def connector_pins(count: int) -> dict[str, str]:
    return {str(number): "" for number in range(1, count + 1)}


CORE_NETS = load_reference_nets()


def core_part(
    ref: str,
    value: str,
    lib_id: str,
    footprint: str,
    sch_pos: tuple[float, float],
    pcb_pos: tuple[float, float],
    rotation: float = 0.0,
    dnp: bool = False,
    description: str = "",
) -> Part:
    pins = dict(CORE_NETS.get(ref, {}))
    pins = {key: value for key, value in pins.items() if value}
    return Part(
        ref=ref,
        value=value,
        lib_id=lib_id,
        footprint=footprint,
        pins=pins,
        sch_pos=sch_pos,
        pcb_pos=pcb_pos,
        rotation=rotation,
        dnp=dnp,
        description=description,
    )


def build_parts() -> list[Part]:
    parts = [
        core_part(
            "U1",
            "RP2354B",
            "MCU_RaspberryPi:RP2354B",
            "RPI_COMPILED:rpi_rp2350b_vias",
            (95, 135),
            (70, 45),
            description="RP2354B A4, QFN-80, integrated 2 MB flash",
        ),
        core_part(
            "U2",
            "NCP1117ST33T3G",
            "Regulator_Linear:NCP1117-3.3_SOT223",
            "Package_TO_SOT_SMD:SOT-223-3_TabPin2",
            (425, 680),
            (30, 20),
            description="1 A, 5 V to 3.3 V linear regulator retained from reference",
        ),
        core_part(
            "U3",
            "W25Q128JVSIQ",
            "Memory_Flash:W25Q128JVS",
            "Package_SO:SOIC-8_5.3x5.3mm_P1.27mm",
            (50, 235),
            (35, 36),
            dnp=True,
            description="External QSPI flash footprint; DNP with RP2354B",
        ),
        core_part(
            "J7",
            "USB-C programming and power",
            "Connector:USB_C_Receptacle_USB2.0_16P",
            "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
            (230, 40),
            (105, 9),
            description="USB 2.0 USB-C device port",
        ),
        core_part(
            "X1",
            "12MHz",
            "Device:Crystal_GND24",
            "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
            (90, 425),
            (78, 59),
            description="12 MHz crystal",
        ),
        core_part(
            "L1",
            "3.3u",
            "Device:L",
            "Inductor_SMD:L_Wuerth_PMCI-201610",
            (122, 135),
            (77, 34),
            description="RP2350 internal regulator inductor",
        ),
        core_part(
            "SW1",
            "BOOTSEL",
            "Switch:SW_Push",
            "Button_Switch_SMD:SW_SPST_TS-1088-xR020",
            (280, 150),
            (52, 61),
            description="BOOTSEL push button",
        ),
        core_part(
            "SW2",
            "RESET",
            "Switch:SW_Push",
            "Button_Switch_SMD:SW_SPST_TS-1088-xR020",
            (315, 150),
            (82, 61),
            description="RP2350 RUN/reset push button",
        ),
    ]

    core_values = {
        "C1": ("10u", "Capacitor_SMD:C_1206_3216Metric"),
        "C2": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
        "C3": ("15p", "Capacitor_SMD:C_1206_3216Metric"),
        "C4": ("15p", "Capacitor_SMD:C_1206_3216Metric"),
        "C5": ("10u", "Capacitor_SMD:C_1206_3216Metric"),
        "C6": ("4.7u", "Capacitor_SMD:C_1206_3216Metric"),
        "C7": ("4.7u", "Capacitor_SMD:C_1206_3216Metric"),
        "C8": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
        "C9": ("4.7u", "Capacitor_SMD:C_1206_3216Metric"),
        "C10": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
        "C11": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
        "C12": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
        "C13": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
        "C14": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
        "C15": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
        "C17": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
        "C18": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
        "C19": ("10u", "Capacitor_SMD:C_1206_3216Metric"),
        "C20": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
        "C21": ("100n", "Capacitor_SMD:C_1206_3216Metric"),
    }
    core_resistors = {
        "R1": "10k",
        "R2": "1k",
        "R3": "33",
        "R4": "1k",
        "R6": "1k",
        "R7": "27",
        "R8": "27",
        "R9": "0",
        "R10": "0",
    }
    core_passive_positions = {
        "C1": ((145, 240), (22, 17)),
        "C2": ((55, 270), (46, 27)),
        "C3": ((120, 385), (74, 64)),
        "C4": ((150, 385), (82, 64)),
        "C5": ((175, 240), (32, 17)),
        "C6": ((145, 155), (80, 31)),
        "C7": ((170, 155), (84, 31)),
        "C8": ((65, 155), (54, 31)),
        "C9": ((115, 160), (75, 35)),
        "C10": ((55, 175), (51, 36)),
        "C11": ((165, 120), (78, 39)),
        "C12": ((190, 120), (82, 39)),
        "C13": ((185, 205), (84, 45)),
        "C14": ((55, 335), (54, 51)),
        "C15": ((205, 285), (82, 51)),
        "C17": ((205, 330), (62, 54)),
        "C18": ((110, 360), (66, 54)),
        "C19": ((230, 235), (34, 14)),
        "C20": ((220, 115), (72, 16)),
        "C21": ((250, 115), (76, 16)),
    }
    core_resistor_positions = {
        "R1": ((25, 145), (41, 25)),
        "R2": ((135, 440), (88, 59)),
        "R3": ((100, 125), (74, 27)),
        "R4": ((255, 445), (88, 61)),
        "R6": ((275, 135), (49, 60)),
        "R7": ((260, 55), (98, 16)),
        "R8": ((260, 90), (98, 20)),
        "R9": ((25, 190), (40, 30)),
        "R10": ((25, 220), (40, 33)),
    }

    for index, (ref, (value, footprint)) in enumerate(core_values.items()):
        sch_pos, pcb_pos = core_passive_positions[ref]
        parts.append(
            core_part(
                ref,
                value,
                "Device:C",
                footprint,
                sch_pos,
                pcb_pos,
                description="Reference-core decoupling or timing capacitor",
            )
        )
    next(part for part in parts if part.ref == "C18").pins["1"] = "+3V3_ESP"
    for ref, value in core_resistors.items():
        sch_pos, pcb_pos = core_resistor_positions[ref]
        parts.append(
            core_part(
                ref,
                value,
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                sch_pos,
                pcb_pos,
                dnp=ref in {"R9", "R10"},
                description="Reference-core resistor; DNP where external flash is not fitted",
            )
        )

    core_aliases = {
        "C1": {**CORE_NETS["C1"]},
        "C5": {**CORE_NETS["C5"]},
        "C19": {**CORE_NETS["C19"]},
        "U2": {**CORE_NETS["U2"]},
        "U3": {**CORE_NETS["U3"]},
        "SW1": {**CORE_NETS["SW1"]},
        "SW2": {**CORE_NETS["SW2"]},
        "X1": {**CORE_NETS["X1"]},
        "L1": {**CORE_NETS["L1"]},
    }
    for part in parts:
        if not part.pins and part.ref in core_aliases:
            part.pins = core_aliases[part.ref]
        if not part.pins and part.ref in CORE_NETS:
            part.pins = dict(CORE_NETS[part.ref])

    # Video input.
    parts.extend(
        [
            Part(
                "J1",
                "IDC16 video input and 5 V",
                "Connector_Generic:Conn_02x08_Odd_Even",
                "Connector_IDC:IDC-Header_2x08_P2.54mm_Vertical",
                {
                    "1": "+15V",
                    "2": "+15V",
                    "3": "+5V_IN_MAIN",
                    "4": "+5V_IN_MAIN",
                    "5": "GND",
                    "6": "VIDEO0",
                    "7": "GND",
                    "8": "VIDEO1",
                    "9": "GND",
                    "10": "VIDEO2",
                    "11": "GND",
                    "12": "VIDEO3",
                    "13": "GND",
                    "14": "VIDEO_HS",
                    "15": "GND",
                    "16": "VIDEO_VS",
                },
                sch_pos=(430, 100),
                pcb_pos=(8, 30),
                rotation=90,
                description="Legacy RGB/sync video input; +15 V reserved",
            ),
            Part(
                "U7",
                "SN74LVC541ADWR",
                "74xx:74LS541",
                "Package_SO:SOIC-20W_7.5x12.8mm_P1.27mm",
                {
                    "1": "GND",
                    "2": "VIDEO0",
                    "3": "VIDEO1",
                    "4": "VIDEO2",
                    "5": "VIDEO3",
                    "6": "VIDEO_HS",
                    "7": "VIDEO_VS",
                    "8": "GND",
                    "9": "GND",
                    "10": "GND",
                    "11": "",
                    "12": "",
                    "13": "GPIO11",
                    "14": "GPIO10",
                    "15": "GPIO9",
                    "16": "GPIO8",
                    "17": "GPIO7",
                    "18": "GPIO6",
                    "19": "GND",
                    "20": "+3V3",
                },
                sch_pos=(410, 220),
                pcb_pos=(26, 30),
                description="3.3 V six-channel video input buffer",
                mpn="SN74LVC541ADWR",
            ),
            Part(
                "C23",
                "100n",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "+3V3_ESP", "2": "GND"},
                sch_pos=(455, 250),
                pcb_pos=(29, 39),
                description="Video-input buffer decoupling on dedicated +3V3_ESP",
            ),
        ]
    )
    parts.extend(
        [
            Part(
                "R96",
                "1k",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "GPIO3", "2": "STATUS_RED_A"},
                sch_pos=(380, 80),
                pcb_pos=(138.0, 75.0),
                description="Red status LED series resistor",
                mpn="0402WGF1001TCE",
                lcsc="C11702",
            ),
            Part(
                "D23",
                "RED",
                "Device:LED",
                "LED_SMD:LED_0805_2012Metric",
                {"2": "STATUS_RED_A", "1": "GND"},
                sch_pos=(420, 80),
                pcb_pos=(141.0, 75.0),
                description="Red status LED on GPIO3, active high",
                mpn="NCD0805R1",
                lcsc="C84256",
            ),
            Part(
                "R97",
                "1k",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "GPIO4", "2": "STATUS_GREEN_A"},
                sch_pos=(460, 80),
                pcb_pos=(138.0, 79.0),
                description="Green status LED series resistor",
                mpn="0402WGF1001TCE",
                lcsc="C11702",
            ),
            Part(
                "D24",
                "GREEN",
                "Device:LED",
                "LED_SMD:LED_0805_2012Metric",
                {"2": "STATUS_GREEN_A", "1": "GND"},
                sch_pos=(500, 80),
                pcb_pos=(141.0, 79.0),
                description="Green status LED on GPIO4, active high",
                mpn="KT-0805G",
                lcsc="C2297",
            ),
        ]
    )
    for index, position in enumerate(
        ((10, 10), (150, 10), (10, 90), (150, 90)), start=1
    ):
        parts.append(
            Part(
                f"MH{index}",
                "MountingHole_3.2mm_M3",
                "Mechanical:MountingHole",
                "MountingHole:MountingHole_3.2mm_M3",
                {},
                sch_pos=(1080, 720 + index * 25),
                pcb_pos=position,
                description="M3 mounting hole",
            )
        )

    # HSTX source resistor networks. The physical P/N order is intentionally
    # reversed to keep the receiver interface monotonic; firmware compensates.
    parts.extend(
        [
            Part(
                "RN6",
                "4x330",
                "Device:R_Pack04",
                "Resistor_SMD:R_Array_Convex_4x0603",
                {
                    "1": "GPIO19",
                    "2": "GPIO18",
                    "3": "GPIO17",
                    "4": "GPIO16",
                    "5": "HSTX_D2_N",
                    "6": "HSTX_D2_P",
                    "7": "HSTX_CLK_N",
                    "8": "HSTX_CLK_P",
                },
                sch_pos=(500, 330),
                pcb_pos=(61.011, 69.266),
                rotation=270,
                dnp=True,
                description="HSTX D2 and clock series network",
                mpn="YC164-FR-07330RL",
                lcsc="C728888",
            ),
            Part(
                "RN7",
                "4x330",
                "Device:R_Pack04",
                "Resistor_SMD:R_Array_Convex_4x0603",
                {
                    "1": "GPIO15",
                    "2": "GPIO14",
                    "3": "GPIO13",
                    "4": "GPIO12",
                    "5": "HSTX_D0_N",
                    "6": "HSTX_D0_P",
                    "7": "HSTX_D1_N",
                    "8": "HSTX_D1_P",
                },
                sch_pos=(560, 330),
                pcb_pos=(65.964, 69.164),
                rotation=270,
                dnp=True,
                description="HSTX D0 and D1 series network",
                mpn="YC164-FR-07330RL",
                lcsc="C728888",
            ),
        ]
    )
    parts.append(
        Part(
            "J5",
            "LVDS 2x10",
            "Connector_Generic:Conn_02x10_Odd_Even",
            "Connector_PinHeader_2.00mm:PinHeader_2x10_P2.00mm_Vertical",
            {
                "1": "+3V3",
                "2": "+3V3",
                "3": "+3V3",
                "4": "GND",
                "5": "GND",
                "6": "GND",
                "7": "HSTX_D0_N",
                "8": "HSTX_D0_P",
                "9": "HSTX_D1_N",
                "10": "HSTX_D1_P",
                "11": "HSTX_D2_N",
                "12": "HSTX_D2_P",
                "13": "GND",
                "14": "GND",
                "15": "HSTX_CLK_N",
                "16": "HSTX_CLK_P",
                "17": "",
                "18": "",
                "19": "",
                "20": "",
            },
            sch_pos=(650, 350),
            pcb_pos=(130, 30),
            dnp=True,
            description="Optional native HSTX LVDS output, 2x10 2 mm",
        )
    )

    # The direct-RGB bus is a dedicated point-to-point channel. As in the
    # Waveshare RP2350-Touch-LCD-7 reference, the GPIOs drive the panel nets
    # directly; there are no series resistor networks between U1 and J4.

    panel_pins = {
        "1": "LCD_LED_P",
        "2": "LCD_LED_P",
        "3": "LED_FB",
        "4": "LED_FB",
        "5": "GND",
        "6": "LCD_VCOM",
        "7": "+3V3",
        "8": "LCD_MODE",
        "9": "LCD_DE",
        "10": "LCD_VS",
        "11": "LCD_HS",
        "12": "LCD_B7",
        "13": "LCD_B6",
        "14": "LCD_B5",
        "15": "LCD_B4",
        "16": "LCD_B3",
        "17": "GND",
        "18": "GND",
        "19": "GND",
        "20": "LCD_G7",
        "21": "LCD_G6",
        "22": "LCD_G5",
        "23": "LCD_G4",
        "24": "LCD_G3",
        "25": "LCD_G2",
        "26": "GND",
        "27": "GND",
        "28": "LCD_R7",
        "29": "LCD_R6",
        "30": "LCD_R5",
        "31": "LCD_R4",
        "32": "LCD_R3",
        "33": "GND",
        "34": "GND",
        "35": "GND",
        "36": "GND",
        "37": "LCD_DCLK",
        "38": "GND",
        "39": "LCD_LR",
        "40": "LCD_UD",
        "41": "LCD_VGH",
        "42": "LCD_VGL",
        "43": "LCD_AVDD",
        "44": "LCD_RESET",
        "45": "",
        "46": "LCD_VCOM",
        "47": "+3V3",
        "48": "GND",
        "49": "",
        "50": "",
    }
    parts.append(
        Part(
            "J4",
            "FPC-05FB-50PH20",
            "Connector_Generic:Conn_01x50",
            "C2856838:FPC-SMD_50P-P0.50_FPC-05FB-50PH20",
            panel_pins,
            sch_pos=(420, 650),
            pcb_pos=(46, 86),
            description="JLCPCB C2856838 50-pin RGB FPC connector",
            mpn="FPC-05FB-50PH20",
            lcsc="C2856838",
        )
    )
    parts.extend(
        [
            Part(
                "R89",
                "0R",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "LCD_LR", "2": "GND"},
                sch_pos=(760, 610),
                pcb_pos=(63, 82),
                description="Panel L/R fixed low, standard horizontal scan",
            ),
            Part(
                "R90",
                "0R",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "LCD_UD", "2": "GND"},
                sch_pos=(800, 610),
                pcb_pos=(67, 82),
                description="Panel U/D fixed low, standard vertical scan",
            ),
            Part(
                "R94",
                "0R",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "LCD_LR", "2": "+3V3"},
                sch_pos=(840, 610),
                pcb_pos=(54.0, 65.0),
                dnp=True,
                description="Optional L/R high strap; fit instead of R89",
            ),
            Part(
                "R95",
                "0R",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "LCD_UD", "2": "+3V3"},
                sch_pos=(880, 610),
                pcb_pos=(54.0, 66.397),
                dnp=True,
                description="Optional U/D high strap; fit instead of R90",
            ),
            Part(
                "R42",
                "10k",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "+3V3", "2": "LCD_RESET"},
                sch_pos=(790, 650),
                pcb_pos=(59, 82),
                description="Panel reset pull-up",
            ),
            Part(
                "R88",
                "10k",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "+3V3", "2": "LCD_MODE"},
                sch_pos=(830, 650),
                pcb_pos=(55, 62),
                description="LCD MODE pull-up, selects DE mode",
            ),
            Part(
                "C47",
                "100n",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "LCD_RESET", "2": "GND"},
                sch_pos=(810, 650),
                pcb_pos=(60, 85),
                description="Panel reset RC delay",
            ),
        ]
    )
    # Wireless bridge and ESP headers.
    parts.extend(
        [
            Part(
                "J2",
                "IDC26 DB25 RS232",
                "Connector_Generic:Conn_02x13_Odd_Even",
                "Connector_IDC:IDC-Header_2x13_P2.54mm_Vertical",
                {
                    "1": "",
                    "2": "RS232_TXD",
                    "3": "RS232_RXD",
                    "4": "RS232_RTS",
                    "5": "RS232_CTS",
                    "6": "",
                    "7": "GND",
                    "8": "",
                    "9": "",
                    "10": "",
                    "11": "",
                    "12": "",
                    "13": "",
                    "14": "",
                    "15": "",
                    "16": "",
                    "17": "",
                    "18": "",
                    "19": "",
                    "20": "",
                    "21": "",
                    "22": "",
                    "23": "",
                    "24": "",
                    "25": "",
                    "26": "",
                },
                sch_pos=(70, 540),
                pcb_pos=(8, 58),
                rotation=90,
                description="IDC26 to DB25 ribbon; straight 1-26 mapping assumed",
            ),
            Part(
                "U5",
                "MAX3232ESE",
                "Interface_UART:MAX3232",
                "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
                {
                    "1": "MAX_C1P",
                    "2": "MAX_VPLUS",
                    "3": "MAX_C1N",
                    "4": "MAX_C2P",
                    "5": "MAX_C2N",
                    "6": "MAX_VMINUS",
                    "7": "RS232_RTS",
                    "8": "RS232_CTS",
                    "9": "ESP_CTS",
                    "10": "ESP_RTS",
                    "11": "ESP_TXD",
                    "12": "ESP_RXD",
                    "13": "RS232_RXD",
                    "14": "RS232_TXD",
                    "15": "GND",
                    "16": "+3V3_ESP",
                },
                sch_pos=(260, 560),
                pcb_pos=(28, 60),
                description="3.3 V RS232 transceiver for isolated wireless subsystem",
                mpn="MAX3232ESE+",
            ),
        ]
    )
    for index, (ref, value, net_a, net_b) in enumerate(
        [
            ("C25", "1u", "MAX_C1P", "MAX_C1N"),
            ("C26", "1u", "MAX_C2P", "MAX_C2N"),
            ("C27", "1u", "MAX_VPLUS", "GND"),
            ("C28", "1u", "MAX_VMINUS", "GND"),
        ],
        start=0,
    ):
        parts.append(
            Part(
                ref,
                value,
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": net_a, "2": net_b},
                sch_pos=(300 + index * 25, 650),
                pcb_pos=(30 + index * 4, 66),
                description="MAX3232 charge-pump capacitor",
            )
        )
    parts.append(
        Part(
            "C29",
            "100n",
            "Device:C",
            "Capacitor_SMD:C_1206_3216Metric",
            {"1": "+3V3", "2": "GND"},
            sch_pos=(400, 650),
            pcb_pos=(42, 66),
            description="MAX3232 decoupling",
        )
    )

    esp_pins = {
        "1": "+3V3_ESP",
        "2": "GND",
        "3": "ESP_CTS",
        "4": "ESP_RTS",
        "5": "ESP_RXD",
        "6": "ESP_TXD",
        "7": "ESP_CHPD",
        "8": "ESP_RST",
    }
    parts.append(
        Part(
            "J3",
            "ESP-01 / ESP-01S",
            "Connector_Generic:Conn_02x04_Odd_Even",
            "Connector_PinHeader_2.54mm:PinHeader_2x04_P2.54mm_Vertical",
            esp_pins,
            sch_pos=(100, 470),
            pcb_pos=(43, 10),
            description="ESP-01 / ESP-01S socket",
        )
    )
    parts.extend(
        [
            Part(
                "U6",
                "AMS1117-3.3",
                "Regulator_Linear:AMS1117-3.3",
                "Package_TO_SOT_SMD:SOT-223-3_TabPin2",
                {
                    "1": "GND",
                    "2": "+3V3_ESP",
                    "3": "+5V",
                },
                sch_pos=(260, 740),
                pcb_pos=(195.0, 30.0),
                description="Dedicated 1 A AMS1117-3.3 regulator for the ESP-01",
                mpn="AMS1117-3.3",
            ),
            Part(
                "C54",
                "10u",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "+5V", "2": "GND"},
                sch_pos=(300, 740),
                pcb_pos=(204.0, 30.0),
                description="AMS1117 ESP-regulator input bypass",
            ),
            Part(
                "C56",
                "22u",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "+5V", "2": "GND"},
                sch_pos=(340, 740),
                pcb_pos=(124.5, 38.0),
                description="AMS1117 additional input bulk capacitor",
            ),
            Part(
                "JP6",
                "ESP BOOT",
                "Connector_Generic:Conn_01x02",
                "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm",
                {"1": "ESP_RTS", "2": "GND"},
                sch_pos=(370, 740),
                pcb_pos=(50, 21),
                description="Optional ESP boot strap",
            ),
            Part(
                "JP8",
                "GPIO46 GND",
                "Connector_Generic:Conn_01x02",
                "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm",
                {"1": "GPIO46_ADC6", "2": "GND"},
                sch_pos=(530, 740),
                pcb_pos=(140.0, 75.0),
                description="Open solder jumper from GPIO46 to GND",
            ),
            Part(
                "JP7",
                "GPIO47 GND",
                "Connector_Generic:Conn_01x02",
                "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm",
                {"1": "GPIO47_ADC7", "2": "GND"},
                sch_pos=(570, 740),
                pcb_pos=(140.0, 80.0),
                description="Open solder jumper from GPIO47 to GND",
            ),
            Part(
                "C30",
                "100u",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "+3V3_ESP", "2": "GND"},
                sch_pos=(410, 740),
                pcb_pos=(45, 21),
                description="ESP peak-current bulk capacitor",
            ),
            Part(
                "C31",
                "100n",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "+3V3_ESP", "2": "GND"},
                sch_pos=(450, 740),
                pcb_pos=(55, 20),
                description="ESP local decoupling",
            ),
        ]
    )

    # Independent TFT analogue bias. AP3012 generates fixed AVDD using the
    # Waveshare 33k/4.7k feedback divider; its switching node drives the
    # VGH/VGL charge pumps. VCOM follows the Waveshare unbuffered adjustable
    # divider. Each
    # charge-pump rail has one zener footprint; another panel changes that
    # rail's BOM value instead of adding parallel voltage-option footprints.
    parts.extend(
        [
            Part(
                "U8",
                "AP3012KTR-G1",
                "Regulator_Switching:AP3012",
                "Package_TO_SOT_SMD:SOT-23-5",
                {
                    "1": "TFT_AVDD_SW",
                    "2": "GND",
                    "3": "LCD_AVDD_FB",
                    "4": "TFT_BIAS_EN",
                    "5": "+5V",
                },
                sch_pos=(930, 150),
                pcb_pos=(188.265, 46.167),
                description="TFT AVDD 1.5 MHz boost, enabled from the 5 V rail",
                mpn="AP3012KTR-G1",
                lcsc="C102618",
            ),
        ]
    )
    # Panel bias passives. D14/D19 are BAT54S series pairs matching the
    # Waveshare VGH/VGL charge pumps; D6 remains the AVDD boost rectifier.
    # D14-D23, R80-R86 and TP1-TP6 are new references.
    panel_bias_parts = [
        ("L3", "22u", "Device:L", "Inductor_SMD:L_1210_3225Metric", {"1": "+5V", "2": "TFT_AVDD_SW"}, (195.265, 28.167)),
        ("D6", "B5819W", "Device:D_Schottky", "Diode_SMD:D_SOD-123", {"2": "TFT_AVDD_SW", "1": "LCD_AVDD"}, (188.265, 27.167)),
        ("C32", "10u", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "+5V", "2": "GND"}, (188.265, 56.167)),
        ("C33", "1u", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "+5V", "2": "GND"}, (193.265, 53.167)),
        ("C53", "100n", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "+5V", "2": "GND"}, (196.265, 53.167)),
        ("R47", "36k", "Device:R", "Resistor_SMD:R_0402_1005Metric", {"1": "LCD_AVDD", "2": "LCD_AVDD_FB"}, (206.265, 39.167)),
        ("R86", "4.7k", "Device:R", "Resistor_SMD:R_0402_1005Metric", {"1": "LCD_AVDD_FB", "2": "GND"}, (201.265, 56.167)),
        ("C37", "22u", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "LCD_AVDD", "2": "GND"}, (181.265, 45.167)),
        ("C34", "100n", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "LCD_AVDD", "2": "GND"}, (181.265, 28.167)),
        ("C38", "100n", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "TFT_AVDD_SW", "2": "LCD_VGH_PUMP"}, (183.265, 23.167)),
        ("D14", "BAT54S", "Device:D_Schottky_Dual_Series_AKC", "Package_TO_SOT_SMD:SOT-23", {"1": "LCD_AVDD", "3": "LCD_VGH_PUMP", "2": "LCD_VGH_RAW"}, (188.265, 33.167)),
        ("C41", "1u", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "LCD_VGH_RAW", "2": "GND"}, (200.265, 30.167)),
        ("C43", "100n", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "LCD_VGH", "2": "GND"}, (90.0, 39.218)),
        ("R80", "1k", "Device:R", "Resistor_SMD:R_0402_1005Metric", {"1": "LCD_VGH_RAW", "2": "LCD_VGH"}, (199.265, 48.167)),
        ("D16", "BZT52C20", "Device:D_Zener", "Diode_SMD:D_SOD-123", {"1": "LCD_VGH", "2": "GND"}, (182.265, 50.167)),
        ("R83", "100k", "Device:R", "Resistor_SMD:R_0402_1005Metric", {"1": "LCD_VGH", "2": "GND"}, (206.265, 53.167)),
        ("C39", "100n", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "TFT_AVDD_SW", "2": "LCD_VGL_PUMP"}, (193.265, 23.167)),
        ("D19", "BAT54S", "Device:D_Schottky_Dual_Series_AKC", "Package_TO_SOT_SMD:SOT-23", {"1": "LCD_VGL_RAW", "3": "LCD_VGL_PUMP", "2": "GND"}, (194.265, 33.167)),
        ("C40", "1u", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "LCD_VGL_RAW", "2": "GND"}, (188.265, 52.167)),
        ("C42", "100n", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "LCD_VGL", "2": "GND"}, (90.0, 33.325)),
        ("R81", "1k", "Device:R", "Resistor_SMD:R_0402_1005Metric", {"1": "LCD_VGL_RAW", "2": "LCD_VGL"}, (194.265, 56.167)),
        ("D21", "BZT52C5V6", "Device:D_Zener", "Diode_SMD:D_SOD-123", {"2": "LCD_VGL", "1": "GND"}, (188.265, 59.167)),
        ("D22", "BZT52C16", "Device:D_Zener", "Diode_SMD:D_SOD-123", {}, (76.5, 65.5)),
        ("R84", "100k", "Device:R", "Resistor_SMD:R_0402_1005Metric", {"1": "LCD_VGL", "2": "GND"}, (174.265, 55.167)),
        ("R82", "10k", "Device:R", "Resistor_SMD:R_0402_1005Metric", {"1": "LCD_AVDD", "2": "LCD_VCOM"}, (176.265, 28.167)),
        ("R85", "5.1k", "Device:R", "Resistor_SMD:R_0402_1005Metric", {"1": "LCD_VCOM", "2": "GND"}, (176.265, 32.167)),
        ("C44", "100n", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "LCD_AVDD", "2": "GND"}, (176.265, 36.167)),
        ("C45", "1u", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "LCD_VCOM", "2": "GND"}, (176.265, 48.167)),
        ("R87", "10k", "Device:R", "Resistor_SMD:R_0402_1005Metric", {"1": "+5V", "2": "TFT_BIAS_EN"}, (192.265, 45.167)),
        ("C51", "1u", "Device:C", "Capacitor_SMD:C_1206_3216Metric", {"1": "TFT_BIAS_EN", "2": "GND"}, (195.265, 45.167)),
    ]
    for index, (ref, value, lib_id, footprint, pins, board_pos) in enumerate(
        panel_bias_parts
    ):
        part = Part(
            ref,
            value,
            lib_id,
            footprint,
            pins,
            sch_pos=(900 + (index % 8) * 28, 420 + (index // 8) * 36),
            pcb_pos=board_pos,
            description="Independent TFT analogue bias component",
        )
        if ref == "D6":
            part.mpn = "B5819W SL"
            part.lcsc = "C8598"
        elif ref in {"R82", "R85"}:
            mpn_lcsc = {
                "R82": ("0402WGF1002TCE", "C25744"),
                "R85": ("0402WGF5101TCE", "C25905"),
            }
            part.mpn, part.lcsc = mpn_lcsc[ref]
            part.description = "Fixed low-impedance VCOM divider resistor"
        elif ref in {"D14", "D19"}:
            part.mpn = "BAT54S"
            part.lcsc = "C19726"
        elif ref == "D16":
            part.mpn, part.lcsc = "BZT52C20", "C2107"
        elif ref == "D21":
            part.mpn, part.lcsc = "BZT52C5V6", "C2119"
        elif ref == "D22":
            part.dnp = True
            part.mpn, part.lcsc = "BZT52C16", "C2105"
            part.description = "Unconnected spare 16 V VGH zener option; DNP"
        parts.append(part)

    for index, (ref, value, net) in enumerate(
        [
            ("TP1", "AVDD", "LCD_AVDD"),
            ("TP2", "VGH", "LCD_VGH"),
            ("TP3", "VGL", "LCD_VGL"),
            ("TP4", "VCOM", "LCD_VCOM"),
            ("TP5", "DVDD_3V3", "+3V3"),
            ("TP6", "+5V", "+5V"),
            ("TP7", "VLED+", "LCD_LED_P"),
            ("TP8", "LED_FB", "LED_FB"),
        ]
    ):
        parts.append(
            Part(
                ref,
                value,
                "Connector:TestPoint",
                "TestPoint:TestPoint_Pad_D1.5mm",
                {"1": net},
                sch_pos=(900 + index * 30, 500),
                pcb_pos=(160.0 + index * 5.0, 64.0),
                description=f"Labelled TFT bias test pad: {value}",
            )
        )

    # AP3032 constant-current backlight boost, following the Waveshare
    # RP2350-Touch-LCD-7 reference topology.
    parts.extend(
        [
            Part(
                "U10",
                "AP3032KTR-G1",
                "PiRaster:AP3032KTR-G1",
                "Package_TO_SOT_SMD:SOT-23-6",
                {
                    "1": "LED_BOOST_SW",
                    "2": "GND",
                    "3": "LED_FB_IC",
                    "4": "BL_EN",
                    "5": "LCD_LED_P",
                    "6": "+5V",
                },
                sch_pos=(600, 700),
                pcb_pos=(125, 63),
                description="AP3032 constant-current LED backlight boost",
                mpn="AP3032KTR-G1",
                lcsc="C264086",
            ),
            Part(
                "L6",
                "10u",
                "Device:L",
                "Inductor_SMD:L_1210_3225Metric",
                {"1": "+5V", "2": "LED_BOOST_SW"},
                sch_pos=(500, 700),
                pcb_pos=(120, 65),
                description="AP3032 boost inductor, >=1.3 A",
            ),
            Part(
                "D9",
                "B5819W",
                "Device:D_Schottky",
                "Diode_SMD:D_SOD-123",
                {"2": "LED_BOOST_SW", "1": "LCD_LED_P"},
                sch_pos=(530, 700),
                pcb_pos=(124, 68),
                description="AP3032 boost rectifier",
                mpn="B5819W SL",
                lcsc="C8598",
            ),
            Part(
                "C46",
                "10u",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "+5V", "2": "GND"},
                sch_pos=(560, 700),
                pcb_pos=(128, 68),
                description="AP3032 input bulk capacitor",
            ),
            Part(
                "C47",
                "1u",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "LCD_LED_P", "2": "GND"},
                sch_pos=(620, 730),
                pcb_pos=(128, 62),
                description="AP3032 output capacitor",
            ),
            Part(
                "C52",
                "100n",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "LCD_LED_P", "2": "GND"},
                sch_pos=(650, 730),
                pcb_pos=(130, 62),
                description="AP3032 output high-frequency bypass",
            ),
        ]
    )
    # Avoid duplicate C47 from panel reset: use C48 for reset instead.
    for part in parts:
        if part.ref == "R42":
            pass
    for part in parts:
        if part.ref == "C47" and part.description.startswith("Panel reset"):
            part.ref = "C48"
    parts.extend(
        [
            Part(
                "R57",
                "1.1",
                "Device:R",
                "Resistor_SMD:R_0805_2012Metric",
                {"1": "LED_FB", "2": "GND"},
                sch_pos=(500, 760),
                pcb_pos=(132, 69),
                description="LED current setting, 182 mA default",
            ),
            Part(
                "R58",
                "1.2",
                "Device:R",
                "Resistor_SMD:R_0805_2012Metric",
                {"1": "LED_FB", "2": "GND"},
                sch_pos=(530, 760),
                pcb_pos=(134, 69),
                dnp=True,
                description="LED current setting, 167 mA; alternative",
            ),
            Part(
                "R93",
                "5.1k",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "LED_FB", "2": "LED_FB_IC"},
                sch_pos=(560, 760),
                pcb_pos=(95.0, 75.8),
                description="AP3032 feedback input series filter",
            ),
            Part(
                "R61",
                "10k",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "+5V", "2": "BL_EN"},
                sch_pos=(620, 760),
                pcb_pos=(120, 60),
                description="Backlight enable pull-up; AP3032 enabled by default",
            ),
            Part(
                "C55",
                "100n",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "+5V", "2": "GND"},
                sch_pos=(650, 760),
                pcb_pos=(95.3, 74.0),
                description="AP3032 local 5 V input bypass",
            ),
            Part(
                "J6",
                "LED BACKLIGHT",
                "Connector_Generic:Conn_01x02",
                "C485339:CONN-SMD_SM02B-BHSS-1-TB",
                {"1": "LCD_LED_P", "2": "LED_FB"},
                sch_pos=(680, 760),
                pcb_pos=(120.8364, 81.8703),
                rotation=90,
                description="JST SM02B-BHSS external LED backlight connector",
                mpn="SM02B-BHSS-1-TB",
                lcsc="C485339",
            ),
        ]
    )

    # Main input power and ESP rail.
    parts.extend(
        [
            Part(
                "D1",
                "SS34",
                "Device:D_Schottky",
                "Diode_SMD:D_SMA",
                {"2": "+5V_IN_MAIN", "1": "+5V_RAW"},
                sch_pos=(80, 760),
                pcb_pos=(16, 23),
                description="Main input ORing diode",
            ),
            Part(
                "F1",
                "2A",
                "Device:Polyfuse",
                "Fuse:Fuse_1206_3216Metric",
                {"1": "+5V_RAW", "2": "+5V"},
                sch_pos=(140, 760),
                pcb_pos=(22, 22),
                description="Board input resettable fuse",
            ),
            Part(
                "D3",
                "SMBJ5.0A",
                "Device:D_TVS",
                "Diode_SMD:D_SMB",
                {"1": "GND", "2": "+5V"},
                sch_pos=(170, 760),
                pcb_pos=(24, 25),
                description="5 V input transient clamp",
            ),
            Part(
                "C49",
                "100u",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "+5V", "2": "GND"},
                sch_pos=(200, 760),
                pcb_pos=(25, 17),
                description="5 V bulk capacitor",
            ),
            Part(
                "C50",
                "22u",
                "Device:C",
                "Capacitor_SMD:C_1206_3216Metric",
                {"1": "+3V3", "2": "GND"},
                sch_pos=(230, 760),
                pcb_pos=(38, 20),
                description="3.3 V bulk capacitor",
            ),
        ]
    )

    # Core connector mappings use footprints/pin names that are convenient in
    # KiCad's standard symbol library while matching the reference circuit.
    j7 = next(part for part in parts if part.ref == "J7")
    j7.pins = {
        "A1": "GND",
        "A4": "+5V",
        "A5": "USB_CC1",
        "A6": "USB_D+",
        "A7": "USB_D-",
        "A9": "+5V",
        "A12": "GND",
        "B1": "GND",
        "B4": "+5V",
        "B5": "USB_CC2",
        "B6": "USB_D+",
        "B7": "USB_D-",
        "B9": "+5V",
        "B12": "GND",
        "SH": "GND",
    }
    parts.extend(
        [
            Part(
                "R17",
                "5.1k",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "USB_CC1", "2": "GND"},
                sch_pos=(330, 80),
                pcb_pos=(74, 9),
                description="USB-C CC1 5.1 kohm sink pull-down",
            ),
            Part(
                "R18",
                "5.1k",
                "Device:R",
                "Resistor_SMD:R_0402_1005Metric",
                {"1": "USB_CC2", "2": "GND"},
                sch_pos=(360, 80),
                pcb_pos=(80, 9),
                description="USB-C CC2 5.1 kohm sink pull-down",
            ),
        ]
    )
    next(part for part in parts if part.ref == "SW1").pins = {
        "1": "GND",
        "2": "USB_BOOT_N",
    }
    next(part for part in parts if part.ref == "SW2").pins = {
        "1": "Net-(R4-Pad1)",
        "2": "RUN",
    }
    for reference in ("SW1", "SW2"):
        part = next(part for part in parts if part.ref == reference)
        part.mpn = "TS-1088-AR02016"
        part.lcsc = "C720477"
    l1 = next(part for part in parts if part.ref == "L1")
    l1.mpn = "CKCS201610-3.3uH/M"
    l1.lcsc = "C5120855"
    l3 = next(part for part in parts if part.ref == "L3")
    l3.mpn = "LQH32PN220MN0L"
    l3.lcsc = "C113081"
    l6 = next(part for part in parts if part.ref == "L6")
    l6.mpn = "TFM322512ALVA100MTAA"
    l6.lcsc = "C1882517"
    for reference in ("C30", "C49"):
        capacitor = next(part for part in parts if part.ref == reference)
        capacitor.mpn = "GRM31CR61A107MEA8L"
        capacitor.lcsc = "C883598"
    direct_gpio_map = {
        "GPIO20": "LCD_DCLK",
        "GPIO21": "LCD_R3",
        "GPIO22": "LCD_R4",
        "GPIO23": "LCD_R5",
        "GPIO24": "LCD_R6",
        "GPIO25": "LCD_R7",
        "GPIO26": "LCD_G2",
        "GPIO27": "LCD_G3",
        "GPIO28": "LCD_G4",
        "GPIO29": "LCD_G5",
        "GPIO30": "LCD_G6",
        "GPIO31": "LCD_G7",
        "GPIO32": "LCD_B3",
        "GPIO33": "LCD_B4",
        "GPIO34": "LCD_B5",
        "GPIO35": "LCD_B6",
        "GPIO36": "LCD_B7",
        "GPIO37": "LCD_HS",
        "GPIO38": "LCD_VS",
        "GPIO39": "LCD_DE",
    }
    u1 = next(part for part in parts if part.ref == "U1")
    u1.pins.pop("33", None)
    u1.pins.pop("34", None)
    for pin, net in list(u1.pins.items()):
        if net in {"GPIO43", "GPIO44", "GPIO45"}:
            u1.pins.pop(pin)
    for pin, net in list(u1.pins.items()):
        if net in direct_gpio_map:
            u1.pins[pin] = direct_gpio_map[net]
    u2 = next(part for part in parts if part.ref == "U2")
    u2.pins.pop("4", None)

    # Use verified JLC Basic packages for the two highest-volume capacitor
    # values; larger bulk capacitors remain on the common 1206 land pattern.
    for part in parts:
        if (
            part.ref.startswith("C")
            and part.ref[1:].isdigit()
        ):
            if (
                part.value in {"15p", "100n", "4.7u"}
                or part.ref in {"C45", "C51"}
            ):
                part.footprint = "Capacitor_SMD:C_0402_1005Metric"
            elif part.value == "1u":
                part.footprint = "Capacitor_SMD:C_0805_2012Metric"
            if part.value == "4.7u":
                part.mpn = "CL05A475MP5NRNC"
                part.lcsc = "C23733"
            elif part.ref in {"C45", "C51"}:
                part.mpn = "CL05A105KA5NQNC"
                part.lcsc = "C52923"

    # Remove empty pin entries; they are intentional no-connects.
    for part in parts:
        part.pins = {pin: net for pin, net in part.pins.items() if net}
        if not part.board_pins:
            part.board_pins = dict(part.pins)

    # Board-only aliases for multi-pad footprints.
    for part in parts:
        if part.ref == "U1":
            part.board_pins.setdefault("81", "GND")
    return parts


def add_schematic(parts: list[Part]) -> None:
    SCHEMATIC_UUIDS.clear()
    configure_symbol_cache()
    sch = ksa.create_schematic("PiRaster2350 Plan C")
    sch._data["paper"] = "A0"
    sch._data["title_block"] = {
        "title": "PiRaster2350 Plan C",
        "date": "2026-11-30",
        "rev": "PLAN-C",
        "company": "PiRaster",
        "comment": {
            1: "RP2354B A4; official RP2350B Minimal base",
            2: "Direct RGB565 plus optional native HSTX LVDS backend",
            3: "AP3012 TFT bias and independent AP3032 LED backlight",
            4: "Unrouted two-layer placement; route manually",
        },
    }
    for part in parts:
        try:
            component = sch.components.add(
                lib_id=part.lib_id,
                reference=part.ref,
                value=part.value,
                position=part.sch_pos,
                footprint=part.footprint,
            )
            if part.dnp:
                component._data.dnp = True
                component.in_bom = False
            if part.description:
                component.add_property("Description", part.description)
            if part.mpn:
                component.add_property("MPN", part.mpn)
            if part.lcsc:
                component.add_property("LCSC", part.lcsc)
            SCHEMATIC_UUIDS[part.ref] = component.uuid
        except Exception as exc:
            raise RuntimeError(f"Failed to add schematic component {part.ref}: {exc}") from exc

    # Add readable block headings.
    headings = [
        ("RP2354B CORE / USB / CRYSTAL", (25, 15)),
        ("VIDEO INPUT BUFFER", (405, 75)),
        ("DIRECT RGB565 / OPTIONAL NATIVE HSTX LVDS", (500, 300)),
        ("RGB50 PANEL CONNECTOR AND STRAPS", (420, 600)),
        ("WIRELESS RS232 / ESP-01", (60, 500)),
        ("TFT BIAS / BACKLIGHT / INPUT POWER", (880, 390)),
    ]
    for text, position in headings:
        sch.add_text(text=text, position=position, size=3.0)

    flag_nets = ["GND", "+5V", "+1V1", "TFT_VIN", "VREG_AVDD", "LCD_AVDD"]
    flags: list[tuple[str, str]] = []
    for index, net_name in enumerate(flag_nets, start=1):
        reference = f"#FLG{index:02d}"
        sch.components.add(
            lib_id="power:PWR_FLAG",
            reference=reference,
            value="PWR_FLAG",
            position=(1100, 120 + index * 30),
        )
        flags.append((net_name, reference))

    # Connect every named net with labels attached directly to the transformed
    # pin endpoints. The public component pin helper is unreliable in
    # kicad-sch-api 0.5.6, while the wire manager helper is correct.
    nets: dict[str, list[tuple[str, str]]] = {}
    references = {part.ref for part in parts}
    for part in parts:
        for pin, net in part.pins.items():
            nets.setdefault(net, []).append((part.ref, pin))
    for net_name, reference in flags:
        nets.setdefault(net_name, []).append((reference, "1"))
    if os.environ.get("PIRASTER_NO_WIRES") != "1":
        for net_name in sorted(nets):
            for reference, pin in nets[net_name]:
                position = sch._wire_manager.get_component_pin_position(reference, pin)
                if position is not None:
                    sch.add_label(net_name, position=(position.x, position.y))
    for pin in ("33", "34"):
        position = sch._wire_manager.get_component_pin_position("U1", pin)
        if position is not None:
            sch.no_connects.add((position.x, position.y))
    sch.save(SCHEMATIC)


def custom_footprint(board, kind: str):
    footprint = pcbnew.FOOTPRINT(board)
    footprint.SetLayer(pcbnew.F_Cu)
    footprint.SetAttributes(pcbnew.FP_SMD)
    if kind == "bhs":
        footprint.SetFPID(pcbnew.LIB_ID("PiRaster", "SM02B-BHSS-1-TB"))
        pads = [(-1.75, 0.0, "1"), (1.75, 0.0, "2")]
        size = (2.2, 1.1)
    elif kind == "df14":
        footprint.SetFPID(pcbnew.LIB_ID("PiRaster", "DF14-20P-1.25H"))
        pads = [((index - 9.5) * 1.25, 0.0, str(index + 1)) for index in range(20)]
        size = (0.7, 1.8)
    else:
        raise ValueError(kind)
    for x, y, number in pads:
        pad = pcbnew.PAD(footprint)
        pad.SetNumber(number)
        pad.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT)
        pad.SetSize(pcbnew.VECTOR2I_MM(*size))
        pad.SetFPRelativePosition(pcbnew.VECTOR2I_MM(x, y))
        pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        layer_set = pcbnew.LSET()
        layer_set.AddLayer(pcbnew.F_Cu)
        layer_set.AddLayer(pcbnew.F_Paste)
        layer_set.AddLayer(pcbnew.F_Mask)
        pad.SetLayerSet(layer_set)
        footprint.Add(pad)
    return footprint


def load_footprint(board, reference: str):
    if reference == "PiRaster:SM02B-BHSS-1-TB":
        return custom_footprint(board, "bhs")
    if reference == "PiRaster:DF14-20P-1.25H":
        return custom_footprint(board, "df14")
    library, name = reference.split(":", 1)
    path = KICAD_FOOTPRINTS / f"{library}.pretty"
    footprint = pcbnew.FootprintLoad(str(path), name)
    if footprint is None:
        raise RuntimeError(f"Footprint not found: {reference}")
    footprint.SetFPID(pcbnew.LIB_ID(library, name))
    return footprint


def add_board(parts: list[Part]) -> None:
    reference = pcbnew.LoadBoard(str(REFERENCE_PCB))
    reference_u1 = next(
        footprint
        for footprint in reference.GetFootprints()
        if footprint.GetReference() == "U1"
    )
    official_u1 = pcbnew.Cast_to_FOOTPRINT(reference_u1.Duplicate(False))
    board = pcbnew.BOARD()
    board.Add(official_u1)
    board.SetCopperLayerCount(2)
    outline = pcbnew.PCB_SHAPE(board)
    outline.SetShape(pcbnew.SHAPE_T_RECT)
    outline.SetStart(pcbnew.VECTOR2I_MM(5, 5))
    outline.SetEnd(pcbnew.VECTOR2I_MM(155, 95))
    outline.SetLayer(pcbnew.Edge_Cuts)
    outline.SetWidth(pcbnew.FromMM(0.1))
    board.Add(outline)

    existing = {footprint.GetReference(): footprint for footprint in board.GetFootprints()}
    net_cache = {}
    for part in parts:
        footprint = existing.get(part.ref)
        if footprint is None:
            footprint = load_footprint(board, part.footprint)
            footprint.SetReference(part.ref)
            board.Add(footprint)
        footprint.SetValue(part.value)
        if part.ref in SCHEMATIC_UUIDS:
            footprint.SetPath(
                pcbnew.KIID_PATH(f"/{SCHEMATIC_UUIDS[part.ref]}")
            )
        footprint.SetPosition(pcbnew.VECTOR2I_MM(70, 45))
        footprint.SetOrientationDegrees(0)
        attrs = footprint.GetAttributes()
        attrs &= ~pcbnew.FP_THROUGH_HOLE
        attrs |= pcbnew.FP_SMD
        if part.dnp:
            attrs |= pcbnew.FP_DNP | pcbnew.FP_EXCLUDE_FROM_BOM
        else:
            attrs &= ~(pcbnew.FP_DNP | pcbnew.FP_EXCLUDE_FROM_BOM)
        footprint.SetAttributes(attrs)

        for pad in footprint.Pads():
            number = pad.GetNumber()
            net_name = part.board_pins.get(number, "")
            if net_name:
                board_net_name = f"/{net_name}"
                net = net_cache.get(board_net_name)
                if net is None:
                    net = board.FindNet(board_net_name)
                    if net is None:
                        net = pcbnew.NETINFO_ITEM(board, board_net_name)
                        board.Add(net)
                    net_cache[board_net_name] = net
                pad.SetNet(net)
            else:
                pad.SetNetCode(0)

    footprints = {footprint.GetReference(): footprint for footprint in board.GetFootprints()}
    fixed_positions = {
        "J1": (12, 30, 90),
        "J2": (12, 62, 90),
        "J3": (45, 10, 0),
        "J7": (95, 10, 0),
        "J4": (50, 89, 0),
        "J5": (135, 70, 0),
        "MH1": (10, 10, 0),
        "MH2": (150, 10, 0),
        "MH3": (10, 90, 0),
        "MH4": (150, 90, 0),
    }
    for ref, (x, y, rotation) in fixed_positions.items():
        footprints[ref].SetPosition(pcbnew.VECTOR2I_MM(x, y))
        footprints[ref].SetOrientationDegrees(rotation)

    placed = list(fixed_positions)
    placement_groups = [
        (
            "power",
            ["U2", "C1", "C5", "C19", "D1", "D3", "F1", "C49", "C50"],
            (20, 16, 43, 25),
        ),
        (
            "video",
            ["U7", "C23"],
            (20, 26, 36, 44),
        ),
        (
            "core",
            [
                "U1",
                "U3",
                "X1",
                "L1",
                "SW1",
                "SW2",
                "C2",
                "C3",
                "C4",
                "C6",
                "C7",
                "C8",
                "C9",
                "C10",
                "C11",
                "C12",
                "C13",
                "C14",
                "C15",
                "C17",
                "C18",
                "C20",
                "C21",
                "R1",
                "R2",
                "R3",
                "R4",
                "R6",
                "R7",
                "R8",
                "R9",
                "R10",
                "R17",
                "R18",
            ],
            (38, 24, 80, 61),
        ),
        (
            "wireless",
            [
                "U5",
                "U6",
                "JP6",
                "JP7",
                "JP8",
                "C25",
                "C26",
                "C27",
                "C28",
                "C29",
                "C30",
                "C31",
                "C54",
                "C56",
            ],
            (20, 51, 44, 82),
        ),
        (
            "hstx",
            ["RN6", "RN7"],
            (82, 18, 103, 42),
        ),
        (
            "panel-control",
            [
                "R89",
                "R90",
                "R94",
                "R95",
                "R42",
                "R88",
                "C48",
            ],
            (57, 76, 94, 88),
        ),
        (
            "status-leds",
            ["R96", "D23", "R97", "D24"],
            (130, 72, 148, 84),
        ),
        (
            "panel-bias",
            [
                "U8",
                "L3",
                "D6",
                "D14",
                "D16",
                "D19",
                "D21",
                "D22",
                "R47",
                "R80",
                "R81",
                "R82",
                "R83",
                "R84",
                "R85",
                "R86",
                "R87",
                "C32",
                "C33",
                "C34",
                "C37",
                "C38",
                "C39",
                "C40",
                "C41",
                "C42",
                "C43",
                "C44",
                "C45",
                "C51",
                "C53",
                "TP1",
                "TP2",
                "TP3",
                "TP4",
                "TP5",
                "TP6",
                "TP7",
                "TP8",
            ],
            (145, 18, 250, 70),
        ),
        (
            "backlight",
            [
                "U10",
                "L6",
                "D9",
                "R57",
                "R58",
                "R93",
                "R61",
                "C55",
                "J6",
                "C52",
                "C46",
                "C47",
            ],
            (112, 54, 144, 84),
        ),
    ]

    occupied_rectangles: list[tuple[float, float, float, float]] = [
        (5.5, 5.5, 14.5, 14.5),
        (145.5, 5.5, 154.5, 14.5),
        (5.5, 85.5, 14.5, 94.5),
        (145.5, 85.5, 154.5, 94.5),
    ]

    def footprint_rect(footprint, gap: float = 0.55):
        box = footprint.GetBoundingBox(False, False)
        return (
            pcbnew.ToMM(box.GetLeft()) - gap,
            pcbnew.ToMM(box.GetTop()) - gap,
            pcbnew.ToMM(box.GetRight()) + gap,
            pcbnew.ToMM(box.GetBottom()) + gap,
        )

    def overlaps(a, b) -> bool:
        return not (
            a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]
        )

    for ref in placed:
        occupied_rectangles.append(footprint_rect(footprints[ref], 0.8))

    assigned = set(placed)
    for _, refs, region in placement_groups:
        group_refs = [ref for ref in refs if ref not in assigned and ref in footprints]
        def component_area(ref):
            rect = footprint_rect(footprints[ref], 0)
            return (rect[2] - rect[0]) * (rect[3] - rect[1])

        group_refs.sort(key=component_area, reverse=True)
        for ref in group_refs:
            footprint = footprints[ref]
            best = None
            for rotation in (0, 90):
                footprint.SetOrientationDegrees(rotation)
                for y in [region[1] + i * 1.0 for i in range(int(region[3] - region[1]) + 1)]:
                    for x in [region[0] + i * 1.0 for i in range(int(region[2] - region[0]) + 1)]:
                        footprint.SetPosition(pcbnew.VECTOR2I_MM(x, y))
                        rect = footprint_rect(footprint, 0.55)
                        if rect[0] < 7 or rect[1] < 7 or rect[2] > 153 or rect[3] > 93:
                            continue
                        if any(overlaps(rect, other) for other in occupied_rectangles):
                            continue
                        center_distance = abs(x - (region[0] + region[2]) / 2) + abs(
                            y - (region[1] + region[3]) / 2
                        )
                        score = center_distance + (2 if rotation else 0)
                        if best is None or score < best[0]:
                            best = (score, x, y, rotation, rect)
                if best is not None:
                    break
            if best is None:
                # Fall back to the full free area before reporting a placement
                # failure.
                for rotation in (0, 90):
                    footprint.SetOrientationDegrees(rotation)
                    for y in [10 + i * 1.0 for i in range(81)]:
                        for x in [10 + i * 1.0 for i in range(141)]:
                            footprint.SetPosition(pcbnew.VECTOR2I_MM(x, y))
                            rect = footprint_rect(footprint, 0.55)
                            if rect[0] < 7 or rect[1] < 7 or rect[2] > 153 or rect[3] > 93:
                                continue
                            if any(overlaps(rect, other) for other in occupied_rectangles):
                                continue
                            best = (0, x, y, rotation, rect)
                            break
                        if best:
                            break
                    if best:
                        break
            if best is None:
                raise RuntimeError(f"Could not place {ref} without overlap")
            _, x, y, rotation, rect = best
            footprint.SetPosition(pcbnew.VECTOR2I_MM(x, y))
            footprint.SetOrientationDegrees(rotation)
            occupied_rectangles.append(rect)
            assigned.add(ref)

    board.GetTitleBlock().SetTitle("PiRaster2350 Plan C")
    board.GetTitleBlock().SetDate("2026-11-30")
    board.GetTitleBlock().SetRevision("PLAN-C")
    board.GetTitleBlock().SetComment(0, "RP2354B A4, two-layer, all parts on top")
    board.GetTitleBlock().SetComment(1, "Unrouted placement; manual routing only")
    board.GetTitleBlock().SetComment(2, "Direct RGB565; optional native HSTX LVDS")
    settings = board.GetDesignSettings()
    settings.m_MinClearance = pcbnew.FromMM(0.15)
    settings.m_MinThroughDrill = pcbnew.FromMM(0.20)
    settings.m_SolderMaskMinWidth = pcbnew.FromMM(0.05)
    default_netclass = board.GetAllNetClasses()["Default"]
    default_netclass.SetClearance(pcbnew.FromMM(0.15))
    default_netclass.SetTrackWidth(pcbnew.FromMM(0.20))

    for footprint in board.GetFootprints():
        footprint.Reference().SetVisible(False)
        if footprint.GetReference().startswith("TP"):
            footprint.Value().SetVisible(True)
            footprint.Value().SetTextSize(pcbnew.VECTOR2I_MM(1.0, 1.0))
            footprint.Value().SetTextThickness(pcbnew.FromMM(0.15))
        else:
            footprint.Value().SetVisible(False)
    pcbnew.SaveBoard(str(PCB), board)


def write_project_metadata(parts: list[Part]) -> None:
    project_file = PROJECT / "PiRaster2350.kicad_pro"
    project_data = json.loads(REFERENCE_PROJECT.read_text(encoding="utf-8"))
    project_data["meta"]["filename"] = project_file.name
    project_data["schematic"]["top_level_sheets"] = [
        {
            "filename": SCHEMATIC.name,
            "name": "PiRaster2350",
            "uuid": "e5baf74a-3246-4e36-80f8-4ec3cb92cd45",
        }
    ]
    project_data["sheets"] = [
        ["e5baf74a-3246-4e36-80f8-4ec3cb92cd45", "PiRaster2350"]
    ]
    project_data["board"]["design_settings"]["defaults"]["board_outline_line_width"] = 0.1
    project_data["board"]["design_settings"]["defaults"]["copper_line_width"] = 0.2
    project_data["erc"]["rule_severities"]["pin_not_connected"] = "ignore"
    project_data["erc"]["rule_severities"]["isolated_pin_label"] = "ignore"
    project_file.write_text(
        json.dumps(project_data, indent=2) + "\n", encoding="utf-8"
    )

    write_bom(parts)
    write_resource_tables()


def write_bom(parts: list[Part]) -> None:
    with (PROJECT / "BOM-stage1.csv").open("w", encoding="utf-8", newline="") as handle:
        handle.write("Reference,Value,Footprint,MPN,LCSC,DNP,Description\n")
        for part in sorted(parts, key=lambda item: natural_key(item.ref)):
            handle.write(
                ",".join(
                    quote_csv(value)
                    for value in (
                        part.ref,
                        part.value,
                        part.footprint,
                        part.mpn,
                        part.lcsc,
                        "DNP" if part.dnp else "FIT",
                        part.description,
                    )
                )
                + "\n"
            )


def write_resource_tables() -> None:
    shutil.copytree(
        ROOT / "lib" / "sanitized",
        PROJECT / "lib" / "sanitized",
        dirs_exist_ok=True,
    )
    board = pcbnew.LoadBoard(str(PCB))
    footprint_writer = pcbnew.PCB_IO_KICAD_SEXPR()
    libraries = {
        "PiRaster": PROJECT / "lib" / "PiRaster.pretty",
        "RPI_COMPILED": PROJECT / "lib" / "RPI_COMPILED.pretty",
        "C2856838": PROJECT / "lib" / "C2856838.pretty",
    }
    for directory in libraries.values():
        directory.mkdir(parents=True, exist_ok=True)
    (PROJECT / "fp-lib-table").write_text(
        "(fp_lib_table\n"
        '  (lib (name "PiRaster")(type "KiCad")(uri "${KIPRJMOD}/lib/PiRaster.pretty")(options "")(descr "PiRaster local footprints"))\n'
        '  (lib (name "RPI_COMPILED")(type "KiCad")(uri "${KIPRJMOD}/lib/RPI_COMPILED.pretty")(options "")(descr "Retained reference footprint"))\n'
        '  (lib (name "C2856838")(type "KiCad")(uri "${KIPRJMOD}/lib/C2856838.pretty")(options "")(descr "JLCPCB C2856838 FPC connector"))\n'
        ")\n",
        encoding="utf-8",
    )
    symbol_libraries = [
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
        "power",
        "PiRaster",
    ]
    symbol_table = ["(sym_lib_table"]
    for library in symbol_libraries:
        symbol_table.append(
            f'  (lib (name "{library}")(type "KiCad")'
            f'(uri "${{KIPRJMOD}}/lib/sanitized/{library}.kicad_sym")'
            f'(options "")(descr "Project-local sanitized {library} symbols"))'
        )
    symbol_table.append(")")
    (PROJECT / "sym-lib-table").write_text(
        "\n".join(symbol_table) + "\n", encoding="utf-8"
    )
    for footprint in board.GetFootprints():
        nickname = str(footprint.GetFPID().GetLibNickname())
        if nickname in libraries:
            footprint_writer.FootprintSave(str(libraries[nickname]), footprint)


def natural_key(value: str):
    import re

    return [int(token) if token.isdigit() else token for token in re.split(r"(\d+)", value)]


def quote_csv(value: str) -> str:
    escaped = str(value).replace('"', '""')
    return f'"{escaped}"'


def main() -> None:
    parts = build_parts()
    if limit := os.environ.get("PIRASTER_LIMIT"):
        parts = parts[: int(limit)]
    add_schematic(parts)
    if os.environ.get("PIRASTER_SCHEMATIC_ONLY") != "1":
        add_board(parts)
        write_project_metadata(parts)
    elif os.environ.get("PIRASTER_SKIP_BOM") != "1":
        write_bom(parts)
    print(f"Generated {len(parts)} schematic/PCB components")


if __name__ == "__main__":
    main()
