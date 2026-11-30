from __future__ import annotations

from collections import Counter

import pcbnew

from generate_project import PROJECT, build_parts


BOARD = PROJECT / "PiRaster2350.kicad_pcb"


def get_net(board, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")
    if board.GetAreaCount() != 0 or board.GetTracks():
        raise RuntimeError("Refusing to update nets on a routed board")

    parts = {part.ref: part for part in build_parts()}
    references = Counter(
        footprint.GetReference() for footprint in board.GetFootprints()
    )
    duplicates = sorted(ref for ref, count in references.items() if count > 1)
    if duplicates:
        raise RuntimeError(f"Duplicate footprint references: {duplicates}")

    changed = 0
    for footprint in board.GetFootprints():
        part = parts.get(footprint.GetReference())
        if part is None:
            continue
        for pad in footprint.Pads():
            net_name = part.board_pins.get(pad.GetNumber(), "")
            if net_name:
                expected = f"/{net_name}"
                if pad.GetNetname() != expected:
                    pad.SetNet(get_net(board, net_name))
                    changed += 1
            elif pad.GetNetname():
                pad.SetNetCode(0)
                changed += 1

    board.BuildConnectivity()
    pcbnew.SaveBoard(str(BOARD), board)
    print(f"Updated {changed} pad nets in {BOARD}")


if __name__ == "__main__":
    main()
