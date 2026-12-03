/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M57 DATE STAMP, original implementation (x100t_date_stamp.c). */
#ifndef X100T_DATE_STAMP_H
#define X100T_DATE_STAMP_H
struct x100t_stamp_setup {
    unsigned int stamp;      /* 0 OFF, 1 ON */
    unsigned int style;      /* 0 ORANGE LED, 1 WHITE, 2 YELLOW */
    unsigned int format;     /* 0 'YY MM DD, 1 DD MM 'YY, 2 MM DD 'YY, 3 TIME */
    unsigned int corner;     /* 0 BOTTOM RIGHT, 1 BOTTOM LEFT */
    unsigned int seconds;    /* the camera's clock when the shot was developed: seconds since 2000-01-01 00:00 */
    int x0, y0, x1, y1;      /* the picture area the stamp may use: the saved window less any frame (x0, x1 even) */
};
/* The date and time of `seconds`, or 0 when it is outside 2000-2099 (a two-digit year would be ambiguous). */
struct x100t_stamp_time { unsigned int year, month, day, hour, minute; };
int x100t_stamp_time(unsigned int seconds, struct x100t_stamp_time *out);
/* The text the stamp shows, at most 9 characters: digits, ' ', '\'' and ':'. Returns its length, 0 for an invalid
 * clock or format. */
unsigned int x100t_stamp_text(const struct x100t_stamp_setup *setup, char *out);
/* Draws the stamp on the developed plane (Y0 Y1 Cb Cr pairs) inside the setup's area. Returns 0 when nothing was
 * drawn (OFF, invalid clock or settings, too small an area), else 1 + format. report (6 words) receives: the result,
 * year << 16 | month << 8 | day, hour << 8 | minute, the text's first four characters, and the drawn box as
 * x0 | y0 << 16 and x1 | y1 << 16 (plane pixels, end exclusive). */
unsigned int x100t_date_stamp_apply(unsigned char *plane, unsigned int pitch, const struct x100t_stamp_setup *setup,
                                    volatile unsigned int *report);
#endif
