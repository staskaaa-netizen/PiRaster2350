#ifndef LVDS_PANEL_EJ080NA_05B_H
#define LVDS_PANEL_EJ080NA_05B_H

/* Innolux EJ080NA-05B, 8 inch, 800x600, through PCB800181 V.1.

   PCB800181 carries a THine THC63LVDF84C receiver and deserializes a
   single-channel LVDS link without scaling. The panel side is parallel RGB.
   This profile reuses the RP2350 HSTX pins and three-data-lane VESA-style
   RGB666 mapping already proven with the Sharp profile. */

#define LVDS_PANEL_NAME "Innolux EJ080NA-05B"

#define LVDS_WIDTH 800
#define LVDS_HEIGHT 600

/* Unlike the Sharp profile, this panel has no measured close-of-frame line
   repeat. Keep the frame at the datasheet's 600 active lines. */
#ifndef LVDS_PANEL_ACTIVE_HEIGHT
#define LVDS_PANEL_ACTIVE_HEIGHT 600
#endif

#ifndef LVDS_PANEL_TURN
#define LVDS_PANEL_TURN 0
#endif

/* Pixel clock and HSTX divider.

   266 MHz / 2 is a 133 MHz HSTX DDR clock. The seven-phase LVDS packing emits
   one pixel for every seven serial phases, so the resulting pixel clock is
   133 MHz * 2 / 7 = 38 MHz. This bench trial lowers both the LVDS rate and the
   PSRAM clock while remaining inside the panel's 33-50 MHz range. */
#define LVDS_SYS_CLOCK_KHZ 266000
#define LVDS_HSTX_PLL_KHZ 266000
#define LVDS_HSTX_CLOCK_DIV 2
#define LVDS_TARGET_USE_HSTX_PLL 0
#define LVDS_PIXEL_CLOCK_HZ 38000000u

/* Existing RP2350 uCNC carrier, unchanged. */
#define LVDS_D0P 12
#define LVDS_D0M 13
#define LVDS_D1P 14
#define LVDS_D1M 15
#define LVDS_D2P 16
#define LVDS_D2M 17
#define LVDS_CLKP 18
#define LVDS_CLKM 19

/* The link is single-channel. HSTX drives three data pairs and one clock pair,
   which is exactly the hardware populated by the passive adapter. */
#define LVDS_LVDS_DATA_LANES 3

/* Three-lane RGB666 mapping: lane 0 is R5..R0,G0; lane 1 is
   G5..G1,B1,B0; lane 2 is B5..B2,HS,VS,DE. This is the existing VESA-style
   packing. HS and VS are active-low; DE is active-high. */
#define LVDS_LVDS_MAP_VESA_6BIT 1
#define LVDS_HSYNC_ACTIVE_LOW 1
#define LVDS_VSYNC_ACTIVE_LOW 1
#define LVDS_DE_ACTIVE_HIGH 1

/* EJ080NA-05B datasheet timing. The 46-clock horizontal blanking is
   front porch 40 + sync 6 + back porch 0 in the datasheet convention used
   here, but the requested profile places the 6-clock sync between a 210-clock
   front porch and a 40-clock back porch. The totals below are authoritative:
   210 + 6 + 40 = 256 blanking clocks, and 800 + 256 = 1056 per line.

   Likewise, 12 + 3 + 20 = 35 blank lines and 600 + 35 = 635 lines/frame.
   Sync widths are included once in the totals. */
#define LVDS_H_FRONT_PORCH 210
#define LVDS_H_SYNC_WIDTH 6
#define LVDS_H_BACK_PORCH 40
#define LVDS_H_TOTAL 1056

#define LVDS_V_FRONT_PORCH 12
#define LVDS_V_SYNC_WIDTH 3
#define LVDS_V_BACK_PORCH 20
#define LVDS_V_TOTAL 635

#endif /* LVDS_PANEL_EJ080NA_05B_H */
