/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study: Taylor Chapman's grain and Color Chrome at the stock begin slot, CPU0 only.
 * Arming, once-per-primary and the size bound raise follow Taylor's lib/still-passes and film-grain.
 * Emulated RAM only, not for release. */
#include "x70_color_chrome.h"
#include "x70_color_chrome_setting.h"
#include "x70_grain.h"
#include "x70_halation.h"
#include "x70_halation_setting.h"
#include "x100t_fx_memory.h"
#include "x100t_fx_settings.h"
#include "x100t_clarity.h"
#include "x100t_light_leaks.h"
#include "x100t_film_borders.h"
#include "x100t_date_stamp.h"

#define START 0x1cb52f4u
#define SUBMIT 0x1cb553cu
#define UNCACHED_ALIAS (1u << 30)
#define PAIRS 64u
/* Cache modes: 0 uncached alias, no maintenance; 1 Taylor's set/way routine;
 * 2 stock's kernel entry, the call stock makes before its own DMA starts. */
#define STOCK_CLEAN_INVALIDATE 0x42634u

enum {
    FX_ARMED, FX_RUNS, FX_EFFECT, FX_BLUE, FX_STRENGTH, FX_SIZE, FX_SEED, FX_ORDER,
    FX_ENTERED, FX_EXITED, FX_CHROME_PAIRS, FX_GRAIN_OK, FX_CACHE, FX_PLANE, FX_GEOMETRY, FX_RAISE,
    FX_STARTS, FX_BEGINS, FX_SUBMITS, FX_RAISED_FROM, FX_RAISED_TO, FX_PREPARE, FX_SKIPPED, FX_LAST_SEED,
    FX_REPEATS, FX_LOG_COUNT, FX_CORE, FX_HALO, FX_HALO_COLOR, FX_HALO_LIT,
    FX_LEASE_MODE, FX_LEASE_STATUS, FX_LEASE_ADDRESS, FX_LEASE_BYTES, FX_LEASE_CODE, FX_LEASE_ACQUIRES,
    FX_LEASE_RELEASES, FX_LEASE_SKIPS, FX_LEASE_CHECK, FX_LEASE_USED, FX_HOLD_ADDRESS, FX_HOLD_BYTES, FX_SEED_MODE, FX_HALO_USED_COLOR, FX_CONTINUOUS_SKIPS, FX_NATIVE,
    FX_PITCH,                               /* M44: the last primary's row pitch in bytes, as stock handed it */
    FX_CLOCK,                               /* M45: stock's clock (seconds since 2000) when the pass began */
    FX_LOG = 48
};
#define LOG_ROWS 16u
#define RAF_PREVIEW_WIDTH 1920u
#define PREVIEW_TICKS 300u                  /* 3 s of 10 ms ticks, as Taylor's */
#define TICK_REGISTER (*(volatile unsigned int *)0xfff00c04u)
/* M45: stock's real-time clock in seconds since 2000, the word that differed by exactly the clock input between two
 * emulated boots (X100T_M45_PHOTOGRAPHIC_RELIABILITY.md). Read only. */
#define CLOCK_SECONDS (*(volatile unsigned int *)0xd6ce34u)
#define SEED_MODE_TICK 1u
#define SEED_MODE_CLOCK 2u
/* M54: words 112-127 (FX_LEAK): the primary request's output words 0xa0-0xbc (112-119), the LIGHT LEAKS setting
 * (120: leaks | color << 4 | expired << 8), then the pass's report (121-127). M55: the camera's settings write word
 * 120 at every pass; a diagnostic override (bit 31, drive key LEAKS) is kept as it is and takes precedence. */
#define LEAK_OVERRIDE 0x80000000u
#define FX_LEAK (FX_LOG + 4 * LOG_ROWS)
#define FX_LEAK_SETTING (FX_LEAK + 8)
#define FX_LEAK_REPORT (FX_LEAK + 9)
extern volatile unsigned int x100t_fx[FX_LEAK + 16];
static struct { unsigned int start, end, tick, valid; } preview;

void x70_grain_dcache_clean_invalidate_all(void);
unsigned int x70_grain_dcache_geometry(void);

static struct x70_chrome_tables tables;
static struct x70_chrome_config config;
static unsigned int table_effect = ~0u, table_blue = ~0u;
static unsigned char *raise_request;

