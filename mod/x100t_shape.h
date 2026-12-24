/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M75 SHAPE & ASPECT: X100T encoder-input structures (X100T_M75_CROP_ARCHITECTURE.md). Layouts as the X70 1.10
 * decomp names them (media/image_work.h struct image_input; current_frame_processing_requests.h struct
 * current_resize_packet), confirmed on the X100T by the probe build's records before any use. */
#ifndef X100T_SHAPE_H
#define X100T_SHAPE_H

struct shape_input {
    unsigned int width, unknown_04, height;
    unsigned char *data;
    unsigned int capacity, size, alignment, mode, flags, first, second;
};

struct shape_packet {
    unsigned int mode, shift, scale_x, scale_y;
    unsigned int source_address, source_half_stride, source_width, source_height;
    unsigned int source_max_x, source_max_y;
    unsigned int destination_address, destination_half_stride, margin_x, margin_y;
    unsigned int destination_width, destination_height, destination_max_x, destination_max_y;
    void *distortion;
    void (*completion)(void);
};

#define SHAPE_INPUT_WORDS 11
#define SHAPE_PACKET_WORDS 20
/* site, kind, scale, order, flags, encode kind, initialize, three input pointers; thumbnail input; primary and
 * secondary inputs each followed by the packet their `first` names */
#define SHAPE_PROBE_WORDS (10 + SHAPE_INPUT_WORDS + 2 * (SHAPE_INPUT_WORDS + SHAPE_PACKET_WORDS))

#define SHAPE_RATIO_COUNT 6          /* 65:24, 4:3, 5:4; M76: 17:6, 2.35:1 (47:20), 7:6 (X100T_M76_ADDITIONAL_ASPECTS.md) */
#define SHAPE_FIRST_KEY 13u          /* 12 is a key stock's row-state routine treats specially (0x1089d5c) */
/* crops; refusals (an image of 640 or more columns left whole), the last one's size and reason (1 packet shape: bit 4
 * decimated, bits 8+ mode; 2 no aligned crop; 3 span outside the source; 4 not a stock primary frame size); Exif
 * blocks rewritten; mismatches (a primary frame refused after its Exif stated the crop: never expected) */
enum { SHAPE_REPORT_CROPS, SHAPE_REPORT_REFUSED, SHAPE_REPORT_IN, SHAPE_REPORT_OUT, SHAPE_REPORT_REFUSED_IN,
       SHAPE_REPORT_REFUSED_REASON, SHAPE_REPORT_EXIF, SHAPE_REPORT_MISMATCH, SHAPE_REPORT_WORDS };

extern unsigned int x100t_shape_ratio;
void x100t_shape_chosen(unsigned int key);
unsigned int x100t_shape_key(unsigned int key);
unsigned int x100t_shape_row_key(unsigned int setting, unsigned int key);
unsigned int x100t_shape_footer(unsigned int key, unsigned int width, unsigned int height);
void x100t_shape_restore(unsigned int ratio);
int x100t_shape_current(unsigned int *rw, unsigned int *rh);                 /* M81 */
extern volatile unsigned int x100t_shape_report[SHAPE_REPORT_WORDS];      /* M81 */
int x100t_shape_bounds(unsigned int width, unsigned int height, unsigned int rw, unsigned int rh,
                       unsigned int *out_width, unsigned int *out_height);

#endif
