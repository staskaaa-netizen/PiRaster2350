from __future__ import annotations

import pcbnew

from apply_panel_bat54s import schematic_uuid_by_reference
from generate_project import PROJECT, build_parts, load_footprint


SOURCE_BOARD = PROJECT / "PiRaster2350-current-target.kicad_pcb"
OUTPUT_BOARD = PROJECT / "PiRaster2350.kicad_pcb"


def get_net(board: pcbnew.BOARD, name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


def main() -> None:
    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")

    parts = {part.ref: part for part in build_parts()}
    footprints = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    replace_refs = sorted(
        (
            reference
            for reference, part in parts.items()
            if reference.startswith("C")
            and reference[1:].isdigit()
            and (
                part.value in {"15p", "100n", "1u", "4.7u"}
                or reference in {"C45", "C51"}
            )
            and reference in footprints
        ),
        key=lambda value: int(value[1:]),
    )

    endpoint_moves = {}
    for reference in replace_refs:
        old = footprints[reference]
        part = parts[reference]
        replacement = load_footprint(board, part.footprint)
        replacement.SetReference(part.ref)
        replacement.SetValue(part.value)
        replacement.SetLayer(old.GetLayer())
        replacement.SetPosition(old.GetPosition())
        replacement.SetOrientationDegrees(old.GetOrientationDegrees())
        replacement.SetAttributes(old.GetAttributes())
        replacement.Reference().SetVisible(False)
        replacement.Value().SetVisible(False)

        old_pads = {pad.GetNumber(): pad for pad in old.Pads()}
        for pad in replacement.Pads():
            net_name = part.board_pins.get(pad.GetNumber(), "")
            if net_name:
                pad.SetNet(get_net(board, net_name))
            else:
                pad.SetNetCode(0)
            old_pad = old_pads.get(pad.GetNumber())
            if old_pad is not None and net_name:
                endpoint_moves[
                    (f"/{net_name}", old_pad.GetPosition().x, old_pad.GetPosition().y)
                ] = pad.GetPosition()

        board.Remove(old)
        board.Add(replacement)

    adjusted_tracks = 0
    for track in board.GetTracks():
        if track.GetClass() != "PCB_TRACK":
            continue
        changed = False
        start_key = (
            track.GetNetname(),
            track.GetStart().x,
            track.GetStart().y,
        )
        end_key = (
            track.GetNetname(),
            track.GetEnd().x,
            track.GetEnd().y,
        )
        if start_key in endpoint_moves:
            track.SetStart(endpoint_moves[start_key])
            changed = True
        if end_key in endpoint_moves:
            track.SetEnd(endpoint_moves[end_key])
            changed = True
        if changed:
            adjusted_tracks += 1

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
    print(f"Updated {len(replace_refs)} Basic 100n/1u capacitor footprints")
    print(f"Adjusted {adjusted_tracks} track endpoints")
    print(f"Saved {OUTPUT_BOARD}")


if __name__ == "__main__":
    main()
