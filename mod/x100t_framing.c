/* SPDX-License-Identifier: GPL-2.0-or-later */
/* NATIVE FRAMING, X100T 1.11. M84 (X100T_M84_FRAMING.md) hooked the geometry routine 0x1143320, which live view never
 * calls; M85 (X100T_M85_FRAMING.md) hooks the routine that frames the live view. Opt-in (X100T_FRAMING=1).
 *
 * Every frame the display composer FUN_013113b0 fills a layer descriptor from one 36-byte entry of its geometry table
 * (0x1469524 for the main layer: three windows of seven aspect entries, 0xfc apart; the aspect index is FUN_013110d8's,
 * from the packed W:H word 0x162d774: 4:3 0, 16:9 1, 3:2 2, 1:1 3) and passes it, through the call at 0x13117a0, to
 * FUN_012054e4. That routine publishes the clip rectangle (shadow 0x178d79c: x + left, y + top, W - left - right,
 * H - top - bottom), which FUN_01204fd8 hands to the video plane's clip registers each frame (FUN_0096af54,
 * FUN_00964294). An entry is (x, y, W, H, top, bottom, left, right, -). Stock frames 16:9 and 1:1 with the margins alone:
 * LCD 16:9 (0, 0, 720, 480, 37, 38, 0, 0), 1:1 (0, 0, 720, 480, 0, 0, 120, 120); EVF 16:9 (0, 43, 1024, 682, 53, 53,
 * 0, 0). Outside the clip the plane shows black; the OSD composes over it unchanged.
 *
 * An added IMAGE SIZE ratio keeps stock's 3:2 (x100t_shape.c), so the composer uses the 3:2 entry, whose margins are
 * zero. x100t_framing_compose takes the call: for a 3:2 window with zero margins while an added ratio is in effect, it
 * sets the margins of the ratio's centered crop of that window with stock's own rounding (this reproduces stock's 16:9
 * margins on the LCD and EVF windows and its 1:1 margins on the LCD), then calls stock. Only the descriptor's four margin halfwords change; the source, the window and the saved JPEG are
 * stock's. Nothing is drawn, allocated or moved (BLACK SURROUND).
 *
 * M87 FRAMING STYLE (X100T_FRAMING_STYLE=1, X100T_M87_FRAMING.md) offers the same crop three more ways: LINE and
 * SEMI-TRANSPARENT leave the whole live view on screen and draw its edges, OFF leaves the live view alone. */
#include "x100t_shape.h"
#if defined(X100T_FRAMING_STYLE) || defined(X100T_FILM_ROLL)
#include "x100t_shooting.h"
#endif

/* The composer's descriptor, as FUN_012054e4 reads it (offsets 0x10-0x27); the rest is stock's and untouched. */
struct x100t_layer {
    unsigned int base, word1, word2, word3;
    unsigned short top, bottom, left, right;          /* +0x10 */
    unsigned int height, width, x, y;                 /* +0x18 */
};

extern int STOCK_COMPOSE_LAYER(struct x100t_layer *layer, unsigned int *result);

/* calls, layers narrowed, the last margins (top | bottom << 16, left | right << 16) */
volatile unsigned int x100t_framing_report[4];

/* The margins of ratio rw:rh's centered crop of a w x h window, with stock's rounding: the visible extent rounded up
 * (16:9 on 720 x 480 gives 405, cut 75), the cut split with the odd pixel at the bottom or right (37 / 38). 0 when
 * the window already has the ratio's shape. */
