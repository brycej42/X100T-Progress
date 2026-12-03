/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M57 DATE STAMP: an original implementation for X100T of the stamp FujiMod documents for its FILM EFFECTS menu
 * (fujimod.com/docs/manual/film-effects/, read only: rows STAMP, STYLE, FORMAT and CORNER and their choices; no FujiMod
 * code, font or art used). The digits are this file's own seven-segment shapes, drawn procedurally over the
 * developed picture inside the window the encoder keeps, so the JPEG keeps its size; nothing outside the stamp's box is
 * read or written, and the RAF is untouched.
 *   STYLE   ORANGE LED: orange digits with a faint glow. WHITE and YELLOW: plain digits.
 *   FORMAT  'YY MM DD, DD MM 'YY, MM DD 'YY (two digits each, zero-padded), TIME (HH:MM, 24-hour).
 *   CORNER  bottom right or bottom left of the picture area, which excludes any film border.
 * Our choices where FujiMod's text is silent: digits 4 % of the window's shorter side tall, 5 % in from the picture
 * area's edges; the source is the camera's clock when the picture is developed (stock's word, seconds since 2000);
 * a clock outside 2000-2099 draws nothing rather than a made-up date. */
#include "x100t_date_stamp.h"

/* Full-range BT.601 colours (Y, Cb, Cr). */
struct ink { unsigned char y, cb, cr; };
static const struct ink inks[3] = { {150, 60, 203}, {245, 128, 128}, {210, 32, 160} };
#define GLOW_ALPHA 80
#define GLYPHS 9

/* Segments a-g, bit 0 = a. */
static const unsigned char digits[10] = {0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f};

int x100t_stamp_time(unsigned int seconds, struct x100t_stamp_time *out)
{
    static const unsigned char month_days[12] = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
    unsigned int days = seconds / 86400u, rest = seconds % 86400u, year = 2000u, month = 0, length;
    for (;;) {
        length = (year & 3u) ? 365u : 366u;       /* 2000-2099: every fourth year, 2000 included */
        if (days < length)
            break;
        days -= length;
        if (++year > 2099u)
            return 0;
    }
    for (;;) {
        length = month_days[month] + (month == 1u && !(year & 3u));
        if (days < length)
            break;
        days -= length;
        ++month;
    }
    out->year = year;
    out->month = month + 1u;
    out->day = days + 1u;
    out->hour = rest / 3600u;
    out->minute = rest / 60u % 60u;
    return 1;
}

static unsigned int two(char *out, unsigned int n)
{
    out[0] = (char)('0' + n / 10u % 10u);
    out[1] = (char)('0' + n % 10u);
    return 2;
}

unsigned int x100t_stamp_text(const struct x100t_stamp_setup *setup, char *out)
{
    struct x100t_stamp_time t;
    unsigned int n = 0, i, field[3];
    if (setup->format > 3u || !x100t_stamp_time(setup->seconds, &t))
        return 0;
    if (setup->format == 3u) {
        n += two(out, t.hour);
        out[n++] = ':';
        n += two(out + n, t.minute);
        out[n] = 0;
        return n;
    }
    /* Field order per format: 0 year, 1 month, 2 day. */
    field[0] = setup->format == 0u ? 0u : setup->format == 1u ? 2u : 1u;
    field[1] = setup->format == 0u ? 1u : setup->format == 1u ? 1u : 2u;
    field[2] = setup->format == 0u ? 2u : 0u;
    for (i = 0; i < 3u; ++i) {
        if (i)
            out[n++] = ' ';
        if (field[i] == 0u)
            out[n++] = '\'';
        n += two(out + n, field[i] == 0u ? t.year : field[i] == 1u ? t.month : t.day);
    }
    out[n] = 0;
    return n;
}

struct rect { int x0, y0, x1, y1; };
struct glyph { int x0, x1, count; struct rect r[7]; };

/* The lit rectangles of one character at (x, y), height h, segment thickness t; returns its advance. */
static int shape(char c, int x, int y, int h, int t, struct glyph *g)
{
    int w = h * 11 / 20, s = t / 4 > 1 ? t / 4 : 1, m = y + h / 2, half = t / 2, k;
    g->x0 = x;
    g->count = 0;
    if (c >= '0' && c <= '9') {
        unsigned int bits = digits[c - '0'];
        const struct rect segs[7] = {
            {x + half + s, y, x + w - half - s, y + t},                          /* a */
            {x + w - t, y + half + s, x + w, m - s},                             /* b */
            {x + w - t, m + s, x + w, y + h - half - s},                         /* c */
            {x + half + s, y + h - t, x + w - half - s, y + h},                  /* d */
            {x, m + s, x + t, y + h - half - s},                                 /* e */
            {x, y + half + s, x + t, m - s},                                     /* f */
            {x + half + s, m - half, x + w - half - s, m - half + t},            /* g */
        };
        for (k = 0; k < 7; ++k)
            if (bits >> k & 1u)
                g->r[g->count++] = segs[k];
        g->x1 = x + w;
    } else if (c == '\'') {
        g->r[g->count++] = (struct rect){x, y, x + t, y + h * 3 / 10};
        g->x1 = x + t;
    } else if (c == ':') {
        g->r[g->count++] = (struct rect){x, y + h * 3 / 10 - half, x + t, y + h * 3 / 10 - half + t};
        g->r[g->count++] = (struct rect){x, y + h * 7 / 10 - half, x + t, y + h * 7 / 10 - half + t};
        g->x1 = x + t;
    } else {
        g->x1 = x + w * 3 / 5;
    }
    return g->x1 - x;
}

/* Chebyshev distance from (px, py) to the nearest lit rectangle among the glyphs whose reach covers px, capped at cap. */
static int distance(const struct glyph *g, int n, int px, int py, int reach, int cap)
{
    int best = cap, i, k;
    for (i = 0; i < n; ++i) {
        if (px < g[i].x0 - reach || px >= g[i].x1 + reach)
            continue;
        for (k = 0; k < g[i].count; ++k) {
            const struct rect *r = &g[i].r[k];
            int dx = px < r->x0 ? r->x0 - px : px >= r->x1 ? px - r->x1 + 1 : 0;
            int dy = py < r->y0 ? r->y0 - py : py >= r->y1 ? py - r->y1 + 1 : 0, d = dx > dy ? dx : dy;
            if (d < best)
                best = d;
        }
    }
    return best;
}

static int alpha_at(int d, int glow)
{
    if (!d)
        return 256;
    if (d > glow)
        return 0;
    return GLOW_ALPHA * (glow + 1 - d) / (glow + 1);
}

unsigned int x100t_date_stamp_apply(unsigned char *plane, unsigned int pitch, const struct x100t_stamp_setup *setup,
                                    volatile unsigned int *report)
{
    struct x100t_stamp_time t;
    struct glyph g[GLYPHS];
    char text[GLYPHS + 1];
    unsigned int length, i;
    int basis, h, t_, glow, gap, margin, width = 0, x, y, bx0, by0, bx1, by1, n;
    struct ink ink;
    for (i = 0; i < 6u; ++i)
        report[i] = 0;
    if (setup->stamp != 1u || setup->style > 2u || setup->corner > 1u)
        return 0;
    length = x100t_stamp_text(setup, text);
    if (!length || !x100t_stamp_time(setup->seconds, &t))
        return 0;
    report[1] = t.year << 16 | t.month << 8 | t.day;
    report[2] = t.hour << 8 | t.minute;
    report[3] = (unsigned int)(unsigned char)text[0] | (unsigned int)(unsigned char)text[1] << 8 |
                (unsigned int)(unsigned char)text[2] << 16 | (unsigned int)(unsigned char)text[3] << 24;
    basis = setup->x1 - setup->x0 < setup->y1 - setup->y0 ? setup->x1 - setup->x0 : setup->y1 - setup->y0;
    h = basis * 4 / 100 & ~1;
    t_ = h / 7;
    if (h < 14 || t_ < 2)
        return 0;
    glow = setup->style == 0u ? t_ : 0;
    gap = h * 11 / 20 * 2 / 5;
    margin = basis * 5 / 100;
    /* Lay the text out at x = 0, then move it into its corner. */
    for (i = 0, x = 0; i < length; ++i)
        x += shape(text[i], x, 0, h, t_, &g[i]) + (i + 1 < length ? gap : 0);
    width = x;
    x = setup->corner ? setup->x0 + margin : setup->x1 - margin - width;
    y = setup->y1 - margin - h;
    bx0 = (x - glow) & ~1;
    by0 = y - glow;
    bx1 = (x + width + glow + 1) & ~1;
    by1 = y + h + glow;
    if (bx0 < setup->x0 || by0 < setup->y0 || bx1 > setup->x1 || by1 > setup->y1)
        return 0;
    n = (int)length;
    for (i = 0; i < length; ++i) {
        int k;
        g[i].x0 += x;
        g[i].x1 += x;
        for (k = 0; k < g[i].count; ++k) {
            g[i].r[k].x0 += x;
            g[i].r[k].x1 += x;
            g[i].r[k].y0 += y;
            g[i].r[k].y1 += y;
        }
    }
    ink = inks[setup->style];
    for (y = by0; y < by1; ++y) {
        unsigned char *p = plane + (unsigned int)y * pitch + (unsigned int)bx0 * 2u;
        for (x = bx0; x < bx1; x += 2, p += 4) {
            int a0 = alpha_at(distance(g, n, x, y, glow, glow + 1), glow);
            int a1 = alpha_at(distance(g, n, x + 1, y, glow, glow + 1), glow), ac = a0 > a1 ? a0 : a1;
            if (!ac)
                continue;
            p[0] = (unsigned char)((p[0] * (256 - a0) + ink.y * a0) >> 8);
            p[1] = (unsigned char)((p[1] * (256 - a1) + ink.y * a1) >> 8);
            p[2] = (unsigned char)((p[2] * (256 - ac) + ink.cb * ac) >> 8);
            p[3] = (unsigned char)((p[3] * (256 - ac) + ink.cr * ac) >> 8);
        }
    }
    report[0] = 1u + setup->format;
    report[4] = (unsigned int)bx0 | (unsigned int)by0 << 16;
    report[5] = (unsigned int)bx1 | (unsigned int)by1 << 16;
    return 1u + setup->format;
}
