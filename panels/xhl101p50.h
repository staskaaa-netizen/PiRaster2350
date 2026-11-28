#ifndef LVDS_PANEL_XHL101P50_H
#define LVDS_PANEL_XHL101P50_H

/* XHL101P50, 10.1 inch, 1024x600, 50-pin parallel RGB through PCB800181 V.1.

   The supplied ER-TFT101-2 V1.0 datasheet has no timing table and describes a
   different 4-lane native-LVDS, 40-pin interface. This profile follows the
   requested 50-pin parallel-RGB path through PCB800181 and uses the common
   provisional 1024x600 timing family:

     pixel clock      51.2 MHz
     horizontal       1024 active + 160 front + 20 sync + 140 back = 1344
     vertical         600 active + 12 front + 3 sync + 20 back = 635

   At 51.2 MHz this is 59.99 Hz. Treat the intervals and polarity as provisional
   until the actual panel is measured. The interface class, pin mapping and
   RGB666 packing match the working EJ080NA-05B/PCB800181 path. */

#define LVDS_PANEL_NAME "XHL101P50"

#define LVDS_WIDTH 1024
#define LVDS_HEIGHT 600

#ifndef LVDS_PANEL_ACTIVE_HEIGHT
#define LVDS_PANEL_ACTIVE_HEIGHT 600
#endif

#ifndef LVDS_PANEL_TURN
#define LVDS_PANEL_TURN 0
#endif

/* Reuse the proven 266 MHz EJ080NA system clock. With the current seven-phase
   HSTX packing this produces a 38 MHz pixel clock. At the provisional full
   1024x600 timing this runs at about 44.53 Hz. */
#define LVDS_SYS_CLOCK_KHZ 266000
#define LVDS_HSTX_PLL_KHZ 266000
#define LVDS_HSTX_CLOCK_DIV 2
#define LVDS_TARGET_USE_HSTX_PLL 0
#define LVDS_PIXEL_CLOCK_HZ 38000000u

/* Existing RP2350 carrier, unchanged. */
#define LVDS_D0P 12
#define LVDS_D0M 13
#define LVDS_D1P 14
#define LVDS_D1M 15
#define LVDS_D2P 16
#define LVDS_D2M 17
#define LVDS_CLKP 18
#define LVDS_CLKM 19

#define LVDS_LVDS_DATA_LANES 3
#define LVDS_LVDS_MAP_VESA_6BIT 1
#define LVDS_HSYNC_ACTIVE_LOW 1
#define LVDS_VSYNC_ACTIVE_LOW 1
#define LVDS_DE_ACTIVE_HIGH 1

/* Keep true blanking before the active area. The Sharp-only stale-line quirk
   was measured on that panel/link and is not inherited by this profile. */
#define LVDS_PANEL_HAS_ACTIVE_CLOSE_TAIL 0

#define LVDS_H_FRONT_PORCH 160
#define LVDS_H_SYNC_WIDTH 20
#define LVDS_H_BACK_PORCH 140
#define LVDS_H_TOTAL 1344

#define LVDS_V_FRONT_PORCH 12
#define LVDS_V_SYNC_WIDTH 3
#define LVDS_V_BACK_PORCH 20
#define LVDS_V_TOTAL 635

#endif /* LVDS_PANEL_XHL101P50_H */