int x100t_framing_margins(unsigned int w, unsigned int h, unsigned int rw, unsigned int rh, unsigned short margins[4])
{
    unsigned int visible, cut;

    margins[0] = margins[1] = margins[2] = margins[3] = 0;
    if (!w || !h || !rw || !rh)
        return 0;
    if (rw * h > rh * w) {                          /* wider than the window: full width, centered height */
        visible = (w * rh + rw - 1) / rw;
        cut = h - visible;
        margins[0] = (unsigned short)(cut / 2);
        margins[1] = (unsigned short)(cut - cut / 2);
    } else if (rw * h < rh * w) {                   /* narrower: full height, centered width */
        visible = (h * rw + rh - 1) / rh;
        cut = w - visible;
        margins[2] = (unsigned short)(cut / 2);
        margins[3] = (unsigned short)(cut - cut / 2);
    } else {
        return 0;
    }
    return cut != 0;
}

/* Stock's composer has already copied the entry and applied one adjustment of its own: for a window flagged 0x162d80e
 * == 2 it turns a zero top margin into 2 and, when the left margin is nonzero, widens left and right by one. A 3:2
 * entry arrives as all zero, or as top 2 with the rest zero; the added ratio's margins get the same adjustment. */
int x100t_framing_compose(struct x100t_layer *layer, unsigned int *result)
{
    unsigned int rw, rh, adjusted;
    unsigned short m[4];

    x100t_framing_report[0]++;
#ifdef X100T_FRAMING_STYLE
    if (x100t_fx_options[OPT_FRAMING])
        return STOCK_COMPOSE_LAYER(layer, result);
#endif
    adjusted = layer->top == 2;
    if ((layer->top == 0 || adjusted) && !(layer->bottom | layer->left | layer->right) && x100t_shape_current(&rw, &rh)
        && x100t_framing_margins(layer->width, layer->height, rw, rh, m)) {
        if (adjusted && m[0] == 0) {
            m[0] = 2;
            if (m[2]) {
                m[2]++;
                m[3]++;
            }
        }
        layer->top = m[0];
        layer->bottom = m[1];
        layer->left = m[2];
        layer->right = m[3];
        x100t_framing_report[1]++;
        x100t_framing_report[2] = m[0] | (unsigned int)m[1] << 16;
        x100t_framing_report[3] = m[2] | (unsigned int)m[3] << 16;
    }
    return STOCK_COMPOSE_LAYER(layer, result);
}

#if defined(X100T_FRAMING_STYLE) || defined(X100T_FILM_ROLL)
/* Stock's overlay draws its framing grid from the stand-by screen (call at 0x1c5a8c4 on the rear screen) and the half-press screen
 * (0x1c60d00; the other displays' calls are in still_effects.py), behind every icon and the AF frame, by 112-byte packets: 0x19ab938 clears one, 0x19aba94 draws it.
 * Its own grid lines are resource 0xff000919 stretched to the line's size, attribute 0x12, black at opacity 50, on a 720 x 480
 * screen. That this resource is the solid block (0xff000000 is not) and that these two calls are the grid's are the private upstream repository
 * findings (lib/framing, Jake Teton-Landis; its X100T hooks by itsties, a private upstream change). The drawing below is this project's. */
#define PACKET_CLEAR 0x19ab938u
#define PACKET_DRAW 0x19aba94u
#define SOLID 0xff000919u
#define SCREEN_W 720u
#define SCREEN_H 480u

/* Stock has one overlay per display, each with a grid of its own whose lines give the picture's place on that canvas:
 * 0x1aa8bb0, rear screen: all of 720 x 480 (thirds at 159 and 319)
 * 0x1aa4f78, finder: 640 x 426 from line 27 of 640 x 480 (thirds at 168 and 310), as the composer's 1024 x 682 at 43 of 768
 * 0x1aa6d94, finder with the camera upright: the same, turned
 * 0x1aaa9cc: 640 x 426 from the top (thirds at 141 and 283)
 * The crop is worked out on 720 x 480 and scaled to the picture. */
struct canvas {
    unsigned short x, y, w, h, turned;
};
static const struct canvas canvases[4] = {{0, 0, SCREEN_W, SCREEN_H, 0}, {0, 27, 640, 426, 0}, {27, 0, 426, 640, 1}, {0, 0, 640, 426, 0}};

