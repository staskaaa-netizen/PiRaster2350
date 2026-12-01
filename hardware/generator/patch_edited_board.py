from pathlib import Path

import pcbnew


ROOT = Path(__file__).resolve().parents[1] / "PiRaster2350"
SOURCE = ROOT / "PiRaster2350-edited-input.kicad_pcb"
OUTPUT = ROOT / "PiRaster2350-edited.kicad_pcb"

board = pcbnew.LoadBoard(str(SOURCE))
footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}


def get_net(name: str):
    net_name = f"/{name}"
    net = board.FindNet(net_name)
    if net is None:
        net = pcbnew.NETINFO_ITEM(board, net_name)
        board.Add(net)
    return net


net_updates = {
    "RN6": {
        "1": "GPIO19",
        "2": "GPIO18",
        "3": "GPIO17",
        "4": "GPIO16",
        "5": "HSTX_D2_N",
        "6": "HSTX_D2_P",
        "7": "HSTX_CLK_N",
        "8": "HSTX_CLK_P",
    },
    "RN7": {
        "1": "GPIO15",
        "2": "GPIO14",
        "3": "GPIO13",
        "4": "GPIO12",
        "5": "HSTX_D0_N",
        "6": "HSTX_D0_P",
        "7": "HSTX_D1_N",
        "8": "HSTX_D1_P",
    },
}

for reference, pin_nets in net_updates.items():
    for pad in footprints[reference].Pads():
        net_name = pin_nets.get(pad.GetNumber())
        if net_name:
            pad.SetNet(get_net(net_name))

for reference in ("J5", "J10"):
    footprint = footprints.pop(reference, None)
    if footprint is not None:
        board.Remove(footprint)

pcbnew.SaveBoard(str(OUTPUT), board)
print(f"Saved {OUTPUT}")
