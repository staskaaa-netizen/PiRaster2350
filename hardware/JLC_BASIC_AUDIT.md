# Plan C JLCPCB Basic audit

Audit date: 2026-12-01.

`Basic` means no extended-part feeder-loading charge. The component price and
assembly charge still apply. JLC classifications and stock can change.

## Basic matches already compatible with Plan C

| Plan C group | Value and package | LCSC | Notes |
| --- | --- | --- | --- |
| C25-C28, C33, C40, C41, C47 | 1 uF 0805 | C28323 | JLC Basic |
| C45, C51 | 1 uF 0402 | C52923 | JLC Basic |
| C2, C8, C10-C18, C20-C23, C29, C31, C34, C38, C39, C42-C44, C48, C52, C53, C55 | 100 nF 0402 | C1525 | JLC Basic |
| C3, C4 | 15 pF 0402 | C1548 | JLC Basic |
| C6, C7, C9 | 4.7 uF 0402 | C23733 | JLC Basic |
| C1, C5, C19, C32, C46, C54 | 10 uF 1206 | C13585 | JLC Basic |
| C37, C50, C56 | 22 uF 25 V 1206 | C12891 | JLC Basic |
| R9, R10, R89, R90, R94, R95 | 0 ohm 0402 | C17168 | JLC Basic |
| R2, R4, R6, R80, R81, R96, R97 | 1 kohm 0402 | C11702 | JLC Basic |
| R1, R42, R61, R82, R85, R87, R88 | 10 kohm 0402 | C25744 | JLC Basic |
| R83, R84 | 100 kohm 0402 | C25741 | JLC Basic |
| R3 | 33 ohm 0402 | C25105 | JLC Basic |
| R17, R18, R93 | 5.1 kohm 0402 | C25905 | JLC Basic |
| R86 | 4.7 kohm 0402 | C25900 | JLC Basic |
| D1 | SS34 SMA | C8678 | JLC Basic |
| D6, D9 | B5819W SOD-123 | C8598 | JLC Basic |
| D23 | Red 0805 LED | C84256 | JLC Basic; GPIO3 status |
| D24 | Green 0805 LED | C2297 | JLC Basic; GPIO4 status |
| U6 | AMS1117-3.3 SOT-223 | C6186 | JLC Basic |
| X1 | 12 MHz SMD3225-4P | C9002 | JLC Basic |

## No exact Basic part in the current package

| Plan C group | Current value/package | Finding | Basic option |
| --- | --- | --- | --- |
| R7, R8 | 27 ohm 0402 | No Basic 0402 or 0805 match found | Extended: C25100 |
| R47 | 36 kohm 0402 | No Basic match found | Extended C43676 |
| R57 | 1.1 ohm 0805 | No Basic match found | Extended: C17376 |
| R58 | 1.2 ohm 0805, DNP | No Basic match found | Extended: C17381 |
| C30, C49 | 100 uF 10 V 1206 | No Basic match found | Extended C883598 |
| U2 | NCP1117ST33T3G SOT-223 | Current exact part is Extended | Fit AMS1117 C6186 instead if acceptable |
| U5 | MAX3232ESE+ SOIC-16 | Extended C143435, in stock | None found |
| U7 | SN74LVC541ADWR SOIC-20W | Extended C2652110, in stock | None found |
| U8 | AP3012KTR-G1 SOT-23-5 | Extended C102618 | None found |
| U10 | AP3032KTR-G1 SOT-23-6 | Extended C264086 | None found |
| D3 | SMBJ5.0A SMB | Extended C113974 | None found |
| D14, D19 | BAT54S SOT-23 | Extended C19726 | None found |
| D16 | BZT52C20 SOD-123 | Extended C2107 | None found |
| D21 | BZT52C5V6 SOD-123 | Extended C2119 | None found |
| D22 | BZT52C16 SOD-123, DNP spare | Extended C2105 | None found |
| RN6, RN7 | 4x330 ohm 0603x4 | Extended C728888 | None found |
| L1 | 3.3 uH 2016 | No Basic match found | Extended options require electrical check |
| L3 | 22 uH 1210 | No Basic match found | Extended options require saturation check |
| L6 | 10 uH 1210 | No Basic match found | Extended C1882517, 1.4 A rated / 1.6 A saturation |
| F1 | 2 A resettable fuse 1206 | No Basic match found | Extended options in stock |
| J4 | FPC-05FB-50PH20 | Extended C2856838 | None found |
| J6 | JST SM02B-BHSS-1-TB 2-pin 3.5 mm | Extended C485339, in stock | None found |
| J7 | USB4105-GF-A USB-C | Extended C3020560 | None found |
| SW1, SW2 | TS-1088-AR02016 4x3 mm switch | Basic C720477, approximately 639k stock | Exact KiCad footprint available |

## Important uCNC audit change

The older uCNC snapshot listed `74HC165D` C5613 as Basic. The live JLCPCB query
on 2026-12-01 now reports C5613 as Extended, so old classification files must
not be treated as permanent.

Raw exact-code results are in `JLC_AUDIT.csv`.

The uCNC 100 nF part C49678 is Basic but is 0805. Plan C uses the 0402 Basic
part C1525 instead.
