/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study: effect settings. Eight value sets: C1-C7 in stock's order, then the current settings. */
#ifndef X100T_FX_SETTINGS_H
#define X100T_FX_SETTINGS_H

/* Value indices are stable file keys. Names follow Taylor's recipe schema where it has one:
 * grain_roughness, grain_size, halation_strength, halation_color, color_chrome_effect, color_chrome_fx_blue, then ours,
 * halation_size and clarity (M47). Keys 6 and 7 were never written before M47 (M44's live slots 6 and 7 were menu
 * cursors, not saved), so every earlier file and custom slot reads 0 there: REALISTIC, and clarity 0 (skipped).
 * Clarity is stored as 0 for 0, 1-5 for +1..+5 and 6-10 for -1..-5. Every value's default is 0, so a value a file or
 * recipe does not hold reads as its default (M57). */
enum fx_setting {
    FX_GRAIN_ROUGHNESS, FX_GRAIN_SIZE, FX_HALATION_STRENGTH, FX_HALATION_COLOR, FX_CHROME_EFFECT, FX_CHROME_BLUE,
    FX_HALATION_SIZE, FX_CLARITY,
    FX_LEAKS, FX_LEAKS_COLOR, FX_LEAKS_EXPIRED,     /* M55 LIGHT LEAKS: FujiMod's light_leaks, _color, _expired */
    FX_BORDERS, FX_BORDERS_STYLE,                   /* M56 FILM BORDERS: film_borders, film_borders_style */
    FX_STAMP, FX_STAMP_STYLE, FX_STAMP_FORMAT, FX_STAMP_CORNER,   /* M57 DATE STAMP: date_stamp, _style, _format, _corner */
    FX_EFFECT_COUNT,
    FX_SETTING_COUNT = FX_EFFECT_COUNT,   /* Live table: every effect (M57: seventeen). */
    FX_FILE_VALUES = 32     /* M57 file format 3: values per set; values this build does not know survive a save. */
};
/* M57: each value's number of choices, in value order (the one table every bounds check reads). */
#define FX_LIMITS {3, 2, 5, 3, 3, 3, 3, 11, 3, 3, 2, 2, 5, 2, 3, 4, 2}
extern const unsigned char fx_limits[FX_EFFECT_COUNT];

/* M57: the mod's stock setting IDs, 0x3e0-0x3ff, in one table. Each entry is a value index, or one of the kinds below.
 * Values 0-7 are 0x3e0-0x3e7, 8-12 (LIGHT LEAKS, FILM BORDERS) 0x3f8-0x3fc and 13-16 (DATE STAMP) 0x3ec-0x3ef;
 * 0x3e8-0x3eb are the recipe action rows and 0x3f0-0x3f7 the pages. Stock's own IDs end at 0x33d. The entry
 * routines (x100t_still_entry.S) read the same table. */
#define FX_FIRST_SETTING 0x3e0u
#define FX_SETTING_SPAN 32u
enum { FX_SLOT_PAGE = 0xfd, FX_SLOT_ACTION = 0xfe, FX_SLOT_STOCK = 0xff };
extern const unsigned char x100t_fx_setting_slots[FX_SETTING_SPAN];
/* Index of an effect setting, or -1. */
static inline int fx_setting_index(unsigned int setting)
{
    unsigned int offset = setting - FX_FIRST_SETTING;
    return offset < FX_SETTING_SPAN && x100t_fx_setting_slots[offset] < FX_EFFECT_COUNT ? x100t_fx_setting_slots[offset] : -1;
}
/* M49: the RECIPES row's setting, after the eight effect values. It has no stored value: reads give 0, writes are
 * ignored, and OK on a row applies that recipe (fx_library_apply). */
