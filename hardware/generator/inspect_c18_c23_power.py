from __future__ import annotations

import math
import os
from pathlib import Path

import pcbnew


PROJECT = Path(os.environ.get("PIRASTER_PROJECT", Path(__file__).resolve().parents[1])).resolve()
BOARD_PATH = PROJECT / "PiRaster2350.kicad_pcb"


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD_PATH))
    footprints = {item.GetReference(): item for item in board.GetFootprints()}

    print("Pads on /+3V3:")
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            if pad.GetNetname() == "/+3V3":
                position = pad.GetPosition()
                print(
                    f"  {footprint.GetReference()}.{pad.GetNumber()} "
                    f"({position.x / 1e6:.4f}, {position.y / 1e6:.4f})"
                )

    for reference in ("C18", "C23"):
        pad = next(item for item in footprints[reference].Pads() if item.GetNumber() == "1")
        position = pad.GetPosition()
        print(
            f"{reference}.1: net={pad.GetNetname()!r} "
            f"position=({position.x / 1e6:.4f}, {position.y / 1e6:.4f})"
        )
        for track in board.GetTracks():
            start = track.GetStart() if hasattr(track, "GetStart") else track.GetPosition()
            end = track.GetEnd() if hasattr(track, "GetEnd") else start
            touches = (
                math.hypot(start.x - position.x, start.y - position.y) < 1000
                or math.hypot(end.x - position.x, end.y - position.y) < 1000
            )
            if touches:
                print(
                    f"  connected copper: net={track.GetNetname()!r} "
                    f"({start.x / 1e6:.4f}, {start.y / 1e6:.4f}) -> "
                    f"({end.x / 1e6:.4f}, {end.y / 1e6:.4f})"
                )
                for point_name, point in (("start", start), ("end", end)):
                    nearby = []
                    for footprint in board.GetFootprints():
                        for other_pad in footprint.Pads():
                            pad_position = other_pad.GetPosition()
                            if math.hypot(
                                pad_position.x - point.x, pad_position.y - point.y
                            ) < 1000:
                                nearby.append(
                                    f"{footprint.GetReference()}.{other_pad.GetNumber()}"
                                    f"={other_pad.GetNetname()}"
                                )
                    print(f"    {point_name} nearby pads: {', '.join(nearby) or 'none'}")


if __name__ == "__main__":
    main()
