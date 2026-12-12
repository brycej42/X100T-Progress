/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M56 FILM BORDERS: an original implementation for X100T of the frames FujiMod documents for its FILM BORDERS mod
 * (decomp/mods/film-borders/README.md, read only: styles, proportions and edge-print wording; no FujiMod code, tables,
 * font or art used). The frame is drawn over the picture's own pixels inside the window the encoder keeps, so the JPEG
 * keeps its size and nothing is scaled; only border pixels are written, rectangles start and end on even pixels (one
 * chroma pair per store), and with BORDERS OFF nothing is read or written.
 *   35MM NEGATIVE  orange-brown rebate top and bottom (8.5 % of the height), sides a fifth of that, rounded sprocket
 *                  holes (36 % of the band tall, 52 % wide, 88 % pitch, centred), orange edge printing (28 % of the
 *                  band, in its 58-86 % zone toward the picture): "> 12" at the top, "FILM NAME > 12A" at the bottom.
 *   35MM SLIDE     the same strip, black rebate, white printing.
 *   INSTANT        white, 4 % of the shorter side at the top and sides, 3.5 times that at the bottom.
 *   THIN BLACK     black, 1.2 % of the shorter side.
 *   35-TO-120      the short side is 35 mm: rounded black holes 2.8 x 1.98 mm on a 4.75 mm pitch, 2 mm in from the top
 *                  and bottom, written over the picture; pale cream print, translucent (125/256), between the edge and
 *                  the holes. The sides are never touched.
 * Our choices where FujiMod's text is silent: the holes are near black; the frame number counts framed shots since
 * power-on on a 36-frame roll (not saved); without a known film the edge reads FUJIFILM X100T. The font is this
 * file's own 5 x 7 dot matrix.
 * M58 NEGATIVE (FujiMod: the frame is drawn on the negative): the 35MM NEGATIVE rebate is clear film base, so it is drawn
 * black and the window's negation turns it into the base; the edge print and every other style are drawn as they are and
 * negated with the picture, so standard inversion returns them; the perforations are drawn after the negation as empty
 * film, near white, in the ink the caller gives (x100t_film_borders_holes). */
#include "x100t_film_borders.h"

/* Rows top to bottom, five bits each, bit 4 leftmost. Index: ' ' 0, '.' 1, '>' 2, '0'-'9' 3-12, 'A'-'Z' 13-38. */
static const unsigned char font[39][7] = {
    {0, 0, 0, 0, 0, 0, 0}, {0, 0, 0, 0, 0, 12, 12}, {8, 12, 14, 15, 14, 12, 8},
    {14, 17, 19, 21, 25, 17, 14}, {4, 12, 4, 4, 4, 4, 14}, {14, 17, 1, 2, 4, 8, 31}, {31, 2, 4, 2, 1, 17, 14},
    {2, 6, 10, 18, 31, 2, 2}, {31, 16, 30, 1, 1, 17, 14}, {6, 8, 16, 30, 17, 17, 14}, {31, 1, 2, 4, 8, 8, 8},
    {14, 17, 17, 14, 17, 17, 14}, {14, 17, 17, 15, 1, 2, 12},
    {14, 17, 17, 31, 17, 17, 17}, {30, 17, 17, 30, 17, 17, 30}, {14, 17, 16, 16, 16, 17, 14}, {30, 17, 17, 17, 17, 17, 30},
    {31, 16, 16, 30, 16, 16, 31}, {31, 16, 16, 30, 16, 16, 16}, {14, 17, 16, 23, 17, 17, 15}, {17, 17, 17, 31, 17, 17, 17},
    {14, 4, 4, 4, 4, 4, 14}, {7, 2, 2, 2, 2, 18, 12}, {17, 18, 20, 24, 20, 18, 17}, {16, 16, 16, 16, 16, 16, 31},
    {17, 27, 21, 21, 17, 17, 17}, {17, 25, 21, 19, 17, 17, 17}, {14, 17, 17, 17, 17, 17, 14}, {30, 17, 17, 30, 16, 16, 16},
    {14, 17, 17, 17, 21, 18, 13}, {30, 17, 17, 30, 20, 18, 17}, {15, 16, 16, 14, 1, 1, 30}, {31, 4, 4, 4, 4, 4, 4},
    {17, 17, 17, 17, 17, 17, 14}, {17, 17, 17, 17, 17, 10, 4}, {17, 17, 17, 21, 21, 21, 10}, {17, 17, 10, 4, 10, 17, 17},
    {17, 17, 10, 4, 4, 4, 4}, {31, 1, 2, 4, 8, 16, 31},
};

