from __future__ import annotations

import pcbnew

from apply_panel_bat54s import schematic_uuid_by_reference
from generate_project import PROJECT, build_parts, load_footprint


SOURCE_BOARD = PROJECT / "PiRaster2350-current-target.kicad_pcb"
OUTPUT_BOARD = PROJECT / "PiRaster2350.kicad_pcb"


def get_net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def replace_resistor(
    board: pcbnew.BOARD,
    old: pcbnew.FOOTPRINT,
    part,
) -> pcbnew.FOOTPRINT:
    replacement = load_footprint(board, part.footprint)
    replacement.SetReference(part.ref)
    replacement.SetValue(part.value)
    replacement.SetLayer(old.GetLayer())
    replacement.SetPosition(old.GetPosition())
    replacement.SetOrientationDegrees(old.GetOrientationDegrees())
    replacement.SetAttributes(old.GetAttributes())
    replacement.Reference().SetVisible(False)
    replacement.Value().SetVisible(False)
    for pin, net_name in part.board_pins.items():
        pad = replacement.FindPadByNumber(pin)
        if pad is None:
            raise RuntimeError(f"{part.ref} is missing pad {pin}")
        pad.SetNet(get_net(board, net_name))
    return replacement


def main() -> None:
    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")
    if board.GetTracks() or board.GetAreaCount():
        raise RuntimeError("Refusing to change a board with tracks, vias or zones")

    footprints = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    required = {"J4", "J6", "JP3", "JP4", "R57", "R58", "R59", "R60"}
    missing = sorted(required - footprints.keys())
    if missing:
        raise RuntimeError("Missing expected backlight references: " + ", ".join(missing))

    parts = {part.ref: part for part in build_parts()}
    for reference in ("R57", "R58", "R59", "R60"):
        old = footprints[reference]
        replacement = replace_resistor(board, old, parts[reference])
        board.Remove(old)
        board.Add(replacement)

    j4_part = parts["J4"]
    for pin, net_name in j4_part.board_pins.items():
        pad = footprints["J4"].FindPadByNumber(pin)
        if pad is not None:
            if net_name:
                pad.SetNet(get_net(board, net_name))
            else:
                pad.SetNetCode(0)

    for reference in ("J6", "JP3", "JP4"):
        board.Remove(footprints[reference])

    uuids = schematic_uuid_by_reference()
    missing = []
    for footprint in board.GetFootprints():
        reference = footprint.GetReference()
        if reference in uuids:
            footprint.SetPath(pcbnew.KIID_PATH(f"/{uuids[reference]}"))
        else:
            missing.append(reference)
    if missing:
        raise RuntimeError(
            "Board references missing from the generated schematic: "
            + ", ".join(sorted(missing))
        )

    board.BuildConnectivity()
    pcbnew.SaveBoard(str(OUTPUT_BOARD), board)
    print("Removed J6, JP3 and JP4")
    print("Connected J4 panel LEDs directly to AP3032 output and feedback")
    print("Changed R57-R60 to 0805")
    print(f"Saved {OUTPUT_BOARD}")


if __name__ == "__main__":
    main()
