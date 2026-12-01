from __future__ import annotations

import os
from pathlib import Path

import pcbnew


PROJECT = Path(os.environ.get("PIRASTER_PROJECT", Path(__file__).resolve().parents[1])).resolve()
BOARD_PATH = PROJECT / "PiRaster2350.kicad_pcb"


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD_PATH))
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}

    for reference, pin in (("U5", "16"), ("J3", "1"), ("JP5", "1"), ("JP5", "2"), ("JP5", "3")):
        footprint = footprints.get(reference)
        if footprint is None:
            print(f"{reference}.{pin}: footprint not present")
            continue
        pad = next(pad for pad in footprint.Pads() if pad.GetNumber() == pin)
        print(
            f"{reference}.{pin}: net={pad.GetNetname()!r} "
            f"position=({pad.GetPosition().x / 1e6:.4f}, {pad.GetPosition().y / 1e6:.4f})"
        )

    for net_name in ("/ESP_VCC", "/+3V3_ESP", "/+3V3"):
        tracks = [track for track in board.GetTracks() if track.GetNetname() == net_name]
        print(f"{net_name}: {len(tracks)} copper items")
        for track in tracks:
            start = track.GetStart() if hasattr(track, "GetStart") else track.GetPosition()
            end = track.GetEnd() if hasattr(track, "GetEnd") else start
            print(
                f"  {type(track).__name__} "
                f"({start.x / 1e6:.4f}, {start.y / 1e6:.4f}) -> "
                f"({end.x / 1e6:.4f}, {end.y / 1e6:.4f})"
            )


if __name__ == "__main__":
    main()
