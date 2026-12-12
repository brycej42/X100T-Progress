/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M56 FILM BORDERS, original implementation (x100t_film_borders.c). */
#ifndef X100T_FILM_BORDERS_H
#define X100T_FILM_BORDERS_H
struct x100t_border_setup {
    unsigned int borders;    /* 0 OFF, 1 ON */
    unsigned int style;      /* 0 35MM NEGATIVE, 1 35MM SLIDE, 2 INSTANT, 3 THIN BLACK, 4 35-TO-120 */
    unsigned int film;       /* the shot's film value (stock film setting), for the edge print */
    unsigned int frame;      /* 1-36 */
    unsigned int negative;   /* M58: 1 when NEGATIVE negates the window after the frame: holes are left for
                              * x100t_film_borders_holes, and the 35MM NEGATIVE rebate is drawn black (clear film once
                              * negated) */
    int x0, y0, x1, y1;      /* the window the encoder keeps, plane pixels (x0 and x1 even) */
};
/* Draws the frame on the developed plane (Y0 Y1 Cb Cr pairs) inside the window. Returns 0 when nothing was drawn,
 * else 1 + style. */
unsigned int x100t_film_borders_apply(unsigned char *plane, unsigned int pitch, const struct x100t_border_setup *setup);
/* M57: the part of the window no frame element covers (all of it with BORDERS OFF), x0 and x1 even: where DATE STAMP
 * may draw. */
void x100t_film_borders_clear(const struct x100t_border_setup *setup, int *x0, int *y0, int *x1, int *y1);
/* M58 NEGATIVE: after the window was negated, the perforations of a frame drawn for it, in ink (Y, Cb, Cr: empty film,
 * x100t_negative_hole). Returns the holes drawn; 0 without NEGATIVE, BORDERS, or a style with holes. */
unsigned int x100t_film_borders_holes(unsigned char *plane, unsigned int pitch, const struct x100t_border_setup *setup,
                                      const unsigned char ink[3]);
#endif
