from __future__ import annotations

import pcbnew

from apply_panel_bat54s import schematic_uuid_by_reference
from generate_project import PROJECT, build_parts


SOURCE_BOARD = PROJECT / "PiRaster2350-current-target.kicad_pcb"
OUTPUT_BOARD = PROJECT / "PiRaster2350.kicad_pcb"


def set_net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def main() -> None:
    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")
    if board.GetTracks() or board.GetAreaCount():
        raise RuntimeError("Refusing to change a board with tracks, vias or zones")

    footprints = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    for reference in ("U9", "RV2", "R47", "R53", "R82", "R85", "R86", "RV1"):
        if reference not in footprints:
            raise RuntimeError(f"Missing expected VCOM reference {reference}")

    parts = {part.ref: part for part in build_parts()}
    for reference in ("R47", "R82", "R85", "R86", "RV1"):
        footprint = footprints[reference]
        part = parts[reference]
        footprint.SetValue(part.value)
        for pad in footprint.Pads():
            net_name = part.board_pins.get(pad.GetNumber(), "")
            if net_name:
                pad.SetNet(set_net(board, net_name))
            else:
                pad.SetNetCode(0)

    for reference in ("U9", "RV2", "R53"):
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
    print("Removed U9, RV2 and R53")
    print("R47=33k, R86=4.7k fixed AVDD feedback")
    print("R82=15k, RV1=10k wiper=VCOM, R85=6.8k")
    print(f"Saved {OUTPUT_BOARD}")


if __name__ == "__main__":
    main()
