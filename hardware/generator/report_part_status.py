from __future__ import annotations

import csv
import os
import re
from pathlib import Path

import pcbnew


PROJECT = Path(os.environ.get("PIRASTER_PROJECT", Path(__file__).resolve().parents[1])).resolve()
BOARD_PATH = PROJECT / "PiRaster2350.kicad_pcb"
MANUFACTURING = PROJECT / "manufacturing"


def natural_key(value: str):
    return [int(token) if token.isdigit() else token for token in re.split(r"(\d+)", value)]


def csv_refs(path: Path, field: str) -> set[str]:
    with path.open(newline="", encoding="utf-8") as handle:
        return {
            reference
            for row in csv.DictReader(handle)
            for reference in row[field].split(",")
            if reference
        }


def main() -> None:
    board = pcbnew.LoadBoard(str(BOARD_PATH))
    board_refs = {
        footprint.GetReference()
        for footprint in board.GetFootprints()
        if footprint.GetReference()
    }
    dnp_refs = {
        footprint.GetReference()
        for footprint in board.GetFootprints()
        if footprint.GetAttributes() & pcbnew.FP_DNP
    }
    smt_refs = csv_refs(MANUFACTURING / "PiRaster2350_JLCPCB_CPL.csv", "Designator")
    manual_refs = csv_refs(MANUFACTURING / "PiRaster2350_MANUAL_BOM.csv", "Reference")
    bom_refs = csv_refs(MANUFACTURING / "PiRaster2350_JLCPCB_BOM.csv", "Designator")

    covered = smt_refs | manual_refs | dnp_refs
    print(f"board={len(board_refs)} smt={len(smt_refs)} manual={len(manual_refs)} dnp={len(dnp_refs)}")
    print(f"unclassified_board_parts={sorted(board_refs - covered, key=natural_key)}")
    print(f"references_not_on_board={sorted(covered - board_refs, key=natural_key)}")
    print(f"bom_cpl_difference={sorted(bom_refs ^ smt_refs, key=natural_key)}")
    print(f"overlapping_smt_manual={sorted(smt_refs & manual_refs, key=natural_key)}")
    print(f"dnp={','.join(sorted(dnp_refs, key=natural_key))}")


if __name__ == "__main__":
    main()