static int glyph(char c)
{
    if (c >= 'A' && c <= 'Z')
        return 13 + (c - 'A');
    if (c >= '0' && c <= '9')
        return 3 + (c - '0');
    return c == '.' ? 1 : c == '>' ? 2 : 0;
}

/* Full-range BT.601 colours (Y, Cb, Cr). */
struct ink { unsigned char y, cb, cr; };
static const struct ink rebate_negative = {56, 109, 158}, print_negative = {139, 77, 192}, black = {10, 128, 128},
                        white = {245, 128, 128}, cream = {236, 116, 133},
                        clear_base = {0, 128, 128};   /* M58: the positive's black; negation makes it the clear base */

static unsigned char *plane_;
static unsigned int pitch_;

static void fill(int x0, int y0, int x1, int y1, struct ink c)
{
    int x, y;
    x0 &= ~1;
    x1 = (x1 + 1) & ~1;
    for (y = y0; y < y1; ++y) {
        unsigned char *p = plane_ + (unsigned int)y * pitch_ + (unsigned int)x0 * 2u;
        for (x = x0; x < x1; x += 2, p += 4) {
            p[0] = c.y;
            p[1] = c.y;
            p[2] = c.cb;
            p[3] = c.cr;
        }
    }
}

/* A rounded rectangle, radius r, clipped to [cy0, cy1) rows. */
static void hole(int x0, int y0, int w, int h, int r, int cy0, int cy1, struct ink c)
{
    int x, y;
    for (y = y0 < cy0 ? cy0 : y0; y < y0 + h && y < cy1; ++y) {
        int dy = y < y0 + r ? y0 + r - y : y >= y0 + h - r ? y - (y0 + h - r - 1) : 0, inset = 0;
        if (dy)
            while (inset < r && (r - inset) * (r - inset) + dy * dy > r * r)
                ++inset;
        x = (x0 + inset) & ~1;
        for (; x < x0 + w - inset; x += 2) {
            unsigned char *p = plane_ + (unsigned int)y * pitch_ + (unsigned int)x * 2u;
            p[0] = c.y;
            p[1] = c.y;
            p[2] = c.cb;
            p[3] = c.cr;
        }
    }
}

/* One line of text, scale s (each dot s x s pixels), from x while x < x1; opaque, or blended at alpha/256. Returns
 * the x after the last glyph drawn. */
static int text(const char *s, int x, int y, int scale, int x1, struct ink c, int alpha)
{
    for (; *s; ++s) {
        const unsigned char *rows = font[glyph(*s)];
        int row, col, dy, dx;
        if (x + 5 * scale > x1)
            break;
        for (row = 0; row < 7; ++row)
            for (col = 0; col < 5; ++col) {
                if (!(rows[row] >> (4 - col) & 1))
                    continue;
                for (dy = 0; dy < scale; ++dy)
                    for (dx = 0; dx < scale; ++dx) {
                        int px = x + col * scale + dx, py = y + row * scale + dy;
                        unsigned char *p = plane_ + (unsigned int)py * pitch_ + (unsigned int)(px & ~1) * 2u;
                        if (alpha >= 256) {
                            p[px & 1] = c.y;
                            p[2] = c.cb;
                            p[3] = c.cr;
                        } else {
                            p[px & 1] = (unsigned char)((p[px & 1] * (256 - alpha) + c.y * alpha) >> 8);
                            if (!(px & 1)) {
                                p[2] = (unsigned char)((p[2] * (256 - alpha) + c.cb * alpha) >> 8);
                                p[3] = (unsigned char)((p[3] * (256 - alpha) + c.cr * alpha) >> 8);
                            }
                        }
                    }
            }
        x += 6 * scale;
    }
    return x;
}

static void repeat(const char *s, int x0, int x1, int y, int scale, struct ink c, int alpha)
{
    int x = x0 + 4 * scale;
    while (x < x1) {
        int next = text(s, x, y, scale, x1, c, alpha);
        if (next == x)
            break;
        x = next + 18 * scale;
    }
}

