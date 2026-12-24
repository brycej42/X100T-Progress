/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study: effect settings on the card, through stock's storage requests, after Jake's lib/cardio.
 * Never touches stock settings or NAND. Without a valid file every effect is Off.
 *
 * M57 format 3 (X100T_M57_SETTINGS_V2.md). Two files alternate, FXSETS.BIN and FXSETS.ALT, each one whole 512-byte record
 * with a generation and CRC: eight sets (C1-C7, current) of 32 values. A save overwrites only the older file, then reads
 * it back and compares it. Load takes the newest valid file, so an interrupted save leaves the previous settings in the
 * other file. Stock has no rename request, and nothing here deletes.
 *
 * Earlier builds kept their records in EFFECTS.BIN and EFFECTS.ALT (format 2, 16 values per set; format 1, eight
 * values, a 44-byte EFFECTS.BIN). When neither FXSETS file exists, the newest valid earlier record is converted in RAM
 * (values 0-12 and recipe names kept, the rest at their defaults); the first save writes FXSETS. The earlier files are
 * never written again, so an earlier build still reads them as they were. A FXSETS record of a later format is refused,
 * and this build then saves nothing, so it cannot overwrite it. Emulated RAM only. */
#include "x100t_fx_settings.h"
#include "x100t_shape.h"
#include "x100t_text_entry.h"
#include "x100t_shooting.h"

#define MAGIC_V1 0x31535846u   /* FXS1: format 1, 44 bytes */
#define MAGIC_V2 0x32535846u   /* FXS2: format 2, 512 bytes, 16 values per set */
#define MAGIC 0x54535846u      /* FXST: format 3 and later; the version field counts */
#define VERSION 3u
#define V1_BYTES 44
#define V1_VALUES 8
#define V2_VERSION 2u
#define V2_SET_BYTES 36
#define V2_VALUES 16
#define V2_KNOWN 13            /* the values format 2 builds wrote: through FILM BORDERS (M56) */
#define VERIFY_FAILED (-3)
#define FUTURE_FORMAT (-4)
#define READ_ONLY (-5)

const unsigned char fx_limits[FX_EFFECT_COUNT] = FX_LIMITS;
#define S FX_SLOT_STOCK
#define A FX_SLOT_ACTION
#define P FX_SLOT_PAGE
const unsigned char x100t_fx_setting_slots[FX_SETTING_SPAN] = {
    0, 1, 2, 3, 4, 5, 6, 7, A, A, A, A, FX_STAMP, FX_STAMP_STYLE, FX_STAMP_FORMAT, FX_STAMP_CORNER,     /* 0x3e0-0x3ef */
#ifdef X100T_DIAGNOSTIC_CAPACITY
    P, P, P, P, P, P, P, P, FX_LEAKS, FX_LEAKS_COLOR, FX_LEAKS_EXPIRED, FX_BORDERS, FX_BORDERS_STYLE, S, S, S,                     /* 0x3f0-0x3ff */
#else
    P, P, P, P, P, P, P, P, FX_LEAKS, FX_LEAKS_COLOR, FX_LEAKS_EXPIRED, FX_BORDERS, FX_BORDERS_STYLE, FX_NEGATIVE, FX_MONO_WC, FX_MONO_MG, /* 0x3f0-0x3ff */
#endif
#ifdef X100T_DIAGNOSTIC_CAPACITY
    A, S, S, S, S, S, S, S, S, S, A, A, S, S, S, S,                                                    /* 0x400-0x40f (M64: UPDATE RECIPE; M67) */
#else
    /* M66: SETTING CONTROL's page (0x401) and its eight policies (0x402-0x409, live values 24-31) */
    /* M67: UNSELECT RECIPE (0x40a) and COMPARE WITH CURRENT (0x40b) */
    /* M76: the text-entry rows NAME, CHARACTER, DELETE, SET (0x40c-0x40f; x100t_text_entry.c) */
    A, P, 24, 25, 26, 27, 28, 29, 30, 31, A, A, A, A, A, A,                                            /* 0x400-0x40f */
#endif
#ifdef X100T_DIAGNOSTIC_CAPACITY
    /* M65 development-only capacity build (never the default): five more pages at 0x410-0x414, and NEGATIVE and
     * MONOCHROMATIC COLOR moved to 0x43f and 0x45e-0x45f (0x3fd-0x3ff become stock's), so every kind of entry is
     * exercised past 0x40f, up to the span's last ID. */
    P, P, P, P, P, S, S, S, S, S, S, S, S, S, S, S,                                                    /* 0x410-0x41f */
    S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S,                                                    /* 0x420-0x42f */
    S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, FX_NEGATIVE,                                          /* 0x430-0x43f */
    S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S,                                                    /* 0x440-0x44f */
    S, S, S, S, S, S, S, S, S, S, S, S, FX_SMOOTH_SKIN, FX_VIGNETTE, FX_MONO_WC, FX_MONO_MG,           /* 0x450-0x45f (M79: VIGNETTE 0x45d; M82: SMOOTH SKIN 0x45c) */
#else
    /* M76: RENAME RECIPE's page (0x410; TEXT ENTRY's in the development-only build) and its RECIPE row (0x411) */
    /* M79: VIGNETTE (0x412) */
    /* M82: SMOOTH SKIN EFFECT (0x413) */
    P, A, FX_VIGNETTE, FX_SMOOTH_SKIN,                                                                 /* 0x410-0x413 */
    /* M87 (x100t_shooting.h): CUSTOM SETTINGS BKT's page (0x414) and rows, FRAMING STYLE (0x419), FILM ROLL's page (0x41a), */
    /* rows and action row (0x420), CUSTOM SETTING NAMES' page (0x421), slot row and text rows */
#ifdef X100T_CUSTOM_BKT
    P, 48, 49, 50, 51,                                                                                 /* 0x414-0x418 */
#else
    S, S, S, S, S,
#endif
#ifdef X100T_FRAMING_STYLE
    52,
#else
    S,
#endif
#ifdef X100T_FILM_ROLL
    P, 53, 54, 55, 56, 57, A,                                                                          /* 0x41a-0x420 */
#else
    S, S, S, S, S, S, S,
#endif
#ifdef X100T_SLOT_NAMES
    P, A, A, A, A, A,                                                                                  /* 0x421-0x426 */
#else
    S, S, S, S, S, S,
#endif
    S, S, S, S, S, S, S, S, S,                                                                         /* 0x427-0x42f */
    S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S,                                                    /* 0x430-0x43f */
    S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S,                                                    /* 0x440-0x44f */
    S, S, S, S, S, S, S, S, S, S, S, S, S, S, S, S,                                                    /* 0x450-0x45f */
#endif
};
#undef S
#undef A
#undef P

typedef void (*done1)(int status);
typedef void (*done2)(int status, int value);
int storage_open_file_async(done2 callback, const char *path, int mode);
int storage_read_async_wrapper(done2 callback, int handle, int size, void *buffer);
int storage_write_file_async(done2 callback, int handle, int size, const void *buffer);
int storage_entry_async(done1 callback, int handle, int zero1, int zero2);
int storage_submit_handle(done1 callback, int handle);
int storage_submit_name(done1 callback, const char *name, int zero);
int storage_current_drive_wrapper(void);

enum { IDLE, LOADING, SAVING, SAVING_RECIPE };        /* M50: a recipe file save (x100t_fx_recipes.c) */
int fx_recipe_save_pending(void);
void fx_recipe_save_run(void (*done)(void));
void fx_recipe_save_prepare(void);
void fx_recipe_save_request(void);
void fx_library_publish_once(void);
int fx_favorite_pending(void);
void fx_favorite_run(void (*done)(void));
void fx_favorite_prepare(int slot);
void fx_favorite_request(void);
int fx_manage_pending(void);                    /* M53: DUPLICATE RECIPE, DELETE RECIPE (x100t_fx_recipes.c) */
void fx_manage_run(void (*done)(void));
void fx_manage_prepare(int kind, int position);
void fx_manage_request(int kind);
static void recipe_saved(void);
/* Status words for tests, read by the host. */
extern volatile unsigned int x100t_fx_store[16];
enum { STORE_LOAD_PENDING, STORE_SAVE_PENDING, STORE_STATE, STORE_LOAD_STATUS, STORE_SAVE_STATUS, STORE_LOADS, STORE_SAVES, STORE_ENABLED,
       STORE_GENERATION, STORE_SOURCE, STORE_TARGET, STORE_VERIFY_FAILS, STORE_WAITS, STORE_GATE, STORE_TASK,
       STORE_FORMAT };   /* M57: the format loaded (3, 2, 1; 0 none) | READ_ONLY_FLAG while a later format is on the card */
#define READ_ONLY_FLAG 0x100u
enum { GATE_CARD = 1, GATE_NOT_REC = 2 };
enum { SOURCE_NONE = 2 };

