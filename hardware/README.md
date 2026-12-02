# PiRaster2350 Plan C

Status: **main hardware plan; schematic baseline agreed, PCB routing in
progress**. The superseded single-board LVDS adapter and THC63-based revision
are retired.

## Architecture

- RP2354B A4 with integrated 2 MB flash.
- Direct RGB565 output on GPIO20-39 for a 50-pin RGB panel.
- Optional native HSTX LVDS output on GPIO12-19.
- THC63LVDF84C and its 100 ohm receiver-side terminations are removed.
- SN74LVC541ADWR six-channel TTL video input retained on GPIO1-6.
- Independent MAX3232E / external ESP-01 wireless subsystem retained, with a
  dedicated AMS1117-3.3 regulator powering both U5 and the ESP socket directly.
- TFT bias uses AP3012; LED backlight uses AP3032.
- Four on-board buttons and a parallel external keypad connector.

Only one video backend may be active at a time. The direct RGB and HSTX buses
are electrically independent, so this is enforced by firmware configuration
and by the DNP population choice for the LVDS option.

## Board rules

- 150 x 90 mm outline.
- Exactly two copper layers.
- 2.0 mm board thickness with ENIG finish for the USB-A edge plug.
- All components on the top side.
- Routing is manual and still in progress.
- Copper zones are not yet defined.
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

R89/R90 provide the low straps and R94/R95 the optional high straps for the
panel L/R and U/D scan-direction inputs. Fit one resistor per input.

See [GPIO_ALLOCATION.md](GPIO_ALLOCATION.md) and [VIDEO_MAPPING.md](VIDEO_MAPPING.md).

## Optional native HSTX LVDS

GPIO12-19 remain connected to the proven HSTX pin mapping. R30-R37 are 330 ohm
0402 series resistors and J5 is a 2x10, 2 mm-pitch header matching the
uCNC RP2350 LVDS pinout.

The 2 mm-pitch uCNC connector requirement takes precedence over the earlier
DF14-20P-1.25H note, which would use a different 1.25 mm-pitch connector.

R30-R37 are fitted; J5 remains DNP by default. There is no transmitter-side 100 ohm
termination. The eight differential conductors are D0, D1, D2 and CLK, each
with complementary P/N polarity.

## TFT bias and backlight

U8 AP3012 generates fixed AVDD using the 36 k / 4.7 k feedback
divider, with positive and negative charge pumps for VGH and VGL. D14 and D19
are BAT54S dual Schottky rectifiers for the two charge pumps. VCOM uses the
fixed 10 k / 5.1 k divider. Each charge-pump rail has one zener footprint,
selected for the supported panel. D22 is an unconnected DNP spare footprint for
the previous 16 V VGH clamp.

U10 AP3032 is a separate constant-current boost for the LED backlight. The
current-sense bank uses four parallel 4.7 ohm resistors for approximately
170 mA. Removing resistors lowers the LED current.
current-sense resistors. A 5.1 k resistor feeds AP3032 pin 3, while a 10 k
pull-up enables the converter by default. The supported normal output range is
up to 24 V; AP3032 provides internal open-load over-voltage protection. The
panel-integrated LEDs connect directly through J4, and J6 provides the external
JST SM02B-BHSS backlight option. They share the same output and feedback nets;
connect only one LED load at a time.

TP1-TP8 provide labelled measurement points for AVDD, VGH, VGL, VCOM, DVDD,
+5 V, VLED+ and the LED feedback node.

See [POWER_AND_PANELS.md](POWER_AND_PANELS.md).

## Retained PiRaster I/O

- U7 SN74LVC541ADWR drives VIDEO0-3, HS and VS consecutively on GPIO6-11.
- J1 retains the IDC16 input pinout.
- J2 remains the IDC26/DB25 RS232 connector.
- J3 is the external ESP-01/ESP-01S socket.
- U6 is a dedicated AMS1117-3.3 supplied from 5 V; U5 pin 16, C18, C23 and J3
  pin 8 use this rail directly. JP5 has been removed.
- RS232 RTS/CTS use the second MAX3232 channel; RN1 is removed.
- D23 red and D24 green status LEDs use GPIO3 and GPIO4 through 1 k resistors.
- J7 is a PCB-integrated USB-A programming edge connector; SW1 and SW2 retain
  BOOTSEL and RESET.

Only SW1 and SW2 remain. Both use the Basic TS-1088 switch on
`Button_Switch_SMD:SW_SPST_TS-1088-xR020`. SW2 drives the RP2350 `RUN` net,
which is the active-low reset input.

JP7 and JP8 are open solder jumpers from GPIO47 and GPIO46 to ground for board
configuration or optional external contacts.

The 15 pF, 100 nF and 4.7 uF capacitors use Basic 0402 parts, 1 uF uses Basic
0805, and larger values use the common 1206 footprint. J8/SWD is removed;
programming is through the RP2350 USB boot path.

J7 is a four-contact PCB USB-A male edge connector for firmware programming
only: +5 V, D-, D+ and GND. It requires ENIG finish and 2.0 mm board thickness.
The USB-C CC resistors are removed; USB series resistors and input-power
protection remain.

## Deliverables

- [Schematic](PiRaster2350.kicad_sch)
- [Schematic PDF](PiRaster2350-schematic.pdf)
- [Partially routed PCB](PiRaster2350.kicad_pcb)
- [BOM](BOM-stage1.csv)
- [JLCPCB notes](JLC_BOM.md)
- [Verification](VERIFICATION.txt)
- [GPIO allocation](GPIO_ALLOCATION.md)
- [Video mapping](VIDEO_MAPPING.md)
- [Power and panel audit](POWER_AND_PANELS.md)