/* Sized as Taylor's halation.c: 16-pixel cells of the 4896 x 3264 plane. */
#define HALO_COLUMNS 306u
#define HALO_ROWS 204u
#define HALO_CELLS (HALO_COLUMNS * HALO_ROWS)
#define HALO_ENTRIES ((HALO_CELLS + 15u) & ~15u)
/* Lease modes for tests: 1 no eligible slot, 2 handle damaged after acquiring, 3 a second lease held
 * through the pass, as a concurrent stock-style user would. */
#define LEASE_NONE 1u
#define LEASE_STALE 2u
#define LEASE_CONCURRENT 3u
/* Tables persist between shots; only the working planes are leased. M57: they live in the mod state region's
 * zero-initialized area (.state_bss, memory_layout.STATE_BSS), not in the image. */
struct x70_halo_tables x100t_halo_tables __attribute__((aligned(32), section(".state_bss")));
static unsigned int halo_strength, halo_color;
static struct fx_memory lease, held;
static unsigned int leased;

/* Stock's recording reservations, as in the mod-region survey. */
#define LEASE_MINIMUM 0x039c4000u
#define LEASE_MAXIMUM 0x20000000u

static void lease_acquire(unsigned int start, unsigned int end, unsigned int output, unsigned int output_bytes)
{
    struct x70_record_memory_extent forbidden[2];
    unsigned int mode = x100t_fx[FX_LEASE_MODE];
    int status;
    forbidden[0].start = start;
    forbidden[0].end = end;
    forbidden[1].start = output;
    forbidden[1].end = output + output_bytes;
    leased = 0;
    if (mode == LEASE_CONCURRENT) {
        if (!fx_memory_acquire(&held, LEASE_MINIMUM, LEASE_MAXIMUM, forbidden, 2)) {
            x100t_fx[FX_HOLD_ADDRESS] = held.base;
            x100t_fx[FX_HOLD_BYTES] = held.bytes;
        }
    }
    status = fx_memory_acquire(&lease, LEASE_MINIMUM, mode == LEASE_NONE ? LEASE_MINIMUM + 1 : LEASE_MAXIMUM, forbidden, 2);
    x100t_fx[FX_LEASE_STATUS] = (unsigned int)status;
    if (status)
        return;
    ++x100t_fx[FX_LEASE_ACQUIRES];
    x100t_fx[FX_LEASE_ADDRESS] = lease.base;
    x100t_fx[FX_LEASE_BYTES] = lease.bytes;
    x100t_fx[FX_LEASE_CODE] = (unsigned int)lease.lease.code;
    leased = 1;
}

static void lease_finish(void)
{
    if (held.lease.code)
        (void)fx_memory_release(&held);
    if (!leased)
        return;
    if (!fx_memory_release(&lease))
        ++x100t_fx[FX_LEASE_RELEASES];
    leased = 0;
}

static int lease_usable(void)
{
    unsigned int address;
    int status;
    if (!leased)
        return 0;
    address = lease.lease.address;
    if (x100t_fx[FX_LEASE_MODE] == LEASE_STALE)
        lease.lease.address = address + 4;
    status = fx_memory_valid(&lease);
    lease.lease.address = address;
    x100t_fx[FX_LEASE_CHECK] = (unsigned int)status;
    return status == 0;
}

/* M47, original extensions to the halation setting; Taylor's engine and setting sources are unchanged.
 * SIZE ("how far the glow spreads", FujiMod manual) widens the two spreading passes. REALISTIC is the engine's own
 * configuration exactly. MEDIUM and LARGE scale the halo and red-halo box radii (cells; 16 px at 4896) by 7/5 and 9/5,
 * rounded, within the engine's 1-16 bound; the core, the source selection and the surround test are unchanged. The
 * passes are running sums on the same reduced planes, so memory is unchanged.
 * ULTRA continues the engine's own strength progression one step: its gains rise about 1.6x per step (WARM 96, 160,
 * 256), so ULTRA is STRONG's gain x 25/16. The engine bounds gain at 1024 and clamps linear light and every channel. */
enum { HALO_REALISTIC, HALO_MEDIUM, HALO_LARGE, HALO_SPREADS };
/* M47 clarity (x100t_clarity.c, original): amount -5..+5 from the stored 0..10. Its state words, for the run report:
 * amount, result, lease bytes used, instructions are not counted here (the run reports pass time). */
