# Plan C TFT Bias

The current Plan C bias implementation is documented in
[POWER_AND_PANELS.md](POWER_AND_PANELS.md).

Summary:

- U8 AP3012 generates fixed AVDD using the Waveshare 33k/4.7k divider.
- The AP3012 switch node drives independent positive and negative charge pumps.
- D14 and D19 are BAT54S dual Schottky packages for VGH and VGL rectification.
- VGH and VGL each have one zener footprint selected for the supported panel.
- VCOM uses the Waveshare unbuffered 15 k / 10 k trimmer / 6.8 k divider.
- DNP R91/R92 allow the tuned RV1 halves to be replaced with fixed resistors.
- TP1-TP4 expose AVDD, VGH, VGL and VCOM.
- The LED backlight is a separate U10 AP3032 constant-current converter.

The THC63LVDF84C receiver circuit from the previous revision has been removed.
