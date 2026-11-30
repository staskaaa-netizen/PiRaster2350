# Plan C Video Mapping

## Direct RGB565 backend

The 50-pin panel connector J4 is driven directly from RP2350B GPIO20-39. As in
the Waveshare reference, there are no series resistor networks on this dedicated
point-to-point RGB channel.

| Signal group | GPIO | LCD net | J4 pin |
| --- | --- | --- | --- |
| PCLK | GP20 | LCD_DCLK | 37 |
| Red R3-R7 | GP21-GP25 | LCD_R3-LCD_R7 | 32-28 |
| Green G2-G7 | GP26-GP31 | LCD_G2-LCD_G7 | 25-20 |
| Blue B3-B7 | GP32-GP36 | LCD_B3-LCD_B7 | 16-12 |
| HSYNC | GP37 | LCD_HS | 11 |
| VSYNC | GP38 | LCD_VS | 10 |
| DE | GP39 | LCD_DE | 9 |

The panel LSBs B0-B2, G0-G1 and R0-R2 are grounded. This is a 16-bit RGB565
interface with the active colour bits placed on the panel's upper colour
inputs.

The GPIO20-GPIO39 range is contiguous and the assignment has zero straight-line
crossings between U1 and J4. Firmware can therefore drive the bus with PIO and
DMA using one contiguous 20-pin output window and one DMA-fed line buffer.

## Optional native HSTX backend

The HSTX mapping follows the proven uCNC board:

| HSTX pair | GPIO | J5 pins |
| --- | --- | --- |
| D0_N / D0_P | GP13 / GP12 | 7 / 8 |
| D1_N / D1_P | GP15 / GP14 | 9 / 10 |
| D2_N / D2_P | GP17 / GP16 | 11 / 12 |
| CLK_N / CLK_P | GP19 / GP18 | 15 / 16 |

J5 is the uCNC-compatible 2x10, 2 mm-pitch connector:

| Pin | Net | Pin | Net |
| ---: | --- | ---: | --- |
| 1 | +3.3 V | 2 | +3.3 V |
| 3 | +3.3 V | 4 | GND |
| 5 | GND | 6 | GND |
| 7 | D0_N | 8 | D0_P |
| 9 | D1_N | 10 | D1_P |
| 11 | D2_N | 12 | D2_P |
| 13 | GND | 14 | GND |
| 15 | CLK_N | 16 | CLK_P |
| 17 | NC | 18 | NC |
| 19 | NC | 20 | NC |

RN6 and RN7 are 4x330 ohm series networks. RN6 carries D2 and CLK; RN7 carries
D0 and D1. The element order follows the verified uCNC connection and swaps P/N
position physically, so firmware must apply the corresponding HSTX polarity
configuration.

There is no transmitter-side 100 ohm termination. RN6, RN7 and J5 are DNP by
default. Populate them only for an LVDS output build.

## Backend selection

The direct RGB and HSTX buses are independent. Firmware must ensure that only
one backend is active and must tri-state or stop the unused interface before
enabling the other.
