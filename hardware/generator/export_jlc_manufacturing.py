from __future__ import annotations

import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path

import pcbnew


PROJECT = Path(__file__).resolve().parents[1]
BOARD_PATH = PROJECT / "PiRaster2350.kicad_pcb"
BOM_PATH = PROJECT / "BOM-stage1.csv"
OUTPUT_DIR = PROJECT / "manufacturing"

MANUAL_REFS = {f"TP{index}" for index in range(1, 9)} | {
    f"JP{index}" for index in range(6, 10)
}
EXCLUDED_REFS = {"J7"}

SPECIAL_LCSC = {
    "U1": "C39843328",
    "U5": "C521169",
    "C18": "C883598",
    "C30": "C883598",
    "C31": "C883598",
    "C49": "C883598",
    "D1": "C8678",
    "D3": "C113974",
    "D6": "C8598",
    "D9": "C8598",
    "D14": "C19726",
    "D16": "C2107",
    "D19": "C19726",
    "D21": "C2119",
    "D23": "C84256",
    "D24": "C2297",
    "F1": "C70085",
    "J4": "C2856838",
    "J6": "C485339",
    "L1": "C5120855",
    "L3": "C113081",
    "L6": "C1882517",
    "RN6": "C12018",
    "RN7": "C12018",
    "SW1": "C720477",
    "SW2": "C720477",
    "U2": "C26537",
    "U5": "C143435",
    "U6": "C6186",
    "U7": "C2652110",
    "U8": "C102618",
    "U10": "C264086",
    "X1": "C9002",
}

ASSEMBLY_VALUE_OVERRIDES = {
    "C18": "100u",
    "C30": "100u",
    "C31": "100u",
    "C49": "100u",
    "SW1": "TS-1088-AR02016",
    "SW2": "TS-1088-AR02016",
}

RESISTOR_LCSC = {
    "0": "C17168",
    "0R": "C17168",
    "1k": "C11702",
    "10k": "C25744",
    "100k": "C25741",
    "33": "C25105",
    "5.1k": "C25905",
    "4.7k": "C25900",
    "27": "C25100",
    "36k": "C43676",
    "33k": "C25779",
    "3.3k": "C25890",
    "1.1": "C17376",
}


def natural_key(value: str):
    return [int(token) if token.isdigit() else token for token in re.split(r"(\d+)", value)]


def footprint_name(footprint: pcbnew.FOOTPRINT) -> str:
    return str(footprint.GetFPID().GetLibItemName())


def board_edges(board: pcbnew.BOARD) -> tuple[float, float, float, float]:
    xs = []
    ys = []
    for drawing in board.GetDrawings():
        if drawing.GetLayer() != pcbnew.Edge_Cuts:
            continue
        for point in (drawing.GetStart(), drawing.GetEnd()):
            xs.append(point.x)
            ys.append(point.y)
    if not xs or not ys:
        raise RuntimeError("No board Edge.Cuts geometry found")
    return min(xs) / 1e6, min(ys) / 1e6, max(xs) / 1e6, max(ys) / 1e6


def pad_kinds(footprint: pcbnew.FOOTPRINT) -> set[int]:
    return {
        pad.GetAttribute()
        for pad in footprint.Pads()
        if pad.GetNumber()
    }