/* Format 3 files first, then the earlier files, read only when neither format 3 file exists. */
static const char *const names[4] = { "\\FXSETS.BIN", "\\FXSETS.ALT", "\\EFFECTS.BIN", "\\EFFECTS.ALT" };
enum { NAMES_CURRENT = 2, NAMES_ALL = 4 };
static struct fx_settings_file candidate[2] __attribute__((aligned(32)));
static int read_bytes[2], read_result[NAMES_ALL];
static char path[32];
static int handle, which, write_failed;

/* Format 2 (M45-M56): 32-byte header, eight 36-byte sets of 16 values, reserved, CRC. */
struct fx_set_v2 {
    unsigned int present;
    unsigned char values[V2_VALUES];
    char recipe[16];
};
struct fx_settings_file_v2 {
    unsigned int magic, version, generation, bytes, sets_count, set_bytes, reserved_header[2];
    struct fx_set_v2 sets[FX_SET_COUNT];
    unsigned char reserved[188];
    unsigned int checksum;
};
_Static_assert(sizeof(struct fx_settings_file_v2) == 512, "format 2 record");
_Static_assert(sizeof(struct fx_set_v2) == V2_SET_BYTES, "format 2 set");

static unsigned int crc32(const unsigned char *data, unsigned int size)
{
    unsigned int crc = 0xffffffffu, i, bit;
    for (i = 0; i < size; ++i) {
        crc ^= data[i];
        for (bit = 0; bit < 8; ++bit)
            crc = crc >> 1 ^ (0xedb88320u & (0u - (crc & 1u)));
    }
    return ~crc;
}

/* Both formats keep the CRC in the record's last word. */
static unsigned int file_crc(const void *file)
{
    return crc32((const unsigned char *)file, sizeof(struct fx_settings_file) - 4);
}

static unsigned int v1_sum(const unsigned int *words)
{
    unsigned int i, total = 0x9e3779b9u;
    for (i = 0; i < 2 + V1_VALUES; ++i)
        total = (total ^ words[i]) * 16777619u;
    return total;
}

static void zero(void *to, unsigned int bytes)
{
    unsigned char *p = (unsigned char *)to;
    while (bytes--)
        *p++ = 0;
}

static void copy(void *to, const void *from, unsigned int bytes)
{
    unsigned char *p = (unsigned char *)to;
    const unsigned char *q = (const unsigned char *)from;
    while (bytes--)
        *p++ = *q++;
}

static void clear_file(struct fx_settings_file *file)
{
    zero(file, sizeof *file);
    file->magic = MAGIC;
    file->version = VERSION;
    file->bytes = sizeof *file;
    file->sets_count = FX_SET_COUNT;
    file->set_bytes = sizeof file->sets[0];
    file->values_count = FX_EFFECT_COUNT;
}

/* Every value this build knows is in range; values a later build added (at or past FX_EFFECT_COUNT) are kept as they
 * are, unread. */
static int in_range(const unsigned char *values)
{
    unsigned int i;
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        if (values[i] >= fx_limits[i])
            return 0;
    return 1;
}

/* A format 3 record is whole, or it is ignored. -1 damaged, -2 a value out of range, FUTURE_FORMAT a later format. */
static int accept(struct fx_settings_file *file, int bytes)
{
    unsigned int i;
    if (bytes >= 8 && file->magic == MAGIC && file->version > VERSION)
        return FUTURE_FORMAT;
    if (bytes != (int)sizeof *file || file->magic != MAGIC || file->version != VERSION || file->bytes != sizeof *file ||
        file->sets_count != FX_SET_COUNT || file->set_bytes != sizeof file->sets[0] || !file->values_count ||
        file->values_count > FX_FILE_VALUES || file->checksum != file_crc(file))
        return -1;
    for (i = 0; i < FX_SET_COUNT; ++i)
        if (!in_range(file->sets[i].values))
            return -2;
    return 0;
}

/* An earlier record (format 1 or 2), checked as the earlier builds checked it, and, with `out`, converted into a format 3
 * record: generation kept, values 0-12 and recipe names copied, every later value at its default (0). Format 1 becomes
 * the current set at generation 0. A format 2 value past FILM BORDERS must be 0, so nothing an earlier build did not
 * write becomes a setting. Returns 0, -1 damaged or -2 out of range; `generation` receives the record's generation. */
static int accept_earlier(const struct fx_settings_file *file, int bytes, struct fx_settings_file *out, unsigned int *generation)
{
    const struct fx_settings_file_v2 *old = (const struct fx_settings_file_v2 *)file;
    unsigned int i, k;
    if (bytes == V1_BYTES && file->magic == MAGIC_V1) {
        const unsigned int *words = (const unsigned int *)file;
        if (words[1] != 1 || words[2 + V1_VALUES] != v1_sum(words))
            return -1;
        for (i = 0; i < V1_VALUES; ++i)
            if (words[2 + i] > 3 || words[2 + i] >= fx_limits[i])
                return -2;
        *generation = 0;
        if (out) {
            clear_file(out);
            out->sets[FX_CURRENT_SET].present = 1;
            for (i = 0; i < V1_VALUES; ++i)
                out->sets[FX_CURRENT_SET].values[i] = (unsigned char)words[2 + i];
        }
        return 0;
    }
    if (bytes != (int)sizeof *old || old->magic != MAGIC_V2 || old->version != V2_VERSION || old->bytes != sizeof *old ||
        old->sets_count != FX_SET_COUNT || old->set_bytes != V2_SET_BYTES || old->checksum != file_crc(old))
        return -1;
    for (i = 0; i < FX_SET_COUNT; ++i)
        for (k = 0; k < V2_VALUES; ++k)
            if (k < V2_KNOWN ? old->sets[i].values[k] >= fx_limits[k] : old->sets[i].values[k] != 0)
                return -2;
    *generation = old->generation;
    if (out) {
        clear_file(out);
        out->generation = old->generation;
        for (i = 0; i < FX_SET_COUNT; ++i) {
            out->sets[i].present = old->sets[i].present;
            copy(out->sets[i].values, old->sets[i].values, V2_KNOWN);
            copy(out->sets[i].recipe, old->sets[i].recipe, sizeof old->sets[i].recipe);
        }
    }
    return 0;
}

static void make_path(const char *tail)
{
    static const char root[] = "C:\\FUJIMOD";
    unsigned int i = 0, j = 0;
    while (root[i]) {
        path[i] = root[i];
        ++i;
    }
    while (tail[j])
        path[i++] = tail[j++];
    path[i] = 0;
    path[0] = (char)storage_current_drive_wrapper();
}

static void finish(unsigned int word, int status)
{
    x100t_fx_store[word] = (unsigned int)status;
    x100t_fx_store[STORE_STATE] = IDLE;
}

static void read_next(void);

static int load_status;

static void load_complete(void)
{
    ++x100t_fx_store[STORE_LOADS];
    finish(STORE_LOAD_STATUS, load_status);
}

static unsigned int generation_of[2];
static int earlier;              /* reading EFFECTS.BIN and EFFECTS.ALT (formats 1 and 2) */

static void finish_load(void)
{
    int source = SOURCE_NONE, i, base = earlier ? NAMES_CURRENT : 0, future;
    unsigned int format = 0;
    if (!read_result[base] && !read_result[base + 1])
        source = generation_of[1] > generation_of[0];
    else if (!read_result[base])
        source = 0;
    else if (!read_result[base + 1])
        source = 1;
    clear_file(&x100t_fx_file);
    if (source != SOURCE_NONE) {
        if (earlier) {
            accept_earlier(&candidate[source], read_bytes[source], &x100t_fx_file, &generation_of[source]);
            format = candidate[source].magic == MAGIC_V1 ? 1u : 2u;
        } else {
            copy(&x100t_fx_file, &candidate[source], sizeof x100t_fx_file);
            format = VERSION;
        }
        for (i = 0; i < FX_EFFECT_COUNT; ++i)
            x100t_fx_values[i] = x100t_fx_file.sets[FX_CURRENT_SET].values[i];
    }
    for (i = 0; i < FX_POLICY_COUNT; ++i)                                                       /* M66 */
        x100t_fx_values[FX_POLICY_FIRST + i] = x100t_fx_file.policies >> i & 1u;
    x100t_fx_quality[0] = source != SOURCE_NONE && !earlier && x100t_fx_file.quality == 1u;    /* M58 */
    x100t_shape_restore(source != SOURCE_NONE && !earlier ? x100t_fx_file.aspect : 0u);           /* M75 */
#ifdef X100T_OPTIONS
    x100t_options_loaded(source != SOURCE_NONE && !earlier);                                    /* M87 */
#endif
    future = read_result[0] == FUTURE_FORMAT || read_result[1] == FUTURE_FORMAT;
    x100t_fx_store[STORE_FORMAT] = format | (future ? READ_ONLY_FLAG : 0u);
    x100t_fx_store[STORE_SOURCE] = (unsigned int)source;
    x100t_fx_store[STORE_GENERATION] = x100t_fx_file.generation;
    /* Saves go to the older format 3 file; after an earlier record (or none), to FXSETS.BIN. */
    x100t_fx_store[STORE_TARGET] = !earlier && source == 0 ? 1 : 0;
    /* With neither file valid, a damaged one says more than a missing one. */
    load_status = source != SOURCE_NONE ? 0 : read_result[base] < 0 ? read_result[base] : read_result[base + 1] < 0 ? read_result[base + 1] : read_result[base];
    fx_films_load(load_complete);
}

