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
    FX_NEGATIVE,                                    /* M58 NEGATIVE: FujiMod's negative */
    FX_MONO_WC, FX_MONO_MG,                         /* M64 MONOCHROMATIC COLOR: WARM-COOL, MAGENTA-GREEN (FujiMod's
                                                     * monochromatic_color "WC n MG n"); stored as CLARITY: 0, 1-9 for
                                                     * +1..+9, 10-18 for -1..-9 */
    FX_TONE_HL, FX_TONE_SH,                         /* M72 half-step HIGHLIGHT / SHADOW TONE (x100t_tone.c): 0 none,
                                                     * 1-4 for -1.5, -0.5, +0.5, +1.5; no setting ID of their own: the
                                                     * stock rows 0x1a6 / 0x1a7 select them (keys 5-8) */
    FX_VIGNETTE,                                    /* M79 VIGNETTE (CREATIVE EFFECTS row, setting 0x412): 0 OFF, 1-3 WEAK,
                                                     * MEDIUM, STRONG; FujiMod's tone_effects "vignette weak" etc. */
    FX_SMOOTH_SKIN,                                 /* M82 SMOOTH SKIN EFFECT (CREATIVE EFFECTS row, setting 0x413): 0 OFF,
                                                     * 1 WEAK, 2 STRONG; FujiMod's smooth_skin "off", "weak", "strong".
                                                     * Format 3 already carries value 23 (FX_FILE_VALUES), so earlier files
                                                     * read OFF and earlier builds keep it on save (X100T_M82_SMOOTH_SKIN.md) */
    FX_EFFECT_COUNT,
    FX_SETTING_COUNT = FX_EFFECT_COUNT,   /* Live table: every effect (M64: twenty; M72: twenty-two; M79: twenty-three; M82: twenty-four). */
    FX_FILE_VALUES = 32     /* M57 file format 3: values per set; values this build does not know survive a save. */
};
/* M66 SETTING CONTROL policies: live values 24-31 (see fx_global_values below). */
#define FX_POLICY_FIRST 24u
/* VIGNETTE's grades. M78 kept the grade, with no menu row, in the current set's value 22 of FXSETS.BIN; M79 makes value
 * 22 the effect FX_VIGNETTE, so an M78 file's grade loads unchanged and every set (C1-C7) and recipe now carries one
 * (X100T_M79_NATIVE_VIGNETTE.md). */
#define FX_VIGNETTE_GRADES 4u
/* M82 SMOOTH SKIN's levels: OFF, WEAK, STRONG (x70_smooth_skin.h X70_SMOOTH_SKIN_LEVELS). */
#define FX_SMOOTH_SKIN_LEVELS 3u
#define FX_POLICY_COUNT 8u
/* M87 shooting options (x100t_shooting.h): live words 48-63, after the stamp and quality blocks (STATE + 0x2cc0). */
#define FX_OPTION_FIRST 48u
#define FX_OPTION_COUNT 16u
#if defined(X100T_CUSTOM_BKT) || defined(X100T_FILM_ROLL) || defined(X100T_FRAMING_STYLE)
#define X100T_OPTIONS 1
#endif
#define FX_ROLL_SETTING 0x420u          /* FILM ROLL's action row (START, FINISH, CANCEL) */
/* M57: each value's number of choices, in value order (the one table every bounds check reads). */
/* M82 (X100T_M82_INTERWORKING_AUDIT.md): a function stock reaches through a word the installer writes (BL, B or a
 * handler slot) keeps ARM state when its file is built as Thumb-2 (X100T_THUMB). No effect in an all-ARM build. */
#define X100T_ARM_ENTRY __attribute__((target("arm")))

#define FX_LIMITS {3, 2, 5, 3, 3, 3, 3, 11, 3, 3, 2, 2, 5, 2, 3, 4, 2, 2, 19, 19, 5, 5, 4, 3}   /* value 22: FX_VIGNETTE_GRADES; 23: FX_SMOOTH_SKIN_LEVELS */
extern const unsigned char fx_limits[FX_EFFECT_COUNT];

