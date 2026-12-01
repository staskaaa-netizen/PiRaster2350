# Plan C JLCPCB BOM Status

Checked against the LCSC catalog on 2026-12-01.

See [JLC_BASIC_AUDIT.md](JLC_BASIC_AUDIT.md) for the live 2026-12-01
Basic/Extended audit, exact LCSC matches and parts with no Basic equivalent.

## Verified critical parts

| Function | Manufacturer part | LCSC | Package | Class | Stock |
| --- | --- | --- | --- | --- | ---: |
| TFT AVDD boost | AP3012KTR-G1 | C102618 | SOT-23-5 | Extended | 46,074 |
| LED backlight boost | AP3032KTR-G1 | C264086 | SOT-23-6 | Extended | 20,170 |
| Bias/backlight rectifiers | B5819W SL | C8598 | SOD-123 | Basic | 1,547,601 |
| VGH 20 V clamp | BZT52C20 | C2107 | SOD-123 | Extended | 6,160 |
| VGL 5.6 V clamp | BZT52C5V6 | C2119 | SOD-123 | Extended | 55,643 |
| Spare 16 V VGH clamp | BZT52C16 | C2105 | SOD-123 | Extended, DNP | 1,579 |
| HSTX 4x330 network | YC164-FR-07330RL | C728888 | 0603x4 | Extended | 8,967 |
| 3.3 uH regulator inductor | CKCS201610-3.3uH/M | C5120855 | 2.0x1.6 mm | Extended | 1,870 |
| 22 uH TFT-bias inductor | LQH32PN220MN0L | C113081 | 1210 | Extended | 4,157 |
| 10 uH backlight inductor | TFM322512ALVA100MTAA | C1882517 | 1210 | Extended | 1,329 |
| 100 uF 10 V bulk capacitor | GRM31CR61A107MEA8L | C883598 | 1206 | Extended | 69,942 |

## Assembly considerations

- All assembly is top-side; no bottom-side loaders are required.
- 15 pF uses Basic 0402 C1548, 100 nF uses Basic 0402 C1525, 4.7 uF uses Basic
  0402 C23733, 1 uF uses Basic 0805 C28323 except C45/C51 on Basic 0402 C52923,
  and larger capacitors use 1206.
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
- C30 and C49 use 100 uF 10 V 1206 parts. The original 220 uF value was reduced
  because no 10 V-or-higher 220 uF part exists in the current 1206 footprint.
  This keeps the routed pads unchanged and avoids a 6.3 V capacitor on the 5 V
  input rail.

## Generic passives

`BOM-stage1.csv` is the authoritative engineering BOM. The SMT assembly
extract in `manufacturing/` maps every fitted SMT reference to an LCSC part.

## Board-level cost risks

- One mechanically large VCOM trimmer is fitted; AVDD uses fixed resistors.
  The trimmer is through-hole and must be hand-soldered if excluded from SMT.
- The 2x10, 2 mm LVDS header is DNP by default.
- The external keypad and original IDC connectors may be hand-soldered.
- R57/R58 are the LED-current population choice; do not fit both.
- R94/R95 are optional scan-direction high straps; fit only one per input.
- D23/D24 are Basic red/green 0805 GPIO3/GPIO4 status LEDs.
- SW1/SW2 use Basic TS-1088 / C720477 instead of the unavailable TL3342.