struct x100t_packet {
    unsigned int resource, kind, word8;
    short x, y, first, second;                              /* +0x0c */
    unsigned short width, height;                           /* +0x14 */
    unsigned char rest18[0x20], attribute, rest39[3];
    unsigned char opacity, color[3];                        /* +0x3c */
    unsigned char rest40[0x30];
};
_Static_assert(sizeof(struct x100t_packet) == 0x70, "stock's packet");

extern int STOCK_FRAMING_GRID(int first, int second, int third, int fourth), STOCK_FRAMING_GRID_640(int first, int second, int third, int fourth),
    STOCK_FRAMING_GRID_TURNED(int first, int second, int third, int fourth), STOCK_FRAMING_GRID_BARS(int first, int second, int third, int fourth);

static void block(int first, int second, unsigned int x, unsigned int y, unsigned int w, unsigned int h, unsigned int color, unsigned int opacity)
{
    struct x100t_packet p;
    if (!w || !h)
        return;
    ((void (*)(struct x100t_packet *))PACKET_CLEAR)(&p);
    p.resource = SOLID;
    p.kind = 5;
    p.x = (short)x;
    p.y = (short)y;
    p.first = (short)first;
    p.second = (short)second;
    p.width = (unsigned short)w;
    p.height = (unsigned short)h;
    p.attribute = 0x12;
    p.opacity = (unsigned char)opacity;
    p.color[0] = p.color[1] = p.color[2] = (unsigned char)color;
    ((void (*)(struct x100t_packet *))PACKET_DRAW)(&p);
}

#ifdef X100T_FRAMING_STYLE
/* A strip of `size` pixels at one edge of the screen: SEMI-TRANSPARENT darkens it; LINE draws only its inner edge, white
 * beside the picture and black outside that, so it reads on any scene and covers no pixel of the picture. */
static void strip(int first, int second, const struct canvas *c, int across, int far, unsigned int size, int line)
{
    unsigned int start = across ? c->y : c->x, at = start + (far ? (across ? c->h : c->w) - size : 0u), k;
    static const struct { unsigned char width, from, color; } edge[2] = {{2, 2, 255}, {2, 4, 0}};
    if (!line) {
        across ? block(first, second, c->x, at, c->w, size, 0, 50) : block(first, second, at, c->y, size, c->h, 0, 50);
        return;
    }
    for (k = 0; k < 2u; ++k) {
        unsigned int pos;
        if (size < edge[k].from)
            continue;
        pos = far ? at + edge[k].from - edge[k].width : at + size - edge[k].from;
        across ? block(first, second, c->x, pos, c->w, edge[k].width, edge[k].color, 100)
               : block(first, second, pos, c->y, edge[k].width, c->h, edge[k].color, 100);
    }
}
#endif

#ifdef X100T_FILM_ROLL
/* FILM ROLL's FRAME COUNTER (X100T_M87_FILM_ROLL.md): the frames left, in digits built from the same solid blocks, white on a
 * darkened box at the top left, where stock's live view has no icon. Drawn only while a roll is loaded; it goes with it. */
enum { COUNTER_X = 84, COUNTER_Y = 12, DIGIT_W = 12, DIGIT_H = 22, STROKE = 3, DIGIT_STEP = 18, COUNTER_EDGE = 5 };

