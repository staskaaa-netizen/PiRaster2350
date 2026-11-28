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

#ifdef __cplusplus
}
#endif

#endif /* PANEL_TEST_H */
