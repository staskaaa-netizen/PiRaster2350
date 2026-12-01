# Plan C TFT Bias

The current Plan C bias implementation is documented in
[POWER_AND_PANELS.md](POWER_AND_PANELS.md).

Summary:

- U8 AP3012 generates approximately 10.82 V AVDD using a 36k/4.7k divider.
- The AP3012 switch node drives independent positive and negative charge pumps.
- D14 and D19 are BAT54S dual Schottky packages for VGH and VGL rectification.
- VGH uses a 20 V clamp and VGL uses a 5.6 V clamp.
- VCOM uses a fixed 10 k / 5.1 k low-impedance divider.
- No VCOM trimmer is fitted; the divider gives approximately 3.66 V, within 5%.
- D22 is an unconnected DNP footprint for an optional 16 V VGH clamp.
- TP1-TP4 expose AVDD, VGH, VGL and VCOM.
- The LED backlight is a separate U10 AP3032 constant-current converter.

The THC63LVDF84C receiver circuit from the previous revision has been removed.
