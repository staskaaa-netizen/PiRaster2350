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


def main() -> None:
    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")
    if any(
        footprint.GetReference() == "J6"
        for footprint in board.GetFootprints()
    ):
        raise RuntimeError("J6 already exists on the target board")

    part = next(part for part in build_parts() if part.ref == "J6")
    footprint = load_footprint(board, part.footprint)
    footprint.SetReference(part.ref)
    footprint.SetValue(part.value)
    footprint.SetLayer(pcbnew.F_Cu)
    footprint.SetPosition(pcbnew.VECTOR2I_MM(*part.pcb_pos))
    footprint.SetOrientationDegrees(part.rotation)
    footprint.Reference().SetVisible(False)
    footprint.Value().SetVisible(False)
    for pad in footprint.Pads():
        net_name = part.board_pins.get(pad.GetNumber(), "")
        if not net_name:
            raise RuntimeError(f"J6 pad {pad.GetNumber()} has no net")
        pad.SetNet(get_net(board, net_name))
    board.Add(footprint)

    uuids = schematic_uuid_by_reference()
    unmatched = []
    for item in board.GetFootprints():
        reference = item.GetReference()
        if reference in uuids:
            item.SetPath(pcbnew.KIID_PATH(f"/{uuids[reference]}"))
        else:
            unmatched.append(reference)
    if unmatched:
        raise RuntimeError(
            "Board references missing from the generated schematic: "
            + ", ".join(sorted(unmatched))
        )

    board.BuildConnectivity()
    pcbnew.SaveBoard(str(OUTPUT_BOARD), board)
    print("Restored J6 SM02B-BHSS external LED backlight connector")
    print(f"Saved {OUTPUT_BOARD}")


if __name__ == "__main__":
    main()
