from __future__ import annotations

import math
import os
import shutil
from datetime import datetime
from pathlib import Path

import pcbnew


PROJECT = Path(os.environ.get("PIRASTER_PROJECT", Path(__file__).resolve().parents[1])).resolve()
BOARD_PATH = PROJECT / "PiRaster2350.kicad_pcb"
BACKUP_DIR = PROJECT / "PiRaster2350-backups"


def net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    item = board.FindNet(net_name)
    if item is None:
        item = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(item)
    return item


def main() -> None:
    BACKUP_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(
        BOARD_PATH,
        BACKUP_DIR / f"{BOARD_PATH.stem}-before-c18-c23-esp-{stamp}{BOARD_PATH.suffix}",
    )

    board = pcbnew.LoadBoard(str(BOARD_PATH))
    footprints = {item.GetReference(): item for item in board.GetFootprints()}
    dedicated = net(board, "+3V3_ESP")
    target_positions = []

    for reference in ("C18", "C23"):
        pad = next(
            item for item in footprints[reference].Pads() if item.GetNumber() == "1"
        )
        target_positions.append(pad.GetPosition())
        pad.SetNet(dedicated)

    changed_tracks = 0
    for track in board.GetTracks():
        if track.GetNetname() != "/+3V3":
            continue
        start = track.GetStart()
        end = track.GetEnd()
        touches_target = any(
            math.hypot(start.x - target.x, start.y - target.y) < 1000
            or math.hypot(end.x - target.x, end.y - target.y) < 1000
            for target in target_positions
        )
        if touches_target:
            track.SetNet(dedicated)
            changed_tracks += 1

    pcbnew.SaveBoard(str(BOARD_PATH), board)
    print(f"Updated C18.1 and C23.1; reneted {changed_tracks} local track segments.")


if __name__ == "__main__":
    main()
