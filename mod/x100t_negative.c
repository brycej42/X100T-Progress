/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M58 NEGATIVE: the developed picture recorded as a scanned, unconverted C-41 color negative (X100T project code,
 * original). FujiMod documents the behavior (FILM BORDERS > NEGATIVE: inverted, on an orange film base, with negative
 * film's low contrast, recoverable by standard inversion); the model, its parameters and the tables are ours
 * (src/x100t_dev/negative_model.py, which also holds the bit-exact Python reference). Per Y0 Y1 Cb Cr pair: each pixel's
 * R, G, B from its Y and the pair's Cb, Cr (full-range BT.601, clamped), each channel through its table, then Y per pixel
 * and Cb, Cr from the pair's mean. Only the given window is read and written; no buffer, no lease. */
#include "x100t_negative.h"
#include "x100t_negative_table.generated.h"

const unsigned char x100t_negative_hole[3] = {X100T_NEGATIVE_HOLE_Y, X100T_NEGATIVE_HOLE_CB, X100T_NEGATIVE_HOLE_CR};

static inline int clamp8(int v)
{
    return v < 0 ? 0 : v > 255 ? 255 : v;
}

unsigned int x100t_negative_apply(unsigned char *plane, unsigned int pitch, int x0, int y0, int x1, int y1)
{
    int x, y;
    unsigned int pairs = 0;
    const unsigned char *tr = x100t_negative_table[0], *tg = x100t_negative_table[1], *tb = x100t_negative_table[2];
    if (x0 < 0 || y0 < 0 || x1 <= x0 || y1 <= y0 || (x0 & 1) || (x1 & 1))
        return 0;
    for (y = y0; y < y1; ++y) {
        unsigned char *p = plane + (unsigned int)y * pitch + (unsigned int)x0 * 2u;
        for (x = x0; x < x1; x += 2, p += 4, ++pairs) {
            int u = p[2] - 128, v = p[3] - 128;
            int dr = 91881 * v + 32768, dg = -22554 * u - 46802 * v + 32768, db = 116130 * u + 32768;
            int y0v = p[0] * 65536, y1v = p[1] * 65536;
            int r0 = tr[clamp8((y0v + dr) >> 16)], g0 = tg[clamp8((y0v + dg) >> 16)], b0 = tb[clamp8((y0v + db) >> 16)];
            int r1 = tr[clamp8((y1v + dr) >> 16)], g1 = tg[clamp8((y1v + dg) >> 16)], b1 = tb[clamp8((y1v + db) >> 16)];
            int r = r0 + r1, g = g0 + g1, b = b0 + b1;
            p[0] = (unsigned char)clamp8((19595 * r0 + 38470 * g0 + 7471 * b0 + 32768) >> 16);
            p[1] = (unsigned char)clamp8((19595 * r1 + 38470 * g1 + 7471 * b1 + 32768) >> 16);
            p[2] = (unsigned char)clamp8(128 + ((-11059 * r - 21709 * g + 32768 * b + 65536) >> 17));
            p[3] = (unsigned char)clamp8(128 + ((32768 * r - 27439 * g - 5329 * b + 65536) >> 17));
        }
    }
    return pairs;
}