static void closed_read(int status)
{
    struct fx_settings_file *file = &candidate[which & 1];
    (void)status;
    if (x100t_fx_store[STORE_ENABLED] == 2)   /* Test: a damaged file. */
        file->magic ^= 1;
    if (which < NAMES_CURRENT) {
        read_result[which] = accept(file, read_bytes[which & 1]);
        generation_of[which & 1] = file->generation;
    } else {
        read_result[which] = accept_earlier(file, read_bytes[which & 1], 0, &generation_of[which & 1]);
    }
    read_next();
}
static void did_read(int status, int bytes)
{
    read_bytes[which & 1] = status ? 0 : bytes;
    if (status)
        storage_submit_handle(closed_read, handle);
    else
        storage_entry_async(closed_read, handle, 0, 0);
}
/* A file that cannot be opened is missing: its result is the open's status, which is never one of accept's. */
static int opened[NAMES_ALL];
static void opened_read(int status, int value)
{
    opened[which] = !status;
    if (status) {
        read_result[which] = status;
        read_next();
        return;
    }
    handle = value;
    storage_read_async_wrapper(did_read, handle, sizeof candidate[0], &candidate[which & 1]);
}
/* FXSETS.BIN, FXSETS.ALT; then, only when neither exists, EFFECTS.BIN and EFFECTS.ALT. */
static void read_next(void)
{
    ++which;
    if (which == NAMES_CURRENT && (opened[0] || opened[1])) {
        finish_load();
        return;
    }
    if (which == NAMES_CURRENT)
        earlier = 1;
    if (which >= NAMES_ALL) {
        finish_load();
        return;
    }
    make_path(names[which]);
    storage_open_file_async(opened_read, path, 0);
}

static void save_done(int status)
{
    if (!status) {
        x100t_fx_file.generation = candidate[1].generation;
        x100t_fx_file.sets[FX_CURRENT_SET] = candidate[1].sets[FX_CURRENT_SET];
        x100t_fx_store[STORE_GENERATION] = candidate[1].generation;
        x100t_fx_store[STORE_TARGET] ^= 1;
    }
    ++x100t_fx_store[STORE_SAVES];
    finish(STORE_SAVE_STATUS, status);
}

static void verified(int status)
{
    const unsigned char *a = (const unsigned char *)&candidate[0], *b = (const unsigned char *)&candidate[1];
    unsigned int i;
    (void)status;
    if (read_bytes[0] != (int)sizeof candidate[0]) {
        ++x100t_fx_store[STORE_VERIFY_FAILS];
        save_done(VERIFY_FAILED);
        return;
    }
    for (i = 0; i < sizeof candidate[0]; ++i) {
        if (a[i] != b[i]) {
            ++x100t_fx_store[STORE_VERIFY_FAILS];
            save_done(VERIFY_FAILED);
            return;
        }
    }
    save_done(0);
}
static void did_verify(int status, int bytes)
{
    read_bytes[0] = status ? 0 : bytes;
    if (status)
        storage_submit_handle(verified, handle);
    else
        storage_entry_async(verified, handle, 0, 0);
}
static void opened_verify(int status, int value)
{
    if (status) {
        save_done(status);
        return;
    }
    handle = value;
    storage_read_async_wrapper(did_verify, handle, sizeof candidate[0], &candidate[0]);
}

static void closed_write(int status)
{
    if (status || write_failed) {
        save_done(status ? status : write_failed);
        return;
    }
    make_path(names[x100t_fx_store[STORE_TARGET]]);
    storage_open_file_async(opened_verify, path, 0);
}
static void did_write(int status, int bytes)
{
    write_failed = status ? status : bytes != (int)sizeof candidate[1] ? VERIFY_FAILED : 0;
    if (write_failed)
        storage_submit_handle(closed_write, handle);
    else
        storage_entry_async(closed_write, handle, 0, 0);
}
static void opened_write(int status, int value)
{
    if (status) {
        save_done(status);
        return;
    }
    handle = value;
    storage_write_file_async(did_write, handle, sizeof candidate[1], &candidate[1]);
}
static void made_folder(int status)
{
    (void)status;   /* An existing folder is not a failure; the open reports a real one. */
    make_path(names[x100t_fx_store[STORE_TARGET]]);
    storage_open_file_async(opened_write, path, 1);
}

static void pack(void)
{
    copy(&candidate[1], &x100t_fx_file, sizeof candidate[1]);
    fx_profiles_committed(candidate[1].sets[FX_CURRENT_SET].values);
    if (candidate[1].values_count < FX_EFFECT_COUNT)
        candidate[1].values_count = FX_EFFECT_COUNT;
    candidate[1].sets[FX_CURRENT_SET].present = 1;
    candidate[1].generation = x100t_fx_file.generation + 1;
    candidate[1].checksum = file_crc(&candidate[1]);
}

void fx_settings_request_save(void)
{
    x100t_fx_store[STORE_SAVE_PENDING] = 1;
}

/* Stock's own view of the settings, for tests. */
#define PROFILE_READ_VALUE 0x8a35b8u
static const unsigned short watched[] = { 0x193, 0x2f, 0x1a4, 0x1a5, 0x1a6, 0x1a7, 0x16e, 0x199, 0x16c, 0x16d, 0x1ab, 0x1ac, 0x1b1, 0x1b2, 0x1af, 0x1b0 };
extern volatile unsigned int x100t_fx_readback[16];
/* The ISO profile value, then whether stock's menu disables each dynamic range row. */
#define ISO_PROFILE_KEY 0x1d0
#define DR_SETTING 0x199
#define MENU_ROW_STATE 0x10857a0u
extern volatile unsigned int x100t_fx_diagnostics[8];
/* AUTO1 to AUTO3 in P mode: base, maximum, minimum shutter. Plain profile reads, like the rest of this readback. */
static const unsigned short auto_watched[9] = { 0x1de, 0x1df, 0x1e0, 0x1eb, 0x1ec, 0x1ed, 0x1f8, 0x1f9, 0x1fa };
extern volatile unsigned int x100t_fx_auto_readback[9];

static void read_back(void)
{
    static int reading, wait;
    unsigned int i;
    if (reading || ++wait & 0x3f)
        return;
    reading = 1;
    for (i = 0; i < 16; ++i)
        x100t_fx_readback[i] = (unsigned int)((int (*)(int, int, int, int))PROFILE_READ_VALUE)(watched[i], 0, 0, FX_CURRENT_SET);
    x100t_fx_diagnostics[0] = (unsigned int)((int (*)(int, int, int, int))PROFILE_READ_VALUE)(ISO_PROFILE_KEY, 0, 0, FX_CURRENT_SET);
    for (i = 0; i < 9; ++i)
        x100t_fx_auto_readback[i] = (unsigned int)((int (*)(int, int, int, int))PROFILE_READ_VALUE)(auto_watched[i], 0, 0, FX_CURRENT_SET);
/* Test builds only: calling the menu state routine from this tick as well as from recall freezes stock's UI. */
#ifdef FX_DR_ROW_DIAGNOSTICS
    for (i = 0; i < 4; ++i)
        x100t_fx_diagnostics[1 + i] = (unsigned int)((int (*)(int, unsigned int))MENU_ROW_STATE)(DR_SETTING, i);
#endif
    reading = 0;
    fx_film_fallback();
#ifdef X100T_CUSTOM_BKT
    x100t_bkt_follow();
#endif
#ifdef X100T_FILM_ROLL
    x100t_roll_tick();
#endif
}

/* A load waits until stock is in REC (the bytes the host tests also read: UI mode 3, system mode 1) and stock's own media
 * check passes, as Jake's X70 loader waits for an idle REC and a mounted card. Checked every 64th tick, on the tick
 * stock already makes; there is no timer or loop of our own. The task that starts the load is recorded for tests. */
#define UI_MODE_BYTE 0xcb7df4u
#define SYSTEM_MODE_BYTE 0xca3fc4u
int storage_check_media_ready(int zero);
int dispatch_current_task(void);

