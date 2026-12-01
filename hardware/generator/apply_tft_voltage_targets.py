from __future__ import annotations

import pcbnew

from apply_panel_bat54s import schematic_uuid_by_reference
from generate_project import PROJECT, build_parts, load_footprint


SOURCE_BOARD = PROJECT / "PiRaster2350-current-target.kicad_pcb"
OUTPUT_BOARD = PROJECT / "PiRaster2350.kicad_pcb"
UPDATED_REFS = {"R47", "R82", "R85", "R91", "R92", "D16", "D21"}


def main() -> None:
    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")

    footprints = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    parts = {part.ref: part for part in build_parts()}
    missing = sorted(UPDATED_REFS - footprints.keys())
    if missing:
        raise RuntimeError("Missing expected references: " + ", ".join(missing))

    for reference in sorted(UPDATED_REFS):
        footprints[reference].SetValue(parts[reference].value)

    for reference in ("R91", "R92"):
        footprint = footprints[reference]
        footprint.SetAttributes(
            footprint.GetAttributes()
            & ~(pcbnew.FP_DNP | pcbnew.FP_EXCLUDE_FROM_BOM)
        )

    rv1 = footprints.get("RV1")
    removed_tracks = []
    if rv1 is not None:
        rv1_pads = {
            (pad.GetNetname(), pad.GetPosition().x, pad.GetPosition().y)
            for pad in rv1.Pads()
        }
        for track in list(board.GetTracks()):
            if (
                track.GetNetname(),
                track.GetStart().x,
                track.GetStart().y,
            ) in rv1_pads or (
                track.GetNetname(),
                track.GetEnd().x,
                track.GetEnd().y,
            ) in rv1_pads:
                removed_tracks.append(track)
        for track in removed_tracks:
            board.Remove(track)
        board.Remove(rv1)

    if "D22" in footprints:
        footprint = footprints["D22"]
        part = parts["D22"]
        footprint.SetValue(part.value)
        footprint.SetPosition(pcbnew.VECTOR2I_MM(*part.pcb_pos))
        footprint.SetOrientationDegrees(part.rotation)
        footprint.SetAttributes(
            footprint.GetAttributes()
            | pcbnew.FP_DNP
            | pcbnew.FP_EXCLUDE_FROM_BOM
        )
        for pad in footprint.Pads():
            pad.SetNetCode(0)
    else:
        part = parts["D22"]
        footprint = load_footprint(board, part.footprint)
        footprint.SetReference(part.ref)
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
        for pad in footprint.Pads():
            pad.SetNetCode(0)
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
    pcbnew.SaveBoard(str(OUTPUT_BOARD), board)
    print("Updated TFT bias values: AVDD 10.82V, VGH clamp 20V, VGL clamp 5.6V")
    print("VCOM fixed values give 3.798V using four Basic resistors")
    print("Added D22 unconnected DNP 16V zener option")
    print(f"Removed RV1 and {len(removed_tracks)} directly attached track segments")
    print(f"Saved {OUTPUT_BOARD}")


if __name__ == "__main__":
    main()
