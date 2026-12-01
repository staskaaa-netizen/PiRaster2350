from __future__ import annotations

import sys
from pathlib import Path

import pcbnew

sys.path.insert(0, r"C:\acc\rp2350\.kicad-mcp\venv\Lib\site-packages")
import sexpdata


PROJECT = Path(__file__).resolve().parents[1]
SOURCE_BOARD = PROJECT / "PiRaster2350-current-target.kicad_pcb"
OUTPUT_BOARD = PROJECT / "PiRaster2350.kicad_pcb"
SCHEMATIC = PROJECT / "PiRaster2350.kicad_sch"
KICAD_FOOTPRINTS = Path(
    r"C:\Users\s.zachazevski\AppData\Local\Programs\KiCad\10.0"
    r"\share\kicad\footprints"
)
KICAD_IO = pcbnew.PCB_IO_KICAD_SEXPR()

SWITCHES = {
    "SW1": {
        "footprint": "Button_Switch_SMD:SW_SPST_TS-1088-xR020",
        "value": "BOOTSEL",
        "nets": {"1": "GND", "2": "USB_BOOT_N"},
    },
    "SW2": {
        "footprint": "Button_Switch_SMD:SW_SPST_TS-1088-xR020",
        "value": "RESET",
        "nets": {"1": "Net-(R4-Pad1)", "2": "RUN"},
    },
}

JUMPERS = {
    "JP8": {
        "value": "GPIO46 GND",
        "position": (140.0, 75.0),
        "nets": {"1": "GPIO46_ADC6", "2": "GND"},
    },
    "JP7": {
        "value": "GPIO47 GND",
        "position": (140.0, 80.0),
        "nets": {"1": "GPIO47_ADC7", "2": "GND"},
    },
}
JUMPER_FOOTPRINT = "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm"


def get_net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def load_footprint(reference: str) -> pcbnew.FOOTPRINT:
    library, name = reference.split(":", 1)
    path = KICAD_FOOTPRINTS / f"{library}.pretty"
    footprint = KICAD_IO.FootprintLoad(str(path), name)
    if footprint is None:
        raise RuntimeError(f"Unable to load {reference}")
    footprint.SetFPID(pcbnew.LIB_ID(library, name))
    return footprint


def schematic_uuid_by_reference() -> dict[str, str]:
    tree = sexpdata.loads(SCHEMATIC.read_text(encoding="utf-8"))
    result = {}
    for symbol in (node for node in tree[1:] if isinstance(node, list)):
        if not symbol or str(symbol[0]) != "symbol":
            continue
        reference = None
        for item in symbol[1:]:
            if (
                isinstance(item, list)
                and len(item) >= 3
                and str(item[0]) == "property"
                and str(item[1]) == "Reference"
            ):
                reference = str(item[2])
                break
        if not reference:
            continue
        uuid = next(
            (
                str(item[1])
                for item in symbol[1:]
                if isinstance(item, list)
                and len(item) >= 2
                and str(item[0]) == "uuid"
            ),
            None,
        )
        if uuid:
            result[reference] = uuid
    return result


def main() -> None:
    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    footprints = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    for reference in (*SWITCHES, *JUMPERS):
        if reference in JUMPERS and reference in footprints:
            raise RuntimeError(f"{reference} already exists")

    snapshots = {}
    all_old_pads = set()
    for reference in SWITCHES:
        old = footprints[reference]
        snapshots[reference] = {
            "layer": old.GetLayer(),
            "position": old.GetPosition(),
            "rotation": old.GetOrientationDegrees(),
            "path": str(old.GetPath()),
            "attributes": old.GetAttributes(),
            "locked": old.IsLocked(),
        }
        all_old_pads.update(
            (pad.GetNetname(), pad.GetPosition().x, pad.GetPosition().y)
            for pad in old.Pads()
        )

    removed_tracks = 0
    for track in list(board.GetTracks()):
        if (
            track.GetNetname(),
            track.GetStart().x,
            track.GetStart().y,
        ) in all_old_pads or (
            track.GetNetname(),
            track.GetEnd().x,
            track.GetEnd().y,
        ) in all_old_pads:
            board.Remove(track)
            removed_tracks += 1
    for reference in SWITCHES:
        board.Remove(footprints[reference])

    for reference, config in SWITCHES.items():
        snapshot = snapshots[reference]
        replacement = load_footprint(config["footprint"])
        replacement.SetReference(reference)
        replacement.SetValue(config["value"])
        replacement.SetLayer(snapshot["layer"])
        replacement.SetPosition(snapshot["position"])
        replacement.SetOrientationDegrees(snapshot["rotation"])
        replacement.SetPath(pcbnew.KIID_PATH(snapshot["path"]))
        replacement.SetAttributes(snapshot["attributes"])
        if snapshot["locked"]:
            replacement.SetLocked(True)
        for pad in replacement.Pads():
            net_name = config["nets"].get(pad.GetNumber(), "")
            pad.SetNet(get_net(board, net_name))
        board.Add(replacement)

    for reference, config in JUMPERS.items():
        footprint = load_footprint(JUMPER_FOOTPRINT)
        footprint.SetReference(reference)
        footprint.SetValue(config["value"])
        footprint.SetLayer(pcbnew.F_Cu)
        footprint.SetPosition(pcbnew.VECTOR2I_MM(*config["position"]))
        footprint.SetAttributes(footprint.GetAttributes() | pcbnew.FP_SMD)
        for pad in footprint.Pads():
            pad.SetNet(get_net(board, config["nets"][pad.GetNumber()]))
        board.Add(footprint)

    u1 = next(
        footprint
        for footprint in board.GetFootprints()
        if footprint.GetReference() == "U1"
    )
    for pin, net_name in (("57", "GPIO46_ADC6"), ("58", "GPIO47_ADC7")):
        u1.FindPadByNumber(pin).SetNet(get_net(board, net_name))

    uuids = schematic_uuid_by_reference()
    missing = [
        footprint.GetReference()
        for footprint in board.GetFootprints()
        if footprint.GetReference() not in uuids
    ]
    if missing:
        raise RuntimeError(
            "Board references missing from schematic: " + ", ".join(sorted(missing))
        )
    for footprint in board.GetFootprints():
        reference = footprint.GetReference()
        footprint.SetPath(pcbnew.KIID_PATH(f"/{uuids[reference]}"))

    board.BuildConnectivity()
    pcbnew.SaveBoard(str(OUTPUT_BOARD), board)
    print("Replaced SW1/SW2 with C720477 TS-1088 footprint")
    print("Added JP7 GPIO47-GND and JP8 GPIO46-GND open solder jumpers")
    print(f"Removed {removed_tracks} directly attached switch tracks")


if __name__ == "__main__":
    main()
