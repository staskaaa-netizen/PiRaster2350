# PiRaster2350 Plan C GPIO Allocation

This is the authoritative Plan C GPIO contract. GPIO numbers are RP2350B GPIO
numbers, not Pico module physical pin numbers. U1 pin numbers are the QFN-80
package pin numbers used by the PCB.

| GPIO | U1 pin | Net | Function |
| ---: | ---: | --- | --- |
| 0 | 77 | GPIO0 | Reserved / existing DNP option |
| 1 | 78 | GPIO1 | Reserved |
| 2 | 79 | GPIO2 | Reserved |
| 3 | 80 | GPIO3 | STATUS_RED, active high |
| 4 | 1 | GPIO4 | STATUS_GREEN, active high |
| 5 | 2 | GPIO5 | Reserved |
| 6 | 3 | GPIO6 | VIDEO0 input through U7 |
| 7 | 4 | GPIO7 | VIDEO1 input through U7 |
| 8 | 6 | GPIO8 | VIDEO2 input through U7 |
| 9 | 7 | GPIO9 | VIDEO3 input through U7 |
| 10 | 8 | GPIO10 | VIDEO_HS input through U7 |
| 11 | 9 | GPIO11 | VIDEO_VS input through U7 |
| 12 | 11 | GPIO12 | HSTX D0_P |
| 13 | 12 | GPIO13 | HSTX D0_N |
| 14 | 13 | GPIO14 | HSTX D1_P |
| 15 | 14 | GPIO15 | HSTX D1_N |
| 16 | 16 | GPIO16 | HSTX D2_P |
| 17 | 17 | GPIO17 | HSTX D2_N |
| 18 | 18 | GPIO18 | HSTX CLK_P |
| 19 | 19 | GPIO19 | HSTX CLK_N |
| 20 | 20 | LCD_DCLK | LCD PCLK |
| 21 | 21 | LCD_R3 | LCD R3 |
| 22 | 22 | LCD_R4 | LCD R4 |
| 23 | 23 | LCD_R5 | LCD R5 |
| 24 | 25 | LCD_R6 | LCD R6 |
| 25 | 26 | LCD_R7 | LCD R7 |
| 26 | 27 | LCD_G2 | LCD G2 |
| 27 | 28 | LCD_G3 | LCD G3 |
| 28 | 36 | LCD_G4 | LCD G4 |
| 29 | 37 | LCD_G5 | LCD G5 |
| 30 | 38 | LCD_G6 | LCD G6 |
| 31 | 39 | LCD_G7 | LCD G7 |
| 32 | 40 | LCD_B3 | LCD B3 |
| 33 | 42 | LCD_B4 | LCD B4 |
| 34 | 43 | LCD_B5 | LCD B5 |
| 35 | 44 | LCD_B6 | LCD B6 |
| 36 | 45 | LCD_B7 | LCD B7 |
| 37 | 46 | LCD_HS | LCD HSYNC |
| 38 | 47 | LCD_VS | LCD VSYNC |
| 39 | 48 | LCD_DE | LCD DE |
| 40 | 49 | GPIO40_ADC0 | Reserved ADC/expansion |
| 41 | 52 | GPIO41_ADC1 | Reserved ADC/expansion |
| 42 | 53 | GPIO42_ADC2 | Reserved ADC/expansion |
| 43 | 54 | GPIO43_ADC3 | Reserved ADC/expansion |
| 44 | 55 | GPIO44_ADC4 | Reserved ADC/expansion |
| 45 | 56 | GPIO45_ADC5 | Reserved ADC/expansion |
| 46 | 57 | GPIO46_ADC6 | JP8 open solder jumper to GND |
| 47 | 58 | GPIO47_ADC7 | JP7 open solder jumper to GND |

## PIO/DMA feasibility

The direct RGB565 bus uses the contiguous GPIO20-GPIO39 range:

- 20 consecutive GPIOs.
- Four timing signals.
- Five blue, six green and five red colour bits.

This permutation has zero straight-line crossings between U1 and J4. The range
fits within one RP2350 PIO pin window and can be driven from DMA-fed PIO FIFOs.
Firmware must serialize the 16-bit RGB565 value into this physical 20-bit
layout.

## Backend exclusivity

Direct RGB and native HSTX use disjoint GPIO ranges. Firmware must disable PIO
RGB output before enabling HSTX, and vice versa. The LVDS connector and series
networks are DNP by default for the direct-RGB configuration.
