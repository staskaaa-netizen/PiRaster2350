#include "panel_test.h"

#include "lvds_draw.h"
#include "lvds_palette.h"

#define PANEL_TEST_SOLID_MS 1000u
#define PANEL_TEST_SOLIDS 5u
#define PANEL_TEST_CYCLE_MS (PANEL_TEST_SOLID_MS * PANEL_TEST_SOLIDS + 6000u)

static uint32_t g_last_cycle = 0xffffffffu;
static uint32_t g_last_1bpp_cycle = 0xffffffffu;
static uint32_t g_last_1bpp_bw_cycle = 0xffffffffu;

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

bool panel_test_1bpp_draw(uint32_t now_ms)
{
    uint32_t phase = (now_ms / 1500u) % 3u;
    int w;
    int h;
    lvds_color_t paper;
    lvds_color_t ink;

    if (phase == g_last_1bpp_cycle) {
        return false;
    }
    g_last_1bpp_cycle = phase;

    lvds_canvas_palette_reset();
    lvds_palette_defaults();
    lvds_palette_define(LVDS_COL_BLACK, 0x0000u);
    lvds_palette_define(LVDS_COL_WHITE_WARM, 0xffffu);
    paper = lvds_palette_color(LVDS_COL_BLACK);
    ink = lvds_palette_color(LVDS_COL_WHITE_WARM);
    w = lvds_canvas_width();
    h = lvds_canvas_height();

    if (phase == 0u) {
        lvds_canvas_clear(ink);
    } else if (phase == 1u) {
        lvds_canvas_clear(paper);
    } else {
        int check_x = w / 2 - 64;
        int check_y = h / 2 - 48;

        lvds_canvas_clear(paper);
        draw_border(w, h, ink);

        /* One-pixel axes expose row/column loss and active-area alignment. */
        lvds_canvas_fill_rect(w / 2, 60, 1, h - 120, ink);
        lvds_canvas_fill_rect(60, h / 2, w - 120, 1, ink);

        /* 64-pixel ruler ticks across the top. */
        for (int x = 0; x < w; x += 64) {
            lvds_canvas_fill_rect(x, 16, 1, 8, ink);
            lvds_canvas_fill_rect(x, h - 24, 1, 8, ink);
        }

        /* One-pixel checkerboard. */
        for (int y = 0; y < 96; y++) {
            for (int x = 0; x < 128; x++) {
                lvds_canvas_pixel(check_x + x, check_y + y,
                                  ((x ^ y) & 1) ? ink : paper);
            }
        }
        lvds_draw_rect(check_x - 1, check_y - 1, 130, 98, ink);

        lvds_draw_text(4, 4, "TL 0,0", ink, paper, LVDS_FONT_SMALL);
        lvds_draw_text(w - 20, 4, "TR", ink, paper, LVDS_FONT_SMALL);
        lvds_draw_text(4, h - 12, "BL", ink, paper, LVDS_FONT_SMALL);
        lvds_draw_text(w - 20, h - 12, "BR", ink, paper, LVDS_FONT_SMALL);
        lvds_draw_text(w / 2 - 90, h - 48,
                       "1bpp border axes ruler checker",
                       ink, paper, LVDS_FONT_SMALL);
    }

    lvds_canvas_present();
    return true;
}

bool panel_test_1bpp_bw_draw(uint32_t now_ms)
{
    uint32_t phase = (now_ms / 2000u) & 1u;
    lvds_color_t colour;

    if (phase == g_last_1bpp_bw_cycle) {
        return false;
    }
    g_last_1bpp_bw_cycle = phase;

    lvds_canvas_palette_reset();
    lvds_palette_defaults();
    lvds_palette_define(LVDS_COL_BLACK, 0x0000u);
    lvds_palette_define(LVDS_COL_WHITE_WARM, 0xffffu);
    colour = lvds_palette_color(phase == 0u ? LVDS_COL_WHITE_WARM
                                          : LVDS_COL_BLACK);
    lvds_canvas_clear(colour);
    lvds_canvas_present();
    return true;
}

void panel_test_color_sweep_draw(void)
{
    static const uint16_t colours[16] = {
        0x0000u, 0xf800u, 0x07e0u, 0x001fu,
        0xffe0u, 0xf81fu, 0x07ffu, 0xffffu,
        0x8000u, 0x0400u, 0x0010u, 0x8410u,
        0xfc00u, 0x801fu, 0x87e0u, 0x041fu
    };
    static const char labels[16] = {
        '0', '1', '2', '3', '4', '5', '6', '7',
        '8', '9', 'A', 'B', 'C', 'D', 'E', 'F'
    };
    int w = lvds_canvas_width();
    int h = lvds_canvas_height();
    int top = 36;
    int bottom = h - 36;
    lvds_color_t black;
    lvds_color_t white;

    lvds_canvas_palette_reset();
    lvds_palette_defaults();
    for (int i = 0; i < 16; i++) {
        lvds_palette_define((lvds_palette_color_id_t)i, colours[i]);
    }
    black = lvds_palette_color((lvds_palette_color_id_t)0);
    white = lvds_palette_color((lvds_palette_color_id_t)7);

    lvds_canvas_clear(black);
    for (int i = 0; i < 16; i++) {
        int x0 = i * w / 16;
        int x1 = (i + 1) * w / 16;
        char label[2] = {labels[i], '\0'};

        lvds_canvas_fill_rect(x0, top, x1 - x0, bottom - top,
                              lvds_palette_color(
                                  (lvds_palette_color_id_t)i));
        lvds_draw_text(x0 + (x1 - x0 - 6) / 2, h - 28,
                       label, white, black, LVDS_FONT_SMALL);
        lvds_draw_text(x0 + (x1 - x0 - 6) / 2, 12,
                       label, white, black, LVDS_FONT_SMALL);
    }
    draw_border(w, h, white);
    lvds_canvas_present();
}