extern volatile unsigned int x100t_fx_clarity_state[4];
static int clarity_amount;
#define HALO_ULTRA 4u
static unsigned int halo_spread, halo_spread_used = HALO_SPREADS;

static unsigned int spread_radius(unsigned int radius, unsigned int spread)
{
    static const unsigned int scale[HALO_SPREADS] = {5, 7, 9};
    unsigned int r = (radius * scale[spread] + 2) / 5;
    return r > 16 ? 16 : r;
}

static int halo_config(unsigned int strength, unsigned int color, unsigned int spread, unsigned int width,
    struct x70_halo_config *settings)
{
    unsigned int ultra = strength == HALO_ULTRA;
    if (x70_halo_setting_config(ultra ? X70_HALO_STRONG : strength, color, width, settings))
        return -22;
    if (ultra)
        settings->gain = (settings->gain * 25 + 8) / 16;
    if (spread >= HALO_SPREADS)
        return -22;
    settings->halo_radius = spread_radius(settings->halo_radius, spread);
    settings->red_radius = spread_radius(settings->red_radius, spread);
    return 0;
}

static void halation(unsigned int view, unsigned int width, unsigned int height, unsigned int pitch)
{
    unsigned int strength = x100t_fx[FX_HALO], color = x100t_fx[FX_HALO_COLOR];
    unsigned int film = *(volatile unsigned int *)(0xca2704u + 0x88u);
    struct x70_halo_raster raster;
    struct x70_halo_workspace workspace;
    struct x70_halo_config settings;
    unsigned int mark, i, *accumulators;
    if (!strength)
        return;
    if (!lease_usable()) {
        ++x100t_fx[FX_LEASE_SKIPS];
        return;
    }
    /* Black-and-white films have no color to scatter, so WARM falls back to NEUTRAL on ACROS, MONOCHROME
     * and SEPIA. RED stays: choosing it there is an intentional creative override. */
    if ((film == 5 || (film >= 7 && film <= 10) || (film >= 20 && film <= 23)) && color == X70_HALO_WARM)
        color = X70_HALO_NEUTRAL;
    x100t_fx[FX_HALO_USED_COLOR] = color;
    if (strength != halo_strength || color != halo_color || halo_spread != halo_spread_used) {
        if (halo_config(strength, color, halo_spread, width, &settings) || x70_halo_prepare(&settings, &x100t_halo_tables))
            return;
        halo_strength = strength;
        halo_color = color;
        halo_spread_used = halo_spread;
    }
    mark = lease.used;
    for (i = 0; i < 4; ++i)
        workspace.plane[i] = fx_memory_take(&lease, HALO_ENTRIES * 2);
    workspace.columns = fx_memory_take(&lease, HALO_COLUMNS * 4);
    accumulators = fx_memory_take(&lease, 2 * HALO_COLUMNS * 4);
    if (!workspace.plane[0] || !workspace.plane[1] || !workspace.plane[2] || !workspace.plane[3] || !workspace.columns || !accumulators) {
        fx_memory_rewind(&lease, mark);
        ++x100t_fx[FX_LEASE_SKIPS];
        return;
    }
    raster.data = (unsigned char *)view;
    raster.width = width;
    raster.height = height;
    raster.stride = pitch;
    workspace.cells = HALO_CELLS;
    workspace.column_capacity = HALO_COLUMNS;
    x100t_fx[FX_HALO_LIT] = (unsigned int)x70_halo_process(&raster, &x100t_halo_tables, &workspace, accumulators);
    x100t_fx[FX_LEASE_USED] = lease.used;
    fx_memory_rewind(&lease, mark);
}

/* Clarity's working memory comes from the same lease as halation's, taken and rewound before halation runs, so the
 * pass's peak use stays halation's 503,168 bytes (about 378,000 here). */
