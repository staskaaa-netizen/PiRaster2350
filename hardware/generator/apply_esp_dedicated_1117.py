from __future__ import annotations

import pcbnew

from apply_panel_bat54s import schematic_uuid_by_reference
from generate_project import PROJECT, build_parts, load_footprint


BOARD = PROJECT / "PiRaster2350.kicad_pcb"


def get_net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def add_part(board: pcbnew.BOARD, part) -> pcbnew.FOOTPRINT:
    footprint = load_footprint(board, part.footprint)
    footprint.SetReference(part.ref)
    footprint.SetValue(part.value)
    footprint.SetLayer(pcbnew.F_Cu)
    footprint.SetPosition(pcbnew.VECTOR2I_MM(*part.pcb_pos))
    footprint.SetOrientationDegrees(part.rotation)
    attributes = footprint.GetAttributes() | pcbnew.FP_SMD
    if part.dnp:
        attributes |= pcbnew.FP_DNP | pcbnew.FP_EXCLUDE_FROM_BOM
    footprint.SetAttributes(attributes)
    footprint.Reference().SetVisible(False)
    footprint.Value().SetVisible(False)
    for pad in footprint.Pads():
        net_name = part.board_pins.get(pad.GetNumber(), "")
        if net_name:
            pad.SetNet(get_net(board, net_name))
        else:
            pad.SetNetCode(0)
    return footprint


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")
    if board.GetTracks() or board.GetAreaCount():
        raise RuntimeError("Refusing to change a board with tracks, vias or zones")

    footprints = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    parts = {part.ref: part for part in build_parts()}
    for reference in ("U6", "C54"):
        part = parts[reference]
        if reference in footprints:
            footprint = footprints[reference]
            footprint.SetPosition(pcbnew.VECTOR2I_MM(*part.pcb_pos))
            footprint.SetOrientationDegrees(part.rotation)
        else:
            board.Add(add_part(board, part))
    if "FB1" in footprints:
        board.Remove(footprints["FB1"])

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
    pcbnew.SaveBoard(str(BOARD), board)
    print("Added dedicated AMS1117-3.3 U6 and input bypass C54")
    print("Removed FB1 from the ESP rail if present")
    print(f"Saved {BOARD}")


if __name__ == "__main__":
    main()