/* M72: stock HIGHLIGHT TONE and SHADOW TONE (stored input 2 - level; picker keys 0-4 are +2..-2, the mod's 5-8 the half
 * steps). x100t_tone.c. */
#define FX_TONE_HL_SETTING 0x1a6u
#define FX_TONE_SH_SETTING 0x1a7u
void x100t_fx_tone_chosen(unsigned int setting, unsigned int key);
unsigned int x100t_fx_tone_key(unsigned int key, unsigned int setting);

/* M57: the mod's stock setting IDs, 0x3e0-0x3ff, in one table. Each entry is a value index, or one of the kinds below.
 * Values 0-7 are 0x3e0-0x3e7, 8-12 (LIGHT LEAKS, FILM BORDERS) 0x3f8-0x3fc, 13-16 (DATE STAMP) 0x3ec-0x3ef and 17
 * (NEGATIVE, M58) 0x3fd; 18-19 (MONOCHROMATIC COLOR, M64) 0x3fe-0x3ff, the last two free IDs;
 * 0x3e8-0x3eb are the recipe action rows and 0x3f0-0x3f7 the pages. Stock's own IDs end at 0x33d. The entry
 * routines (x100t_still_entry.S) read the same table. */
#define FX_FIRST_SETTING 0x3e0u
#define FX_SETTING_SPAN 128u    /* M65: 0x3e0-0x45f (M64: 48). Stock dispatches only IDs 1-0x33d (read 0x8a35b8, write
                                 * 0x8a9bb8), 0xa-0x336 (apply 0x10810bc), 5-0x306 (translate 0x108e2b0) and 0-0x345 (value
                                 * table 0x8b51c0); the four entries take this span first (X100T_M65_SETTING_NAMESPACE.md). */
enum { FX_SLOT_PAGE = 0xfd, FX_SLOT_ACTION = 0xfe, FX_SLOT_STOCK = 0xff };
extern const unsigned char x100t_fx_setting_slots[FX_SETTING_SPAN];
/* Index of an effect setting or (M66) a SETTING CONTROL policy, or -1. */
static inline int fx_setting_index(unsigned int setting)
{
    unsigned int offset = setting - FX_FIRST_SETTING, slot;
    if (offset >= FX_SETTING_SPAN)
        return -1;
    slot = x100t_fx_setting_slots[offset];
#ifdef X100T_OPTIONS
    if (slot - FX_OPTION_FIRST < FX_OPTION_COUNT)
        return (int)slot;
#endif
    return slot < FX_EFFECT_COUNT || slot - FX_POLICY_FIRST < FX_POLICY_COUNT ? (int)slot : -1;
}
/* M49: the RECIPES row's setting, after the eight effect values. It has no stored value: reads give 0, writes are
 * ignored, and OK on a row applies that recipe (fx_library_apply). */
#define FX_RECIPE_SETTING (FX_FIRST_SETTING + 8u)
/* M50: FAVORITE RECIPES' setting: no stored value either; OK on a slot opens the confirmation (x100t_fx_settings.c). */
#define FX_FAVORITE_SETTING (FX_FIRST_SETTING + 9u)
/* M53: DUPLICATE RECIPE and DELETE RECIPE: no stored value either; OK on a recipe opens the confirmation. */
#define FX_DUPLICATE_SETTING (FX_FIRST_SETTING + 10u)
#define FX_DELETE_SETTING (FX_FIRST_SETTING + 11u)
/* M64: UPDATE RECIPE, the same kind of row, at the first ID after the full 0x3e0-0x3ff range. */
#define FX_UPDATE_SETTING 0x400u
/* M67: UNSELECT RECIPE and COMPARE WITH CURRENT, rows of the same kind (X100T_M67_ACTIVE_RECIPE.md). */
#define FX_UNSELECT_SETTING 0x40au
#define FX_COMPARE_SETTING 0x40bu
void fx_recipe_active_clear(void);
int fx_library_apply(unsigned int position);
/* M58 ULTRAFINE (X100T_M58_JPEG_QUALITY.md): stock IMAGE QUALITY (setting 0x189, value 0-4: FINE, NORMAL, FINE+RAW,
 * NORMAL+RAW, RAW, the picker's child keys) gains keys 5 ULTRAFINE and 6 ULTRAFINE+RAW. Stock only ever stores 0-4. */