#define CLARITY_CELLS HALO_ENTRIES
#define CLARITY_COLUMNS HALO_COLUMNS
static void clarity(unsigned int view, unsigned int width, unsigned int height, unsigned int pitch)
{
    struct x100t_clarity_raster raster;
    struct x100t_clarity_work work;
    unsigned int mark;
    x100t_fx_clarity_state[0] = (unsigned int)clarity_amount;
    if (!clarity_amount)
        return;
    if (!lease_usable()) {
        x100t_fx_clarity_state[1] = 0xfffffff4u;
        ++x100t_fx[FX_LEASE_SKIPS];
        return;
    }
    mark = lease.used;
    work.fine = fx_memory_take(&lease, CLARITY_CELLS * 2);
    work.coarse = fx_memory_take(&lease, CLARITY_CELLS * 2);
    work.spare = fx_memory_take(&lease, CLARITY_CELLS * 2);
    work.sums = fx_memory_take(&lease, CLARITY_COLUMNS * 4);
    work.band = fx_memory_take(&lease, CLARITY_COLUMNS * 4);
    if (!work.fine || !work.coarse || !work.spare || !work.sums || !work.band) {
        fx_memory_rewind(&lease, mark);
        x100t_fx_clarity_state[1] = 0xfffffff4u;
        ++x100t_fx[FX_LEASE_SKIPS];
        return;
    }
    work.cells = CLARITY_CELLS;
    work.columns = CLARITY_COLUMNS;
    raster.data = (unsigned char *)view;
    raster.width = width;
    raster.height = height;
    raster.stride = pitch;
    x100t_fx_clarity_state[2] = lease.used - mark;
    x100t_fx_clarity_state[1] = (unsigned int)x100t_clarity_apply(&raster, &work, clarity_amount);
    fx_memory_rewind(&lease, mark);
}

static void maintain(unsigned int mode)
{
    if (mode == 1)
        x70_grain_dcache_clean_invalidate_all();
    else if (mode == 2)
        ((void (*)(unsigned int, unsigned int))STOCK_CLEAN_INVALIDATE)(0, 0);
    if (mode)
        __asm__ volatile("dsb" ::: "memory");
}

static void chrome(unsigned int view, unsigned int width, unsigned int height, unsigned int pitch)
{
    unsigned int effect = x100t_fx[FX_EFFECT], blue = x100t_fx[FX_BLUE];
    if (!effect && !blue)
        return;
    if (effect != table_effect || blue != table_blue) {
        if (x70_chrome_setting(X70_CHROME_ORDINARY, effect, blue, &config) != 1)
            return;
        x100t_fx[FX_PREPARE] = (unsigned int)x70_chrome_prepare(&config, &tables);
        if (x100t_fx[FX_PREPARE])
            return;
        table_effect = effect;
        table_blue = blue;
    }
    x100t_fx[FX_CHROME_PAIRS] = (unsigned int)x70_chrome_rows(&tables, (unsigned char *)view, width / 2, height, pitch);
}

static void grain(unsigned int view, unsigned int width, unsigned int height, unsigned int pitch, unsigned int seed)
{
    unsigned int strength = x100t_fx[FX_STRENGTH], size = x100t_fx[FX_SIZE];
    if (!strength)
        return;
    x100t_fx[FX_GRAIN_OK] = (unsigned int)x70_grain_prepare(width, strength, size, seed, PAIRS);
    if (x100t_fx[FX_GRAIN_OK])
        x70_grain_apply_rows(view, pitch, width, 0, height, size, seed, PAIRS, 0, 0);
}

/* Native menu values to engine values. */
/* M54 LIGHT LEAKS (x100t_light_leaks.c). The plane is developed whole (4896 x 3264); the encoder keeps a centred
 * window with the output's aspect (run m52-c-size2: an L 1:1 encode of the same plane), so leaks enter at that
 * window's edges. Monochrome films get the light without its colour. */
#define FILM_VALUE (*(volatile unsigned int *)0xca278cu)
/* The centred window with the output's aspect (request + 0xa0, + 0xa4: output width and height, run m54-p-*), x even. */
static void saved_window(unsigned int out_w, unsigned int out_h, unsigned int width, unsigned int height, int *x0, int *y0,
                         int *x1, int *y1)
{
    *x0 = 0;
    *y0 = 0;
    *x1 = (int)width;
    *y1 = (int)height;
    if (!out_w || !out_h || out_w > 8192u || out_h > 8192u)
        return;
    if ((unsigned long long)out_w * height > (unsigned long long)out_h * width) {          /* wider: fewer rows */
        unsigned int rows = (unsigned int)((unsigned long long)width * out_h / out_w);
        *y0 = (int)((height - rows) / 2u);
        *y1 = *y0 + (int)rows;
    } else if ((unsigned long long)out_w * height < (unsigned long long)out_h * width) {   /* narrower: fewer columns */
        unsigned int cols = (unsigned int)((unsigned long long)height * out_w / out_h) & ~1u;
        *x0 = (int)(((width - cols) / 2u) & ~1u);
        *x1 = *x0 + (int)cols;
    }
}

