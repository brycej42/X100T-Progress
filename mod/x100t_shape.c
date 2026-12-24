/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M75 SHAPE & ASPECT, X100T 1.11 (X100T_M75_CROP_ARCHITECTURE.md, X100T_M75_XPAN_CAPTURE.md).
 *
 * The X100T's encoder-input path is the X70's: image_setup_descriptors (0x1cadd50, byte-identical to X70 1.10
 * 0x1ccdd50, 256 of 256 words) and stream_initialize_image (0x1caf310) are called from
 * record_prepare_capture_compression (0x11693bc; sites 0x1169848, 0x1169984) and its direct variant (0x1169a14;
 * sites 0x1169de0, 0x1169f28), at the X70's own offsets. Jake's X70 aspect-ratio mod (the private upstream repository
 * decomp/mods/lib/shaped-capture, read only) crops the encoder inputs at these calls. This file is an independent
 * X100T implementation, written against the X100T's measured contract (m75-r-p-*):
 *
 *  - the primary input carries a resize packet whose source is the whole 4896 x 3264 plane; stock's 16:9 and 1:1
 *    differ from 3:2 only in the packet's destination size (and 16:9's vertical scale), and the warp centers the
 *    destination on the source (stock 1:1 is the exact centered 3264-column crop, stock 16:9 starts at row 252);
 *  - the 160 x 120 thumbnail and the 320 x 240 preview are read from one 320 x 240 buffer that stock has already
 *    letterboxed for its own aspect.
 *
 * An added aspect therefore keeps stock's native aspect at 3:2 and shrinks only the primary destination to the
 * centered aligned crop, keeping the source, its pitch, the scale and the warp; the small buffer's rows outside the
 * crop are filled with stock's margin before either small image is set up. No buffer is allocated or moved.
 *
 * The ratio is chosen natively: IMAGE SIZE gains L, M and S at 65:24, 4:3 and 5:4 (keys 13-21, after stock's nine).
 * An added choice stores stock's same-size 3:2 (setting 0x184 never holds a key stock does not know) and the ratio
 * here; it persists in the settings file's aspect word. Probe build (X100T_SHAPE=probe, development only): every call
 * is recorded in x100t_shape_probe. */
#include "x100t_shape.h"
#include "x100t_fx_settings.h"

extern void STOCK_IMAGE_SETUP_DESCRIPTORS(void *image, unsigned char *source, const struct shape_input *thumbnail,
    const struct shape_input *primary, const struct shape_input *secondary, unsigned int scale, unsigned int order,
    unsigned int flags, unsigned int kind, int initialize);
extern void STOCK_STREAM_INITIALIZE_IMAGE(void *image, unsigned int source, const void *owner, const void *thumbnail,
    const void *primary, const void *secondary, int scale, int order, int flags, int kind);
extern void STOCK_CAPTURE_BUILD_METADATA_BLOCKS(void *state, void *primary, int auxiliary, unsigned char *common,
    void *vendor, void *tags, int option);
extern const void *STOCK_EXIF_SELECT_IFD_TABLE(unsigned int ifd);
extern unsigned int STOCK_EXIF_IFD_TABLE_COUNT(unsigned int ifd);

/* Ratios after stock's: index 1-3 (0 is stock). */
/* Ratio values are saved (x100t_fx_file.aspect): M76's are appended, so M75's 1-3 keep their meaning. 2.35:1 is 47:20. */
static const unsigned char shape_ratios[SHAPE_RATIO_COUNT + 1][2] = { {0, 0}, {65, 24}, {4, 3}, {5, 4}, {17, 6}, {47, 20}, {7, 6} };

/* The ratio in effect (0 stock), and the report: crops, refusals (an added ratio in effect over a stock 3:2 primary
 * whose packet is not the plain full-frame shape; that shot is recorded at stock 3:2 and counted here), and the last
 * crop's input and output sizes (width | height << 16). */
unsigned int x100t_shape_ratio;
volatile unsigned int x100t_shape_report[SHAPE_REPORT_WORDS];

/* ui_input_settings (0xca2704): +0x54 IMAGE SIZE (0 L, 1 M, 2 S), +0x64 aspect (1 3:2, 2 16:9, 3 1:1), one word
 * each; measured for all nine IMAGE SIZE choices (m75-u-*). An added ratio applies only over stock 3:2. */
#define UI_INPUT_SETTINGS 0xca2704u
#define STOCK_ASPECT (*(volatile unsigned int *)(UI_INPUT_SETTINGS + 0x64u))
#define STOCK_ASPECT_3_2 1u

static int shaping(void)
{
    return x100t_shape_ratio && x100t_shape_ratio <= SHAPE_RATIO_COUNT && STOCK_ASPECT == STOCK_ASPECT_3_2;
}

/* M81: the added ratio in effect over stock 3:2 (0 when none), for the RAF geometry writer (x100t_raf_geometry.c). */
int x100t_shape_current(unsigned int *rw, unsigned int *rh)
{
    if (!shaping())
        return 0;
    *rw = shape_ratios[x100t_shape_ratio][0];
    *rh = shape_ratios[x100t_shape_ratio][1];
    return 1;
}

static unsigned int ratio_w(void) { return shape_ratios[x100t_shape_ratio][0]; }
static unsigned int ratio_h(void) { return shape_ratios[x100t_shape_ratio][1]; }

/* IMAGE SIZE (setting 0x184; key = size * 4 + aspect, stock keys 1-3, 5-7, 9-11). Added keys: 13 + size * 3 +
 * ratio - 1. Stock's key switch (0x10835d0, r5 = key) reads each key's size and aspect from the table at 0xabb458 and
 * applies them through 0x900aa8 and 0x900db8; for an added key both calls go through x100t_size_entry /
 * x100t_aspect_entry, which give the size and stock's 3:2 instead of the words past the table's end. */
unsigned int x100t_shape_size_of(unsigned int key, unsigned int stock_size)
{
    return key >= SHAPE_FIRST_KEY && key < SHAPE_FIRST_KEY + 3 * SHAPE_RATIO_COUNT ?
           (key - SHAPE_FIRST_KEY) / SHAPE_RATIO_COUNT : stock_size;
}

unsigned int x100t_shape_aspect_of(unsigned int key, unsigned int stock_aspect)
{
    if (key >= SHAPE_FIRST_KEY && key < SHAPE_FIRST_KEY + 3 * SHAPE_RATIO_COUNT) {
        x100t_shape_chosen(key);
        return STOCK_ASPECT_3_2;
    }
    x100t_shape_chosen(key);
    return stock_aspect;
}

void x100t_shape_chosen(unsigned int key)
{
    unsigned int ratio = key >= SHAPE_FIRST_KEY && key < SHAPE_FIRST_KEY + 3 * SHAPE_RATIO_COUNT ?
                         (key - SHAPE_FIRST_KEY) % SHAPE_RATIO_COUNT + 1 : 0;
    x100t_shape_ratio = ratio;
    x100t_fx_aspect_store(ratio);
}

/* The picker's cursor and the row's value: stock's 3:2 key reads as the added choice of that size while one is on. */
unsigned int x100t_shape_key(unsigned int key)
{
    if (x100t_shape_ratio && x100t_shape_ratio <= SHAPE_RATIO_COUNT && key <= 11u && (key & 3u) == STOCK_ASPECT_3_2)
        return SHAPE_FIRST_KEY + (key >> 2) * SHAPE_RATIO_COUNT + x100t_shape_ratio - 1;
    return key;
}

/* Stock's menu row state routine (0x10857a0, r0 setting, r1 key) shows a choice only if its per-mode availability
 * tables know the key (0x1089e00 onwards); an added key is asked as its size's stock 3:2 key, so it is available,
 * dimmed or hidden exactly when that choice is. */
unsigned int x100t_shape_row_key(unsigned int setting, unsigned int key)
{
    if (setting == 0x184u && key >= SHAPE_FIRST_KEY && key < SHAPE_FIRST_KEY + 3 * SHAPE_RATIO_COUNT)
        return (key - SHAPE_FIRST_KEY) / SHAPE_RATIO_COUNT * 4u + STOCK_ASPECT_3_2;
    return key;
}

/* IMAGE SIZE's footer (0x19e769c, r6 = the cursor's key): stock picks the width and height from the live size and
 * aspect words, then its megapixel routine (0x19e75c4) and formatter run from the join at 0x19e7928, where
 * x100t_footer_entry asks here. An added key shows its own crop of that 3:2 size; every other key keeps stock's. The
 * frame estimate beside it is stock's per-format table (0x19e7628), which has no added formats: it stays the size's
 * 3:2 figure (X100T_M75_ASPECT_RATIOS.md). */
unsigned int x100t_shape_footer(unsigned int key, unsigned int width, unsigned int height)
{
    unsigned int w, h;
    if (key >= SHAPE_FIRST_KEY && key < SHAPE_FIRST_KEY + 3 * SHAPE_RATIO_COUNT && width * 2 == height * 3 &&
        x100t_shape_bounds(width, height, shape_ratios[(key - SHAPE_FIRST_KEY) % SHAPE_RATIO_COUNT + 1][0],
                           shape_ratios[(key - SHAPE_FIRST_KEY) % SHAPE_RATIO_COUNT + 1][1], &w, &h))
        return w | h << 16;
    return width | height << 16;
}

void x100t_shape_restore(unsigned int ratio)
{
    x100t_shape_ratio = ratio <= SHAPE_RATIO_COUNT ? ratio : 0;
}

#ifdef X100T_SHAPE_PROBE
/* Probe record: calls, three reserved words, then the last 4 calls' records. */
volatile unsigned int x100t_shape_probe[4 + 4 * SHAPE_PROBE_WORDS];

static void copy_words(volatile unsigned int *to, const void *from, unsigned int count)
{
    const unsigned int *source = (const unsigned int *)from;
    unsigned int i;
    for (i = 0; i < count; ++i)
        to[i] = source ? source[i] : 0;
}

static void record_input(volatile unsigned int *to, const struct shape_input *input)
{
    copy_words(to, input, SHAPE_INPUT_WORDS);
    copy_words(to + SHAPE_INPUT_WORDS, input ? (const void *)input->first : 0, SHAPE_PACKET_WORDS);
}

static void record_call(unsigned int site, unsigned int kind, const struct shape_input *thumbnail,
    const struct shape_input *primary, const struct shape_input *secondary, unsigned int scale, unsigned int order,
    unsigned int flags, unsigned int encode_kind, int initialize)
{
    unsigned int calls = x100t_shape_probe[0];
    volatile unsigned int *at = x100t_shape_probe + 4 + (calls & 3) * SHAPE_PROBE_WORDS;
    at[0] = site; at[1] = kind; at[2] = scale; at[3] = order; at[4] = flags; at[5] = encode_kind;
    at[6] = (unsigned int)initialize; at[7] = (unsigned int)primary; at[8] = (unsigned int)secondary;
    at[9] = (unsigned int)thumbnail;
    copy_words(at + 10, thumbnail, SHAPE_INPUT_WORDS);
    record_input(at + 10 + SHAPE_INPUT_WORDS, primary);
    record_input(at + 10 + 2 * SHAPE_INPUT_WORDS + SHAPE_PACKET_WORDS, secondary);
    x100t_shape_probe[0] = calls + 1;
}

#define RECORD(...) record_call(__VA_ARGS__)
#else
#define RECORD(...) ((void)0)
#endif

/* The centered crop of a width x height frame at ratio rw:rh, aligned as the encoder needs (widths to 16, heights to
 * 8; nearest aligned value, never larger than the frame). Returns 0 when the ratio is stock or the result is empty. */
int x100t_shape_bounds(unsigned int width, unsigned int height, unsigned int rw, unsigned int rh,
                       unsigned int *out_width, unsigned int *out_height)
{
    unsigned int w = width, h = height;
    if (!rw || !rh || !width || !height || width > 8192 || height > 8192)
        return 0;
    if ((unsigned long long)width * rh > (unsigned long long)height * rw)          /* wider than the ratio: crop columns */
        w = (unsigned int)(((unsigned long long)height * rw * 2 / rh + 16) / 32) * 16;
    else                                                                           /* taller: crop rows */
        h = (unsigned int)(((unsigned long long)width * rh * 2 / rw + 8) / 16) * 8;
    if (w > width) w = width & ~15u;
    if (h > height) h = height & ~7u;
    if (!w || !h || (w == width && h == height))
        return 0;
    *out_width = w;
    *out_height = h;
    return 1;
}

/* Primary: the stock packet maps a full-frame 3:2 destination onto the whole source at one scale per axis, with no
 * margins. Only that shape is cropped; anything else (stock 16:9 or 1:1, RAW CONVERSION sizes, digital
 * teleconversion) passes unchanged. */
static struct shape_input crop_input;
static struct shape_packet crop_packet;

/* Which images are cropped, and which Exif blocks describe a crop: one predicate, by the image's own encoded size.
 * Stock builds an image's Exif block (record_prepare_capture_output) before its encoder inputs
 * (record_prepare_capture_compression): plan-size3's per-image decisions reached each shot's Exif one shot late
 * (m75-m-L6524-play: 3 crops, 2 Exif rewrites; single shots: 0). So both sides ask the same question of the size
 * alone: only stock's primary frames (IMAGE SIZE L, M and S at 3:2) are cropped; every other image keeps its stock
 * canvas and stock Exif. The RAF's embedded 1920 x 1280 preview is such an image (refused as shape 0x111: mode 1,
 * decimated), so its Exif stays 1920 x 1280 (the 1920 x 712 of m75-c-raw-1, plan-size2, is the reproducer). */
static int eligible(unsigned int width, unsigned int height)
{
    return (width == 4896u && height == 3264u) || (width == 3456u && height == 2304u) ||
           (width == 2496u && height == 1664u);
}

static const struct shape_input *refuse(const struct shape_input *input, unsigned int reason)
{
    ++x100t_shape_report[SHAPE_REPORT_REFUSED];
    x100t_shape_report[SHAPE_REPORT_REFUSED_IN] = input->width | input->height << 16;
    x100t_shape_report[SHAPE_REPORT_REFUSED_REASON] = reason;
    if (eligible(input->width, input->height))
        ++x100t_shape_report[SHAPE_REPORT_MISMATCH];      /* its Exif already states the crop: never expected */
    return input;
}

static const struct shape_input *crop_primary(const struct shape_input *input)
{
    const struct shape_packet *packet;
    unsigned int width, height, span_x, span_y;
    if (!input || !input->first || !shaping() || input->width < 640)
        return input;
    if (!eligible(input->width, input->height))
        return refuse(input, 4u);
    packet = (const struct shape_packet *)input->first;
    if (packet->mode != 1 || packet->shift || packet->margin_x || packet->margin_y || !packet->scale_x ||
        packet->scale_x != packet->scale_y || packet->destination_width != input->width ||
        packet->destination_height != input->height || input->width * 2 != input->height * 3 ||
        packet->source_width * 2 != packet->source_height * 3)
        return refuse(input, 1u | (packet->shift ? 0x10u : 0u) | packet->mode << 8);
    if (!x100t_shape_bounds(input->width, input->height, ratio_w(), ratio_h(), &width, &height))
        return refuse(input, 2u);
    /* The warp samples destination d at source_max/2 + (d - (D-1)/2) * scale/4096: the crop's span must stay inside. */
    span_x = (unsigned int)(((unsigned long long)(width - 1) * packet->scale_x + 4095) / 4096);
    span_y = (unsigned int)(((unsigned long long)(height - 1) * packet->scale_y + 4095) / 4096);
    if (span_x > packet->source_max_x || span_y > packet->source_max_y)
        return refuse(input, 3u);
    crop_packet = *packet;
    crop_packet.destination_width = width;
    crop_packet.destination_height = height;
    crop_packet.destination_half_stride = width;
    crop_packet.destination_max_x = width - 1;
    crop_packet.destination_max_y = height - 1;
    crop_input = *input;
    crop_input.width = width;
    crop_input.height = height;
    crop_input.first = (unsigned int)&crop_packet;
    ++x100t_shape_report[SHAPE_REPORT_CROPS];
    x100t_shape_report[SHAPE_REPORT_IN] = input->width | input->height << 16;
    x100t_shape_report[SHAPE_REPORT_OUT] = width | height << 16;
    return &crop_input;
}

/* Small images: blank the rows (or columns) of the 320 x 240 buffer outside the crop of stock's 3:2 letterbox. The
 * buffer is the one both the thumbnail and the preview read; it is addressed through the uncached alias stock hands
 * over, as the still pass's mode 0. The fill is stock's own margin: row 0 lies outside the 3:2 content (rows 13..225),
 * so its bytes are stock's black in whatever 4:2:2 order the buffer uses (zero bytes are green, m75-x1-L3x2). */
static void letterbox_small(const struct shape_input *input)
{
    unsigned int content_width, content_height, width, height, pitch, row, top, bottom, left, right, i;
    unsigned char *data;
    if (!input || !shaping() || input->width != 320 || input->height != 240 || !input->data)
        return;
    pitch = (input->width + input->unknown_04) * 2;
    data = input->data;
    content_width = 320;                    /* stock's 3:2 letterbox inside 320 x 240: 320 x 213, centered */
    content_height = 213;
    if (!x100t_shape_bounds(content_width * 16, content_height * 16, ratio_w(), ratio_h(), &width, &height))
        return;
    width = (width + 8) / 16;
    height = (height + 8) / 16;
    top = (240 - height) / 2;
    bottom = top + height;
    left = (320 - width) / 2 & ~1u;          /* whole 4:2:2 pairs */
    right = left + width;
    if (right > 320) right = 320;
    if (top < 1)
        return;
    for (row = 0; row < 240; ++row) {
        unsigned char *line = data + row * pitch;
        if (row == 0)
            continue;
        if (row < top || row >= bottom) {
            for (i = 0; i < 640; ++i)
                line[i] = data[i];
        } else {
            for (i = 0; i < left * 2; ++i)
                line[i] = data[i];
            for (i = right * 2; i < 640; ++i)
                line[i] = data[i];
        }
    }
}

void x100t_shape_setup_descriptors(void *image, unsigned char *source, const struct shape_input *thumbnail,
    const struct shape_input *primary, const struct shape_input *secondary, unsigned int scale, unsigned int order,
    unsigned int flags, unsigned int kind, int initialize)
{
    const struct shape_input *main = crop_primary(primary);
    if (thumbnail && thumbnail->first) {
        /* the thumbnail's packet reads the 320 x 240 buffer: letterbox it before either small image exists */
        const struct shape_packet *packet = (const struct shape_packet *)thumbnail->first;
        struct shape_input small = { packet->source_width, packet->source_half_stride - packet->source_width,
                                     packet->source_height, (unsigned char *)packet->source_address };
        letterbox_small(&small);
    }
    letterbox_small(secondary);
    RECORD((unsigned int)__builtin_return_address(0) - 4, 1, thumbnail, main, secondary, scale, order, flags,
                kind, initialize);
    STOCK_IMAGE_SETUP_DESCRIPTORS(image, source, thumbnail, main, secondary, scale, order, flags, kind, initialize);
}

void x100t_shape_initialize_stream(void *image, unsigned int source, const void *owner, const void *thumbnail,
    const void *primary, const void *secondary, int scale, int order, int flags, int kind)
{
    const struct shape_input *main = crop_primary((const struct shape_input *)primary);
    letterbox_small((const struct shape_input *)secondary);
    RECORD((unsigned int)__builtin_return_address(0) - 4, 2, (const struct shape_input *)thumbnail, main,
                (const struct shape_input *)secondary, (unsigned int)scale, (unsigned int)order, (unsigned int)flags,
                (unsigned int)kind, 0);
    STOCK_STREAM_INITIALIZE_IMAGE(image, source, owner, thumbnail, main, secondary, scale, order, flags, kind);
}

/* Exif: stock fills ExifImageWidth/Height (0xa002/0xa003, LONG) into the common metadata block from the capture
 * geometry while record_prepare_capture_output (0x1167f24) builds the record metadata; follow the crop. The offsets
 * come from stock's own Exif IFD rule table (32-byte rules: tag, flags, type, limit, callback, count, 3 words, offset). */
struct shape_tiff_rule {
    unsigned short tag, flags, type, limit;
    unsigned int callback, count, unknown[3];
    int offset;
};

#define SHAPE_COMMON_BYTES 0x344u

static unsigned int *exif_dimension(unsigned char *common, unsigned int tag)
{
    const struct shape_tiff_rule *rules = (const struct shape_tiff_rule *)STOCK_EXIF_SELECT_IFD_TABLE(1);
    unsigned int count = STOCK_EXIF_IFD_TABLE_COUNT(1), i;
    for (i = 0; rules && i < count; ++i)
        if (rules[i].tag == tag && rules[i].type == 4 && rules[i].offset >= 0 && !(rules[i].offset & 3) &&
            (unsigned int)rules[i].offset + 4 <= SHAPE_COMMON_BYTES)
            return (unsigned int *)(common + rules[i].offset);
    return 0;
}

void x100t_shape_build_metadata(void *state, void *primary, int auxiliary, unsigned char *common, void *vendor,
                                void *tags, int option)
{
    unsigned int *width, *height, w, h;
    STOCK_CAPTURE_BUILD_METADATA_BLOCKS(state, primary, auxiliary, common, vendor, tags, option);
    if (!common || !shaping())
        return;
    width = exif_dimension(common, 0xa002);
    height = exif_dimension(common, 0xa003);
    if (!width || !height || !eligible(*width, *height))
        return;
    if (!x100t_shape_bounds(*width, *height, ratio_w(), ratio_h(), &w, &h))
        return;
    *width = w;
    *height = h;
    ++x100t_shape_report[SHAPE_REPORT_EXIF];
}