def choose_lcsc(ref: str, value: str, default_lcsc: str) -> str:
    if default_lcsc:
        return default_lcsc
    if ref in SPECIAL_LCSC:
        return SPECIAL_LCSC[ref]
    if ref.startswith("C") and ref[1:].isdigit():
        if ref in {"C45", "C51"}:
            return "C52923"
        return {
            "15p": "C1548",
            "100n": "C1525",
            "1u": "C28323",
            "4.7u": "C23733",
            "10u": "C13585",
            "22u": "C12891",
        }.get(value, "")
    if ref.startswith("R") and ref[1:].isdigit():
        return RESISTOR_LCSC.get(value, "")
    return ""


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    board = pcbnew.LoadBoard(str(BOARD_PATH))
    left, top, right, bottom = board_edges(board)

    bom_rows = {}
    with BOM_PATH.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            bom_rows[row["Reference"]] = row

    placement_rows = []
    smt_refs = set()
    manual_rows = []
    dnp_rows = []
    excluded_refs = []
    mixed_refs = []
    missing_models = []
    outside_refs = []

    for footprint in sorted(board.GetFootprints(), key=lambda f: natural_key(f.GetReference())):
        ref = footprint.GetReference()
        if not ref:
            continue
        bom = bom_rows.get(ref, {})
        attrs = footprint.GetAttributes()
        kinds = pad_kinds(footprint)
        is_dnp = bool(attrs & pcbnew.FP_DNP)
        is_manual = ref in MANUAL_REFS or not kinds or kinds == {pcbnew.PAD_ATTRIB_PTH}
        is_mixed = pcbnew.PAD_ATTRIB_SMD in kinds and pcbnew.PAD_ATTRIB_PTH in kinds
        value = footprint.GetValue()
        assembly_value = ASSEMBLY_VALUE_OVERRIDES.get(ref, value)
        lcsc = choose_lcsc(ref, assembly_value, bom.get("LCSC", ""))

        if ref in EXCLUDED_REFS:
            excluded_refs.append(ref)
            continue

        x = (footprint.GetPosition().x / 1e6) - left
        y = bottom - (footprint.GetPosition().y / 1e6)
        rotation = footprint.GetOrientationDegrees() % 360
        side = "Top" if footprint.GetLayer() == pcbnew.F_Cu else "Bottom"
        inside = (
            left <= footprint.GetPosition().x / 1e6 <= right
            and top <= footprint.GetPosition().y / 1e6 <= bottom
        )
        if not inside:
            outside_refs.append(ref)
        if is_dnp:
            status = "DNP"
            dnp_rows.append(
                {"Reference": ref, "Value": value, "Footprint": footprint_name(footprint)}
            )
        elif is_manual:
            status = "MANUAL"
            manual_rows.append(
                {
                    "Reference": ref,
                    "Value": value,
                    "Footprint": footprint_name(footprint),
                    "Reason": "through-hole, module, test pad or solder jumper",
                }
            )
        else:
            status = "SMT"
            smt_refs.add(ref)
            placement_rows.append(
                {
                    "Designator": ref,
                    "Mid X": f"{x:.4f}mm",
                    "Mid Y": f"{y:.4f}mm",
                    "Layer": side,
                    "Rotation": f"{rotation:.3f}",
                }
            )
            if is_mixed:
                mixed_refs.append(ref)
            if not list(footprint.Models()):
                missing_models.append(ref)

        if status == "SMT" and is_mixed:
            status = "SMT_MIXED"
        placement_rows[-1]["Status"] = status if placement_rows else status

    placement_fields = ["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]
    with (OUTPUT_DIR / "PiRaster2350_JLCPCB_CPL.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=placement_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(placement_rows)

    grouped = defaultdict(list)
    for ref in smt_refs:
        footprint = next(
            item for item in board.GetFootprints() if item.GetReference() == ref
        )
        bom = bom_rows.get(ref, {})
        value = footprint.GetValue()
        assembly_value = ASSEMBLY_VALUE_OVERRIDES.get(ref, value)
        lcsc = choose_lcsc(ref, assembly_value, bom.get("LCSC", "")) or "TBD"
        grouped[(assembly_value, footprint_name(footprint), lcsc)].append(ref)

    bom_fields = ["Comment", "Designator", "Footprint", "JLCPCB Part #"]
    bom_output = []
    for (value, package, lcsc), refs in sorted(grouped.items()):
        bom_output.append(
            {
                "Comment": value,
                "Designator": ",".join(sorted(refs, key=natural_key)),
                "Footprint": package,
                "JLCPCB Part #": lcsc,
            }
        )
    with (OUTPUT_DIR / "PiRaster2350_JLCPCB_BOM.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=bom_fields)
        writer.writeheader()
        writer.writerows(bom_output)

    with (OUTPUT_DIR / "PiRaster2350_MANUAL_BOM.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["Reference", "Value", "Footprint", "Reason"]
        )
        writer.writeheader()
        writer.writerows(manual_rows)

    missing_groups = [
        row for row in bom_output if row["JLCPCB Part #"] == "TBD"
    ]
    bom_refs = {
        reference
        for row in bom_output
        for reference in row["Designator"].split(",")
    }
    cpl_refs = {row["Designator"] for row in placement_rows}
    report = {
        "board": str(BOARD_PATH),
        "coordinate_origin": "board lower-left; positive Y upward",
        "footprints": len(list(board.GetFootprints())),
        "smt_placements": len(placement_rows),
        "bom_groups": len(bom_output),
        "dnp_references": len(dnp_rows),
        "manual_references": len(manual_rows),
        "excluded_references": excluded_refs,
        "mixed_smt_through_hole_references": mixed_refs,
        "missing_lcsc_groups": len(missing_groups),
        "missing_lcsc_refs": [row["Designator"] for row in missing_groups],
        "cpl_refs_missing_from_bom": sorted(cpl_refs - bom_refs, key=natural_key),
        "bom_refs_missing_from_cpl": sorted(bom_refs - cpl_refs, key=natural_key),
        "references_outside_board": outside_refs,
        "smd_references_without_3d_model": missing_models,
    }
    (OUTPUT_DIR / "PiRaster2350_JLCPCB_REPORT.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )

    readiness = [
        "# PiRaster2350 JLCPCB assembly readiness",
        "",
        f"- Board footprints: {report['footprints']}",
        f"- SMT placements in CPL: {report['smt_placements']}",
        f"- Grouped JLC BOM lines: {report['bom_groups']}",
        f"- DNP footprints excluded: {report['dnp_references']}",
        f"- Manual/non-SMT footprints excluded: {report['manual_references']}",
        f"- Missing LCSC BOM groups: {report['missing_lcsc_groups']}",
            f"- CPL refs missing from BOM: {', '.join(report['cpl_refs_missing_from_bom']) or 'none'}",
            f"- BOM refs missing from CPL: {', '.join(report['bom_refs_missing_from_cpl']) or 'none'}",
        "",
        "## Missing LCSC assignments",
        "",
    ]
    if missing_groups:
        for row in missing_groups:
            readiness.append(
                f"- {row['Comment']} / {row['Footprint']}: {row['Designator']}"
            )
    else:
        readiness.append("- None")
    readiness.extend(
        [
            "",
            "## Placement notes",
            "",
            f"- Mixed SMT/through-hole footprints requiring review: {', '.join(mixed_refs) or 'none'}",
            f"- References outside board outline: {', '.join(outside_refs) or 'none'}",
            f"- SMT footprints without 3D model: {', '.join(missing_models) or 'none'}",
            "- CPL rotations are raw KiCad rotations; verify the JLC placement preview.",
            "- DNP and manual rows are excluded from the JLC CPL.",
        ]
    )
    (OUTPUT_DIR / "PiRaster2350_JLCPCB_READINESS.md").write_text(
        "\n".join(readiness) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
