/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M54 LIGHT LEAKS (incl. EXPIRED): an original implementation for X100T of the behavior FujiMod documents for its
 * LIGHT LEAKS mod (decomp/mods/light-leaks/README.md, read only; no FujiMod code or tables used). Every still JPEG in
 * single-frame drive gets its own random plan from the pass seed: about one frame in six has no leak; SUBTLE draws one
 * or two leaks, STRONG one to three. A leak is a soft glow entering at an edge or corner of the part of the plane the
 * encoder keeps, smoothstep(1 - d^2) times its strength, coloured from a hot core to a cooler fringe, screened over
 * the picture in YCbCr: Y += L (255 - Y) / 255, chroma moved toward the light's by the same amount. White stays white
 * and the light never darkens. EXPIRED gives every shot a slight random cast (at most 8 codes of Cb and Cr), blacks
 * lifted by 3 to 14 codes, 232 to 252/256 contrast and 80 to 94% saturation, through three 256-entry maps applied
 * before the light. With LEAKS and EXPIRED off nothing is read or written. Monochrome films (x100t_light_leaks_apply's
 * mono) get the light without its colour: a black-and-white emulsion records brightness only (our choice; FujiMod's
 * text does not say). Working state is this file's static tables (about 6.9 KiB); no plane copy is made. */
#include "x100t_light_leaks.h"

#define LEAK_STEPS 512u
#define MAX_LEAKS 3u
struct leak {
    int cx, cy;                       /* centre, plane pixels (may lie outside the window) */
    unsigned int radius;
    unsigned long long scale;         /* LEAK_STEPS * 2^32 / radius^2 */
    int x0, x1, y0, y1;               /* bounding box clipped to the window */
};
static struct leak leaks[MAX_LEAKS];
static unsigned int light[MAX_LEAKS][LEAK_STEPS];   /* L (0-255) | (cb + 128) << 8 | (cr + 128) << 16 */
static unsigned char map_y[256], map_cb[256], map_cr[256];
static unsigned int rng;

static unsigned int next(void)
{
    rng ^= rng << 13;
    rng ^= rng >> 17;
    rng ^= rng << 5;
    return rng;
}
static unsigned int pick(unsigned int low, unsigned int high)      /* inclusive */
{
    return low + next() % (high - low + 1u);
}

/* Colour stops, core to fringe, as Cb and Cr offsets of a full-range BT.601 colour. */
static const signed char ramps[3][3][2] = {
    {{-60, 30}, {-70, 70}, {-40, 100}},        /* WARM: yellow, orange, red */
    {{-50, 90}, {-20, 110}, {10, 100}},        /* RED: orange-red to crimson */
    {{40, 90}, {80, 40}, {60, -40}},           /* RAINBOW: magenta, violet, cyan */
};

static void fill_light(unsigned int index, unsigned int strength, unsigned int color, int cyan)
{
    unsigned int i;
    for (i = 0; i < LEAK_STEPS; ++i) {
        /* t = 1 - d^2 in Q16; smoothstep(t) = t^2 (3 - 2t) */
        unsigned int t = ((LEAK_STEPS - i) << 16) / LEAK_STEPS;
        unsigned int s = (unsigned int)(((unsigned long long)t * t >> 16) * ((3u << 16) - 2u * t) >> 16);
        unsigned int l = (s * strength + (1u << 15)) >> 16;
        unsigned int along = i * 2u * 256u / LEAK_STEPS;   /* 0 core .. 511 fringe over the two segments */
        unsigned int k = along >= 256u ? 1u : 0u, f = along & 255u;
        const signed char *a = ramps[color][k], *b = ramps[color][k + 1u];
        int cb = a[0] + (b[0] - a[0]) * (int)f / 256, cr = a[1] + (b[1] - a[1]) * (int)f / 256;
        if (color == 2u && !cyan && k == 1u) {
            cb = a[0];
            cr = a[1];
        }
        light[index][i] = (l > 255u ? 255u : l) | (unsigned int)(cb + 128) << 8 | (unsigned int)(cr + 128) << 16;
    }
}

static void fill_maps(void)
{
    int cast_b = (int)pick(0, 16) - 8, cast_r = (int)pick(0, 16) - 8;
    unsigned int lift = pick(3, 14), contrast = pick(232, 252), saturation = pick(205, 241);   /* 80-94 % of 256 */
    unsigned int v;
    for (v = 0; v < 256u; ++v) {
        unsigned int y = lift + (v * contrast >> 8) * (255u - lift) / 255u;
        int c = (int)v - 128, cb = 128 + c * (int)saturation / 256 + cast_b, cr = 128 + c * (int)saturation / 256 + cast_r;
        map_y[v] = (unsigned char)(y > 255u ? 255u : y);
        map_cb[v] = (unsigned char)(cb < 0 ? 0 : cb > 255 ? 255 : cb);
        map_cr[v] = (unsigned char)(cr < 0 ? 0 : cr > 255 ? 255 : cr);
    }
}

