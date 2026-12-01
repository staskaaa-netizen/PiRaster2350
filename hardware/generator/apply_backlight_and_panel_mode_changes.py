from __future__ import annotations

import pcbnew

from apply_panel_bat54s import schematic_uuid_by_reference
from generate_project import PROJECT, build_parts, load_footprint


SOURCE_BOARD = PROJECT / "PiRaster2350-current-target.kicad_pcb"
OUTPUT_BOARD = PROJECT / "PiRaster2350.kicad_pcb"
REMOVE_REFS = {"J9", "D2", "JP2", "R59", "R60"}
UPDATE_REFS = {"U10", "R61", "C42", "C43"}
ADD_REFS = {"R93", "R94", "R95", "C55"}


def get_net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def set_part_pads(board: pcbnew.BOARD, footprint: pcbnew.FOOTPRINT, part) -> None:
    for pad in footprint.Pads():
        net_name = part.board_pins.get(pad.GetNumber(), "")
        if net_name:
            pad.SetNet(get_net(board, net_name))
        else:
            pad.SetNetCode(0)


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
    set_part_pads(board, footprint, part)
    return footprint


def main() -> None:
    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")

    footprints = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    required = REMOVE_REFS | UPDATE_REFS
    missing = sorted(required - footprints.keys())
    if missing:
        raise RuntimeError("Missing expected references: " + ", ".join(missing))

    changed_pad_numbers = {
        "U10": {"3"},
        "R61": {"1", "2"},
        "C42": {"1", "2"},
        "C43": {"1", "2"},
    }
    target_pads = {
        (pad.GetNetname(), pad.GetPosition().x, pad.GetPosition().y)
        for reference in required
        for pad in footprints[reference].Pads()
        if reference in REMOVE_REFS
        or pad.GetNumber() in changed_pad_numbers[reference]
    }
    removed_tracks = []
    for track in list(board.GetTracks()):
        start = (
            track.GetNetname(),
            track.GetStart().x,
            track.GetStart().y,
        )
        end = (
            track.GetNetname(),
            track.GetEnd().x,
            track.GetEnd().y,
        )
        if start in target_pads or end in target_pads:
            removed_tracks.append(track)
    for track in removed_tracks:
        board.Remove(track)

    for reference in sorted(REMOVE_REFS):
        board.Remove(footprints[reference])

    parts = {part.ref: part for part in build_parts()}
    for reference in UPDATE_REFS:
        footprint = footprints[reference]
        part = parts[reference]
        footprint.SetValue(part.value)
        if reference in {"C42", "C43"}:
            footprint.SetPosition(pcbnew.VECTOR2I_MM(*part.pcb_pos))
            footprint.SetOrientationDegrees(part.rotation)
        set_part_pads(board, footprint, part)

    for reference in sorted(ADD_REFS):
        if reference in footprints:
            footprint = footprints[reference]
            part = parts[reference]
            footprint.SetPosition(pcbnew.VECTOR2I_MM(*part.pcb_pos))
            footprint.SetOrientationDegrees(part.rotation)
        else:
            board.Add(add_part(board, parts[reference]))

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
    pcbnew.SaveBoard(str(OUTPUT_BOARD), board)
    print(f"Removed {', '.join(sorted(REMOVE_REFS))}")
    print(f"Added {', '.join(sorted(ADD_REFS))}")
    print(f"Removed {len(removed_tracks)} directly attached routed segments")
    print(f"Saved {OUTPUT_BOARD}")


if __name__ == "__main__":
    main()