/* M56 FILM BORDERS (x100t_film_borders.c), after the leaks: the frame takes no leak, grain, halation or clarity. Report:
 * x100t_fx_manage words 58-61 (style drawn + 1, frame, framed shots, window). The frame number counts framed shots
 * since power-on, 1-36. */
extern volatile unsigned int x100t_fx_manage[128];
static unsigned int framed;
static void film_borders(unsigned int view, unsigned int pitch, unsigned char *request, unsigned int width, unsigned int height,
                         struct x100t_border_setup *setup)
{
    setup->borders = x100t_fx_values[FX_BORDERS] < 2u ? x100t_fx_values[FX_BORDERS] : 0;
    setup->style = x100t_fx_values[FX_BORDERS_STYLE] < 5u ? x100t_fx_values[FX_BORDERS_STYLE] : 0;
    saved_window(*(unsigned int *)(request + 0xa0), *(unsigned int *)(request + 0xa4), width, height,
                 &setup->x0, &setup->y0, &setup->x1, &setup->y1);
    x100t_fx_manage[58] = 0;
    if (!setup->borders)
        return;
    setup->film = FILM_VALUE;
    setup->frame = framed % 36u + 1u;
    x100t_fx_manage[58] = x100t_film_borders_apply((unsigned char *)view, pitch, setup);
    if (x100t_fx_manage[58])
        ++framed;
    x100t_fx_manage[59] = setup->frame;
    x100t_fx_manage[60] = framed;
    x100t_fx_manage[61] = (unsigned int)(setup->x1 - setup->x0) | (unsigned int)(setup->y1 - setup->y0) << 16;
}

/* M57 DATE STAMP (x100t_date_stamp.c), last before the encoder: over the picture, inside any frame, never on it. The
 * date is stock's clock as the pass began (FX_CLOCK). Report: x100t_fx_stamp words 0-5 (x100t_date_stamp.h), 6 the
 * clock read, 7 the passes that drew a stamp. */
extern volatile unsigned int x100t_fx_stamp[8];
static void date_stamp(unsigned int view, unsigned int pitch, const struct x100t_border_setup *frame)
{
    struct x100t_stamp_setup setup;
    setup.stamp = x100t_fx_values[FX_STAMP];
    x100t_fx_stamp[0] = 0;
    if (setup.stamp != 1u)
        return;
    setup.style = x100t_fx_values[FX_STAMP_STYLE];
    setup.format = x100t_fx_values[FX_STAMP_FORMAT];
    setup.corner = x100t_fx_values[FX_STAMP_CORNER];
    setup.seconds = x100t_fx[FX_CLOCK];
    x100t_film_borders_clear(frame, &setup.x0, &setup.y0, &setup.x1, &setup.y1);
    x100t_fx_stamp[6] = setup.seconds;
    if (x100t_date_stamp_apply((unsigned char *)view, pitch, &setup, x100t_fx_stamp))
        ++x100t_fx_stamp[7];
}

static int monochrome_film(unsigned int film)
{
    return film == 5u || (film >= 7u && film <= 10u) || (film >= 20u && film <= 23u);
}
static void light_leaks(unsigned int view, unsigned int width, unsigned int height, unsigned int pitch, unsigned int seed,
                        unsigned char *request)
{
    unsigned int word = x100t_fx[FX_LEAK_SETTING], out_w = *(unsigned int *)(request + 0xa0), out_h = *(unsigned int *)(request + 0xa4);
    struct x100t_leak_setup setup;
    setup.leaks = word & 15u;
    setup.color = (word >> 4) & 15u;
    setup.expired = (word >> 8) & 1u;
    x100t_fx[FX_LEAK_REPORT] = 0;
    if (setup.leaks > 2u)
        setup.leaks = 0;
    if (!setup.leaks && !setup.expired)
        return;
    saved_window(out_w, out_h, width, height, &setup.x0, &setup.y0, &setup.x1, &setup.y1);
    x100t_light_leaks_apply((unsigned char *)view, pitch, &setup, seed, monochrome_film(FILM_VALUE), &x100t_fx[FX_LEAK_REPORT]);
}

