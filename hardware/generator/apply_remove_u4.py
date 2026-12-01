from __future__ import annotations

import pcbnew

from apply_panel_bat54s import schematic_uuid_by_reference
from generate_project import PROJECT


SOURCE_BOARD = PROJECT / "PiRaster2350-current-target.kicad_pcb"
OUTPUT_BOARD = PROJECT / "PiRaster2350.kicad_pcb"
REMOVE_REFS = {"U4", "R11", "R13"}


def main() -> None:
    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")

    footprints = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    missing = sorted(REMOVE_REFS - footprints.keys())
    if missing:
        raise RuntimeError("Missing expected references: " + ", ".join(missing))

    target_pads = {
        (pad.GetNetname(), pad.GetPosition().x, pad.GetPosition().y)
        for reference in REMOVE_REFS
        for pad in footprints[reference].Pads()
    }
    removed_tracks = []
    for track in list(board.GetTracks()):
        key_start = (
            track.GetNetname(),
            track.GetStart().x,
            track.GetStart().y,
        )
        key_end = (
            track.GetNetname(),
            track.GetEnd().x,
            track.GetEnd().y,
        )
        if key_start in target_pads or key_end in target_pads:
            removed_tracks.append(track)
    for track in removed_tracks:
        board.Remove(track)

    for reference in sorted(REMOVE_REFS):
        board.Remove(footprints[reference])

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
    print(f"Removed {len(removed_tracks)} directly attached routed segments")
    print(f"Saved {OUTPUT_BOARD}")


if __name__ == "__main__":
    main()
