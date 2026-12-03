/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study (M47, optimized M48): CLARITY, an original approximation written for this project, not Fujifilm's
 * or FujiMod's algorithm. FujiMod's manual: positive values deepen and brighten broad local structure in the midtones,
 * negative values soften it, highlights and shadows are protected, 0 skips it.
 *
 * On the packed Y0 Y1 Cb Cr plane (one u32 per pixel pair, Y0 in bits 0-7, Y1 in 8-15):
 * 1. fine: the mean luma of each 16 x 16 cell (Q8);
 * 2. coarse: fine smoothed by two box passes of radius CLARITY_RADIUS cells (about 64 px), so fine - coarse is the
 *    broad local structure at roughly 16 to 100 px, not single-pixel detail or noise;
 * 3. each pixel's Y moves by amount * CLARITY_GAIN * midtone(Y) * (fine - coarse), both interpolated bilinearly
 *    between cell centers. midtone(Y) = 4Y(255 - Y)/255^2 is 1 at mid gray and 0 at black and white. Cb and Cr are
 *    not touched, so neutral colors stay neutral.
 * Working memory: three planes of cells (u16) and two rows of cell columns (32-bit), all from the caller.
 *
 * M48: the same arithmetic, restructured (X100T_M48_PERFORMANCE.md). Its output is bit-identical to M47's
 * (tests/host/clarity_host.c compares the two on full planes for every amount):
 * - cell means accumulate each cell's eight pixel pairs in a register before one store;
 * - between two cell centers the interpolation numerator band[i0] * (16 - wx) + band[i1] * wx is linear in wx, so it
 *   steps by band[i1] - band[i0] per pixel and is shifted exactly as before;
 * - a stretch whose two band ends are both 0 has a numerator of 0 throughout, which changes no pixel: it is skipped;
 * - amount * CLARITY_GAIN is one constant (the products stay below 2^31, as in M47, so the value is the same). */
#include "x100t_clarity.h"

#define CELL 16u
#define CLARITY_RADIUS 4u
#define CLARITY_GAIN 31     /* 0.12 per step, Q8: +5 moves Y by 0.6 x the local structure at mid gray */

static unsigned char midtone[256];
static int midtone_ready;

static unsigned int clip8(int v) { return v < 0 ? 0 : v > 255 ? 255 : (unsigned int)v; }

static void prepare(void)
{
    unsigned int y;
    for (y = 0; y < 256; ++y)
        midtone[y] = (unsigned char)((4u * y * (255u - y) * 255u + 65025u / 2) / 65025u);
    midtone_ready = 1;
}

/* One box pass of radius r along rows (horizontal) or columns, src -> dst; the window is clipped at the borders and
 * each output is the mean of the cells inside it. */
static void box(const unsigned short *src, unsigned short *dst, unsigned int mw, unsigned int mh, unsigned int r, int vertical)
{
    unsigned int lines = vertical ? mw : mh, length = vertical ? mh : mw, step = vertical ? mw : 1, line, i;
    for (line = 0; line < lines; ++line) {
        const unsigned short *in = src + (vertical ? line : line * mw);
        unsigned short *out = dst + (vertical ? line : line * mw);
        unsigned int sum = 0, count = 0;
        for (i = 0; i < r && i < length; ++i) {
            sum += in[i * step];
            ++count;
        }
        for (i = 0; i < length; ++i) {
            if (i + r < length) {
                sum += in[(i + r) * step];
                ++count;
            }
            out[i * step] = (unsigned short)((sum + count / 2) / count);
            if (i >= r) {
                sum -= in[(i - r) * step];
                --count;
            }
        }
    }
}

/* Pixel pairs [pair, end) of one row, whose interpolation numerators start at n (first pixel) and step by d per pixel.
 * band = n >> 10 (Q16 -> Q6) and delta = band * scale * midtone(Y) >> 22, exactly as M47 computed them. */
static void adjust(unsigned int *row, unsigned int pair, unsigned int end, int n, int d, int scale)
{
    for (; pair < end; ++pair) {
        unsigned int pixel = row[pair];
        int y0 = (int)(pixel & 255), y1 = (int)((pixel >> 8) & 255);
        int b0 = n >> 10, b1 = (n + d) >> 10;
        y0 += (b0 * scale * midtone[y0]) >> 22;
        y1 += (b1 * scale * midtone[y1]) >> 22;
        row[pair] = (pixel & 0xffff0000u) | clip8(y0) | clip8(y1) << 8;
        n += 2 * d;
    }
}

