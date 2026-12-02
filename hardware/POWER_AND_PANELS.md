# Plan C Power and Panel Audit

## ESP 3.3 V supply

U6 is a dedicated AMS1117-3.3 in SOT-223, supplied from the main 5 V rail.
C54 provides 10 uF local input bypass and C56 adds 22 uF input bulk; C30 and
C31 provide 100 uF bulk and 100 nF high-frequency output bypass. The 15 pF,
100 nF and 4.7 uF capacitors use Basic 0402 parts, 1 uF uses Basic 0805, and
larger values use the common 1206 land pattern. FB1 and JP5 are removed so the
ESP regulator output is not tied back to the RP2354B/panel 3.3 V rail. U5 pin
16, C18, C23 and J3 pin 8 are powered directly from this dedicated rail.

## TFT bias

The TFT bias follows the Waveshare RP2350-Touch-LCD-7 panel-voltage topology.

- U8: AP3012KTR-G1, SOT-23-5, JLC C102618.
- L3: 10 uH TDK TFM322512ALVA100MTAA, shared with L6.
- D6: B5819W rectifier.
- C32/C33/C53: 10 uF, 1 uF and 100 nF input decoupling.
- C37/C34: 22 uF and 100 nF AVDD output filtering.
- AVDD feedback: fixed R47/R86 divider, 36 k / 4.7 k, giving approximately
  10.82 V for the specified 10.65-11.05 V window.
- VGH: positive charge pump on the AP3012 switch node, current-limited by R80,
  rectified by the D14 BAT54S series pair, clamped by D16 and discharged by R83.
- VGL: negative charge pump on the AP3012 switch node, current-limited by R81,
  rectified by the D19 BAT54S series pair, clamped by D21 and discharged by R84.
- VCOM: two-resistor fixed divider R82=10 k and R85=5.1 k. No trimmer is
  fitted. The nominal value is approximately 3.66 V, within 5% of the 3.8 V
  panel target.
- D22 is an unconnected, DNP spare BZT52C16 16 V zener footprint.
- R87/C51 delay AP3012 startup.

There is one zener footprint per gate rail. Build variants change D16/D21
values; they do not fit banks of parallel voltage-option footprints.
D14/D19 use SOT-23 BAT54S packages. Their charge-pump topology follows the
Waveshare RP2350-Touch-LCD-7 design and removes the former discrete diode pairs.

Both VCOM resistors are 0402 JLC Basic parts. Change their fixed values only if
a different panel requires a different VCOM setting.

TP1-TP4 provide labelled AVDD, VGH, VGL and VCOM measurement pads.

## LED backlight

The backlight is independent from the TFT bias:

- U10: AP3032KTR-G1, SOT-23-6, JLC C264086.
- L6: 10 uH TDK TFM322512ALVA100MTAA, shared with L3.
- D9: B5819W.
- C46: 10 uF input bulk.
- C47/C52: 1 uF and 100 nF output filtering.
- FB reference: 200 mV.
- Current formula: `ILED = 0.200 V / R_FB`.

Current-setting resistor options:

| Reference | R_FB | Nominal LED current | Population |
| --- | ---: | ---: | --- |
| R57-R60 | 4 x 4.7 ohm parallel | approximately 170 mA | Fit |

Exactly one current-sense resistor is fitted. R61 is a 10 k pull-up from
`BL_EN` to +5 V, so the AP3032 is enabled by default and the former JP2 jumper
is removed. R93 places 5.1 k in series with the AP3032 pin-3 feedback input;
the regulated sense node remains `LED_FB`. C55 provides local 100 nF input
bypass at the AP3032 5 V pin.

The AP3032 has an internal open-load OVP threshold of approximately 27 V; the
supported LED string design maximum is 24 V. Do not use a string that can
approach the OVP threshold.

The 50-pin panel's integral LEDs connect directly through J4. J6 is the external
two-pin JST SM02B-BHSS backlight connector on the same output and feedback nets.
There are no selection jumpers; connect either the panel LEDs or an external
LED string, not both.

R57-R60 use Basic 0805 resistors. Removing one or more resistors reduces the
LED current.

TP7 and TP8 expose VLED+ and the LED feedback node.

## Supported 8-inch panel: EJ080NA-05B

The local EJ080NA-05B datasheet verifies:

| Rail | Panel requirement | Plan C setting |
| --- | --- | --- |
| DVDD | 3.3 V | 3.3 V |
| AVDD | 10.65-11.05 V, 10.85 V typical | R47=36 k, R86=4.7 k, approximately 10.82 V |
| VGH | 20-22 V, 21 V typical | D16 = BZT52C20, 20 V |
| VGL | -6.5 to -4.5 V, -5.5 V typical | D21 = BZT52C5V6, -5.6 V |
| VCOM | 3.6-4.0 V, 3.8 V typical | R82=10 k, R85=5.1 k, approximately 3.66 V |
| LED current | 162-198 mA | R57-R60 = 4 x 4.7 ohm, approximately 170 mA |

J4 pin order and RGB565 upper-bit mapping are verified. MODE is pulled high
through R88 for DE mode; DITHB remains high. L/R and U/D each have two 0 ohm
strap footprints: one to GND and one to 3.3 V, with only one fitted per input.
VGH and VGL each have their 100 nF high-frequency bypass at the regulated rail,
beside R83/R84.

## 10.1-inch panel audit

The available 10.1-inch datasheet in the PiRaster project is
**ER-TFT101-2**. It is not an RGB50 panel:

- Interface: single-channel LVDS.
- AVDD: 10.65-11.05 V.
- VGH: 20-22 V.
- VGL: -6.5 to -4.5 V.
- VCOM: 3.6-4.0 V.
- LED string: 8.7-10.2 V at 130-180 mA.

ER-TFT101-2 therefore cannot connect to J4 as a drop-in RGB50 panel and is not
verified for the direct-RGB Plan C connector.

No exact BuyDisplay 10.1-inch RGB50 model number or pin-level datasheet has been
identified. BuyDisplay compatibility remains unverified until that exact model
is specified. In particular, verify its VGH/VGL limits and whether its LED
cathode wiring is compatible with J4 pins 1-4.

The electrically verified 8-inch Plan C build is EJ080NA-05B. A different RGB50
panel requires a documented BOM variant for D16/D21 and the LED current resistor.
