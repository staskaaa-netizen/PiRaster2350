from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil

import pcbnew

from generate_project import PROJECT, build_parts


BOARD = PROJECT / "PiRaster2350.kicad_pcb"
BACKUPS = PROJECT / "PiRaster2350-backups"

LEGACY_BIAS_REFS = {
    "U8",
    "U9",
    "L3",
    "L4",
    "L5",
    "D6",
    "D7",
    "D8",
    "R47",
    "R53",
    "RN2",
    "RN3",
    "RN4",
    "C32",
    "C33",
    "C34",
    "C35",
    "C36",
    "C37",
    "C38",
    "C39",
    "C40",
    "C41",
    "C42",
    "C43",
    "C44",
    "C45",
    "RV1",
}

NEW_BIAS_REFS = {
    "U8",
    "U9",
    "L3",
    "D6",
    "D14",
    "D15",
    "D16",
    "D19",
    "D20",
    "D21",
    "C32",
    "C33",
    "C34",
    "C37",
    "C38",
    "C39",
    "C40",
    "C41",
    "C42",
    "C43",
    "C44",
    "C45",
    "R47",
    "R53",
    "R80",
    "R81",
    "R82",
    "R83",
    "R84",
    "R85",
    "R86",
    "R87",
    "C51",
    "RV1",
    "RV2",
    "TP1",
    "TP2",
    "TP3",
    "TP4",
    "TP5",
    "TP6",
}


def get_net(board, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def footprint_rect(footprint, gap: float = 0.55):
    box = footprint.GetBoundingBox(False, False)
    return (
        pcbnew.ToMM(box.GetLeft()) - gap,
        pcbnew.ToMM(box.GetTop()) - gap,
        pcbnew.ToMM(box.GetRight()) + gap,
        pcbnew.ToMM(box.GetBottom()) + gap,
    )


def overlaps(a, b) -> bool:
    return not (
        a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]
    )


def load_footprint(board, lib_id: str):
    library, name = lib_id.split(":", 1)
    library_path = (
        Path(r"C:\Users\s.zachazevski\AppData\Local\Programs\KiCad\10.0")
        / "share"
        / "kicad"
        / "footprints"
        / f"{library}.pretty"
    )
    footprint = pcbnew.FootprintLoad(str(library_path), name)
    if footprint is None:
        raise RuntimeError(f"Footprint not found: {lib_id}")
    footprint.SetFPID(pcbnew.LIB_ID(library, name))
    return footprint


def find_free_position(board, footprint, desired, occupied):
    desired_x, desired_y = desired
    candidates = []
    for y in [15 + index for index in range(96)]:
        for x in [158 + index for index in range(143)]:
            distance = abs(x - desired_x) + abs(y - desired_y)
            candidates.append((distance, x, y))
    candidates.sort()

    for _, x, y in candidates:
        footprint.SetPosition(pcbnew.VECTOR2I_MM(x, y))
        rect = footprint_rect(footprint)
        if any(overlaps(rect, other) for other in occupied):
            continue
        occupied.append(rect)
        return x, y
    raise RuntimeError(f"No free placement for {footprint.GetReference()}")


def main() -> None:
    BACKUPS.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = BACKUPS / f"PiRaster2350-before-tft-bias-{stamp}.kicad_pcb"
    shutil.copy2(BOARD, backup)

    board = pcbnew.LoadBoard(str(BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")
    if board.GetAreaCount() != 0 or board.GetTracks():
        raise RuntimeError("Refusing to modify a routed board")

    for footprint in list(board.GetFootprints()):
        if footprint.GetReference() in LEGACY_BIAS_REFS:
            board.RemoveNative(footprint)

    occupied = [
        footprint_rect(footprint)
        for footprint in board.GetFootprints()
        if footprint.GetLayer() == pcbnew.F_Cu
    ]
    all_parts = {part.ref: part for part in build_parts()}

    for reference in sorted(NEW_BIAS_REFS, key=lambda item: (len(item), item)):
        part = all_parts[reference]
        footprint = load_footprint(board, part.footprint)
        footprint.SetReference(part.ref)
        footprint.SetValue(part.value)
        footprint.SetLayer(pcbnew.F_Cu)
        footprint.SetOrientationDegrees(part.rotation)
        footprint.Reference().SetVisible(False)
        footprint.Value().SetVisible(part.ref.startswith("TP"))
        if footprint.Value().IsVisible():
            footprint.Value().SetTextSize(pcbnew.VECTOR2I_MM(1.0, 1.0))
            footprint.Value().SetTextThickness(pcbnew.FromMM(0.15))

        x, y = find_free_position(
            board,
            footprint,
            part.pcb_pos,
            occupied,
        )
        footprint.SetPosition(pcbnew.VECTOR2I_MM(x, y))
        footprint.SetOrientationDegrees(part.rotation)
        board.Add(footprint)

        for pad in footprint.Pads():
            net_name = part.board_pins.get(pad.GetNumber(), "")
            if net_name:
                pad.SetNet(get_net(board, net_name))
            else:
                pad.SetNetCode(0)

    board.GetTitleBlock().SetComment(
        2,
        "EJ080NA-05B bias: AP3012 AVDD, charge-pump VGH/VGL, buffered VCOM",
    )
    board.BuildConnectivity()
    pcbnew.SaveBoard(str(BOARD), board)
    print(f"Backup: {backup}")
    print(f"Updated {BOARD} with {len(NEW_BIAS_REFS)} independent TFT-bias parts")


if __name__ == "__main__":
    main()
