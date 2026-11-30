# Plan C JLCPCB BOM Status

Checked against the LCSC catalog on 2026-11-30.

## Verified critical parts

| Function | Manufacturer part | LCSC | Package | Class | Stock |
| --- | --- | --- | --- | --- | ---: |
| TFT AVDD boost | AP3012KTR-G1 | C102618 | SOT-23-5 | Extended | 46,074 |
| LED backlight boost | AP3032KTR-G1 | C264086 | SOT-23-6 | Extended | 20,170 |
| Bias/backlight rectifiers | B5819W SL | C8598 | SOD-123 | Basic | 1,547,601 |
| VGH 16 V clamp | BZT52C16 | C2105 | SOD-123 | Extended | 1,602 |
| VGL 7.5 V clamp | BZT52C7V5 | C2121 | SOD-123 | Extended | 1,019 |
| HSTX 4x330 network | YC164-FR-07330RL | C728888 | 0603x4 | Extended | 8,967 |

## Assembly considerations

- All assembly is top-side; no bottom-side loaders are required.
- Basic parts incur no extended-part feeder loading.
- Preferred Extended parts should be checked in the JLCPCB quote because the
  preferred-part list changes.
- The Plan C design uses five Extended part types in the critical list above.
  If JLCPCB applies a non-preferred Extended loading fee, the worst-case feeder
  charge is the sum for those five types; the actual charge must be confirmed
  in the upload-time quote.
- The direct-RGB channel has no series resistor networks and requires no extra
  feeder setup.
- RN6/RN7 and J5 remain DNP for the default direct-RGB build.

## Generic passives

`BOM-stage1.csv` is the authoritative engineering BOM and now includes the new
AP3012, AP3032 and resistor-network part numbers. The generic resistors,
capacitors, headers, jumper footprints and WeAct-compatible core parts still
need their production LCSC numbers assigned from the current JLCPCB catalog
before uploading a final SMT assembly order.

This distinction is intentional: the new power and network devices have been
stock-verified, but a complete production JLC BOM cannot be called verified
while generic passives remain without LCSC numbers.

## Board-level cost risks

- One mechanically large VCOM trimmer is fitted; AVDD uses fixed resistors.
  The trimmer is through-hole and must be hand-soldered if excluded from SMT.
- The 2x10, 2 mm LVDS header is DNP by default.
- The external keypad and original IDC connectors may be hand-soldered.
- JP2 and configurable LED-current parts are selective-population items.