static const char *film_name(unsigned int film)
{
    static const char *const names[24] = {
        "PROVIA", "ASTIA", 0, "VELVIA", 0, "SEPIA", 0, "MONOCHROME", "MONOCHROME", "MONOCHROME", "MONOCHROME",
        "PRO NEG.", "PRO NEG.", "CLASSIC CHROME", "ETERNA", "CLASSIC NEG.", "ETERNA BLEACH BYPASS", "NOSTALGIC NEG.",
        "REALA ACE", 0, "ACROS", "ACROS", "ACROS", "ACROS"};
    return film < 24 && names[film] ? names[film] : "FUJIFILM X100T";
}

static void number(char *out, unsigned int n, const char *prefix, const char *suffix)
{
    unsigned int i = 0;
    for (; *prefix; ++prefix)
        out[i++] = *prefix;
    if (n >= 10)
        out[i++] = (char)('0' + n / 10);
    out[i++] = (char)('0' + n % 10);
    for (; *suffix; ++suffix)
        out[i++] = *suffix;
    out[i] = 0;
}

/* M57: each style's thickness, shared by the drawing and by x100t_film_borders_clear. */
static int strip_band(int h) { return h * 85 / 1000; }
static int instant_side(int shorter) { return shorter * 4 / 100; }
static int thin_side(int shorter) { int t = shorter * 12 / 1000; return t < 2 ? 2 : t; }
/* 35-TO-120: holes 2 mm in from the edge, 1.98 mm tall, on a 35 mm short side. */
static int conversion_in(int shorter) { return shorter * 200 / 3500; }
static int conversion_hole(int shorter) { return shorter * 198 / 3500; }

/* The strip's sprocket holes; returns how many. */
static unsigned int strip_holes(const struct x100t_border_setup *s, struct ink c)
{
    int w = s->x1 - s->x0, band = strip_band(s->y1 - s->y0);
    int ph = band * 36 / 100, pw = band * 52 / 100, pp = band * 88 / 100, n, start, i, k;
    n = pp > 0 ? (w - pw) / pp + 1 : 0;
    start = s->x0 + (w - ((n - 1) * pp + pw)) / 2;
    for (k = 0; k < 2; ++k) {
        int top_row = k ? s->y1 - band * 10 / 100 - ph : s->y0 + band * 10 / 100;
        for (i = 0; i < n; ++i)
            hole(start + i * pp, top_row, pw, ph, pw / 6, s->y0, s->y1, c);
    }
    return n > 0 ? 2u * (unsigned int)n : 0u;
}

static void strip(const struct x100t_border_setup *s, int slide)
{
    int h = s->y1 - s->y0, band = strip_band(h), side = band / 5, i, scale, ty;
    struct ink rebate = s->negative && !slide ? clear_base : slide ? black : rebate_negative,
               ink = slide ? white : print_negative;
    char top[8], bottom[48];
    const char *name = film_name(s->film);
    fill(s->x0, s->y0, s->x1, s->y0 + band, rebate);
    fill(s->x0, s->y1 - band, s->x1, s->y1, rebate);
    fill(s->x0, s->y0 + band, s->x0 + side, s->y1 - band, rebate);
    fill(s->x1 - side, s->y0 + band, s->x1, s->y1 - band, rebate);
    if (!s->negative)
        strip_holes(s, black);
    scale = band * 28 / 100 / 7;
    if (scale < 1)
        scale = 1;
    number(top, s->frame, "> ", "");
    for (i = 0; name[i] && i < 30; ++i)
        bottom[i] = name[i];
    number(bottom + i, s->frame, " > ", "A");
    ty = band * 58 / 100;
    repeat(top, s->x0 + side, s->x1 - side, s->y0 + ty, scale, ink, 256);
    repeat(bottom, s->x0 + side, s->x1 - side, s->y1 - ty - 7 * scale, scale, ink, 256);
}

/* 35-TO-120's holes; returns how many. */
static unsigned int conversion_holes(const struct x100t_border_setup *s, struct ink c)
{
    int w = s->x1 - s->x0, h = s->y1 - s->y0, shorter = w < h ? w : h;
    int hw = shorter * 280 / 3500, hh = conversion_hole(shorter), pitch = shorter * 475 / 3500, in = conversion_in(shorter);
    int r = shorter * 50 / 3500, n = pitch > 0 ? (w - hw) / pitch + 1 : 0, start = s->x0 + (w - ((n - 1) * pitch + hw)) / 2;
    int i;
    for (i = 0; i < n; ++i) {
        hole(start + i * pitch, s->y0 + in, hw, hh, r, s->y0, s->y1, c);
        hole(start + i * pitch, s->y1 - in - hh, hw, hh, r, s->y0, s->y1, c);
    }
    return n > 0 ? 2u * (unsigned int)n : 0u;
}

