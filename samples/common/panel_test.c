#include "panel_test.h"

#include "lvds_draw.h"
#include "lvds_palette.h"

#define PANEL_TEST_SOLID_MS 1000u
#define PANEL_TEST_SOLIDS 5u
#define PANEL_TEST_CYCLE_MS (PANEL_TEST_SOLID_MS * PANEL_TEST_SOLIDS + 6000u)

static uint32_t g_last_cycle = 0xffffffffu;

static void draw_border(int w, int h, lvds_color_t color)
{
    lvds_canvas_fill_rect(0, 0, w, 1, color);
    lvds_canvas_fill_rect(0, h - 1, w, 1, color);
    lvds_canvas_fill_rect(0, 0, 1, h, color);
    lvds_canvas_fill_rect(w - 1, 0, 1, h, color);
}

static void draw_corner_text(int w, int h, lvds_color_t ink,
                             lvds_color_t paper)
{
    static const char *const top_left = "TL 0,0";
    static const char *const top_right = "TR";
    static const char *const bottom_left = "BL";
    static const char *const bottom_right = "BR";

    lvds_draw_text(4, 4, top_left, ink, paper, LVDS_FONT_SMALL);
    lvds_draw_text(w - lvds_draw_text_width(top_right, LVDS_FONT_SMALL) - 4,
                   4, top_right, ink, paper, LVDS_FONT_SMALL);
    lvds_draw_text(4, h - 12, bottom_left, ink, paper, LVDS_FONT_SMALL);
    lvds_draw_text(w - lvds_draw_text_width(bottom_right, LVDS_FONT_SMALL) - 4,
                   h - 12, bottom_right, ink, paper, LVDS_FONT_SMALL);
}

static void draw_all_palette_colours(int w, int h, lvds_color_t ink,
                                     lvds_color_t paper)
{
    int x0 = 40;
    int span = w - 80;

    for (int i = 0; i < LVDS_COL_COUNT; i++) {
        int bx = x0 + i * span / LVDS_COL_COUNT;
        int bx2 = x0 + (i + 1) * span / LVDS_COL_COUNT;
        lvds_canvas_fill_rect(bx, 30, bx2 - bx, 34,
                              lvds_palette_color((lvds_palette_color_id_t)i));
    }
    lvds_draw_text(x0, 68, "palette slots 0..15, left to right",
                   ink, paper, LVDS_FONT_SMALL);
}

static void draw_checkerboard(int x0, int y0, int w, int h, lvds_color_t a,
                              lvds_color_t b)
{
    for (int y = 0; y < h; y++) {
        for (int x = 0; x < w; x++) {
            lvds_canvas_pixel(x0 + x, y0 + y, ((x ^ y) & 1) ? a : b);
        }
    }
}

static void draw_steps(int x, int y, int w, int h, bool vertical,
                       lvds_color_t edge)
{
    static const lvds_palette_color_id_t steps[] = {
        LVDS_COL_BLACK, LVDS_COL_GRAY_96, LVDS_COL_GRAY_128,
        LVDS_COL_GRAY_160, LVDS_COL_GRAY_192, LVDS_COL_WHITE
    };
    const int count = (int)(sizeof(steps) / sizeof(steps[0]));

    for (int i = 0; i < count; i++) {
        lvds_color_t color = lvds_palette_color(steps[i]);

        if (vertical) {
            int y0 = y + i * h / count;
            int y1 = y + (i + 1) * h / count;
            lvds_canvas_fill_rect(x, y0, w, y1 - y0, color);
        } else {
            int x0 = x + i * w / count;
            int x1 = x + (i + 1) * w / count;
            lvds_canvas_fill_rect(x0, y, x1 - x0, h, color);
        }
    }
    lvds_draw_rect(x, y, w, h, edge);
}

static void draw_detail(int w, int h)
{
    lvds_color_t black = lvds_palette_color(LVDS_COL_BLACK);
    lvds_color_t white = lvds_palette_color(LVDS_COL_WHITE);
    lvds_color_t red = lvds_palette_color(LVDS_COL_RED_BRIGHT);
    lvds_color_t green = lvds_palette_color(LVDS_COL_GREEN_BRIGHT);
    int check_w = w / 4;
    int check_h = h / 6;
    int check_x = (w - check_w) / 2;
    int check_y = 105;

    lvds_canvas_clear(black);
    draw_all_palette_colours(w, h, white, black);

    /* One-pixel lines expose dropped columns/rows and a one-line displacement
       at the active-area edges. */
    lvds_draw_line(20, 82, w - 21, 82, white);
    lvds_draw_line(w / 2, 100, w / 2, h - 120, white);

    draw_checkerboard(check_x, check_y, check_w, check_h, black, green);
    lvds_draw_rect(check_x - 1, check_y - 1, check_w + 2, check_h + 2, red);

    draw_steps(40, h - 105, w - 80, 18, false, white);
    draw_steps(40, h - 75, w - 80, 18, true, white);
    lvds_draw_text(40, h - 118, "horizontal gradient / vertical gradient",
                   white, black, LVDS_FONT_SMALL);

    draw_corner_text(w, h, white, black);

    /* A full-screen one-pixel border is the last drawing operation, so every
       edge remains visible over the patterns. */
    draw_border(w, h, white);
}

bool panel_test_draw(uint32_t now_ms)
{
    uint32_t cycle = now_ms % PANEL_TEST_CYCLE_MS;
    uint32_t phase = cycle < PANEL_TEST_SOLID_MS * PANEL_TEST_SOLIDS
                         ? cycle / PANEL_TEST_SOLID_MS
                         : PANEL_TEST_SOLIDS;

    if (phase == g_last_cycle) {
        return false;
    }
    g_last_cycle = phase;

    lvds_canvas_palette_reset();
    lvds_palette_defaults();

    if (phase < PANEL_TEST_SOLIDS) {
        static const lvds_palette_color_id_t names[PANEL_TEST_SOLIDS] = {
            LVDS_COL_RED, LVDS_COL_GREEN, LVDS_COL_BLUE,
            LVDS_COL_BLACK, LVDS_COL_WHITE
        };
        static const uint16_t colours[PANEL_TEST_SOLIDS] = {
            0xf800u, 0x07e0u, 0x001fu, 0x0000u, 0xffffu
        };

        lvds_palette_define(names[phase], colours[phase]);
        lvds_canvas_clear(lvds_palette_color(names[phase]));
    } else {
        draw_detail(lvds_canvas_width(), lvds_canvas_height());
    }

    lvds_canvas_present();
    return true;
}