static int load_ready(void)
{
    static unsigned int wait;
    unsigned int reason = 0;
    if (++wait & 0x3f)
        return 0;
    if (*(volatile unsigned char *)UI_MODE_BYTE != 3 || *(volatile unsigned char *)SYSTEM_MODE_BYTE != 1)
        reason = GATE_NOT_REC;
    else if (storage_check_media_ready(0))
        reason = GATE_CARD;
    x100t_fx_store[STORE_GATE] = reason;
    if (reason) {
        ++x100t_fx_store[STORE_WAITS];
        return 0;
    }
    x100t_fx_store[STORE_TASK] = (unsigned int)dispatch_current_task();
    return 1;
}

static void recipe_saved(void)
{
    x100t_fx_store[STORE_STATE] = IDLE;
}

void fx_settings_tick(void)
{
    fx_text_tick();                     /* M76: entering the text-entry page starts its edit */
    fx_library_publish_once();
    read_back();
    if (!x100t_fx_store[STORE_ENABLED] || x100t_fx_store[STORE_STATE] != IDLE)
        return;
    if (x100t_fx_store[STORE_LOAD_PENDING] && load_ready()) {
        x100t_fx_store[STORE_LOAD_PENDING] = 0;
        x100t_fx_store[STORE_STATE] = LOADING;
        which = -1;
        earlier = 0;
        read_next();
    } else if (x100t_fx_store[STORE_SAVE_PENDING] && (x100t_fx_store[STORE_FORMAT] & READ_ONLY_FLAG)) {
        x100t_fx_store[STORE_SAVE_PENDING] = 0;         /* M57: a later format is on the card; never overwrite it */
        ++x100t_fx_store[STORE_SAVES];
        x100t_fx_store[STORE_SAVE_STATUS] = (unsigned int)READ_ONLY;
    } else if (x100t_fx_store[STORE_SAVE_PENDING]) {
        x100t_fx_store[STORE_SAVE_PENDING] = 0;
        x100t_fx_store[STORE_STATE] = SAVING;
        write_failed = 0;
        pack();
        make_path("");
        storage_submit_name(made_folder, path, 0);
    } else if (fx_recipe_save_pending()) {
        x100t_fx_store[STORE_STATE] = SAVING_RECIPE;
        fx_recipe_save_run(recipe_saved);
    } else if (fx_favorite_pending()) {
        x100t_fx_store[STORE_STATE] = SAVING_RECIPE;      /* SETTINGS.JSN rewritten: the same exclusive card use */
        fx_favorite_run(recipe_saved);
    } else if (fx_manage_pending()) {
        x100t_fx_store[STORE_STATE] = SAVING_RECIPE;      /* M53: a recipe copied or deleted: the same exclusive card use */
        fx_manage_run(recipe_saved);
    }
}

/* M46: OK on one of our pages. Stock's UI picks the OK handler per page setting: MOVIE SET-UP's handler (0xfde3d8)
 * sends the open event for every row, so a value row's node becomes current and the page screen draws its choices;
 * AF's (0xfdd440) does the same for its nested page. An unknown page setting gets the generic handler, which sends the
 * open event and the page follow-up (0xfdd360) or the return event and the popup follow-up (0xfdd3c8). x100t_ok_entry,
 * at 0xfdd3c8, continues at stock's open sequence while the current node is one of our page roots; inside an open
 * choice list (the current node is a value row) OK keeps stock's return, which confirms the choice. The menu manager
 * holds the current node at MANAGER (read as 0xf5c2b0 reads it). */
#define MANAGER 0xc8c0e0u
#define GROUP_ROOT(group) (*(const unsigned int *)(0xb5929cu + 4 * (group)))
extern volatile unsigned int x100t_fx_pages[2 * FX_PAGE_SLOTS];
int x100t_fx_ok_opens(void)
{
    unsigned int node = *(volatile unsigned int *)MANAGER, i;
    for (i = 0; i < FX_PAGE_SLOTS && x100t_fx_pages[i]; ++i)
        if (node && node == GROUP_ROOT(x100t_fx_pages[i]))
            return 1;
    return 0;
}

/* M46 page screen. Stock's UI shows a page through a screen bound to one group (screen 0x41c draws group 0x2e: its
 * callback 0x19d7f0c passes the constant to the page-screen draw 0x19e6b98). All our pages use that screen; its group
 * comes from here: the manager's current node's group when it is one of our pages, else the screen's own 0x2e. */
#define PAGE_SCREEN_GROUP 0x2eu
X100T_ARM_ENTRY unsigned int x100t_fx_page_screen_group(void)
{
    const unsigned int *node = *(const unsigned int *const *)MANAGER;
    unsigned int i;
    if (node)
        for (i = 0; i < FX_PAGE_SLOTS && x100t_fx_pages[i]; ++i)
            if (node[0] == x100t_fx_pages[i])
                return node[0];
    return PAGE_SCREEN_GROUP;
}

/* Stock's list icons are font glyphs inside a row's label. Ours are vectors in the bitmap catalog, so
 * the row's one grid draw becomes two pixel draws: the icon, then the label one icon advance to its right. */
#define GRID_DRAW 0x19aa858u
#define PIXEL_DRAW 0x19aaac4u
#define GRID_WIDTH 20
#define GRID_HEIGHT 24
#define ROW_ICON_X 4
#define ROW_ICON_Y 9
#define ROW_TEXT_ADVANCE 48
#define PIXEL_MODE_METRIC 3
#define ROW_ICONS 64         /* (label text, icon key) pairs: rows and page titles (M64: 16 at STATE + 0x980, all used); M65: 64 at STATE + 0x1580. A bitmap is shared by any number of pairs */
extern const unsigned int x100t_fx_row_icons[ROW_ICONS * 2];

X100T_ARM_ENTRY void x100t_fx_row_grid(int column, int row, unsigned int id, int mode)
{
    typedef void (*pixel_draw)(int, int, unsigned int, int, unsigned int, unsigned short, unsigned short);
    unsigned int i;
    for (i = 0; i < ROW_ICONS && x100t_fx_row_icons[i * 2]; ++i) {     /* M65: the pairs end at the first 0 label */
        if (id == x100t_fx_row_icons[i * 2]) {
            int x = (column - 1) * GRID_WIDTH, y = (row - 1) * GRID_HEIGHT;
            ((pixel_draw)PIXEL_DRAW)(x + ROW_ICON_X, y + ROW_ICON_Y, x100t_fx_row_icons[i * 2 + 1], 0, PIXEL_MODE_METRIC, 100, 100);
            ((pixel_draw)PIXEL_DRAW)(x + ROW_TEXT_ADVANCE, y, id, 0, PIXEL_MODE_METRIC, 0, 0);
            return;
        }
    }
    ((void (*)(int, int, unsigned int, int))GRID_DRAW)(column, row, id, mode);
}

/* A row's value. Stock's aligned draw has no path to the added film icons, so they are placed where stock's
 * right-aligned values end, after Jake's x70_resources_tree_aligned_resource. Everything else is stock's. */
#define ALIGNED_DRAW 0x19ab6e8u
#define LAST_STOCK_BITMAP 0xff000bf1u
#define VALUE_END 617
#define FILM_ICON_SIZE 36
#define FILM_ICON_Y 6

/* M49: the RECIPES row has no current value. Its list opens on its first recipe, so stock would show that name as the
 * row's value; the row's value is not drawn at all. Its texts are the IDs in the library plan's last two words. */
#define LIBRARY_PLAN_WORDS 88
#define LIBRARY_FIRST_TEXT 86
#define LIBRARY_LAST_TEXT 87
extern const unsigned int x100t_fx_library_plan[LIBRARY_PLAN_WORDS];

X100T_ARM_ENTRY void x100t_fx_row_value(int column, int columns, int row, int rows, int halign, int valign, unsigned int id, short option,
                        unsigned short scale_x, unsigned short scale_y)
{
    if (x100t_fx_library_plan[LIBRARY_FIRST_TEXT] && id >= x100t_fx_library_plan[LIBRARY_FIRST_TEXT] &&
        id <= x100t_fx_library_plan[LIBRARY_LAST_TEXT])
        return;
    if (id > LAST_STOCK_BITMAP) {
        ((void (*)(int, int, unsigned int, int, unsigned int, unsigned short, unsigned short))PIXEL_DRAW)(
            VALUE_END - FILM_ICON_SIZE, (row - 1) * GRID_HEIGHT + FILM_ICON_Y, id, 0, PIXEL_MODE_METRIC, 100, 100);
        return;
    }
    ((void (*)(int, int, int, int, int, int, unsigned int, short, unsigned short, unsigned short))ALIGNED_DRAW)(
        column, columns, row, rows, halign, valign, id, option, scale_x, scale_y);
}

