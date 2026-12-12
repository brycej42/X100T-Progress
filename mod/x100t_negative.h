/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M58 NEGATIVE (x100t_negative.c), an original model (src/x100t_dev/negative_model.py). */
#ifndef X100T_NEGATIVE_H
#define X100T_NEGATIVE_H
/* Negates the window [x0, x1) x [y0, y1) of the developed plane (Y0 Y1 Cb Cr pairs) in place: the picture as a scanned,
 * unconverted color negative. x0 and x1 even. Returns the pairs written; 0, with nothing written, for a bad window. */
unsigned int x100t_negative_apply(unsigned char *plane, unsigned int pitch, int x0, int y0, int x1, int y1);
/* Empty film (a perforation), full-range BT.601 Y, Cb, Cr: near white, brighter than the base. */
extern const unsigned char x100t_negative_hole[3];
#endif
