from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[1]
for site_packages in (
    PROJECT.parent / ".kicad-mcp" / "venv" / "Lib" / "site-packages",
    Path(r"C:\acc\rp2350\.kicad-mcp\venv\Lib\site-packages"),
):
    if site_packages.exists():
        sys.path.insert(0, str(site_packages))
        break

import sexpdata
import pcbnew
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_project import build_parts


def s_name(node) -> str:
    return str(node[0]) if isinstance(node, list) and node else ""


def s_children(node, child_name: str):
    return [item for item in node[1:] if s_name(item) == child_name]


def s_value(node, child_name: str, default=""):
    found = s_children(node, child_name)
    return found[0][1] if found and len(found[0]) > 1 else default


tree = sexpdata.loads((PROJECT / "PiRaster2350.net").read_text(encoding="utf-8"))
schematic_nets = {}
for net in s_children(s_children(tree, "nets")[0], "net"):
    net_name = str(s_value(net, "name"))
    if net_name.startswith("unconnected-"):
        continue
    for node in s_children(net, "node"):
        reference = str(s_value(node, "ref"))
        pin = str(s_value(node, "pin"))
        schematic_nets[(reference, pin)] = net_name

board = pcbnew.LoadBoard(str(PROJECT / "PiRaster2350.kicad_pcb"))
board_nets = {}
for footprint in board.GetFootprints():
    reference = footprint.GetReference()
    for pad in footprint.Pads():
        net_name = pad.GetNetname()
        if net_name:
            board_nets[(reference, pad.GetNumber())] = net_name

parts = build_parts()
expected_board_nets = {
    (part.ref, pin): f"/{net}"
    for part in parts
    for pin, net in part.board_pins.items()
    if net
}

mismatches = []
for part in parts:
    for pin, net in part.pins.items():
        expected = f"/{net}"
        actual = schematic_nets.get((part.ref, pin))
        if actual != expected:
            mismatches.append(((part.ref, pin), expected, actual))

board_mismatches = []
for key, expected in sorted(expected_board_nets.items()):
    actual = board_nets.get(key)
    if actual != expected:
        board_mismatches.append((key, expected, actual))

extra_connected_pads = sorted(
    (key, net)
    for key, net in board_nets.items()
    if key not in expected_board_nets and key != ("U2", "4")
)

print(f"schematic connected pads: {len(schematic_nets)}")
print(f"board connected pads: {len(board_nets)}")
print(f"schematic mismatches: {len(mismatches)}")
for item in mismatches[:40]:
    print("MISMATCH", item)
print(f"board mismatches: {len(board_mismatches)}")
for item in board_mismatches[:40]:
    print("BOARD_MISMATCH", item)
print(f"extra connected board pads: {len(extra_connected_pads)}")
for item in extra_connected_pads[:40]:
    print("EXTRA", item)

raise SystemExit(
    1 if mismatches or board_mismatches or extra_connected_pads else 0
)