/* A slot page's value is an item whose x is stock's right-align sentinel, which only stock's text path resolves.
 * An added film's icon is placed at this page's value edge instead. Offsets are X100T's, from drawer 0x19ab788. */
#define ITEM_DRAW 0x19ab788u
#define ITEM_Y 0xe
#define PAGE_VALUE_END 580

X100T_ARM_ENTRY void x100t_fx_tree_item(unsigned char *item)
{
    unsigned int id = *(unsigned int *)item;
    if (id > LAST_STOCK_BITMAP) {
        ((void (*)(int, int, unsigned int, int, unsigned int, unsigned short, unsigned short))PIXEL_DRAW)(
            PAGE_VALUE_END - FILM_ICON_SIZE, *(short *)(item + ITEM_Y) + FILM_ICON_Y, id, 0, PIXEL_MODE_METRIC, 100, 100);
        return;
    }
    ((void (*)(unsigned char *))ITEM_DRAW)(item);
}

/* M46 tab column. Stock's drawer (0x19ecdc0) draws its SHOOTING tabs, then its three SETUP tabs, one icon per call of
 * TAB_ICON_DRAW at grid rows 3, 5, 7, ..., into eight fixed slots (rows 3 to 17). With the sixth SHOOTING tab the
 * installer raises stock's count to 6 and routes both calls here. The sixth tab's icon is the derived stock icon for
 * the column theme stock uses (word TAB_THEME, read as the drawer reads it), selected when stock's cursor is on it.
 * Nine tabs exceed the eight slots: the window keeps every tab reachable by moving one slot down while the cursor is
 * on SETUP 3, the only tab outside the first eight. With any other count (one in some modes, three in PLAYBACK)
 * stock's drawing is unchanged. The thunks pass stock's count, the drawer's local at fp - 0xa8. */
#define TAB_ICON_DRAW 0x19aaab0u
#define TAB_MENU 0x1839824u          /* stock menu state: +4 menu group, +0x1f tab within the group */
#define TAB_THEME 0x18397f0u
#define TAB_GROUP_SHOOTING 0x1u
#define TAB_GROUP_PLAYBACK 0x30u
#define TAB_GROUP_SETUP 0x42u
#define TAB_FIRST_ROW 3
#define TAB_LAST_ROW 17
#define TAB_SIXTH 5
#define TAB_SETUP_LAST 2
enum { TAB_COLUMN_COUNT = 6 };
extern volatile unsigned int x100t_fx_tab_column[8];   /* (selected, normal) per theme, then the SHOOTING count */

static int tab_window(void)
{
    unsigned int group = *(volatile unsigned int *)(TAB_MENU + 4);
    unsigned int tab = *(volatile unsigned char *)(TAB_MENU + 0x1f);
    return group == TAB_GROUP_SETUP && tab == TAB_SETUP_LAST ? 1 : 0;
}

static int tab_column_active(int count)
{
    return x100t_fx_tab_column[TAB_COLUMN_COUNT] != 0 && (unsigned int)count == x100t_fx_tab_column[TAB_COLUMN_COUNT];
}

void x100t_fx_tab_shooting(int column, int row, unsigned int id, int count)
{
    if (tab_column_active(count)) {
        unsigned int group = *(volatile unsigned int *)(TAB_MENU + 4);
        if ((row - TAB_FIRST_ROW) / 2 == TAB_SIXTH && group != TAB_GROUP_PLAYBACK) {
            unsigned int word = *(volatile unsigned int *)TAB_THEME, theme = word == 0 ? 1 : word == 2 ? 2 : 0;
            int selected = group == TAB_GROUP_SHOOTING && *(volatile unsigned char *)(TAB_MENU + 0x1f) == TAB_SIXTH;
            id = x100t_fx_tab_column[theme * 2 + (selected ? 0 : 1)];
        }
        row -= 2 * tab_window();
        if (row < TAB_FIRST_ROW)
            return;
    }
    ((void (*)(int, int, unsigned int))TAB_ICON_DRAW)(column, row, id);
}

void x100t_fx_tab_setup(int column, int row, unsigned int id, int count)
{
    if (tab_column_active(count)) {
        row -= 2 * tab_window();
        if (row > TAB_LAST_ROW)
            return;
    }
    ((void (*)(int, int, unsigned int))TAB_ICON_DRAW)(column, row, id);
}

/* M46 page settings. A page row has no value of its own: stock's translation for MOVIE SET-UP's setting 0x17d
 * (0x108eefc) asks the menu manager for the page's visible child key (0xf5a2b0: group, setting, index 0) in modes 1
 * and 0x10, and answers END, no value, otherwise. Our pages do the same through the same routine. */
#define PAGE_NO_VALUE 0x7ffffffeu
#define GROUP_ROOTS 0xb5929cu
#define NODE_SETTING 2
#define NODE_CHILDREN 8
/* x100t_fx_pages (M65: STATE + 0x1500): page groups, 0-terminated, then their title texts. */
/* The key stock's row reader (0xf59ee0) looks up among the page's children: a child with a node there marks the
 * row as an entry to a deeper page, so stock draws its arrow and no value, as for its own nested pages (AF's
 * RELEASE/FOCUS PRIORITY, group 0x2d). Stock answers it through 0xf5a2b0, whose search starts from the current
 * group's root; ours is answered from the page node itself: its first child key. */
unsigned int x100t_fx_page_translate(int mode, int group, int setting)
{
    unsigned int i;
    (void)group;
    if (mode != 1 && mode != 0x10)
        return PAGE_NO_VALUE;
    for (i = 0; i < FX_PAGE_SLOTS && x100t_fx_pages[i]; ++i) {
        const unsigned int *node = *(const unsigned int *const *)(GROUP_ROOTS + 4 * x100t_fx_pages[i]);
        if (node && node[NODE_SETTING] == (unsigned int)setting && node[NODE_CHILDREN])
            return *(const unsigned int *)node[NODE_CHILDREN];
    }
    return PAGE_NO_VALUE;
}

/* M46: the page drawer's value lookup (call 0x19ead6c of 0xf5a6a4). A row that opens one of our pages has no value;
 * stock suppresses its own nested rows' values per setting (0x19f8750), so ours answer no text, which the item
 * drawer skips. Every other row is stock's lookup. */
#define RECORD_LOOKUP 0xf5a6a4u
/* M65: a page setting is any FX_SLOT_PAGE entry (0x3f0-0x3f7 by default; LIGHT LEAKS, CREATIVE EFFECTS, FILM BORDERS,
 * DATE STAMP, MONOCHROMATIC COLOR ...), no longer a fixed range. */
static int fx_page_setting(unsigned int setting)
{
    unsigned int offset = setting - FX_FIRST_SETTING;
    return offset < FX_SETTING_SPAN && x100t_fx_setting_slots[offset] == FX_SLOT_PAGE;
}
X100T_ARM_ENTRY unsigned int x100t_fx_page_value(int group, unsigned int setting, unsigned int key, int word)
{
    if (fx_page_setting(setting) || setting == FX_RECIPE_SETTING ||
        setting == FX_FAVORITE_SETTING || setting == FX_DUPLICATE_SETTING || setting == FX_DELETE_SETTING || setting == FX_UPDATE_SETTING ||
        setting == FX_UNSELECT_SETTING || setting == FX_COMPARE_SETTING)
        return 0;                       /* M49: RECIPES, M50: FAVORITE RECIPES, M53: DUPLICATE, DELETE, M64: UPDATE, M67: UNSELECT,
                                         * COMPARE have no value */
    return ((unsigned int (*)(int, unsigned int, unsigned int, int))RECORD_LOOKUP)(group, setting, key, word);
}

/* M65 MONOCHROMATIC COLOR availability (X100T_M65_MONOCHROMATIC_AVAILABILITY.md). Stock's row reader (0xf59ee0) asks
 * its row state routine (0x10857a0) for each row as (the page's setting, the row's key), and dims and skips a row
 * answered 2, as RAW CONVERSION's DYNAMIC RANGE. The host lists (setting, key) pairs in x100t_fx_mono_rows (STATE +
 * 0x1780; key ANY_KEY for every row of a page), 0-terminated; while the live film is not one MONOCHROMATIC COLOR
 * tones, those rows answer 2. Stored values are kept. Words 6-7 report the last film asked and the disabled answers. */
#define ANY_KEY 0xffffffffu
#define LIVE_FILM (*(volatile unsigned int *)0xca278cu)
#define MONO_ROW_PAIRS 3
extern volatile unsigned int x100t_fx_mono_rows[8];
int x100t_fx_row_disabled(unsigned int setting, unsigned int key)
{
    unsigned int i, film;
    for (i = 0; i < MONO_ROW_PAIRS && x100t_fx_mono_rows[2 * i]; ++i) {
        if (setting != x100t_fx_mono_rows[2 * i] || (x100t_fx_mono_rows[2 * i + 1] != ANY_KEY && key != x100t_fx_mono_rows[2 * i + 1]))
            continue;
        film = LIVE_FILM;
        x100t_fx_mono_rows[6] = film;
        if (fx_mono_toned_film(film))
            return 0;
        ++x100t_fx_mono_rows[7];
        return 1;
    }
    return 0;
}

