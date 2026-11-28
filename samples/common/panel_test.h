#ifndef PANEL_TEST_H
#define PANEL_TEST_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Standalone panel/LVDS diagnostic.

   The first five phases are full-screen red, green, blue, black and white.
   The final phase is a static mapping/timing page: all sixteen palette slots,
   one-pixel lines, checkerboard, border, corner text and stepped gradients.
   Returns true when it has drawn a new phase. */
bool panel_test_draw(uint32_t now_ms);

/* Two-colour 1024x600-friendly diagnostic for a 1-bpp target. Phases 0 and 1
   are full-screen foreground and background; phase 2 is a static timing and
   mapping page. Returns true when it has drawn a new phase. */
bool panel_test_1bpp_draw(uint32_t now_ms);

/* Pure full-screen black/white alternation for contrast and active-area
   diagnosis. Two-second white and black phases; no other values are used. */
bool panel_test_1bpp_bw_draw(uint32_t now_ms);

/* One static frame containing sixteen high-contrast palette colours as
   labelled vertical bars. Requires a target with at least 16 palette slots. */
void panel_test_color_sweep_draw(void);

#ifdef __cplusplus
}
#endif

#endif /* PANEL_TEST_H */
