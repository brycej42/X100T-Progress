/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study (M47): CLARITY, an original approximation (x100t_clarity.c). */
#ifndef X100T_CLARITY_H
#define X100T_CLARITY_H

struct x100t_clarity_raster {
    unsigned char *data;               /* packed Y0 Y1 Cb Cr, in place */
    unsigned int width, height, stride;
};

/* Caller-owned working memory: three planes of `cells` u16 and two rows of `columns` 32-bit entries. */
struct x100t_clarity_work {
    unsigned short *fine, *coarse, *spare;
    unsigned int cells;
    unsigned int *sums;
    int *band;
    unsigned int columns;
};

/* amount -5..+5; 0 returns 0 without touching the plane. Returns 1 when applied, -22 for an invalid raster or
 * amount, -12 when the working memory is too small. */
int x100t_clarity_apply(const struct x100t_clarity_raster *, const struct x100t_clarity_work *, int amount);
#endif
