from __future__ import annotations

import pcbnew

from apply_panel_bat54s import schematic_uuid_by_reference
from generate_project import PROJECT, build_parts, load_footprint


BOARD = PROJECT / "PiRaster2350.kicad_pcb"
STATUS_REFS = ("R96", "D23", "R97", "D24")


def get_net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD))
    existing = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    already = sorted(set(STATUS_REFS) & existing.keys())
    if already:
        raise RuntimeError("Status LEDs already exist: " + ", ".join(already))

    parts = {part.ref: part for part in build_parts()}
    for reference in STATUS_REFS:
        part = parts[reference]
        footprint = load_footprint(board, part.footprint)
        footprint.SetReference(part.ref)
        footprint.SetValue(part.value)
        footprint.SetLayer(pcbnew.F_Cu)
        footprint.SetPosition(pcbnew.VECTOR2I_MM(*part.pcb_pos))
        footprint.SetOrientationDegrees(part.rotation)
        footprint.SetAttributes(footprint.GetAttributes() | pcbnew.FP_SMD)
        footprint.Reference().SetVisible(False)
        footprint.Value().SetVisible(False)
        for pad in footprint.Pads():
            net_name = part.board_pins.get(pad.GetNumber(), "")
            if not net_name:
                raise RuntimeError(f"{reference} pad {pad.GetNumber()} has no net")
            pad.SetNet(get_net(board, net_name))
        board.Add(footprint)

    uuids = schematic_uuid_by_reference()
    unmatched = []
    for footprint in board.GetFootprints():
        reference = footprint.GetReference()
        if reference in uuids:
            footprint.SetPath(pcbnew.KIID_PATH(f"/{uuids[reference]}"))
        else:
            unmatched.append(reference)
    if unmatched:
        raise RuntimeError(
            "Board references missing from the generated schematic: "
            + ", ".join(sorted(unmatched))
        )

    board.BuildConnectivity()
    pcbnew.SaveBoard(str(BOARD), board)
    print("Added D23 red GPIO3 and D24 green GPIO4 status LEDs")


if __name__ == "__main__":
    main()
