# PiRaster2350 Plan C

Status: **main hardware plan; logical placement, unrouted**. The superseded
single-board LVDS adapter and THC63-based revision are retired.

## Architecture

- RP2354B A4 with integrated 2 MB flash.
- Direct RGB565 output on GPIO20-39 for a 50-pin RGB panel.
- Optional native HSTX LVDS output on GPIO12-19.
- THC63LVDF84C and its 100 ohm receiver-side terminations are removed.
- SN74LVC541ADWR six-channel TTL video input retained on GPIO1-6.
- Independent MAX3232E / external ESP-01 wireless subsystem retained, with a
  dedicated AMS1117-3.3 regulator for the ESP rail.
- TFT bias uses AP3012; LED backlight uses AP3032.
- Four on-board buttons and a parallel external keypad connector.

Only one video backend may be active at a time. The direct RGB and HSTX buses
are electrically independent, so this is enforced by firmware configuration
and by the DNP population choice for the LVDS option.

## Board rules

- 150 x 90 mm outline.
- Exactly two copper layers.
- All components on the top side.
- No tracks, vias or copper zones.
- Routing remains manual.
- Schematic ERC: 0 violations.
- Schematic/PCB connected-pad mismatches: 0.

## Direct RGB565

The Waveshare RGB565 GPIO bank is retained, but equivalent bits are permuted
globally across GPIO20-GPIO39 to eliminate point-to-point crossings:

| GPIO | Signal |
| --- | --- |
| GP20 | LCD_PCLK |
| GP21-GP25 | LCD_R3-R7 |
| GP26-GP31 | LCD_G2-G7 |
| GP32-GP36 | LCD_B3-B7 |
| GP37 | LCD_HSYNC |
| GP38 | LCD_VSYNC |
| GP39 | LCD_DE |

The 20 signals connect directly from the RP2354B GPIOs to J4, matching the
dedicated RGB channel in the Waveshare reference. There are no series resistor
networks on this point-to-point interface.

The direct RGB bus remains contiguous from GPIO20 through GPIO39, allowing
PIO/DMA driving with a single pin range. The measured U1-to-J4 straight-line
fanout has zero crossings. Full RGB565 is supported; input bits are permuted
once while packing each pixel into the physical lane order. Unused panel LSBs
`B0-B2`, `G0-G1` and `R0-R2` are grounded.

R89 and R90 are 0402 0 ohm straps that hold L/R and U/D low for the standard
scan orientation.

See [GPIO_ALLOCATION.md](GPIO_ALLOCATION.md) and [VIDEO_MAPPING.md](VIDEO_MAPPING.md).

## Optional native HSTX LVDS

GPIO12-19 remain connected to the proven HSTX pin mapping. RN6 and RN7 are
4x330 ohm series networks and J5 is a 2x10, 2 mm-pitch header matching the
uCNC RP2350 LVDS pinout.

The 2 mm-pitch uCNC connector requirement takes precedence over the earlier
DF14-20P-1.25H note, which would use a different 1.25 mm-pitch connector.

RN6, RN7 and J5 are DNP by default. There is no transmitter-side 100 ohm
termination. The eight differential conductors are D0, D1, D2 and CLK, each
with complementary P/N polarity.

## TFT bias and backlight

U8 AP3012 generates fixed AVDD using the Waveshare 33 k / 4.7 k feedback
divider, with positive and negative charge pumps for VGH and VGL. D14 and D19
are BAT54S dual Schottky rectifiers for the two charge pumps. RV1 is the sole
bias trimmer and sets VCOM through the Waveshare unbuffered divider. Each
charge-pump rail has one zener footprint, selected for the supported panel.
R91/R92 are DNP fixed-value replacements for the two halves of RV1 after VCOM
is tuned.

U10 AP3032 is a separate constant-current boost for the LED backlight. The
feedback network selects approximately 143, 167, 182 or 294 mA by fitting one
resistor. JP2 is the hardware enable. The supported normal output range is up
to 24 V; AP3032 provides internal open-load over-voltage protection. The
panel-integrated LEDs connect directly through J4; no external backlight
connector is fitted.

TP1-TP8 provide labelled measurement points for AVDD, VGH, VGL, VCOM, DVDD,
+5 V, VLED+ and the LED feedback node.

See [POWER_AND_PANELS.md](POWER_AND_PANELS.md).

## Retained PiRaster I/O

- U7 SN74LVC541ADWR drives VIDEO0-3, HS and VS consecutively on GPIO6-11.
- J1 retains the IDC16 input pinout.
- J2 remains the IDC26/DB25 RS232 connector.
- J3 is the external ESP-01/ESP-01S socket.
- U6 is a dedicated AMS1117-3.3 supplied from 5 V; the ESP rail is not derived
  from the RP2354B or panel 3.3 V regulator.
- RS232 RTS/CTS use the second MAX3232 channel; RN1 is removed.
- SW3-SW6 are MENU/BACK, +, - and OK on GPIO43-46.
- J7, SW1 and SW2 retain USB, BOOTSEL and RESET.
- J8 is the SWD header.

All six on-board switches use `Button_Switch_SMD:SW_SPST_TL3342`. SW2 drives the
RP2350 `RUN` net, which is the active-low reset input.

J7 remains a USB-C USB 2.0 receptacle with independent 5.1 kohm CC1/CC2 sink
pull-downs R17 and R18.

## Deliverables

- [Schematic](PiRaster2350.kicad_sch)
- [Schematic PDF](PiRaster2350-schematic.pdf)
- [Unrouted PCB](PiRaster2350.kicad_pcb)
- [BOM](BOM-stage1.csv)
- [JLCPCB notes](JLC_BOM.md)
- [Verification](VERIFICATION.txt)
- [GPIO allocation](GPIO_ALLOCATION.md)
- [Video mapping](VIDEO_MAPPING.md)
- [Power and panel audit](POWER_AND_PANELS.md)
