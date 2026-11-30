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
    if board.GetTracks() or board.GetAreaCount():
        raise RuntimeError("Refusing to change a board with tracks, vias or zones")

    existing = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    if "RV1" not in existing:
        raise RuntimeError("Missing expected VCOM trimmer RV1")
    for reference in ("R91", "R92"):
        if reference in existing:
            raise RuntimeError(f"{reference} already exists on the target board")

    parts = {part.ref: part for part in build_parts()}
    for reference in ("R91", "R92"):
        part = parts[reference]
        footprint = load_footprint(board, part.footprint)
        footprint.SetReference(reference)
        footprint.SetValue(part.value)
        footprint.SetLayer(pcbnew.F_Cu)
        footprint.SetPosition(pcbnew.VECTOR2I_MM(*part.pcb_pos))
        footprint.SetOrientationDegrees(part.rotation)
        footprint.SetAttributes(
            footprint.GetAttributes()
            | pcbnew.FP_SMD
            | pcbnew.FP_DNP
            | pcbnew.FP_EXCLUDE_FROM_BOM
        )
        footprint.Reference().SetVisible(False)
        footprint.Value().SetVisible(False)
        for pin, net_name in part.board_pins.items():
            pad = footprint.FindPadByNumber(pin)
            if pad is None:
                raise RuntimeError(f"{reference} is missing pad {pin}")
            pad.SetNet(get_net(board, net_name))
        board.Add(footprint)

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
    print("Added DNP fixed-value VCOM options R91 and R92")
    print(f"Saved {OUTPUT_BOARD}")


if __name__ == "__main__":
    main()