static void conversion(const struct x100t_border_setup *s)
{
    int w = s->x1 - s->x0, h = s->y1 - s->y0, shorter = w < h ? w : h, in = conversion_in(shorter);
    int i, scale = shorter * 160 / 3500 / 7, y;
    char top[8], bottom[48];
    const char *name = film_name(s->film);
    if (!s->negative)
        conversion_holes(s, black);
    if (scale < 1)
        scale = 1;
    number(top, s->frame, "", "");
    for (i = 0; name[i] && i < 30; ++i)
        bottom[i] = name[i];
    number(bottom + i, s->frame, "  ", "A >");
    y = (in - 7 * scale) / 2;
    if (y < 0)
        y = 0;
    repeat(top, s->x0, s->x1, s->y0 + y, scale, cream, 125);
    repeat(bottom, s->x0, s->x1, s->y1 - y - 7 * scale, scale, cream, 125);
}

unsigned int x100t_film_borders_apply(unsigned char *plane, unsigned int pitch, const struct x100t_border_setup *setup)
{
    int w = setup->x1 - setup->x0, h = setup->y1 - setup->y0, shorter = w < h ? w : h, t;
    if (!setup->borders || setup->style > 4u || w < 64 || h < 64)
        return 0;
    plane_ = plane;
    pitch_ = pitch;
    switch (setup->style) {
    case 0:
        strip(setup, 0);
        break;
    case 1:
        strip(setup, 1);
        break;
    case 2:
        t = instant_side(shorter);
        fill(setup->x0, setup->y0, setup->x1, setup->y0 + t, white);
        fill(setup->x0, setup->y1 - t * 7 / 2, setup->x1, setup->y1, white);
        fill(setup->x0, setup->y0 + t, setup->x0 + t, setup->y1 - t * 7 / 2, white);
        fill(setup->x1 - t, setup->y0 + t, setup->x1, setup->y1 - t * 7 / 2, white);
        break;
    case 3:
        t = thin_side(shorter);
        fill(setup->x0, setup->y0, setup->x1, setup->y0 + t, black);
        fill(setup->x0, setup->y1 - t, setup->x1, setup->y1, black);
        fill(setup->x0, setup->y0 + t, setup->x0 + t, setup->y1 - t, black);
        fill(setup->x1 - t, setup->y0 + t, setup->x1, setup->y1 - t, black);
        break;
    default:
        conversion(setup);
        break;
    }
    return 1u + setup->style;
}

void x100t_film_borders_clear(const struct x100t_border_setup *setup, int *x0, int *y0, int *x1, int *y1)
{
    int w = setup->x1 - setup->x0, h = setup->y1 - setup->y0, shorter = w < h ? w : h, top = 0, bottom = 0, side = 0;
    if (setup->borders && setup->style <= 4u && w >= 64 && h >= 64) {
        switch (setup->style) {
        case 0:
        case 1:
            top = bottom = strip_band(h);
            side = top / 5;
            break;
        case 2:
            top = side = instant_side(shorter);
            bottom = top * 7 / 2;
            break;
        case 3:
            top = bottom = side = thin_side(shorter);
            break;
        default:
            top = bottom = conversion_in(shorter) + conversion_hole(shorter);
            break;
        }
    }
    *x0 = (setup->x0 + side + 1) & ~1;
    *x1 = (setup->x1 - side) & ~1;
    *y0 = setup->y0 + top;
    *y1 = setup->y1 - bottom;
}

unsigned int x100t_film_borders_holes(unsigned char *plane, unsigned int pitch, const struct x100t_border_setup *setup,
                                      const unsigned char ink[3])
{
    int w = setup->x1 - setup->x0, h = setup->y1 - setup->y0;
    struct ink empty;
    if (!setup->negative || !setup->borders || setup->style > 4u || w < 64 || h < 64)
        return 0;
    empty.y = ink[0];
    empty.cb = ink[1];
    empty.cr = ink[2];
    plane_ = plane;
    pitch_ = pitch;
    if (setup->style <= 1u)
        return strip_holes(setup, empty);
    return setup->style == 4u ? conversion_holes(setup, empty) : 0u;
}
