# Plan C Power and Panel Audit

## ESP 3.3 V supply

U6 is a dedicated AMS1117-3.3 in SOT-223, supplied from the main 5 V rail.
C54 provides 10 uF input bypass; C30 and C31 provide 220 uF bulk and 100 nF
high-frequency output bypass. FB1 is removed so the ESP regulator output is
not tied back to the RP2354B/panel 3.3 V rail. JP5 still isolates ESP_VCC.

## TFT bias

The TFT bias follows the Waveshare RP2350-Touch-LCD-7 panel-voltage topology.

- U8: AP3012KTR-G1, SOT-23-5, JLC C102618.
- L3: 22 uH boost inductor, 0.9 A or greater.
- D6: B5819W rectifier.
- C32/C33/C53: 10 uF, 1 uF and 100 nF input decoupling.
- C37/C34: 22 uF and 100 nF AVDD output filtering.
- AVDD feedback: fixed R47/R86 divider, using the Waveshare 33 k / 4.7 k
  starting values (approximately 10.0 V). Change these fixed resistors if a
  particular panel requires a different AVDD setting.
- VGH: positive charge pump on the AP3012 switch node, current-limited by R80,
  rectified by the D14 BAT54S series pair, clamped by D16 and discharged by R83.
- VGL: negative charge pump on the AP3012 switch node, current-limited by R81,
  rectified by the D19 BAT54S series pair, clamped by D21 and discharged by R84.
- VCOM: unbuffered Waveshare-style divider R82/RV1/R85. R82 is 15 k,
  RV1 is a 10 k trimmer, and R85 is 6.8 k. The trimmer wiper drives VCOM
  directly, without an operational-amplifier buffer.
- R91 and R92 are optional DNP 0402 footprints that replace the two halves
  of RV1 after adjustment. Fit their measured fixed values, then remove RV1.
- R87/C51 delay AP3012 startup.

There is one zener footprint per gate rail. Build variants change D16/D21
values; they do not fit banks of parallel voltage-option footprints.
D14/D19 use SOT-23 BAT54S packages. Their charge-pump topology follows the
Waveshare RP2350-Touch-LCD-7 design and removes the former discrete diode pairs.

VCOM tuning procedure: adjust RV1 for the panel, power down and remove RV1,
measure its two end-to-wiper resistances, then fit those fixed values at
R91 and R92.

TP1-TP4 provide labelled AVDD, VGH, VGL and VCOM measurement pads.

## LED backlight

The backlight is independent from the TFT bias:

- U10: AP3032KTR-G1, SOT-23-6, JLC C264086.
- L6: 10 uH, saturation current at least 1.3 A.
- D9: B5819W.
- C46: 10 uF input bulk.
- C47/C52: 1 uF and 100 nF output filtering.
- FB reference: 200 mV.
- Current formula: `ILED = 0.200 V / R_FB`.

Current-setting resistor options:

| Reference | R_FB | Nominal LED current | Population |
| --- | ---: | ---: | --- |
| R57 | 1.1 ohm | 182 mA | Fit |
| R58 | 1.2 ohm | 167 mA | DNP |
| R59 | 1.4 ohm | 143 mA | DNP |
| R60 | 0.68 ohm | 294 mA | DNP |

Exactly one resistor is fitted. JP2 provides a hardware enable. The AP3032 has
an internal open-load OVP threshold of approximately 27 V; the supported LED
string design maximum is 24 V. Do not use a string that can approach the OVP
threshold.

The 50-pin panel's integral LEDs connect directly through J4. There is no
external backlight connector or panel/external LED selection jumper.

R57-R60 use 0805 packages. Their worst-case dissipation is approximately
59 mW with R60 at the 294 mA setting, giving adequate margin in 0805.

TP7 and TP8 expose VLED+ and the LED feedback node.

## Supported 8-inch panel: EJ080NA-05B

The local EJ080NA-05B datasheet verifies:

| Rail | Panel requirement | Plan C setting |
| --- | --- | --- |
| DVDD | 3.3 V | 3.3 V |
| AVDD | 10.2-10.6 V, 10.4 V typical | start with fixed R47=33 k, R86=4.7 k; adjust for the fitted panel |
| VGH | 15.5-16.5 V | D16 = 16 V |
| VGL | -7.5 to -6.5 V | D21 = 7.5 V |
| VCOM | 3.5-4.5 V | trim RV1 |
| LED current | 162-198 mA | R57 = 1.1 ohm, 182 mA |

J4 pin order and RGB565 upper-bit mapping are verified. MODE is pulled high
through R88 for DE mode; DITHB remains high.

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