/* M65 RAW CONVERSION added films (X100T_M65_RAW_CONVERSION.md). The conversion picker (setting 0x2d9) lists keys
 * 0-10 for the stock films and, from RAW_FIRST_KEY, the films the host lists in x100t_fx_raw (words 0-15, film value
 * per key, 0-terminated). A committed added key stores RAW_CODE | film as the conversion's color code (parameter block
 * +8) with no monochrome code (+0x1c); development (x100t_raw_develop_entry) then processes that film. Report: 16
 * commits, 17 the last key, 18 developments, 19 the last film developed, 20 value lookups answered, 21 AS SHOT tags
 * answered (an added film's MakerNote FilmMode is RAW_TAG_FIRST + film - RAW_FILM_FIRST, x100t_film_processing.c). */
#define RAW_TAG_FIRST 0xf100u
#define RAW_FILM_FIRST 14u
#define RAW_SETTING 0x2d9u
#define RAW_FIRST_KEY 11u
#define RAW_CODE 0x100u
#define RAW_BLOCK ((volatile unsigned int *)0xcbf34cu)
extern volatile unsigned int x100t_fx_raw[24];
/* M66 card films: the picker's card rows (published at each card load, as on the shooting pickers) carry the card
 * film's own value as their key, RAW_CARD_FIRST + slot. Only a loaded slot commits or answers a code. AS SHOT
 * resolves a card shot through its slot (x100t_raw_tag): the FilmMode names the slot, not the film it held. */
#define RAW_CARD_FIRST 24u
#define RAW_CARD_SLOTS 16u
extern volatile unsigned int x100t_film_card_valid;
static unsigned int raw_card(unsigned int film)
{
    return film - RAW_CARD_FIRST < RAW_CARD_SLOTS && x100t_film_card_valid >> (film - RAW_CARD_FIRST) & 1;
}

int x100t_raw_commit(unsigned int setting, unsigned int key)
{
    unsigned int index = key - RAW_FIRST_KEY, film;
    if (setting != RAW_SETTING)
        return 0;
    if (raw_card(key))
        film = key;
    else if (index < 16u && x100t_fx_raw[index])
        film = x100t_fx_raw[index];
    else
        return 0;
    RAW_BLOCK[2] = RAW_CODE | film;
    RAW_BLOCK[7] = 0;
    ++x100t_fx_raw[16];
    x100t_fx_raw[17] = key;
    return 1;
}

unsigned int x100t_raw_key(unsigned int code)
{
    unsigned int i;
    ++x100t_fx_raw[20];
    for (i = 0; i < 16u && x100t_fx_raw[i]; ++i)
        if (x100t_fx_raw[i] == (code & 0xffu))
            return RAW_FIRST_KEY + i;
    if (raw_card(code & 0xffu))
        return code & 0xffu;
    return 0;
}

unsigned int x100t_raw_tag(unsigned int tag)
{
    unsigned int i, film = tag - RAW_TAG_FIRST + RAW_FILM_FIRST;
    if (tag - RAW_TAG_FIRST < 0x100u)
        for (i = 0; i < 16u && x100t_fx_raw[i]; ++i)
            if (x100t_fx_raw[i] == film) {
                ++x100t_fx_raw[21];
                return RAW_CODE | film;
            }
    /* M66: a card film's FilmMode names its slot (0xf10a + slot); AS SHOT develops it while that slot holds a valid
     * film, and stays stock's (no answer, PROVIA) once the slot is empty or invalid. */
    if (tag - RAW_TAG_FIRST < 0x100u && raw_card(film)) {
        ++x100t_fx_raw[21];
        return RAW_CODE | film;
    }
    return 0xffffffffu;
}

void x100t_raw_developed(unsigned int film)
{
    ++x100t_fx_raw[18];
    x100t_fx_raw[19] = film;
}

/* M46 page titles. Stock's title switch (0x19eddf0) sends our groups here (x100t_page_title_entry, group in r7); the
 * title is drawn by stock's own title drawer, whose grid draw (0x19e2af4) comes to x100t_fx_title_grid. */
#define TITLE_DRAW 0x19e2a8cu
void x100t_fx_page_title(unsigned int group)
{
    unsigned int i;
    for (i = 0; i < FX_PAGE_SLOTS && x100t_fx_pages[i]; ++i)
        if (x100t_fx_pages[i] == group)
            ((void (*)(unsigned int, int))TITLE_DRAW)(x100t_fx_pages[FX_PAGE_SLOTS + i], 0);
}

X100T_ARM_ENTRY void x100t_fx_title_grid(int column, int row, unsigned int id)
{
    x100t_fx_row_grid(column, row, id, 1);
}

X100T_ARM_ENTRY __attribute__((naked)) void x100t_page_title_entry(void)
{
    __asm__ volatile("mov r0, r7\n\tbl x100t_fx_page_title\n\tb menu_title_done\n");
}

X100T_ARM_ENTRY __attribute__((naked)) void x100t_tab_shooting_entry(void)
{
    __asm__ volatile("ldr r3, [fp, #-0xa8]\n\tb x100t_fx_tab_shooting\n");
}

X100T_ARM_ENTRY __attribute__((naked)) void x100t_tab_setup_entry(void)
{
    __asm__ volatile("ldr r3, [fp, #-0xa8]\n\tb x100t_fx_tab_setup\n");
}

/* Stock's commit site reads the cursor report. Ours is captured here, then stock continues. */
#define REPORT_READ 0x8a13c4u
#define REPORT_COLLECT 0x8a0d84u
extern volatile unsigned int x100t_fx_reports[1 + 8 * 16];
int x100t_fx_commit(int first, int second, int event, int code)
{
    unsigned int report[11], i, row;
    int result = ((int (*)(int, int))REPORT_READ)(first, second);
    for (i = 0; i < 11; ++i)
        report[i] = 0;
    ((int (*)(unsigned int *))REPORT_COLLECT)(report);
    /* Event 0x11 with key 0x1f is OK in a popup; 0x1c is BACK, which leaves the value alone. */
    if ((event & 0xff) == 0x11 && (((unsigned int)event >> 16) & 0xff) == 0x1f &&
        fx_setting_index(report[3]) >= 0)
        fx_settings_changed((unsigned int)fx_setting_index(report[3]), report[4]);
    /* M49: OK on a RECIPES row applies that recipe (x100t_fx_recipes.c); BACK leaves everything as it was. */
    if ((event & 0xff) == 0x11 && (((unsigned int)event >> 16) & 0xff) == 0x1f && report[3] == FX_RECIPE_SETTING)
        fx_library_apply(report[4]);
    if ((event & 0xff) == 0x11 && (((unsigned int)event >> 16) & 0xff) == 0x1f)
        fx_text_commit(report[3], report[4]);       /* M76: OK in a text-entry list; others are not ours */
#ifdef X100T_FILM_ROLL
    if ((event & 0xff) == 0x11 && (((unsigned int)event >> 16) & 0xff) == 0x1f && report[3] == FX_ROLL_SETTING)
        x100t_roll_command(report[4]);
#endif
    row = x100t_fx_reports[0];
    if (report[3] >= FX_FIRST_SETTING || (row && x100t_fx_reports[1 + (row - 1) * 8 + 1] >= FX_FIRST_SETTING)) {
        if (row < 16) {
            x100t_fx_reports[1 + row * 8] = (unsigned int)first;
            x100t_fx_reports[1 + row * 8 + 1] = report[3];
            x100t_fx_reports[1 + row * 8 + 2] = report[4];
            x100t_fx_reports[1 + row * 8 + 3] = report[5];
            x100t_fx_reports[1 + row * 8 + 4] = report[6];
            x100t_fx_reports[1 + row * 8 + 5] = (unsigned int)event;
            x100t_fx_reports[1 + row * 8 + 6] = (unsigned int)code;
            x100t_fx_reports[1 + row * 8 + 7] = (unsigned int)second;
            x100t_fx_reports[0] = row + 1;
        }
    }
    return result;
}

