from __future__ import annotations

import shutil
import os
from datetime import datetime
from pathlib import Path

import pcbnew


PROJECT = Path(os.environ.get("PIRASTER_PROJECT", Path(__file__).resolve().parents[1])).resolve()
BOARD_PATH = PROJECT / "PiRaster2350.kicad_pcb"
SCHEMATIC_PATH = PROJECT / "PiRaster2350.kicad_sch"
SCHEMATIC_OUTPUT = Path(
    os.environ.get("PIRASTER_SCHEMATIC_OUTPUT", SCHEMATIC_PATH)
).resolve()
BACKUP_DIR = PROJECT / "PiRaster2350-backups"


def backup(path: Path) -> None:
    BACKUP_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(path, BACKUP_DIR / f"{path.stem}-before-u5-esp-power-{stamp}{path.suffix}")


def net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    item = board.FindNet(net_name)
    if item is None:
        item = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(item)
    return item


def pad(footprint: pcbnew.FOOTPRINT, number: str):
    return next(item for item in footprint.Pads() if item.GetNumber() == number)


def update_board() -> None:
    backup(BOARD_PATH)
    board = pcbnew.LoadBoard(str(BOARD_PATH))
    footprints = {item.GetReference(): item for item in board.GetFootprints()}
    dedicated = net(board, "+3V3_ESP")
    old_esp_power = board.FindNet("/ESP_VCC")

    pad(footprints["U5"], "16").SetNet(dedicated)
    pad(footprints["J3"], "1").SetNet(dedicated)

    if old_esp_power is not None:
        for track in board.GetTracks():
            if track.GetNetname() == "/ESP_VCC":
                track.SetNet(dedicated)

    jumper = footprints.get("JP5")
    if jumper is not None:
        board.Remove(jumper)
    pcbnew.SaveBoard(str(BOARD_PATH), board)


def remove_top_level_block(
    text: str, marker: str, prefixes: tuple[str, ...], required: bool = True
) -> str:
    if marker not in text:
        if required:
            raise RuntimeError(f"Could not find schematic block marker: {marker}")
        return text
    marker_index = text.index(marker)
    starts = [text.rfind(f"\n\t({prefix}", 0, marker_index) for prefix in prefixes]
    start = max(starts)
    if start < 0:
        raise RuntimeError(f"Could not locate enclosing block for {marker}")

    depth = 0
    in_string = False
    escaped = False
    end = None
    for index in range(start + 2, len(text)):
        character = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
            continue
        if character == '"':
            in_string = True
        elif character == "(":
            depth += 1
        elif character == ")":
            depth -= 1
            if depth == 0:
                end = index + 1
                break
    if end is None:
        raise RuntimeError(f"Unbalanced schematic block for {marker}")
    return text[:start] + text[end:]


def replace_label_name(text: str, uuid: str, name: str) -> str:
    index = text.index(uuid)
    start = text.rfind('\n\t(label "', 0, index)
    name_start = text.index('"', start + len('\n\t(label ')) + 1
    name_end = text.index('"', name_start)
    return text[:name_start] + name + text[name_end:]


def update_schematic() -> None:
    print(f"Schematic path: {SCHEMATIC_PATH}")
    if SCHEMATIC_OUTPUT == SCHEMATIC_PATH:
        backup(SCHEMATIC_PATH)
    text = SCHEMATIC_PATH.read_text(encoding="utf-8")
    marker = '(property "Reference" "JP5")'
    print(f"JP5 markers before edit: {text.count(marker)}")
    text = replace_label_name(
        text, "ce34f1fa-096e-4f7c-874a-9620920940e8", "+3V3_ESP"
    )
    text = replace_label_name(
        text, "dbebe4b7-491d-4925-8264-538e2ee32b94", "+3V3_ESP"
    )
    while marker in text:
        text = remove_top_level_block(
            text, marker, ("symbol",)
        )
    if marker in text:
        raise RuntimeError("JP5 symbol block was not removed")
    print(f"JP5 markers after in-memory edit: {text.count(marker)}")
    text = remove_top_level_block(
        text, "aa601b09-4c80-4791-bbc5-2acf54a4d9a0", ("label",), required=False
    )
    SCHEMATIC_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    SCHEMATIC_OUTPUT.write_text(text, encoding="utf-8")
    print(
        "JP5 markers after save: "
        f"{SCHEMATIC_OUTPUT.read_text(encoding='utf-8').count(marker)}"
    )
    print(f"Schematic output: {SCHEMATIC_OUTPUT}")


def main() -> None:
    if os.environ.get("PIRASTER_SCHEMATIC_ONLY") != "1":
        update_board()
    update_schematic()
    print("Updated U5 pin 16 and J3 pin 1 to /+3V3_ESP; removed JP5.")


if __name__ == "__main__":
    main()
