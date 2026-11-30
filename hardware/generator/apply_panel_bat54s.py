from __future__ import annotations

from pathlib import Path

import pcbnew

from generate_project import PROJECT, build_parts, load_footprint
import sexpdata


SOURCE_BOARD = PROJECT / "PiRaster2350-current-target.kicad_pcb"
OUTPUT_BOARD = PROJECT / "PiRaster2350.kicad_pcb"
SCHEMATIC = PROJECT / "PiRaster2350.kicad_sch"


def get_net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def set_pad_net(
    board: pcbnew.BOARD,
    footprint: pcbnew.FOOTPRINT,
    number: str,
    net_name: str,
) -> None:
    pad = footprint.FindPadByNumber(number)
    if pad is None:
        raise RuntimeError(
            f"{footprint.GetReference()} does not have a pad numbered {number}"
        )
    pad.SetNet(get_net(board, net_name))


def make_replacement(
    board: pcbnew.BOARD,
    old: pcbnew.FOOTPRINT,
    part,
) -> pcbnew.FOOTPRINT:
    replacement = load_footprint(board, part.footprint)
    replacement.SetReference(part.ref)
    replacement.SetValue(part.value)
    replacement.SetFPID(pcbnew.LIB_ID("Package_TO_SOT_SMD", "SOT-23"))
    replacement.SetLayer(old.GetLayer())
    replacement.SetPosition(old.GetPosition())
    replacement.SetOrientationDegrees(old.GetOrientationDegrees())
    replacement.SetPath(old.GetPath())
    replacement.SetAttributes(old.GetAttributes())
    if old.IsLocked():
        replacement.SetLocked(True)

    for text in (replacement.Reference(), replacement.Value()):
        text.SetVisible(False)
        text.SetTextSize(pcbnew.VECTOR2I_MM(0.8, 0.8))
        text.SetTextThickness(pcbnew.FromMM(0.12))

    for pin, net_name in part.board_pins.items():
        if net_name:
            set_pad_net(board, replacement, pin, net_name)
    return replacement


def schematic_uuid_by_reference() -> dict[str, str]:
    tree = sexpdata.loads(SCHEMATIC.read_text(encoding="utf-8"))
    result: dict[str, str] = {}
    for symbol in (node for node in tree[1:] if isinstance(node, list)):
        if not symbol or str(symbol[0]) != "symbol":
            continue
        reference = None
        for item in symbol[1:]:
            if (
                isinstance(item, list)
                and len(item) >= 3
                and str(item[0]) == "property"
                and str(item[1]) == "Reference"
            ):
                reference = str(item[2])
                break
        if not reference:
            continue
        uuid = next(
            (
                str(item[1])
                for item in symbol[1:]
                if isinstance(item, list)
                and len(item) >= 2
                and str(item[0]) == "uuid"
            ),
            None,
        )
        if uuid:
            result[reference] = uuid
    return result


def main() -> None:
    if not SOURCE_BOARD.exists():
        raise RuntimeError(f"Missing current target board: {SOURCE_BOARD}")

    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")
    if board.GetTracks() or board.GetAreaCount():
        raise RuntimeError("Refusing to change a board with tracks, vias or zones")

    parts = {part.ref: part for part in build_parts()}
    footprints = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    for reference in ("D14", "D19"):
        if reference not in footprints:
            raise RuntimeError(f"Missing required diode slot {reference}")
    for reference in ("D15", "D20"):
        if reference not in footprints:
            raise RuntimeError(f"Missing obsolete diode slot {reference}")

    replaced = {}
    for reference in ("D14", "D19"):
        old = footprints[reference]
        replacement = make_replacement(board, old, parts[reference])
        replaced[reference] = (
            old.GetPosition().x,
            old.GetPosition().y,
            old.GetOrientationDegrees(),
        )
        board.Remove(old)
        board.Add(replacement)

    for reference in ("D15", "D20"):
        board.Remove(footprints[reference])

    if SCHEMATIC.exists():
        uuids = schematic_uuid_by_reference()
        missing = []
        for footprint in board.GetFootprints():
            reference = footprint.GetReference()
            if reference in uuids:
                footprint.SetPath(pcbnew.KIID_PATH(f"/{uuids[reference]}"))
            else:
                missing.append(reference)
        if missing:
            raise RuntimeError(
                "Board references missing from the generated schematic: "
                + ", ".join(sorted(missing))
            )

    board.BuildConnectivity()
    pcbnew.SaveBoard(str(OUTPUT_BOARD), board)
    for reference, (x, y, rotation) in sorted(replaced.items()):
        print(
            f"{reference}: BAT54S at {x / 1_000_000:.4f}, "
            f"{y / 1_000_000:.4f} mm, {rotation:.3f} deg"
        )
    print(f"Removed D15 and D20; saved {OUTPUT_BOARD}")


if __name__ == "__main__":
    main()
