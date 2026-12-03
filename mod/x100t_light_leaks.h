/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M54 LIGHT LEAKS (incl. EXPIRED), original implementation (x100t_light_leaks.c). */
#ifndef X100T_LIGHT_LEAKS_H
#define X100T_LIGHT_LEAKS_H
struct x100t_leak_setup {
    unsigned int leaks;      /* 0 OFF, 1 SUBTLE, 2 STRONG */
    unsigned int color;      /* 0 WARM, 1 RED, 2 RAINBOW */
    unsigned int expired;    /* 0 OFF, 1 ON */
    int x0, y0, x1, y1;      /* the window the encoder keeps, plane pixels (x0 even) */
};
/* Applies the plan for this seed to the developed plane (Y0 Y1 Cb Cr pairs). Returns the number of leaks; report
 * (7 words) receives the count and each leak's centre, radius and peak. */
unsigned int x100t_light_leaks_apply(unsigned char *plane, unsigned int pitch, const struct x100t_leak_setup *setup,
                                     unsigned int seed, int mono, volatile unsigned int *report);
#endif
