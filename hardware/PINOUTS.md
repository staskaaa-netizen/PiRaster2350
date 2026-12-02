# Plan C Connector Pinouts

## J1 - original Siemens-style IDC16 video input

| Pin | Signal | Pin | Signal |
| ---: | --- | ---: | --- |
| 1 | +15 V reserved | 2 | +15 V reserved |
| 3 | +5 V input | 4 | +5 V input |
| 5 | GND | 6 | VIDEO0 |
| 7 | GND | 8 | VIDEO1 |
| 9 | GND | 10 | VIDEO2 |
| 11 | GND | 12 | VIDEO3 |
| 13 | GND | 14 | VIDEO_HS |
| 15 | GND | 16 | VIDEO_VS |

U7 buffers these six signals into GPIO1-GPIO6.

## J2 - IDC26 / RS232

| J2 pin | Signal |
| ---: | --- |
| 2 | RS232_TXD |
| 3 | RS232_RXD |
| 4 | RS232_RTS |
| 5 | RS232_CTS |
| 7 | GND |

The second MAX3232 channel carries RTS/CTS. Other pins are unused. Confirm the
DB25 ribbon mapping before fabrication.

## J3 - ESP-01 / ESP-01S

| Pin | Signal |
| ---: | --- |
| 1 | GND |
| 2 | GPIO2 / `ESP_CTS` |
| 3 | GPIO0 / `ESP_RTS` / boot jumper |
| 4 | RXD / `ESP_RXD` |
| 5 | TXD / `ESP_TXD` |
| 6 | CH_PD / `ESP_CHPD` |
| 7 | RST / `ESP_RST` |
| 8 | +3V3_ESP |

This follows the standard ESP-01/ESP-01S module pin order. Pull GPIO0 low
during reset to enter the bootloader.

## J4 - RGB50 TFT panel

J4 is the 50-pin FPC connector `FPC-05FB-50PH20`, JLCPCB C2856838.

| Pin | Signal | Pin | Signal |
| ---: | --- | ---: | --- |
| 1-2 | LED+ | 3-4 | LED- |
| 5 | GND | 6 | VCOM |
| 7 | DVDD 3.3 V | 8 | MODE, 10k pull-up to 3.3 V |
| 9 | DE | 10 | VSYNC |
| 11 | HSYNC | 12-16 | B7-B3 |
| 17-19 | GND, B2-B0 unused | 20-25 | G7-G2 |
| 26-27 | G1-G0 unused | 28-32 | R7-R3 |
| 33-35 | R2-R0 unused | 36 | GND |
| 37 | PCLK | 38 | GND |
| 39 | L/R | 40 | U/D |
| 41 | VGH | 42 | VGL |
| 43 | AVDD | 44 | RESET |
| 45 | NC | 46 | VCOM |
| 47 | DITHB = 3.3 V | 48 | GND |
| 49-50 | NC |  |  |

This connector is verified for EJ080NA-05B and is not compatible with the
available ER-TFT101-2 LVDS module.

R88 pulls MODE high, selecting DE timing mode as in the Waveshare reference.

L/R and U/D each have low and high 0 ohm strap footprints. Fit exactly one per
signal for the required panel orientation.

## J5 - optional native HSTX LVDS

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
| 17-20 | NC |  |  |

J5 is a 2x10, 2 mm-pitch vertical header and is DNP by default.

## J6 - external LED backlight

JST `SM02B-BHSS-1-TB(LF)(SN)`, 2-pin 3.5 mm right-angle SMD, LCSC C485339.

| Pin | Signal |
| ---: | --- |
| 1 | LED- current feedback (`LED_FB`) |
| 2 | LED+ (`LCD_LED_P`) |

J6 and J4's integral-LED pins share the same nets. Connect only one LED load.

## JP9 - optional D22 VGH clamp

Open solder jumper in series with the optional D22 16 V zener. Fit D22 and
bridge JP9 only when the lower-voltage clamp is required. D16 remains the
normal fitted 20 V VGH clamp.

## J55 - GPIO expansion

2.54 mm 1x6 pin header:

| Pin | Signal |
| ---: | --- |
| 1 | GPIO45 / ADC5 |
| 2 | GPIO44 / ADC4 |
| 3 | GPIO43 / ADC3 |
| 4 | GPIO42 / ADC2 |
| 5 | GND |
| 6 | +3V3 |

## J7 - USB-A programming edge

Four exposed PCB edge contacts provide firmware programming only:

| Contact | Signal |
| ---: | --- |
| A4 (pad 1) | +5 V / VBUS |
| A7 (pad 2) | USB D− |
| A6 (pad 3) | USB D+ |
| A1 (pad 4) | GND |

The connector requires 2.0 mm board thickness and ENIG finish. It is excluded
from BOM and placement files.

