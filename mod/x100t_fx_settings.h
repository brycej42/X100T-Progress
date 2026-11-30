/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study: effect settings. Eight value sets: C1-C7 in stock's order, then the current settings. */
#ifndef X100T_FX_SETTINGS_H
#define X100T_FX_SETTINGS_H

/* Value indices are stable file keys. Names follow Taylor's recipe schema where it has one:
 * grain_roughness, grain_size, halation_strength, halation_color, color_chrome_effect, color_chrome_fx_blue, then ours,
 * halation_size and clarity (M47). Keys 6 and 7 were never written before M47 (M44's live slots 6 and 7 were menu
 * cursors, not saved), so every earlier file and custom slot reads 0 there: REALISTIC, and clarity 0 (skipped).
 * Clarity is stored as 0 for 0, 1-5 for +1..+5 and 6-10 for -1..-5. */
enum fx_setting {
    FX_GRAIN_ROUGHNESS, FX_GRAIN_SIZE, FX_HALATION_STRENGTH, FX_HALATION_COLOR, FX_CHROME_EFFECT, FX_CHROME_BLUE,
    FX_HALATION_SIZE, FX_CLARITY,
    FX_EFFECT_COUNT,
    FX_SETTING_COUNT = 8,   /* Live table: the eight effects. */
    FX_FILE_VALUES = 16     /* File capacity: unknown values survive a save. */
};
#define FX_FIRST_SETTING 0x3e0u
#define FX_SET_COUNT 8
#define FX_CURRENT_SET 7

struct fx_set {
    unsigned int present;                  /* 0: never saved here, which recalls as stock's look. */
    unsigned char values[FX_FILE_VALUES];
    char recipe[16];                       /* Reserved: an 8.3 name under FUJIMOD/RECIPES, as in SETTINGS.JSN. */
};

/* One file, 512 bytes. A later version adds fields inside `reserved`, which every save preserves. */
struct fx_settings_file {
    unsigned int magic, version, generation, bytes, sets_count, set_bytes, reserved_header[2];
    struct fx_set sets[FX_SET_COUNT];
    unsigned char reserved[188];
    unsigned int checksum;
};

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
