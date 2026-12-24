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
#include "x100t_negative.h"
#include "x100t_mono_color.h"
#include "x100t_date_stamp.h"
#include "x70_tone_fx.h"
#include "x70_smooth_skin.h"

#ifdef X100T_CUSTOM_BKT
/* M86 CUSTOM SETTINGS BKT: a pass reads its effect values from here: its frame's slot, or the live ones. */
static unsigned int pass_values[FX_FILE_VALUES];
static void live_values(void)
{
    unsigned int i;
    for (i = 0; i < FX_FILE_VALUES; ++i)
        pass_values[i] = x100t_fx_values[i];
}
#define x100t_fx_values pass_values
extern volatile unsigned int x100t_bkt[8];
extern int x100t_bkt_slot(const unsigned char *stage);
extern int x100t_slot_look(int slot, struct fx_recipe *look);
#endif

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
/* M58 ULTRAFINE (X100T_M58_JPEG_QUALITY.md): FujiMod's jpeg-max behavior on X100T. With IMAGE QUALITY at ULTRAFINE or
 * ULTRAFINE+RAW (word Q_MODE), the primary JPEG's first encode takes all-ones quantizers. Stock's capacity, desired size
 * and retry are untouched: a picture the encoder's buffer cannot hold fails that encode, and stock's retry (0x1cb55e4,
 * through submit 0x1cb553c) prepares stock's own, coarser tables again; this request is no longer armed then. The RAF
 * preview (encoded width 1920), the thumbnail and the secondary keep stock's tables. Report words below. */
enum { Q_MODE, Q_ARMED, Q_WRITTEN, Q_REFUSED, Q_PREPARES, Q_CHANNEL, Q_SCALE, Q_KIND };
extern volatile unsigned int x100t_fx_quality[8];
#define TABLE_PRIMARY 0x18ccf90u              /* prepare_tables 0x1cb54c0: luminance, then chrominance */
#define TABLE_SECONDARY 0x18cc900u
#define TABLE_BYTES 64u
#define FINE_SCALE 31u                          /* stock FINE's first scale for the primary (runs m58-j-fine-*) */
static unsigned char *ultra_request;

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

#ifdef X100T_DIAGNOSTIC_LEASE
/* M68 development-only (X100T_M68_CONVERSION_MEMORY.md): after each acquire, a read-only survey of group 0x22 as
 * Jake's reserve (adapted/jake/record-memory) judges it, without its semaphore. Words: 0 surveys; per survey (two
 * kept, 24 words from 1 + slot * 24): status, selected, handle, count, entries, overlap records in use, then counts of
 * slots reserved, referenced, without a valid extent, outside the limits, overlapping the plane, overlapping the
 * output, overlapping an overlap record, eligible; then the first eligible slot (start, bytes), the forbidden plane
 * (start, end), and the first four slots' starts and bytes. Nothing is written outside this array. */
