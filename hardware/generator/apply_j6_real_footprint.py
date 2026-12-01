from __future__ import annotations

import pcbnew

from apply_panel_bat54s import schematic_uuid_by_reference
from generate_project import KICAD_FOOTPRINTS, PROJECT


SOURCE_BOARD = PROJECT / "PiRaster2350-current-target.kicad_pcb"
OUTPUT_BOARD = PROJECT / "PiRaster2350.kicad_pcb"
LIBRARY = PROJECT / "lib" / "C485339.pretty"
FOOTPRINT_NAME = "CONN-SMD_SM02B-BHSS-1-TB"


def get_net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def main() -> None:
    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    old = next(
        (
            footprint
            for footprint in board.GetFootprints()
            if footprint.GetReference() == "J6"
        ),
        None,
    )
    if old is None:
        raise RuntimeError("J6 is missing from the target board")

    old_pos = old.GetPosition()
    old_orientation = old.GetOrientationDegrees()
    old_path = old.GetPath()
    old_attributes = old.GetAttributes()
    old_locked = old.IsLocked()

    old_pads = {
        (pad.GetNetname(), pad.GetPosition().x, pad.GetPosition().y)
        for pad in old.Pads()
    }
    removed_tracks = []
    for track in list(board.GetTracks()):
        if (
            track.GetNetname(),
            track.GetStart().x,
            track.GetStart().y,
        ) in old_pads or (
            track.GetNetname(),
            track.GetEnd().x,
            track.GetEnd().y,
        ) in old_pads:
            removed_tracks.append(track)
    for track in removed_tracks:
        board.Remove(track)

    footprint = pcbnew.FootprintLoad(str(LIBRARY), FOOTPRINT_NAME)
    if footprint is None:
        raise RuntimeError("Unable to load the C485339 JST footprint")
    board.Remove(old)
    footprint.SetFPID(pcbnew.LIB_ID("C485339", FOOTPRINT_NAME))
    footprint.SetReference("J6")
    footprint.SetValue("LED BACKLIGHT")
    footprint.SetPosition(old_pos)
    footprint.SetOrientationDegrees(old_orientation)
    footprint.SetPath(old_path)
    footprint.SetAttributes(old_attributes)
    if old_locked:
        footprint.SetLocked(True)
    footprint.Reference().SetVisible(False)
    footprint.Value().SetVisible(False)
    for pad in footprint.Pads():
        net_name = {"1": "LCD_LED_P", "2": "LED_FB"}.get(pad.GetNumber(), "")
        if net_name:
            pad.SetNet(get_net(board, net_name))
        else:
            pad.SetNetCode(0)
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
    print("Replaced J6 with the visible C485339 JST footprint and 3D model")
    print(f"Removed {len(removed_tracks)} directly attached track segments")


if __name__ == "__main__":
    main()