#define FX_QUALITY_SETTING 0x189u
extern volatile unsigned int x100t_fx_quality[8];   /* word 0: the mode (1 ULTRAFINE); the still pass reports in 1-7 */
void x100t_fx_quality_chosen(unsigned int key);
unsigned int x100t_fx_quality_key(unsigned int key);
void x100t_fx_aspect_store(unsigned int ratio);     /* M75 */
#define FX_SET_COUNT 8
/* M64/M65: the films MONOCHROMATIC COLOR tones, by live film value: MONOCHROME and its filters (7-10) and the ACROS
 * films (20-23); not SEPIA (5) or a color film. The still pass (x100t_still_effects.c) and the menu's availability
 * (x100t_fx_row_disabled) both ask this. */
static inline int fx_mono_toned_film(unsigned int film)
{
    return (film >= 7u && film <= 10u) || (film >= 20u && film <= 23u);
}
/* M57: page slots; M65: sixteen, at STATE + 0x1500 (the groups, then their title texts). Page settings are the
 * FX_SLOT_PAGE entries of x100t_fx_setting_slots (0x3f0-0x3f7 in the default build). */
#define FX_PAGE_SLOTS 16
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
    unsigned int magic, version, generation, bytes, sets_count, set_bytes, values_count;
    unsigned int quality;                  /* M58: 1 ULTRAFINE (IMAGE QUALITY's FINE choices encode with all-ones
                                            * quantizers), 0 stock. Global: no set, recipe or C1-C7 carries it. M57
                                            * wrote 0 here and keeps the word as it finds it. */
    struct fx_set sets[FX_SET_COUNT];
    unsigned int policies;                 /* M66 SETTING CONTROL: bit g, group g is GLOBAL. Earlier format 3 builds
                                            * wrote 0 here (reserved) and keep the word as they find it. */
    unsigned int aspect;                   /* M75: IMAGE SIZE's added ratio (1 65:24, 2 4:3, 3 5:4; M76: 4 17:6, 5 2.35:1, 6 7:6), 0 stock. Global, as
                                            * quality. Earlier format 3 builds wrote 0 here (reserved) and keep it. */
    unsigned char options[FX_OPTION_COUNT]; /* M87 shooting options (x100t_shooting.h); earlier format 3 builds wrote 0
                                            * here (reserved) and keep the bytes as they find them */
    unsigned char roll[24];                /* M87 FILM ROLL: what CANCEL ROLL puts back (x100t_film_roll.c) */
    unsigned char reserved[12];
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

/* The live block holds FX_FILE_VALUES words: effects 0-19, then (M66) the SETTING CONTROL policies at 24-31. */
extern volatile unsigned int x100t_fx_values[FX_FILE_VALUES];
/* M66 SETTING CONTROL (X100T_M66_RECIPE_SETTING_CONTROL.md; FujiMod's EDIT/SAVE CUSTOM SETTING > SETTING CONTROL): per
 * setting group, FROM CUSTOM SETTING (0, the default: C1-C7 and recipes carry it, as before M66) or GLOBAL (1: no C1-C7
 * recall or recipe changes it, and saving a slot or updating a recipe keeps that slot's or recipe's own stored value).
 * Groups in the manual's order, without D RANGE PRIORITY (no X100T setting of the mod's): GRAIN EFFECT, COLOR CHROME,
 * HALATION, CLARITY, LIGHT LEAKS, FILM BORDERS, NEGATIVE, DATE STAMP. Live at x100t_fx_values[24 + group] (settings
 * 0x402-0x409); stored as one mask in the settings file (struct fx_settings_file.policies), never in a set or recipe. */
#define FX_POLICY_SETTING_FIRST 0x402u
unsigned int fx_global_values(void);       /* bit i: effect value i belongs to a GLOBAL group */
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