#include "capture/reccont/record_object_list.h"
extern unsigned char record_group_reservations[][26];
extern unsigned short record_group_reference_counts[];
extern unsigned int record_group_object_records[512 * 11];
volatile unsigned int x100t_lease_survey[1 + 2 * 24];
static unsigned int survey_extent(const unsigned int *entry, unsigned int *start)
{
    unsigned int bytes = entry[2], rows;
    if (entry[0] != 0 || entry[1] >= 0x60000000U) return 0;
    *start = entry[1] & 0x3fffffffU;
    if (entry[3] && entry[5]) {
        if (entry[3] > 0x20000000U / entry[5]) return 0;
        rows = entry[3] * entry[5];
        if (rows > bytes) bytes = rows;
    }
    if (!bytes || (bytes & 3) || (*start & 3) || *start < 0x02000000U || *start >= 0x20000000U ||
        bytes > 0x20000000U - *start) return 0;
    return bytes;
}
static void lease_survey(int status, unsigned int low, unsigned int high, const struct x70_record_memory_extent *forbidden)
{
    volatile unsigned int *w = &x100t_lease_survey[1 + (x100t_lease_survey[0]++ & 1u) * 24];
    struct record_object_group *group = record_object_group(FX_MEMORY_GROUP);
    unsigned int canonical = record_canonical_object_group(FX_MEMORY_GROUP), used, slot, i, start, bytes, other;
    int bucket = group->unknown_8;
    for (i = 0; i < 24u; ++i)
        w[i] = 0;
    w[0] = (unsigned int)status;
    w[1] = (unsigned int)record_object_group_state.selected;
    w[2] = (unsigned int)group->handle;
    w[3] = (unsigned int)group->count;
    w[4] = (unsigned int)group->entries;
    for (used = 0; used < 511u && (record_group_object_records[used * 11] & 0xffffu); used++) {}
    w[5] = used;
    w[16] = forbidden[0].start;
    w[17] = forbidden[0].end;
    if (group->count <= 0 || group->count > 200 || !group->entries)
        return;
    for (slot = 0; slot < (unsigned int)group->count; slot++) {
        unsigned int *entry = (unsigned int *)&group->entries[slot];
        bytes = survey_extent(entry, &start);
        if (slot < 4u) {
            w[18 + slot] = bytes ? start : entry[1];
            if (slot < 2u)
                w[22 + slot] = bytes;
        }
        if (record_group_reservations[canonical][slot >> 3] & (0x80U >> (slot & 7))) { ++w[6]; continue; }
        if (bucket && record_group_reference_counts[(bucket - 1) * 201 + slot + 1]) { ++w[7]; continue; }
        if (!bytes) { ++w[8]; continue; }
        if (start < low || start + bytes > high) { ++w[9]; continue; }
        if (start < forbidden[0].end && forbidden[0].start < start + bytes) { ++w[10]; continue; }
        if (start < forbidden[1].end && forbidden[1].start < start + bytes) { ++w[11]; continue; }
        for (i = 0; i < used; i++) {
            unsigned int *payload = &record_group_object_records[i * 11 + 4], other_bytes;
            if (payload[0] != 0) continue;
            other_bytes = survey_extent(payload, &other);
            if (!other_bytes || (start < other + other_bytes && other < start + bytes)) break;
        }
        if (i != used) { ++w[12]; continue; }
        if (!w[13]++) {
            w[14] = start;
            w[15] = bytes;
        }
    }
}
#endif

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
#ifdef X100T_DIAGNOSTIC_LEASE
    lease_survey(-1, LEASE_MINIMUM, mode == LEASE_NONE ? LEASE_MINIMUM + 1 : LEASE_MAXIMUM, forbidden);
#endif
    status = fx_memory_acquire(&lease, LEASE_MINIMUM, mode == LEASE_NONE ? LEASE_MINIMUM + 1 : LEASE_MAXIMUM, forbidden, 2);
    x100t_fx[FX_LEASE_STATUS] = (unsigned int)status;
#ifdef X100T_DIAGNOSTIC_LEASE
    x100t_lease_survey[1 + ((x100t_lease_survey[0] - 1u) & 1u) * 24] = (unsigned int)status;
#endif
    if (status)
        return;
    ++x100t_fx[FX_LEASE_ACQUIRES];
    x100t_fx[FX_LEASE_ADDRESS] = lease.base;
    x100t_fx[FX_LEASE_BYTES] = lease.bytes;
    x100t_fx[FX_LEASE_CODE] = (unsigned int)lease.lease.code;
    leased = 1;
}

#ifdef X100T_PIPELINE_MEMORY
/* M81 Track E (X100T_M81_PIPELINE_MEMORY.md), development builds only (X100T_FX_DEFINES=X100T_PIPELINE_MEMORY): the
 * pass's memory as it runs. Words: 0 passes, 1 lease bytes of the last pass, 2 its lease high-water mark, 3 the
 * largest high-water mark of any pass, 4 the stack pointer at pass entry, 5 the lowest stack pointer sampled at a
 * stage boundary, 6..17 the high-water mark after each stage (clarity, chrome, vignette, smooth skin, grain,
 * halation, light leaks, mono color, borders, negative, stamp, and the end). */
extern volatile unsigned int x100t_fx_memory_peak;
volatile unsigned int x100t_fx_pipeline[18];
static void pipeline_stage(unsigned int stage)
{
    unsigned int sp;
    __asm__ volatile("mov %0, sp" : "=r"(sp));
    if (sp < x100t_fx_pipeline[5])
        x100t_fx_pipeline[5] = sp;
    x100t_fx_pipeline[6 + stage] = x100t_fx_memory_peak;
}
static void pipeline_begin(void)
{
    unsigned int sp, i;
    __asm__ volatile("mov %0, sp" : "=r"(sp));
    x100t_fx_memory_peak = 0;
    x100t_fx_pipeline[4] = x100t_fx_pipeline[5] = sp;
    for (i = 6; i < 18; ++i)
        x100t_fx_pipeline[i] = 0;
}
static void pipeline_end(void)
{
    ++x100t_fx_pipeline[0];
    x100t_fx_pipeline[1] = lease.bytes;
    x100t_fx_pipeline[2] = x100t_fx_memory_peak;
    if (x100t_fx_memory_peak > x100t_fx_pipeline[3])
        x100t_fx_pipeline[3] = x100t_fx_memory_peak;
    pipeline_stage(11);
}
#define PIPELINE(stage) pipeline_stage(stage)
#else
#define pipeline_begin() ((void)0)
#define pipeline_end() ((void)0)
#define PIPELINE(stage) ((void)0)
#endif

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