static void use_native_settings(void)
{
    static const unsigned char strengths[3] = {0, 1, 3}, sizes[2] = {1, 2};
    static const unsigned char colors[3] = {X70_HALO_WARM, X70_HALO_RED, X70_HALO_NEUTRAL};
    unsigned int roughness = x100t_fx_values[FX_GRAIN_ROUGHNESS], size = x100t_fx_values[FX_GRAIN_SIZE], color = x100t_fx_values[FX_HALATION_COLOR];
    x100t_fx[FX_STRENGTH] = strengths[roughness < 3 ? roughness : 0];
    x100t_fx[FX_SIZE] = sizes[size < 2 ? size : 0];
    x100t_fx[FX_HALO] = x100t_fx_values[FX_HALATION_STRENGTH] <= HALO_ULTRA ? x100t_fx_values[FX_HALATION_STRENGTH] : 0;
    halo_spread = x100t_fx_values[FX_HALATION_SIZE] < HALO_SPREADS ? x100t_fx_values[FX_HALATION_SIZE] : HALO_REALISTIC;
    {
        unsigned int stored = x100t_fx_values[FX_CLARITY];
        clarity_amount = stored <= 5 ? (int)stored : stored <= 10 ? 5 - (int)stored : 0;
    }
    x100t_fx[FX_HALO_COLOR] = colors[color < 3 ? color : 0];
    x100t_fx[FX_EFFECT] = x100t_fx_values[FX_CHROME_EFFECT] < 3 ? x100t_fx_values[FX_CHROME_EFFECT] : 0;
    x100t_fx[FX_BLUE] = x100t_fx_values[FX_CHROME_BLUE] < 3 ? x100t_fx_values[FX_CHROME_BLUE] : 0;
    if (!(x100t_fx[FX_LEAK_SETTING] & LEAK_OVERRIDE))         /* M55: the native LIGHT LEAKS settings */
        x100t_fx[FX_LEAK_SETTING] = (x100t_fx_values[FX_LEAKS] < 3 ? x100t_fx_values[FX_LEAKS] : 0) |
            (x100t_fx_values[FX_LEAKS_COLOR] < 3 ? x100t_fx_values[FX_LEAKS_COLOR] : 0) << 4 |
            (x100t_fx_values[FX_LEAKS_EXPIRED] < 2 ? x100t_fx_values[FX_LEAKS_EXPIRED] : 0) << 8;
}