#define FX_RECIPE_SETTING (FX_FIRST_SETTING + 8u)
/* M50: FAVORITE RECIPES' setting: no stored value either; OK on a slot opens the confirmation (x100t_fx_settings.c). */
#define FX_FAVORITE_SETTING (FX_FIRST_SETTING + 9u)
/* M53: DUPLICATE RECIPE and DELETE RECIPE: no stored value either; OK on a recipe opens the confirmation. */
#define FX_DUPLICATE_SETTING (FX_FIRST_SETTING + 10u)
#define FX_DELETE_SETTING (FX_FIRST_SETTING + 11u)
int fx_library_apply(unsigned int position);
#define FX_SET_COUNT 8
/* M57: page slots (STATE + 0xb00 holds the groups, then their title texts), and page settings 0x3f0-0x3f7. */
#define FX_PAGE_SLOTS 8
#define FX_CURRENT_SET 7

struct fx_set {
    unsigned int present;                  /* 0: never saved here, which recalls as stock's look. */
    unsigned char values[FX_FILE_VALUES];
    char recipe[16];                       /* Reserved: an 8.3 name under FUJIMOD/RECIPES, as in SETTINGS.JSN. */
};

/* M57 format 3: one file, 512 bytes (X100T_M57_SETTINGS_V2.md). values_count is the number of values the writing build
 * knew; a later build adds values up to FX_FILE_VALUES without a new format, and every save keeps values and reserved
 * bytes it does not know. */
struct fx_settings_file {
    unsigned int magic, version, generation, bytes, sets_count, set_bytes, values_count, reserved_header;
    struct fx_set sets[FX_SET_COUNT];
    unsigned char reserved[60];
    unsigned int checksum;
};
_Static_assert(sizeof(struct fx_set) == 52, "format 3 set");
_Static_assert(sizeof(struct fx_settings_file) == 512, "format 3 record");

/* A named recipe, parsed from the card. */
/* Stock's order: ISO before the dynamic range it limits, and white balance before the shift that belongs to it. */
enum fx_stock_key { FX_STOCK_ISO, FX_STOCK_DR, FX_STOCK_WB, FX_STOCK_KELVIN, FX_STOCK_RED, FX_STOCK_BLUE, FX_STOCK_HIGHLIGHT, FX_STOCK_SHADOW,
                    FX_STOCK_COLOR, FX_STOCK_SHARPNESS, FX_STOCK_NR, FX_STOCK_COUNT };
struct fx_recipe {
    unsigned char valid, film, values[FX_EFFECT_COUNT];
    unsigned short stock_mask;             /* Keys present in the file. */
    unsigned char partial;                 /* Schema keys this body does not apply yet. */
    unsigned char has_film;
    signed char inputs[FX_STOCK_COUNT];    /* Third column of stock's code table. */
    unsigned char auto_preset;             /* 1 to 3 when iso selects AUTO1 to AUTO3. */
    unsigned short auto_mask;              /* Preset fields present: preset * 3 + field. */
    signed char auto_inputs[9];            /* Base, maximum, minimum shutter for each preset. */
    unsigned char retained_choices;        /* stock_choices entries kept and not applied: no owner on this body. */
};

extern volatile unsigned int x100t_fx_values[FX_SETTING_COUNT];
extern struct fx_settings_file x100t_fx_file;

/* Called often on the UI task. Starts a pending load or save when the card path is idle. */
void fx_settings_tick(void);
void fx_settings_changed(unsigned int index, unsigned int value);
void fx_settings_request_save(void);
void fx_profiles_committed(unsigned char *target);
void fx_films_load(void (*done)(void));
const struct fx_recipe *fx_recipe_for(int slot);
int fx_recipe_apply_stock(const struct fx_recipe *recipe);
void fx_film_fallback(void);
void fx_film_rows_follow(void);
void fx_film_rows_follow_slot(int edited);
#define FX_SHIFT_COUNT 20
void fx_recipe_shift_capture(unsigned char *target);
int fx_recipe_shift_restore(const unsigned char *source);
void fx_recipe_flush(void);
#endif