int x100t_clarity_apply(const struct x100t_clarity_raster *p, const struct x100t_clarity_work *w, int amount)
{
    unsigned int mw, mh, cx, cy, x, y, pairs;
    int scale;
    if (!amount)
        return 0;
    if (amount < -5 || amount > 5 || !p->data || (p->width & 1) || !p->width || !p->height || p->stride < p->width * 2)
        return -22;
    mw = (p->width + CELL - 1) / CELL;
    mh = (p->height + CELL - 1) / CELL;
    if (mw * mh > w->cells || mw > w->columns)
        return -12;
    if (!midtone_ready)
        prepare();
    pairs = p->width / 2;
    scale = amount * CLARITY_GAIN;
    /* 1. Cell means, Q8: each cell's pairs summed in a register, then stored once. */
    for (cy = 0; cy < mh; ++cy) {
        unsigned int y0 = cy * CELL, y1 = y0 + CELL < p->height ? y0 + CELL : p->height;
        unsigned int *sums = w->sums;
        for (cx = 0; cx < mw; ++cx)
            sums[cx] = 0;
        for (y = y0; y < y1; ++y) {
            const unsigned int *row = (const unsigned int *)(p->data + y * p->stride);
            unsigned int pair = 0;
            for (cx = 0; cx < mw; ++cx) {
                unsigned int end = pair + CELL / 2 < pairs ? pair + CELL / 2 : pairs, sum = 0;
                for (; pair < end; ++pair) {
                    unsigned int pixel = row[pair];
                    sum += (pixel & 255) + ((pixel >> 8) & 255);
                }
                sums[cx] += sum;
            }
        }
        for (cx = 0; cx < mw; ++cx) {
            unsigned int x1 = cx * CELL + CELL < p->width ? cx * CELL + CELL : p->width;
            unsigned int area = (x1 - cx * CELL) * (y1 - y0);
            w->fine[cy * mw + cx] = (unsigned short)((sums[cx] * 256u + area / 2) / area);
        }
    }
    /* 2. Coarse: two separable box passes. */
    box(w->fine, w->spare, mw, mh, CLARITY_RADIUS, 0);
    box(w->spare, w->coarse, mw, mh, CLARITY_RADIUS, 1);
    box(w->coarse, w->spare, mw, mh, CLARITY_RADIUS, 0);
    box(w->spare, w->coarse, mw, mh, CLARITY_RADIUS, 1);
    /* 3. Per pixel. Cell centers are at c * 16 + 8: pixels left of the first center and from the last center on take
     * the end cells' band unweighted; between centers i and i + 1 the numerator steps linearly. */
    for (y = 0; y < p->height; ++y) {
        unsigned int *row = (unsigned int *)(p->data + y * p->stride);
        int py = (int)y - (int)(CELL / 2), j0 = py >> 4, wy = py & 15, j1;
        int *band = w->band;
        if (j0 < 0) { j0 = 0; wy = 0; }
        if (j0 >= (int)mh - 1) { j0 = (int)mh - 1; wy = 0; }
        j1 = j0 + 1 < (int)mh ? j0 + 1 : j0;
        for (cx = 0; cx < mw; ++cx) {
            /* Q12: Q8 value x 16 vertical weights. The band is fine - coarse. */
            int f = w->fine[j0 * mw + cx] * (16 - wy) + w->fine[j1 * mw + cx] * wy;
            int c = w->coarse[j0 * mw + cx] * (16 - wy) + w->coarse[j1 * mw + cx] * wy;
            band[cx] = f - c;
        }
        /* Left of the first center: x < 8. */
        x = CELL / 2 < p->width ? CELL / 2 : p->width;
        if (band[0])
            adjust(row, 0, x / 2, band[0] * 16, 0, scale);
        /* Between centers cx and cx + 1: x = 16 cx + 8 .. 16 cx + 23, weight 0..15. */
        for (cx = 0; cx + 1 < mw && x < p->width; ++cx) {
            unsigned int end = x + CELL < p->width ? x + CELL : p->width;
            if (band[cx] || band[cx + 1])
                adjust(row, x / 2, end / 2, band[cx] * 16, band[cx + 1] - band[cx], scale);
            x = end;
        }
        /* From the last center on. */
        if (x < p->width && band[mw - 1])
            adjust(row, x / 2, pairs, band[mw - 1] * 16, 0, scale);
    }
    return 1;
}
