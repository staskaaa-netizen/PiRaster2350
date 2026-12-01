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


def add_part(board: pcbnew.BOARD, part) -> pcbnew.FOOTPRINT:
    footprint = load_footprint(board, part.footprint)
    footprint.SetReference(part.ref)
    footprint.SetValue(part.value)
    footprint.SetLayer(pcbnew.F_Cu)
    footprint.SetPosition(pcbnew.VECTOR2I_MM(*part.pcb_pos))
    footprint.SetOrientationDegrees(part.rotation)
    attributes = footprint.GetAttributes() | pcbnew.FP_SMD
    if part.dnp:
        attributes |= pcbnew.FP_DNP | pcbnew.FP_EXCLUDE_FROM_BOM
    footprint.SetAttributes(attributes)
    footprint.Reference().SetVisible(False)
    footprint.Value().SetVisible(False)
    for pad in footprint.Pads():
        net_name = part.board_pins.get(pad.GetNumber(), "")
        if net_name:
            pad.SetNet(get_net(board, net_name))
        else:
            pad.SetNetCode(0)
    return footprint


def main() -> None:
    board = pcbnew.LoadBoard(str(SOURCE_BOARD))
    if board.GetCopperLayerCount() != 2:
        raise RuntimeError("Expected a two-layer board")

    parts = {part.ref: part for part in build_parts()}
    footprint_by_ref = {
        footprint.GetReference(): footprint for footprint in board.GetFootprints()
    }
    cap_refs = sorted(
        (
            reference
            for reference in footprint_by_ref
            if reference.startswith("C")
            and reference[1:].isdigit()
        ),
        key=lambda value: int(value[1:]),
    )

    endpoint_moves = {}
    for reference in cap_refs:
        old = footprint_by_ref[reference]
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

    j8 = footprint_by_ref.get("J8")
    if j8 is None:
        raise RuntimeError("Missing expected SWD connector J8")
    j8_pads = {
        (pad.GetNetname(), pad.GetPosition().x, pad.GetPosition().y)
        for pad in j8.Pads()
    }
    removed_tracks = []
    for track in list(board.GetTracks()):
        if (
            track.GetNetname(),
            track.GetStart().x,
            track.GetStart().y,
        ) in j8_pads or (
            track.GetNetname(),
            track.GetEnd().x,
            track.GetEnd().y,
        ) in j8_pads:
            removed_tracks.append(track)
    for track in removed_tracks:
        board.Remove(track)
    board.Remove(j8)

    u1 = next(
        footprint
        for footprint in board.GetFootprints()
        if footprint.GetReference() == "U1"
    )
    for number in ("33", "34"):
        pad = u1.FindPadByNumber(number)
        if pad is None:
            raise RuntimeError(f"U1 is missing SWD pad {number}")
        pad.SetNetCode(0)

    if "C56" in footprint_by_ref:
        raise RuntimeError("C56 already exists on the target board")
    board.Add(add_part(board, parts["C56"]))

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
    print(f"Replaced {len(cap_refs)} capacitor footprints with 1206")
    print(f"Adjusted {adjusted_tracks} track endpoints to the larger pads")
    print(f"Added C56; removed J8 and {len(removed_tracks)} attached segments")
    print(f"Saved {OUTPUT_BOARD}")


if __name__ == "__main__":
    main()