/* A digit from blocks that never overlap: three bars, and the two sides as one stroke where both halves are lit. */
static void digit(int first, int second, unsigned int x, unsigned int y, unsigned int value)
{
    /* bits: 0 top, 1 middle, 2 bottom, 3 left upper, 4 left lower, 5 right upper, 6 right lower */
    static const unsigned char lit[10] = {0x7d, 0x60, 0x37, 0x67, 0x6a, 0x4f, 0x5f, 0x61, 0x7f, 0x6f};
    unsigned int bits = lit[value % 10u], side, k, half = (DIGIT_H - STROKE) / 2u;
    for (k = 0; k < 3u; ++k)
        if (bits >> k & 1u)
            block(first, second, x + STROKE, y + k * half + (k == 2u ? (DIGIT_H - STROKE) - 2u * half : 0u), DIGIT_W - 2 * STROKE, STROKE, 255, 100);
    for (side = 0; side < 2u; ++side) {
        unsigned int two = bits >> (3u + 2u * side) & 3u, at = x + side * (DIGIT_W - STROKE), upper = half + STROKE;
        if (two == 3u)
            block(first, second, at, y, STROKE, DIGIT_H, 255, 100);
        else if (two == 1u)
            block(first, second, at, y, STROKE, upper, 255, 100);
        else if (two == 2u)
            block(first, second, at, y + DIGIT_H - upper, STROKE, upper, 255, 100);
    }
}

static void counter(int first, int second, const struct canvas *c)
{
    int left = x100t_roll_left();
    unsigned int tens = left >= 10, left_edge = c->x + COUNTER_X * c->w / SCREEN_W, top = c->y + COUNTER_Y, x = left_edge + COUNTER_EDGE;
    if (left < 0 || x100t_fx_options[OPT_ROLL_COUNTER])
        return;
    block(first, second, left_edge, top, 2u * COUNTER_EDGE + DIGIT_W + tens * DIGIT_STEP, DIGIT_H + 2u * COUNTER_EDGE, 0, 50);
    if (tens)
        digit(first, second, x, top + COUNTER_EDGE, (unsigned int)left / 10u);
    digit(first, second, x + tens * DIGIT_STEP, top + COUNTER_EDGE, (unsigned int)left % 10u);
}
#endif

/* Stock's display record, which its own drawing code reads (0x1a08590, 0x1aa4f9c). In the finder its mode word is 1 on the
 * electronic view and 2 on the optical one (run m87-fr-ovf-probe). Nothing is drawn over the optical view: stock's bright
 * frame marks another field there, and how these lines would lie on the scene is not known (B-30). */
#define DISPLAY_RECORD 0xc9671cu
#define FINDER_MODE (0x118u / 4u)
#define FINDER_OPTICAL 2u

static void overlay(int first, int second, const struct canvas *c)
{
    if (c != &canvases[0] && (*(volatile unsigned int *volatile *)DISPLAY_RECORD)[FINDER_MODE] == FINDER_OPTICAL)
        return;
#ifdef X100T_FILM_ROLL
    counter(first, second, c);
#endif
#ifdef X100T_FRAMING_STYLE
    unsigned int style = x100t_fx_options[OPT_FRAMING], rw, rh;
    unsigned short m[4];
    if ((style == 1u || style == 2u) && x100t_shape_current(&rw, &rh) && x100t_framing_margins(SCREEN_W, SCREEN_H, rw, rh, m)) {
        int across = m[0] || m[1], side;
        for (side = 0; side < 2; ++side) {
            unsigned int size = across ? m[side] * (c->turned ? c->w : c->h) / SCREEN_H : m[2 + side] * (c->turned ? c->h : c->w) / SCREEN_W;
            strip(first, second, c, across ^ c->turned, side, size, style == 1u);
        }
    }
#endif
}

#define GRID(name, stock, n)                                      \
    int name(int first, int second, int third, int fourth)        \
    {                                                             \
        int result = stock(first, second, third, fourth);         \
        overlay(first, second, &canvases[n]);                     \
        return result;                                            \
    }
GRID(x100t_framing_grid, STOCK_FRAMING_GRID, 0)
GRID(x100t_framing_grid_640, STOCK_FRAMING_GRID_640, 1)
GRID(x100t_framing_grid_turned, STOCK_FRAMING_GRID_TURNED, 2)
GRID(x100t_framing_grid_bars, STOCK_FRAMING_GRID_BARS, 3)
#endif
