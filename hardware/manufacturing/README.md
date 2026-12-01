# PiRaster2350 assembly files

Generated from the current saved PCB:

- `PiRaster2350_JLCPCB_BOM.csv`: grouped fitted SMT BOM.
- `PiRaster2350_JLCPCB_CPL.csv`: 104 SMT placements, board lower-left origin,
  millimetres, positive Y upward.
- `PiRaster2350_MANUAL_BOM.csv`: through-hole, module, test-pad and solder-jumper
  references excluded from the SMT CPL.
- `PiRaster2350_JLCPCB_REPORT.json`: machine-readable BOM/CPL cross-check.
- `PiRaster2350_JLCPCB_READINESS.md`: human-readable blockers and placement
  notes.
- `PiRaster2350_JLCPCB_STOCK_AUDIT.csv`: live LCSC code, class, stock and
  package audit for every BOM line.
- `PiRaster2350_JLCPCB_STOCK_AUDIT.json`: compact stock audit summary.
- `PiRaster2350_kicad_pos_raw.csv`: unmodified KiCad position export for
  comparison.

The BOM and CPL reference sets match exactly. Ten DNP footprints are excluded.
All 42 BOM groups have exact in-stock LCSC codes.

Assembly substitutions:

- L6: TDK `TFM322512ALVA100MTAA`, C1882517, 10 uH 1210, 1.4 A rated and
  1.6 A saturation.
- C30/C49: Murata `GRM31CR61A107MEA8L`, C883598, 100 uF 10 V 1206. No safe
  10 V-or-higher 220 uF part was available in the existing 1206 footprint.

JP5 has been removed. U5 pin 16 and J3 pin 1 are both connected directly to the
dedicated `+3V3_ESP` regulator output.

CPL rotations are raw KiCad rotations. Verify the uploaded JLC placement preview,
especially J7 and polarized components, before paying for assembly.