/* M58 ULTRAFINE. The mode word (x100t_fx_quality[0], read by the still pass) follows IMAGE QUALITY's own choice.
 * Stock does not store the chosen key: its key switch (0x1083664, r5 = key) sets two input fields through stock's
 * setters, JPEG quality (0x900cd8: ui_input_settings+0x5c, 1 FINE, 0 NORMAL) and RAW mode (0x900e98: +0x68, 0 JPEG,
 * 1 RAW, 2 RAW+JPEG), and 0x9150a4 then composes setting 0x189 (0-4) from them (runs m58-q-clamp-trace*). The
 * switch's common exit calls x100t_fx_quality_chosen(key) first (x100t_quality_entry): ULTRAFINE and ULTRAFINE+RAW set
 * the fields as FINE and FINE+RAW do and turn the mode on; a stock key turns it off. Other writers of the setting
 * (custom settings, RESET) change stock's value only, as FujiMod's global setting is changed by no custom setting;
 * the still pass also arms the tables only at FINE's own scale. */
#define STOCK_SET_JPEG_QUALITY 0x900cd8u
#define STOCK_SET_RAW_MODE 0x900e98u
#define QUALITY_ULTRAFINE 5u
#define QUALITY_ULTRAFINE_RAW 6u
#define QUALITY_FINE 0u
#define QUALITY_FINE_RAW 2u

static void quality_mode(unsigned int mode)
{
    x100t_fx_quality[0] = mode;
    if (x100t_fx_file.quality != mode) {
        x100t_fx_file.quality = mode;
        fx_settings_request_save();
    }
}

void x100t_fx_quality_chosen(unsigned int key)
{
    if (key == QUALITY_ULTRAFINE || key == QUALITY_ULTRAFINE_RAW) {
        ((void (*)(unsigned int))STOCK_SET_JPEG_QUALITY)(1u);
        ((void (*)(unsigned int))STOCK_SET_RAW_MODE)(key == QUALITY_ULTRAFINE ? 0u : 2u);
        quality_mode(1);
    } else if (key <= 4u) {
        quality_mode(0);
    }
}

/* M75: IMAGE SIZE's added ratio (mod/x100t_shape.c), saved as the quality mode is. */
void x100t_fx_aspect_store(unsigned int ratio)
{
    if (x100t_fx_file.aspect != ratio) {
        x100t_fx_file.aspect = ratio;
        fx_settings_request_save();
    }
}

/* The picker's cursor and the row's value: stock's FINE choices read as ULTRAFINE while the mode is on. */
unsigned int x100t_fx_quality_key(unsigned int key)
{
    if (x100t_fx_quality[0] == 1u && (key == QUALITY_FINE || key == QUALITY_FINE_RAW))
        return key == QUALITY_FINE ? QUALITY_ULTRAFINE : QUALITY_ULTRAFINE_RAW;
    return key;
}

/* M66 SETTING CONTROL: each group's effect values. */
static const unsigned int policy_values[FX_POLICY_COUNT] = {
    1u << FX_GRAIN_ROUGHNESS | 1u << FX_GRAIN_SIZE,
    1u << FX_CHROME_EFFECT | 1u << FX_CHROME_BLUE,
    1u << FX_HALATION_STRENGTH | 1u << FX_HALATION_COLOR | 1u << FX_HALATION_SIZE,
    1u << FX_CLARITY,
    1u << FX_LEAKS | 1u << FX_LEAKS_COLOR | 1u << FX_LEAKS_EXPIRED,
    1u << FX_BORDERS | 1u << FX_BORDERS_STYLE,
    1u << FX_NEGATIVE,
    1u << FX_STAMP | 1u << FX_STAMP_STYLE | 1u << FX_STAMP_FORMAT | 1u << FX_STAMP_CORNER,
};

unsigned int fx_global_values(void)
{
    unsigned int g, mask = 0;
    for (g = 0; g < FX_POLICY_COUNT; ++g)
        if (x100t_fx_file.policies >> g & 1u)
            mask |= policy_values[g];
    return mask;
}

void fx_settings_changed(unsigned int index, unsigned int value)
{
    if (index - FX_POLICY_FIRST < FX_POLICY_COUNT) {
        unsigned int bit = 1u << (index - FX_POLICY_FIRST);
        if (value > 1u)
            return;
        x100t_fx_values[index] = value;
        if (((x100t_fx_file.policies & bit) != 0) != value) {
            x100t_fx_file.policies ^= bit;
            fx_settings_request_save();
        }
        return;
    }
#ifdef X100T_OPTIONS
    if (index - FX_OPTION_FIRST < FX_OPTION_COUNT) {
        x100t_option_store(index - FX_OPTION_FIRST, value);
        return;
    }
#endif
#ifdef X100T_FILM_ROLL
    if (index < FX_SETTING_COUNT && x100t_roll_locked())
        return;                                     /* M87: a locked roll's recipe */
#endif
    if (index < FX_SETTING_COUNT && x100t_fx_values[index] != value) {
        x100t_fx_values[index] = value;
        fx_settings_request_save();
    }
}

/* M48 FILM EFFECTS RESET (X100T_M48_EXTENDED_SETTINGS.md). The FILM EFFECTS page's RESET row is a clone of stock's
 * SET-UP RESET row (setting 0x56) whose one choice is FILM EFFECTS RESET. The shooting menu is stock's UI machine 0x4b
 * (state halfword at UI_STATE + 2 * 0x4b); its confirmation is state 8 with screen 0x435, which stock's generic OK
 * handler opens for one of its own shooting settings (0xfdd914-0xfdd94c). OK on our choice opens that same
 * confirmation (x100t_ok_entry). While our RESET row is the menu manager's current node:
 * - the dialog's texts (stock IDs in x100t_fx_reset[4..], each followed by ours) are drawn as ours;
 * - OK on the confirmation's OK resets the FILM EFFECTS values instead of stock's action (x100t_fx_confirm_ok).
 * CANCEL changes nothing. Stock's own RESET row is a different node, so it is untouched. Nothing else is
 * reset: C1-C7, recipes and card films are other stores. */
#define RESET_SETTING 0x56u
#define SCREEN_REQUEST 0x106a05cu
#define SCREEN_SHOW 0x106a254u
#define TEXT_GRID_DRAW 0x19aa858u
#define UI_STATE 0x15eeb9cu
#define MENU_STATE 0xcac0b8u
#define SHOOTING_MACHINE 0x4bu
#define CONFIRM_STATE 8u
#define CONFIRM_SCREEN 0x435
#define CONFIRM_CURSOR 0xc004u
/* dialogs, resets, stock passes, texts replaced; [4..23] (stock text, ours) pairs; [24] the shooting machine's state
 * when the dialog opened, [25] its state when stock's handler left the dialog; [26..31] texts drawn (log) */
extern volatile unsigned int x100t_fx_reset[32];
#define RESET_PAIRS_END 24
#define RESET_SAVED_STATE 24
#define RESET_STOCK_STATE 25
#define RESET_LOG 26

/* M50: the action rows that open the confirmation: FILM EFFECTS RESET, and SAVE CURRENT SETTINGS (its node in
 * x100t_fx_actions). Each has its own texts; OK on OK runs its own action. Nonzero names the action. */
enum { ACTION_NONE, ACTION_RESET, ACTION_SAVE, ACTION_FAVORITE, ACTION_DUPLICATE, ACTION_DELETE, ACTION_UPDATE, ACTION_UNSELECT,
       ACTION_COMPARE };
extern volatile unsigned int x100t_fx_actions[128];
/* M53: DUPLICATE RECIPE (words 0-63) and DELETE RECIPE (64-127) in x100t_fx_manage (still_effects.manage_plan): each its
 * node, then its text pairs from word MANAGE_PAIRS. */
extern volatile unsigned int x100t_fx_manage[128];
/* M64: UPDATE RECIPE's words, laid out as one manage block, in a block of their own (STATE + 0x1400). */
extern volatile unsigned int x100t_fx_update[64];
/* M67: UNSELECT RECIPE (words 0-63) and COMPARE WITH CURRENT (64-127), the same layout (STATE + 0x1800). */
extern volatile unsigned int x100t_fx_select[128];
#define MANAGE_STRIDE 64
#define MANAGE_ROWS 5
#define MANAGE_PAIRS 4
#define MANAGE_PAIRS_END 24
#define ACTIONS_SAVE_NODE 0
#define ACTIONS_SAVE_PAIRS 2
#define ACTIONS_PAIRS_END 22
#define ACTIONS_FAVORITE_NODE 41
#define ACTIONS_FAVORITE_PAIRS 44
#define ACTIONS_FAVORITE_PAIRS_END 64
#define CURRENT_CHOICE 0x8a1324u     /* stock's current choice key: the slot, 0-6 */

static volatile unsigned int *manage_block(int i)
{
    return i == 2 ? x100t_fx_update : i > 2 ? &x100t_fx_select[(i - 3) * MANAGE_STRIDE] : &x100t_fx_manage[i * MANAGE_STRIDE];
}