void x100t_fx_begin(unsigned char *state)
{
    unsigned char *request = *(unsigned char **)(state + 0x28);
    unsigned int *packet = (unsigned int *)(request + 0xa0 + 0x3c);
    unsigned int plane, width, height, pitch, view, seed, cache;
    ++x100t_fx[FX_BEGINS];
    if (x100t_fx[FX_NATIVE])
        use_native_settings();
    if (*(unsigned int *)(request + 0x0c) != 1 || *(unsigned int *)(request + 0xc0) != 1 || !x100t_fx[FX_ARMED])
        return;
    --x100t_fx[FX_ARMED];
    plane = packet[4];
    pitch = packet[5] * 2;
    x100t_fx[FX_PITCH] = pitch;
    width = packet[6];
    height = packet[7];
    if (!width || (width & 1) || width > 4896 || !height || height > 3264 || pitch < width * 2 || pitch > 9888 || !plane || (plane & 15)) {
        ++x100t_fx[FX_SKIPPED];
        return;
    }
    {
        /* Taylor's once-per-capture rule: RAW+JPEG encodes one plane twice. */
        unsigned int encoded = *(unsigned int *)(request + 0xa0), now = TICK_REGISTER, repeat;
        unsigned int start = plane & ~UNCACHED_ALIAS, end = start + (height - 1) * pitch + width * 2;
        unsigned int row = x100t_fx[FX_LOG_COUNT];
        if (encoded == RAF_PREVIEW_WIDTH) {
            repeat = 0;
            preview.start = start;
            preview.end = end;
            preview.tick = now;
            preview.valid = 1;
        } else {
            repeat = preview.valid && now - preview.tick < PREVIEW_TICKS && start >= preview.start && end <= preview.end;
            preview.valid = 0;
        }
        if (row < LOG_ROWS) {
            x100t_fx[FX_LOG + row * 4] = encoded;
            x100t_fx[FX_LOG + row * 4 + 1] = plane;
            x100t_fx[FX_LOG + row * 4 + 2] = width | height << 16;
            x100t_fx[FX_LOG + row * 4 + 3] = repeat | now << 1;
            x100t_fx[FX_LOG_COUNT] = row + 1;
        }
        if (repeat) {
            ++x100t_fx[FX_REPEATS];
            if (x100t_fx[FX_STRENGTH])
                raise_request = request;
            return;
        }
    }
    {
        unsigned int i;
        for (i = 0; i < 8u; ++i)
            x100t_fx[FX_LEAK + i] = *(unsigned int *)(request + 0xa0 + 4u * i);
    }
    /* Taylor's rule: burst frames record without passes. */
    if (*(volatile unsigned int *)(0xca2704u + 0x0cu) == 1) {
        ++x100t_fx[FX_CONTINUOUS_SKIPS];
        return;
    }
    x100t_fx[FX_ENTERED] = x100t_fx[FX_ENTERED] + 1;
    cache = x100t_fx[FX_CACHE];
    view = cache ? plane & ~UNCACHED_ALIAS : plane;
    /* Seeds: an explicit fixed seed (validation) steps per shot; mode 1 takes the stock tick; mode 2, and the default
     * when no fixed seed is set (a camera's normal state), mixes stock's clock, so the first shot after each power-on
     * differs. */
    x100t_fx[FX_CLOCK] = CLOCK_SECONDS;
    seed = x100t_fx[FX_SEED] + x100t_fx[FX_RUNS] * 40503u;
    if (x100t_fx[FX_SEED_MODE] == SEED_MODE_TICK)
        seed = (TICK_REGISTER + 1u) * 2654435761u ^ (x100t_fx[FX_RUNS] + 1u) * 40503u;
    else if (x100t_fx[FX_SEED_MODE] == SEED_MODE_CLOCK || !x100t_fx[FX_SEED])
        seed = (x100t_fx[FX_CLOCK] + 1u) * 2654435761u ^ (x100t_fx[FX_RUNS] + 1u) * 40503u ^ TICK_REGISTER;
    x100t_fx[FX_LAST_SEED] = seed;
    x100t_fx[FX_PLANE] = plane;
    x100t_fx[FX_GEOMETRY] = x70_grain_dcache_geometry();
    {
        unsigned int core;
        __asm__ volatile("mrc p15, 0, %0, c0, c0, 5" : "=r"(core));
        x100t_fx[FX_CORE] = core;
    }
    if (x100t_fx[FX_HALO] || clarity_amount)
        lease_acquire(plane & ~UNCACHED_ALIAS, (plane & ~UNCACHED_ALIAS) + height * pitch,
                      *(unsigned int *)(request + 0xa0 + 0x0c) & ~UNCACHED_ALIAS, *(unsigned int *)(request + 0xa0 + 0x10));
    maintain(cache);
    clarity(view, width, height, pitch);    /* M47: first, so grain is never sharpened and halation's glow is not structure */
    if (x100t_fx[FX_ORDER]) {
        grain(view, width, height, pitch, seed);
        chrome(view, width, height, pitch);
    } else {
        chrome(view, width, height, pitch);
        grain(view, width, height, pitch, seed);
    }
    halation(view, width, height, pitch);
    light_leaks(view, width, height, pitch, seed, request);     /* M54: after halation, so the glow is light on film */
    if (x100t_fx[FX_NATIVE]) {
        struct x100t_border_setup frame;
        film_borders(view, pitch, request, width, height, &frame);    /* M56 */
        date_stamp(view, pitch, &frame);                               /* M57: last before the encoder */
    }
    maintain(cache);
    lease_finish();
    if (x100t_fx[FX_STRENGTH])
        raise_request = request;
    ++x100t_fx[FX_RUNS];
    x100t_fx[FX_EXITED] = x100t_fx[FX_EXITED] + 1;
}

/* Stock tone-curve words, applied after each stock register copy. Pairs of address and value. */
extern volatile unsigned int x100t_fx_words[64];
void x100t_fx_registers_after(void)
{
    unsigned int i, count = x100t_fx_words[0];
    for (i = 0; i < count && i < 31; ++i)
        *(volatile unsigned int *)x100t_fx_words[1 + 2 * i] = x100t_fx_words[2 + 2 * i];
}