static unsigned int plan(const struct x100t_leak_setup *setup)
{
    unsigned int count, i, w = (unsigned int)(setup->x1 - setup->x0), h = (unsigned int)(setup->y1 - setup->y0);
    unsigned int shorter = w < h ? w : h;
    if (!setup->leaks || pick(0, 5) == 0)
        return 0;
    count = setup->leaks == 1u ? pick(1, 2) : pick(1, 3);
    for (i = 0; i < count; ++i) {
        struct leak *k = &leaks[i];
        unsigned int side = pick(0, 7), along = pick(10, 90);
        unsigned int radius = setup->leaks == 1u ? shorter * pick(25, 45) / 100u : shorter * pick(35, 70) / 100u;
        unsigned int strength = setup->leaks == 1u ? pick(90, 140) : pick(150, 240);    /* peak L of 255 */
        int out = (int)(radius * pick(10, 35) / 100u);   /* how far outside the edge the centre sits */
        int xa = setup->x0 + (int)(w * along / 100u), ya = setup->y0 + (int)(h * along / 100u);
        switch (side) {
        case 0: k->cx = xa; k->cy = setup->y0 - out; break;               /* top */
        case 1: k->cx = xa; k->cy = setup->y1 + out; break;               /* bottom */
        case 2: k->cx = setup->x0 - out; k->cy = ya; break;               /* left */
        case 3: k->cx = setup->x1 + out; k->cy = ya; break;               /* right */
        case 4: k->cx = setup->x0 - out; k->cy = setup->y0 - out; break;  /* corners */
        case 5: k->cx = setup->x1 + out; k->cy = setup->y0 - out; break;
        case 6: k->cx = setup->x0 - out; k->cy = setup->y1 + out; break;
        default: k->cx = setup->x1 + out; k->cy = setup->y1 + out; break;
        }
        k->radius = radius < 16u ? 16u : radius;
        k->scale = ((unsigned long long)LEAK_STEPS << 32) / ((unsigned long long)k->radius * k->radius);
        k->x0 = k->cx - (int)k->radius < setup->x0 ? setup->x0 : k->cx - (int)k->radius;
        k->x1 = k->cx + (int)k->radius > setup->x1 ? setup->x1 : k->cx + (int)k->radius;
        k->y0 = k->cy - (int)k->radius < setup->y0 ? setup->y0 : k->cy - (int)k->radius;
        k->y1 = k->cy + (int)k->radius > setup->y1 ? setup->y1 : k->cy + (int)k->radius;
        k->x0 &= ~1;
        fill_light(i, strength, setup->color < 3u ? setup->color : 0u, (int)(next() & 1u));
    }
    return count;
}

static unsigned int hash(unsigned int x, unsigned int y)
{
    unsigned int h = x * 0x9e3779b1u ^ y * 0x85ebca77u;
    h ^= h >> 15;
    h *= 0x2c1b3c6du;
    return (h ^ h >> 12) & 255u;
}

/* One leak over its box, pixel pairs: Y0 Y1 Cb Cr. */
static void glow(unsigned char *plane, unsigned int pitch, const struct leak *k, const unsigned int *table, int mono)
{
    int y, x;
    for (y = k->y0; y < k->y1; ++y) {
        unsigned char *row = plane + (unsigned int)y * pitch;
        long long dy = y - k->cy;
        unsigned long long dy2 = (unsigned long long)(dy * dy);
        for (x = k->x0; x + 1 < k->x1; x += 2) {
            long long dx = x + 1 - k->cx;       /* the pair's centre */
            unsigned long long d2 = (unsigned long long)(dx * dx) + dy2;
            unsigned int index = (unsigned int)((d2 * k->scale) >> 32), entry, l, yy, t, n;
            unsigned char *p;
            if (index >= LEAK_STEPS)
                continue;
            entry = table[index];
            l = entry & 255u;
            if (!l)
                continue;
            p = row + (unsigned int)x * 2u;
            for (n = 0; n < 2u; ++n) {
                yy = p[n];
                p[n] = (unsigned char)(yy + ((l * (255u - yy) * 257u + (hash((unsigned int)x + n, (unsigned int)y) << 8)) >> 16));
            }
            if (!mono) {
                int cb = (int)p[2], cr = (int)p[3], lcb = (int)((entry >> 8) & 255u), lcr = (int)(entry >> 16);
                t = l * (255u - (p[0] + p[1]) / 2u) / 255u;
                cb += (lcb - cb) * (int)t / 255;
                cr += (lcr - cr) * (int)t / 255;
                p[2] = (unsigned char)(cb < 0 ? 0 : cb > 255 ? 255 : cb);
                p[3] = (unsigned char)(cr < 0 ? 0 : cr > 255 ? 255 : cr);
            }
        }
    }
}

static void expire(unsigned char *plane, unsigned int pitch, const struct x100t_leak_setup *setup, int mono)
{
    int y, x;
    for (y = setup->y0; y < setup->y1; ++y) {
        unsigned char *p = plane + (unsigned int)y * pitch + (unsigned int)setup->x0 * 2u;
        for (x = setup->x0; x + 1 < setup->x1; x += 2, p += 4) {
            p[0] = map_y[p[0]];
            p[1] = map_y[p[1]];
            if (!mono) {
                p[2] = map_cb[p[2]];
                p[3] = map_cr[p[3]];
            }
        }
    }
}

unsigned int x100t_light_leaks_apply(unsigned char *plane, unsigned int pitch, const struct x100t_leak_setup *setup,
                                     unsigned int seed, int mono, volatile unsigned int *report)
{
    unsigned int count, i;
    if (!setup->leaks && !setup->expired)
        return 0;
    rng = seed ^ 0x6c8e9cf5u;
    if (!rng)
        rng = 1;
    count = plan(setup);
    if (setup->expired) {
        fill_maps();
        expire(plane, pitch, setup, mono);
    }
    for (i = 0; i < count; ++i)
        glow(plane, pitch, &leaks[i], light[i], mono);
    if (report) {
        report[0] = count;
        for (i = 0; i < count && i < MAX_LEAKS; ++i) {
            report[1 + i * 2] = (unsigned int)(leaks[i].cx & 0xffff) | (unsigned int)leaks[i].cy << 16;
            report[2 + i * 2] = leaks[i].radius | (light[i][0] & 255u) << 16;
        }
    }
    return count;
}