static int reset_row_current(void)
{
    const unsigned int *node = *(const unsigned int *const *)MANAGER;
    unsigned int i;
    if (node && x100t_fx_actions[ACTIONS_FAVORITE_NODE] && node == (const unsigned int *)x100t_fx_actions[ACTIONS_FAVORITE_NODE])
        return ACTION_FAVORITE;         /* setting FX_FAVORITE_SETTING, recognized by its node */
    for (i = 0; i < MANAGE_ROWS; ++i)
        if (node && manage_block((int)i)[0] && node == (const unsigned int *)manage_block((int)i)[0])
            return ACTION_DUPLICATE + (int)i;
    if (!node || node[NODE_SETTING] != RESET_SETTING)
        return ACTION_NONE;
    if (x100t_fx_actions[ACTIONS_SAVE_NODE] && node == (const unsigned int *)x100t_fx_actions[ACTIONS_SAVE_NODE])
        return ACTION_SAVE;
    for (i = 0; i < FX_PAGE_SLOTS && x100t_fx_pages[i]; ++i)
        if (node[0] == x100t_fx_pages[i])
            return ACTION_RESET;
    return ACTION_NONE;
}

static void save_as_new(void)
{
    fx_recipe_save_request();
}

static void set_favorite(void)
{
    fx_favorite_request();
}

int x100t_fx_ok_reset(void)
{
    return reset_row_current();
}

/* Stock's 0xfdd914-0xfdd94c, in the generic handler's frame: the confirmation state, the cursor on CANCEL (0), the
 * confirmation screen. */
int x100t_fx_reset_dialog(void)
{
    volatile unsigned short *state = (volatile unsigned short *)(UI_STATE + 2 * SHOOTING_MACHINE);
    if (reset_row_current() == ACTION_SAVE)
        fx_recipe_save_prepare();       /* the note names the file the save will create */
    else if (reset_row_current() == ACTION_FAVORITE)
        fx_favorite_prepare(((int (*)(void))CURRENT_CHOICE)());
    else if (reset_row_current() >= ACTION_DUPLICATE)
        fx_manage_prepare(reset_row_current() - ACTION_DUPLICATE, ((int (*)(void))CURRENT_CHOICE)());
    x100t_fx_reset[RESET_SAVED_STATE] = *state;     /* our page's choice-list state */
    *state = CONFIRM_STATE;
    *(volatile unsigned int *)(MENU_STATE + CONFIRM_CURSOR) = 0;
    ((int (*)(int))SCREEN_REQUEST)(CONFIRM_SCREEN);
    ((int (*)(int))SCREEN_SHOW)(9);
    ++x100t_fx_reset[0];
    return 2;
}

/* Leaving the confirmation. Stock's OK handler (0xfddc18) and BACK handler (0xfdf5f4), slots CONFIRM_OK_SLOT and
 * CONFIRM_BACK_SLOT in still_effects.py, both do nothing while busy (0x909820(0x56), 0x1068eac(0)); otherwise BACK, and
 * OK on CANCEL (cursor 0), return to the choice list (state 6, screen 0x137), and OK on OK sends stock's own action for
 * its setting. Stock's state 6 is the choice list of a row on a SHOOTING tab; ours is on a page, so on our RESET row
 * the machine goes back to the state it had when the dialog opened (run m48-reset-cancel: in state 6 the page's BACK
 * did not return to the SHOOTING list). */
#define CONFIRM_OK_HANDLER 0xfddc18u
#define CONFIRM_BACK_HANDLER 0xfdf5f4u
#define CONFIRM_BUSY 0x909820u
#define CONFIRM_READY 0x1068eacu
static int leave_confirmation(unsigned int handler, int machine, int event)
{
    volatile unsigned short *state = (volatile unsigned short *)(UI_STATE + 2 * SHOOTING_MACHINE);
    int result = ((int (*)(int, int))handler)(machine, event);
    x100t_fx_reset[RESET_STOCK_STATE] = *state;
    if (*state != CONFIRM_STATE)                    /* stock left the dialog (it was not busy) */
        *state = (unsigned short)x100t_fx_reset[RESET_SAVED_STATE];
    return result;
}

/* On our RESET row, OK on OK resets the effects, then leaves exactly as CANCEL does: the cursor is set to CANCEL before
 * stock's handler runs. */
X100T_ARM_ENTRY int x100t_fx_confirm_ok(int machine, int event)
{
    volatile unsigned int *cursor = (volatile unsigned int *)(MENU_STATE + CONFIRM_CURSOR);
    unsigned int i;
    if (!reset_row_current()) {
        ++x100t_fx_reset[2];
        return ((int (*)(int, int))CONFIRM_OK_HANDLER)(machine, event);
    }
    if (*cursor && !((int (*)(int))CONFIRM_BUSY)(0x56) && ((int (*)(int))CONFIRM_READY)(0)) {
        if (reset_row_current() == ACTION_SAVE) {
            save_as_new();
        } else if (reset_row_current() == ACTION_FAVORITE) {
            set_favorite();
        } else if (reset_row_current() >= ACTION_DUPLICATE) {
            fx_manage_request(reset_row_current() - ACTION_DUPLICATE);
        } else {
            for (i = 0; i < FX_SETTING_COUNT; ++i)
                fx_settings_changed(i, 0);  /* every effect's default is 0 (x100t_fx_settings.h) */
            ++x100t_fx_reset[1];
        }
        *cursor = 0;
    }
    return leave_confirmation(CONFIRM_OK_HANDLER, machine, event);
}

X100T_ARM_ENTRY int x100t_fx_confirm_back(int machine, int event)
{
    if (!reset_row_current()) {
        ++x100t_fx_reset[2];
        return ((int (*)(int, int))CONFIRM_BACK_HANDLER)(machine, event);
    }
    return leave_confirmation(CONFIRM_BACK_HANDLER, machine, event);
}

#define STOCK_SLOT_SAVE_TEXT 0x542u
X100T_ARM_ENTRY void x100t_fx_reset_text(int column, int row, unsigned int id, int mode)
{
    unsigned int i;
    int action = reset_row_current();
    if (action == ACTION_RESET && id < 0x1000) {
        for (i = RESET_LOG; i < 32 && x100t_fx_reset[i] && x100t_fx_reset[i] != id; ++i)
            ;
        if (i < 32 && !x100t_fx_reset[i])
            x100t_fx_reset[i] = id;       /* investigation log: the texts drawn while our row is current */
        for (i = 4; i + 1 < RESET_PAIRS_END && x100t_fx_reset[i]; i += 2)
            if (x100t_fx_reset[i] == id) {
                id = x100t_fx_reset[i + 1];
                ++x100t_fx_reset[3];
                break;
            }
    } else if ((action == ACTION_SAVE || action == ACTION_FAVORITE) && id < 0x1000) {
        unsigned int first = action == ACTION_SAVE ? ACTIONS_SAVE_PAIRS : ACTIONS_FAVORITE_PAIRS;
        unsigned int end = action == ACTION_SAVE ? ACTIONS_PAIRS_END : ACTIONS_FAVORITE_PAIRS_END;
        for (i = first; i + 1 < end && x100t_fx_actions[i]; i += 2)
            if (x100t_fx_actions[i] == id) {
                id = x100t_fx_actions[i + 1];
                break;
            }
    } else if (action >= ACTION_DUPLICATE && id < 0x1000) {
        volatile unsigned int *block = manage_block(action - ACTION_DUPLICATE);
        for (i = MANAGE_PAIRS; i + 1 < MANAGE_PAIRS_END && block[i]; i += 2)
            if (block[i] == id) {
                id = block[i + 1];
                break;
            }
    }
#ifdef X100T_FAVORITE_GUARD
    /* M87: stock's SAVE CUSTOM SETTING confirmation (questions 0x542-0x548, CUSTOM n SET OK?, CANCEL selected; run
     * m87-probe-dlg) for a slot with a favorite: REPLACE Cn?, and under it the favorite's name, where the shooting menu's
     * confirmation has its note. */
    else if (id - STOCK_SLOT_SAVE_TEXT < 7u && fx_favorite_holds((int)(id - STOCK_SLOT_SAVE_TEXT))) {
        unsigned int question = 0;
        fx_favorite_replaced_texts((int)(id - STOCK_SLOT_SAVE_TEXT));
        for (i = ACTIONS_FAVORITE_PAIRS; i + 1 < ACTIONS_FAVORITE_PAIRS_END && x100t_fx_actions[i]; i += 2)
            if (x100t_fx_actions[i] == 0x536u)
                question = x100t_fx_actions[i + 1];
            else if (x100t_fx_actions[i] == 0x53du)
                ((void (*)(int, int, unsigned int, int))TEXT_GRID_DRAW)(column, row, x100t_fx_actions[i + 1], mode);
        if (question)
            id = question;
    }
#endif
    ((void (*)(int, int, unsigned int, int))TEXT_GRID_DRAW)(column, row, id, mode);
}