/* Replaces the BL sites of the start routine: each synchronized kind-1 start arms one run. */
void x100t_fx_start(unsigned int priority, unsigned char *request, void (*callback)(int))
{
    ++x100t_fx[FX_STARTS];
    if (*(unsigned int *)(request + 0x0c) == 1 && *(unsigned int *)(request + 0xc0) == 1)
        ++x100t_fx[FX_ARMED];
    ((void (*)(unsigned int, unsigned char *, void (*)(int)))START)(priority, request, callback);
}

/* Replaces begin's BL of submit: Taylor's bound raise, clamped below the capacity. */
void x100t_fx_submit(unsigned char *request)
{
    unsigned int percent = x100t_fx[FX_RAISE];
    ++x100t_fx[FX_SUBMITS];
    if (percent && request == raise_request && *(unsigned int *)(request + 0x0c) == 1) {
        unsigned int *desired = (unsigned int *)(request + 0xa0 + 0x10), *bound = (unsigned int *)(request + 0xa0 + 0x14);
        unsigned int limit = *desired - *desired / 50u;
        unsigned int raised = *bound / 100u * (100u + percent) + *bound % 100u * (100u + percent) / 100u;
        x100t_fx[FX_RAISED_FROM] = *bound;
        *bound = raised > limit ? limit : raised;
        x100t_fx[FX_RAISED_TO] = *bound;
    }
    raise_request = 0;
    ((void (*)(unsigned char *))SUBMIT)(request);
}

/* Division and copies the compiler expects, for a target without udiv. */
unsigned long long __aeabi_uidivmod(unsigned int n, unsigned int d)
{
    unsigned int q = 0, r = 0;
    int i;
    for (i = 31; i >= 0; --i) {
        r = r << 1 | (n >> i & 1);
        if (r >= d) {
            r -= d;
            q |= 1u << i;
        }
    }
    return (unsigned long long)r << 32 | q;
}
unsigned int __aeabi_uidiv(unsigned int n, unsigned int d) { return (unsigned int)__aeabi_uidivmod(n, d); }
unsigned long long __aeabi_idivmod(int n, int d)
{
    unsigned int un = n < 0 ? -(unsigned int)n : (unsigned int)n, ud = d < 0 ? -(unsigned int)d : (unsigned int)d;
    unsigned long long pair = __aeabi_uidivmod(un, ud);
    unsigned int q = (unsigned int)pair, r = (unsigned int)(pair >> 32);
    if ((n < 0) != (d < 0))
        q = -q;
    if (n < 0)
        r = -r;
    return (unsigned long long)r << 32 | q;
}
int __aeabi_idiv(int n, int d) { return (int)(unsigned int)__aeabi_idivmod(n, d); }

void x100t_ud64(unsigned long long n, unsigned long long d, unsigned long long *out)
{
    unsigned long long q = 0, r = 0;
    int i;
    for (i = 63; i >= 0; --i) {
        r = r << 1 | (n >> i & 1);
        if (r >= d) {
            r -= d;
            q |= 1ull << i;
        }
    }
    out[0] = q;
    out[1] = r;
}
void x100t_sd64(long long n, long long d, long long *out)
{
    unsigned long long un = n < 0 ? -(unsigned long long)n : (unsigned long long)n;
    unsigned long long ud = d < 0 ? -(unsigned long long)d : (unsigned long long)d, pair[2];
    x100t_ud64(un, ud, pair);
    out[0] = (n < 0) != (d < 0) ? -(long long)pair[0] : (long long)pair[0];
    out[1] = n < 0 ? -(long long)pair[1] : (long long)pair[1];
}

void *memcpy(void *to, const void *from, unsigned int size)
{
    unsigned char *a = to;
    const unsigned char *b = from;
    while (size--)
        *a++ = *b++;
    return to;
}
void *__aeabi_memcpy(void *to, const void *from, unsigned int size) { return memcpy(to, from, size); }
void *__aeabi_memcpy4(void *to, const void *from, unsigned int size) { return memcpy(to, from, size); }
void *__aeabi_memcpy8(void *to, const void *from, unsigned int size) { return memcpy(to, from, size); }
void *memset(void *to, int value, unsigned int size)
{
    unsigned char *a = to;
    while (size--)
        *a++ = (unsigned char)value;
    return to;
}
void __aeabi_memclr(void *to, unsigned int size) { memset(to, 0, size); }
void __aeabi_memclr4(void *to, unsigned int size) { memset(to, 0, size); }
void __aeabi_memclr8(void *to, unsigned int size) { memset(to, 0, size); }