#ifdef X100T_PHOTO_RECORD
static unsigned int halo_film;
#endif
static void halation(unsigned int view, unsigned int width, unsigned int height, unsigned int pitch)
{
    unsigned int strength = x100t_fx[FX_HALO], color = x100t_fx[FX_HALO_COLOR];
#ifdef X100T_PHOTO_RECORD
    unsigned int film = halo_film;                  /* M86: the photo's film, not the live setting's */
#else
    unsigned int film = *(volatile unsigned int *)(0xca2704u + 0x88u);
#endif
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
#define LIVE_FILM (*(volatile unsigned int *)0xca278cu)
/* M66 RAW CONVERSION effects (X100T_M66_RAW_CONVERSION_EFFECTS.md): a conversion's pass takes the developed film, which
 * stock's development (and x100t_raw_develop_entry for an added film) writes at 0x1926898 + 0x7cc before the encode; a
 * shot's takes the shooting film. */
#define DEVELOPED_FILM (*(volatile unsigned int *)(0x1926898u + 0x7ccu))
static unsigned int pass_film;
#define FILM_VALUE pass_film
#ifdef X100T_PHOTO_RECORD
/* M86 B-27, THE PHOTO A PASS BELONGS TO (X100T_M86_DEVELOPMENT_IDENTITY.md), after upstream a private upstream change by Chris
 * Rudmin: stock names a photo by its capture stage. It writes a photo's MakerNote with that stage immediately before each
 * synchronized primary encode of the photo, the RAF preview's and the JPEG's (runs m86-stg-*), and the stage holds the
 * film it was developed with (+0x50c). So the MakerNote files the record, the next synchronized primary start claims it
 * for its own request, and the pass of that request alone reads it. A start that finds no record, or a pass whose
 * request claimed none, has no film: never the live setting's or another photo's.
 * Report: 0 records filed, 1 claimed, 2 starts without a record, 3 passes without one, 4 the last claimed stage, 5 its
 * film, 6 records replaced before any start claimed them. */
#define STAGE_FILM 0x50cu
#define NO_FILM 0xffffffffu
extern unsigned int X100T_FILM_METADATA(const unsigned char *stage);
volatile unsigned int x100t_photo_report[7];
static struct {
    const unsigned char *stage;
    unsigned int film;
#ifdef X100T_CUSTOM_BKT
    int slot;
#endif
} photo_filed, photo_claimed;
static const unsigned char *photo_request;

unsigned int x100t_photo_metadata(const unsigned char *stage)
{
    ++x100t_photo_report[0];
    if (photo_filed.stage)
        ++x100t_photo_report[6];
    photo_filed.stage = stage;
    photo_filed.film = *(const unsigned int *)(stage + STAGE_FILM);
#ifdef X100T_CUSTOM_BKT
    photo_filed.slot = x100t_bkt_slot(stage);
#endif
    return X100T_FILM_METADATA(stage);
}

static void photo_claim(const unsigned char *request)
{
    photo_claimed = photo_filed;
    photo_request = request;
    photo_filed.stage = 0;
    if (!photo_claimed.stage) {
        ++x100t_photo_report[2];
        return;
    }
    ++x100t_photo_report[1];
    x100t_photo_report[4] = (unsigned int)photo_claimed.stage;
    x100t_photo_report[5] = photo_claimed.film;
}

#ifdef X100T_CUSTOM_BKT
/* The effect values of the photo this request encodes: its slot's, or its slot's favorite's (M87); a slot never saved with
 * effects has them Off. */
static void photo_values(const unsigned char *request)
{
    struct fx_recipe look;
    unsigned int i;
    live_values();
    if (!photo_claimed.stage || photo_request != request || photo_claimed.slot < 0)
        return;
    x100t_slot_look(photo_claimed.slot, &look);
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        if (!(fx_global_values() >> i & 1u))
            pass_values[i] = look.values[i];
    ++x100t_bkt[6];
}
#endif

static unsigned int photo_film(const unsigned char *request)
{
    unsigned int film = NO_FILM;
    if (photo_claimed.stage && photo_request == request)
        film = photo_claimed.film;
    else
        ++x100t_photo_report[3];
    photo_claimed.stage = 0;
    return film;
}
#endif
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
    setup->negative = x100t_fx_values[FX_NEGATIVE] == 1u;     /* M58: the frame is drawn for the negative */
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

/* M58 NEGATIVE (x100t_negative.c), after the frame and before the stamp: the saved window is negated, any frame with it,
 * then a frame's perforations are drawn as empty film; the stamp is drawn after, in its own colors. Report:
 * x100t_fx_manage words 62 (pairs negated) and 63 (perforations drawn). */
static void negative(unsigned int view, unsigned int pitch, const struct x100t_border_setup *frame)
{
    x100t_fx_manage[62] = 0;
    x100t_fx_manage[63] = 0;
    if (!frame->negative)
        return;
    x100t_fx_manage[62] = x100t_negative_apply((unsigned char *)view, pitch, frame->x0, frame->y0, frame->x1, frame->y1);
    x100t_fx_manage[63] = x100t_film_borders_holes((unsigned char *)view, pitch, frame, x100t_negative_hole);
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

/* M64 MONOCHROMATIC COLOR (x100t_mono_color.c, adapted from Taylor Chapman's tone effects), after the leaks and before
 * FILM BORDERS: the toned picture is the print, so halation and leak light on it are toned with it; the frame, the
 * NEGATIVE base and the stamp keep their own colors. Monochrome films only, as FujiMod documents: MONOCHROME, its
 * filters (7-10) and the ACROS films (20-23); not SEPIA (5). Report x100t_fx_mono: 0 pairs toned, 1 film, 2 the steps
 * (wc + 9 | (mg + 9) << 8), 3 passes that toned. */
volatile unsigned int x100t_fx_mono[4];
static struct x100t_mono_table mono_table;
static int mono_built_wc = 0, mono_built_mg = 0;
static void mono_color(unsigned int view, unsigned int pitch, unsigned char *request, unsigned int width, unsigned int height)
{
    int wc = x100t_mono_step(x100t_fx_values[FX_MONO_WC]), mg = x100t_mono_step(x100t_fx_values[FX_MONO_MG]);
    int x0, y0, x1, y1;
    unsigned int film = FILM_VALUE;
    x100t_fx_mono[0] = 0;
    x100t_fx_mono[1] = film;
    x100t_fx_mono[2] = (unsigned int)(wc + 9) | (unsigned int)(mg + 9) << 8;
    if ((!wc && !mg) || !fx_mono_toned_film(film))
        return;
    if (wc != mono_built_wc || mg != mono_built_mg) {
        if (!x100t_mono_color_prepare(wc, mg, &mono_table))
            return;
        mono_built_wc = wc;
        mono_built_mg = mg;
    }
    saved_window(*(unsigned int *)(request + 0xa0), *(unsigned int *)(request + 0xa4), width, height, &x0, &y0, &x1, &y1);
    x100t_fx_mono[0] = x100t_mono_color_apply((unsigned char *)view, pitch, x0, y0, x1, y1, &mono_table);
    if (x100t_fx_mono[0])
        ++x100t_fx_mono[3];
}

/* M78 VIGNETTE (M79: the CREATIVE EFFECTS row FX_VIGNETTE). Taylor Chapman's tone-effects library with the
 * VIGNETTE port and ring dither of a private upstream change (head 4a9cc2f6), copied unchanged to adapted/upstream-m78/tone-effects
 * (X100T_M78_SOURCE_PROVENANCE.md): a cos^4 falloff, 1/3, 2/3 and 1 EV at the corners for WEAK, MEDIUM and STRONG, centered
 * on the window the encoder keeps; the aperture is not read (the library's wide-open falloff, as upstream's EXR II pass).
 * The tables (about 11.5 KB) are taken from the pass's lease and given back; the image keeps none. Report
 * x100t_fx_vignette: 0 status (0 applied, 1 off, 2 no usable lease, 3 window layout refused, 4 tables refused), 1 grade,
 * 2 window width | height << 16, 3 passes vignetted. */
volatile unsigned int x100t_fx_vignette[4];
#ifdef X100T_RAW_VIGNETTE
static unsigned int pass_converting;         /* below, with SMOOTH SKIN */
#endif
static void vignette(unsigned int view, unsigned int pitch, unsigned char *request, unsigned int width, unsigned int height)
{
    unsigned int grade = x100t_fx_values[FX_VIGNETTE], mark, start;
#ifdef X100T_RAW_VIGNETTE
    int own;
#endif
    struct x70_tone_settings settings = {0};
    struct x70_tone_tables *tables;
    int x0, y0, x1, y1;
    x100t_fx_vignette[1] = grade;
    x100t_fx_vignette[0] = 1;
    if (!grade || grade >= FX_VIGNETTE_GRADES)
        return;
    x100t_fx_vignette[0] = 2;
#ifdef X100T_RAW_VIGNETTE
    /* M87 (X100T_M87_RAW_CONVERSION.md): RAW CONVERSION's record group has no free block (M68), but the tables fit the mod's
     * own HALATION tables, which only a pass reads and which no conversion uses (HALATION has no lease there either).
     * HALATION builds them again before its next pass. */
    own = pass_converting && !lease_usable();
    if (!own && !lease_usable())
        return;
#else
    if (!lease_usable())
        return;
#endif
    saved_window(*(unsigned int *)(request + 0xa0), *(unsigned int *)(request + 0xa4), width, height, &x0, &y0, &x1, &y1);
    x100t_fx_vignette[2] = (unsigned int)(x1 - x0) | (unsigned int)(y1 - y0) << 16;
    x100t_fx_vignette[0] = 3;
    start = view + (unsigned int)y0 * pitch + 2u * (unsigned int)x0;
    if ((start & 3u) || (pitch & 3u) || ((x1 - x0) & 1))
        return;
    x100t_fx_vignette[0] = 4;
    mark = lease.used;
#ifdef X100T_RAW_VIGNETTE
    _Static_assert(sizeof *tables <= sizeof x100t_halo_tables && _Alignof(struct x70_tone_tables) <= 32, "VIGNETTE's tables fit HALATION's");
    if (own) {
        halo_strength = 0;
        tables = (struct x70_tone_tables *)(void *)&x100t_halo_tables;
    } else
#endif
    tables = fx_memory_take(&lease, sizeof *tables);
    settings.vignette = (int)grade;
    if (tables && x70_tone_prepare(&settings, 0, 0, (unsigned int)(x1 - x0), (unsigned int)(y1 - y0), tables)) {
        x70_tone_rows(tables, (unsigned char *)start, (unsigned int)(x1 - x0) / 2u, (unsigned int)(y1 - y0), pitch, 0);
        x100t_fx_vignette[0] = 0;
        ++x100t_fx_vignette[3];
    }
#ifdef X100T_RAW_VIGNETTE
    if (!own)
#endif
    fx_memory_rewind(&lease, mark);
}

/* M81 SMOOTH SKIN (X100T_M81_SMOOTH_SKIN.md): Christopher Rudmin's lib/smooth-skin engine
 * (upstream a private upstream change, rev d41ebb72, unchanged in adapted/upstream-m81/smooth-skin) over the saved window, one core, whole
 * window in one call, its 95,240 B scratch from the pass lease (no new image buffer). M82 (X100T_M82_SMOOTH_SKIN.md): the
 * level is the CREATIVE EFFECTS row SMOOTH SKIN EFFECT, value FX_SMOOTH_SKIN (1 WEAK, 2 STRONG), stored, reset and
 * recalled with every other effect; a development build's -DX100T_SMOOTH_SKIN_LEVEL replaces it. RAW CONVERSION never
 * smooths: its pass has no lease and no memory contract for the scratch, and the conversion is refused before the lease
 * is looked at. Report: status (0 applied, 1 off, 2 no lease, 3 window, 4 no scratch, 5 engine refused, 6 RAW
 * CONVERSION), level, window width | height << 16, applied count. */
volatile unsigned int x100t_fx_skin[4];
static unsigned int pass_converting;
static unsigned int skin_level(void)
{
#ifdef X100T_SMOOTH_SKIN_LEVEL
    return X100T_SMOOTH_SKIN_LEVEL;
#else
    return x100t_fx_values[FX_SMOOTH_SKIN];
#endif
}
static void smooth_skin(unsigned int view, unsigned int pitch, unsigned char *request, unsigned int width, unsigned int height)
{
    int x0, y0, x1, y1;
    unsigned int mark, start, level = skin_level();
    struct x70_smooth_skin_scratch *rings;
    x100t_fx_skin[1] = level;
    x100t_fx_skin[0] = 1;
    if (level != X70_SMOOTH_SKIN_WEAK && level != X70_SMOOTH_SKIN_STRONG)
        return;
    x100t_fx_skin[0] = 6;
    if (pass_converting)
        return;
    x100t_fx_skin[0] = 2;
    if (!lease_usable())
        return;
    saved_window(*(unsigned int *)(request + 0xa0), *(unsigned int *)(request + 0xa4), width, height, &x0, &y0, &x1, &y1);
    x100t_fx_skin[2] = (unsigned int)(x1 - x0) | (unsigned int)(y1 - y0) << 16;
    x100t_fx_skin[0] = 3;
    start = view + (unsigned int)y0 * pitch + 2u * (unsigned int)x0;
    if (((x1 - x0) & 1) || (unsigned int)(x1 - x0) > X70_SMOOTH_SKIN_MAX_WIDTH)
        return;
    x100t_fx_skin[0] = 4;
    mark = lease.used;
    rings = fx_memory_take(&lease, sizeof *rings);
    if (rings) {
        x100t_fx_skin[0] = 5;
        if (!x70_smooth_skin_apply((unsigned char *)start, (unsigned int)(x1 - x0), (unsigned int)(y1 - y0), pitch,
                                   (int)level, rings)) {
            x100t_fx_skin[0] = 0;
            ++x100t_fx_skin[3];
        }
    }
    fx_memory_rewind(&lease, mark);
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

#ifdef X100T_DIAGNOSTIC_BEGIN_LOG
volatile unsigned int x100t_begin_log[1 + 4 * 16];
volatile unsigned int x100t_begin_dump[1 + 2 * 128];
#endif

/* M66 RAW CONVERSION effects. Stock's development (0x1d2dfbc, x100t_raw_develop_entry: once per conversion, never for its
 * preview or a BACK; M65 runs m65-b-*) marks one conversion pending; the next kind-1 start whose request word 0xc0 is 0
 * (the conversion's main encode: no synchronized plane packet, runs m66-e-beginlog, m66-e-begindump) arms one pass.
 * Its plane is request + 0xa8, width and height + 0xa0 and + 0xa4, rows dense (pitch = width * 2: run m66-e-convplane2,
 * row 1600 found at plane + 1600 * 9792). Only the geometry measured, 4896 x 3264, is processed; another is counted and
 * left as stock develops it. x100t_fx_raw words: 22 conversions marked; 23 conversion passes run (low half) and
 * conversions skipped for their geometry (high half). */
#define RAW_REPORT_MARKED 22u
#define RAW_REPORT_PASSES 23u
#define RAW_REPORT_SKIPPED 0x10000u
#define CONVERSION_WIDTH 4896u
#define CONVERSION_HEIGHT 3264u
extern volatile unsigned int x100t_fx_raw[24];
static struct { unsigned int pending, armed; } conversion;

/* M72: RAW CONVERSION develops with its own HIGHLIGHT / SHADOW TONE (the RAF's, or the conversion menu's), so the
 * shooting half step must not reach its grid lookup (run m72-c-hl+1.5: one development lookup, key 61, was mixed).
 * Suspended from development until its main encode starts (x100t_fx_start), X100T_M72_TONE_MENU_INTEGRATION.md. */
extern volatile unsigned int x100t_fx_tone_suspended;

void x100t_fx_conversion_developing(void)
{
    conversion.pending = 1;
    x100t_fx_tone_suspended = 1;
    ++x100t_fx_raw[RAW_REPORT_MARKED];
}

void x100t_fx_begin(unsigned char *state)
{
    unsigned char *request = *(unsigned char **)(state + 0x28);
    unsigned int *packet = (unsigned int *)(request + 0xa0 + 0x3c);
    unsigned int plane, width, height, pitch, view, seed, cache, converting;
    ++x100t_fx[FX_BEGINS];
#ifdef X100T_DIAGNOSTIC_BEGIN_LOG
    /* M66 development-only: every begin's request kind words, encoded width and plane size (X100T_M66_RAW_CONVERSION_EFFECTS.md). */
    if (x100t_begin_log[0] < 16u) {
        unsigned int *row = (unsigned int *)&x100t_begin_log[1 + 4 * x100t_begin_log[0]];
        row[0] = *(unsigned int *)(request + 0x0c);
        row[1] = *(unsigned int *)(request + 0xc0);
        row[2] = *(unsigned int *)(request + 0xa0);
        row[3] = packet[6] | packet[7] << 16;
        ++x100t_begin_log[0];
    }
    if (*(unsigned int *)(request + 0x0c) == 1) {          /* the request and its state, for each kind-1 begin (two kept) */
        unsigned int i, slot = x100t_begin_dump[0]++ & 1u;
        for (i = 0; i < 64u; ++i) {
            x100t_begin_dump[1 + slot * 128 + i] = ((unsigned int *)request)[i];
            x100t_begin_dump[1 + slot * 128 + 64 + i] = ((unsigned int *)state)[i];
        }
    }
#endif
#ifdef X100T_CUSTOM_BKT
    photo_values(request);
#endif
    if (x100t_fx[FX_NATIVE])
        use_native_settings();
    converting = *(unsigned int *)(request + 0x0c) == 1 && *(unsigned int *)(request + 0xc0) == 0 && conversion.armed;
    pass_converting = converting;
    if (converting) {
        --conversion.armed;
        plane = *(unsigned int *)(request + 0xa8);
        width = *(unsigned int *)(request + 0xa0);
        height = *(unsigned int *)(request + 0xa4);
        pitch = width * 2u;
        pass_film = DEVELOPED_FILM;
        if (width != CONVERSION_WIDTH || height != CONVERSION_HEIGHT) {
            x100t_fx_raw[RAW_REPORT_PASSES] += RAW_REPORT_SKIPPED;
            return;
        }
    } else {
        if (*(unsigned int *)(request + 0x0c) != 1 || *(unsigned int *)(request + 0xc0) != 1 || !x100t_fx[FX_ARMED])
            return;
        --x100t_fx[FX_ARMED];
        plane = packet[4];
        pitch = packet[5] * 2;
        width = packet[6];
        height = packet[7];
#ifdef X100T_PHOTO_RECORD
        pass_film = photo_film(request);
#else
        pass_film = LIVE_FILM;
#endif
    }
#ifdef X100T_PHOTO_RECORD
    halo_film = pass_film;
#endif
    x100t_fx[FX_PITCH] = pitch;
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
            repeat = !converting && preview.valid && now - preview.tick < PREVIEW_TICKS && start >= preview.start && end <= preview.end;
            preview.valid = 0;
        }
        if (encoded != RAF_PREVIEW_WIDTH && x100t_fx_quality[Q_MODE] == 1u && !converting) {    /* M58: the main encode; M66: a shot's */
            ultra_request = request;
            ++x100t_fx_quality[Q_ARMED];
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
    /* Taylor's rule: burst frames record without passes. M66: a conversion is never a burst frame. */
    if (!converting && *(volatile unsigned int *)(0xca2704u + 0x0cu) == 1) {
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
    if (x100t_fx[FX_HALO] || clarity_amount || x100t_fx_values[FX_VIGNETTE] || (skin_level() && !converting))   /* M78: VIGNETTE's tables; M81: SMOOTH SKIN's rings */
        lease_acquire(plane & ~UNCACHED_ALIAS, (plane & ~UNCACHED_ALIAS) + height * pitch,
                      *(unsigned int *)(request + 0xa0 + 0x0c) & ~UNCACHED_ALIAS, *(unsigned int *)(request + 0xa0 + 0x10));
    pipeline_begin();
    maintain(cache);
    clarity(view, width, height, pitch);    /* M47: first, so grain is never sharpened and halation's glow is not structure */
    PIPELINE(0);
    /* M78 VIGNETTE after COLOR CHROME and before grain, as FujiMod orders it (still pass order 120); with the grain-first
     * order (FX_ORDER) it follows both. */
    /* M81 SMOOTH SKIN (development builds) before grain in both orders, as FujiMod orders it (still pass order 180,
     * after VIGNETTE's 120 and before GRAIN), so grain is never smoothed. */
    if (x100t_fx[FX_ORDER]) {
        smooth_skin(view, pitch, request, width, height);
        PIPELINE(3);
        grain(view, width, height, pitch, seed);
        PIPELINE(4);
        chrome(view, width, height, pitch);
        PIPELINE(1);
        vignette(view, pitch, request, width, height);
        PIPELINE(2);
    } else {
        chrome(view, width, height, pitch);
        PIPELINE(1);
        vignette(view, pitch, request, width, height);
        PIPELINE(2);
        smooth_skin(view, pitch, request, width, height);
        PIPELINE(3);
        grain(view, width, height, pitch, seed);
        PIPELINE(4);
    }
    halation(view, width, height, pitch);
    PIPELINE(5);
    light_leaks(view, width, height, pitch, seed, request);     /* M54: after halation, so the glow is light on film */
    PIPELINE(6);
    if (x100t_fx[FX_NATIVE]) {
        struct x100t_border_setup frame;
        mono_color(view, pitch, request, width, height);              /* M64: before the frame */
        PIPELINE(7);
        film_borders(view, pitch, request, width, height, &frame);    /* M56 */
        PIPELINE(8);
        negative(view, pitch, &frame);                                 /* M58 */
        PIPELINE(9);
        if (!converting)                                               /* M66: the stamp's clock is the shot's, not a conversion's */
            date_stamp(view, pitch, &frame);                           /* M57: last before the encoder */
        PIPELINE(10);
    }
    maintain(cache);
    pipeline_end();
    lease_finish();
    /* M58: Taylor's once-per-capture window runs from the end of the RAF preview's pass, not its start, so a long pass
     * cannot push the main encode of the same plane outside it and process the plane twice. NEGATIVE's pass (about
     * 1.1 G emulated instructions at L 3:2) did, and negated the RAW+JPEG JPEG twice (run m58-n-raw-l32, batch 2,
     * reports/m58-prov/attempts/batch2-repeat). */
    if (preview.valid && *(unsigned int *)(request + 0xa0) == RAF_PREVIEW_WIDTH)
        preview.tick = TICK_REGISTER;
    if (x100t_fx[FX_STRENGTH])
        raise_request = request;
    ++x100t_fx[FX_RUNS];
    if (converting)
        ++x100t_fx_raw[RAW_REPORT_PASSES];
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
#ifdef X100T_PHOTO_RECORD
    if (*(unsigned int *)(request + 0x0c) == 1 && *(unsigned int *)(request + 0xc0) == 1)
        photo_claim(request);
#endif
    if (*(unsigned int *)(request + 0x0c) == 1 && *(unsigned int *)(request + 0xc0) == 1)
        ++x100t_fx[FX_ARMED];
    else if (*(unsigned int *)(request + 0x0c) == 1 && *(unsigned int *)(request + 0xc0) == 0 && conversion.pending) {
        conversion.pending = 0;                 /* M66: the conversion's main encode, once */
#ifdef X100T_PHOTO_RECORD
        photo_filed.stage = 0;                  /* a conversion's MakerNote record is never left for a shot */
#endif
        conversion.armed = 1;
        x100t_fx_tone_suspended = 0;            /* M72 */
    }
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

/* M58: after stock's prepare_tables (0x1cb54c0) in submit (call site 0x1cb5590, x100t_prepare_entry), with the channel
 * it prepared (request + 0xa0). Only the armed request's first prepare is changed, and only when stock prepared both
 * tables at their known places this time (channel + 0x24 == 1). */
void x100t_fx_quality_prepared(unsigned char *channel, unsigned int scale, unsigned int kind)
{
    unsigned char *request = channel - 0xa0, *luma, *chroma;
    unsigned int i;
    ++x100t_fx_quality[Q_PREPARES];
    if (!ultra_request || request != ultra_request)
        return;
    ultra_request = 0;
    x100t_fx_quality[Q_CHANNEL] = (unsigned int)channel;
    x100t_fx_quality[Q_SCALE] = scale;
    x100t_fx_quality[Q_KIND] = kind;
    luma = *(unsigned char **)(channel + 0x28);
    chroma = *(unsigned char **)(channel + 0x2c);
    if (scale != FINE_SCALE || *(unsigned int *)(channel + 0x24) != 1u || luma != (unsigned char *)TABLE_PRIMARY ||
        chroma != (unsigned char *)TABLE_SECONDARY) {
        ++x100t_fx_quality[Q_REFUSED];
        return;
    }
    for (i = 0; i < TABLE_BYTES; ++i) {
        luma[i] = 1;
        chroma[i] = 1;
    }
    ++x100t_fx_quality[Q_WRITTEN];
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
#ifdef X100T_FOLD_RUNTIME   /* M72 measurement only (X100T_M72_MEMORY_ACCOUNTING.md): the copies as aliases; not the default build */
void *__aeabi_memcpy(void *to, const void *from, unsigned int size) __attribute__((alias("memcpy")));
void *__aeabi_memcpy4(void *to, const void *from, unsigned int size) __attribute__((alias("memcpy")));
void *__aeabi_memcpy8(void *to, const void *from, unsigned int size) __attribute__((alias("memcpy")));
#else
void *__aeabi_memcpy(void *to, const void *from, unsigned int size) { return memcpy(to, from, size); }
void *__aeabi_memcpy4(void *to, const void *from, unsigned int size) { return memcpy(to, from, size); }
void *__aeabi_memcpy8(void *to, const void *from, unsigned int size) { return memcpy(to, from, size); }
#endif
void *memset(void *to, int value, unsigned int size)
{
    unsigned char *a = to;
    while (size--)
        *a++ = (unsigned char)value;
    return to;
}
void __aeabi_memclr(void *to, unsigned int size) { memset(to, 0, size); }
#ifdef X100T_FOLD_RUNTIME
void __aeabi_memclr4(void *to, unsigned int size) __attribute__((alias("__aeabi_memclr")));
void __aeabi_memclr8(void *to, unsigned int size) __attribute__((alias("__aeabi_memclr")));
#else
void __aeabi_memclr4(void *to, unsigned int size) { memset(to, 0, size); }
void __aeabi_memclr8(void *to, unsigned int size) { memset(to, 0, size); }
#endif
