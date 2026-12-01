from __future__ import annotations

import pcbnew

from apply_panel_bat54s import schematic_uuid_by_reference
from generate_project import PROJECT


SOURCE_BOARD = PROJECT / "PiRaster2350-current-target.kicad_pcb"
OUTPUT_BOARD = PROJECT / "PiRaster2350.kicad_pcb"
REMOVE_REFS = {"R91", "R92"}


def get_net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def main() -> None:
    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    footprints = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    missing = sorted(({"R82", "R85"} | REMOVE_REFS) - footprints.keys())
    if missing:
        raise RuntimeError("Missing expected references: " + ", ".join(missing))

    target_pads = {
        (pad.GetNetname(), pad.GetPosition().x, pad.GetPosition().y)
        for reference in REMOVE_REFS | {"R82", "R85"}
        for pad in footprints[reference].Pads()
    }
    removed_tracks = []
    for track in list(board.GetTracks()):
        if (
            track.GetNetname(),
            track.GetStart().x,
            track.GetStart().y,
        ) in target_pads or (
            track.GetNetname(),
            track.GetEnd().x,
            track.GetEnd().y,
        ) in target_pads:
            removed_tracks.append(track)
    for track in removed_tracks:
        board.Remove(track)

    r82 = footprints["R82"]
    r82.SetValue("10k")
    for pad in r82.Pads():
        pad.SetNet(get_net(board, "LCD_AVDD" if pad.GetNumber() == "1" else "LCD_VCOM"))

    r85 = footprints["R85"]
    r85.SetValue("5.1k")
    for pad in r85.Pads():
        pad.SetNet(get_net(board, "LCD_VCOM" if pad.GetNumber() == "1" else "GND"))

    for reference in REMOVE_REFS:
        board.Remove(footprints[reference])

    uuids = schematic_uuid_by_reference()
    unmatched = [
        footprint.GetReference()
        for footprint in board.GetFootprints()
        if footprint.GetReference() not in uuids
    ]
    if unmatched:
        raise RuntimeError(
            "Board references missing from schematic: " + ", ".join(sorted(unmatched))
        )
    for footprint in board.GetFootprints():
        reference = footprint.GetReference()
        footprint.SetPath(pcbnew.KIID_PATH(f"/{uuids[reference]}"))

    board.BuildConnectivity()
    pcbnew.SaveBoard(str(OUTPUT_BOARD), board)
    print("VCOM reduced to R82=10k and R85=5.1k; R91/R92 removed")
    print(f"Removed {len(removed_tracks)} directly attached routed segments")


if __name__ == "__main__":
    main()
