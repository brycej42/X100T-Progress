/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M87 shooting options and the slot reading they share (x100t_shooting.h). */
#include "x100t_shooting.h"

#define PROFILE_READ 0x8a35b8u
#define MAP_SETTING_CODE 0x8a1600u
#define FILM_SETTING 0x193
#define MAP_CODE_COLUMN 1
#define MAP_INPUT_COLUMN 3

/* each option's number of choices, in option order */
static const unsigned char limits[OPT_COUNT] = {2, 7, 7, 7, 4, 3, 8, 2, 2, 2, 5, 37, 255};

static int roll_private(unsigned int option)
{
    return option >= OPT_ROLL_STATE;
}

/* A menu row's choice. The roll's own words are refused here: only x100t_film_roll.c writes them. */
void x100t_option_store(unsigned int option, unsigned int value)
{
    if (option >= OPT_COUNT || value >= limits[option] || roll_private(option) || x100t_fx_options[option] == value)
        return;
#ifdef X100T_FILM_ROLL
    if (option >= OPT_ROLL_LENGTH && option <= OPT_ROLL_LOCK && x100t_fx_options[OPT_ROLL_STATE] == 1u)
        return;                         /* a roll's length, recipe and lock are fixed when it starts */
#endif
    x100t_fx_options[option] = value;
    x100t_fx_file.options[option] = (unsigned char)value;
#ifdef X100T_CUSTOM_BKT
    if (option <= OPT_FRAME_3)
        x100t_bkt_option(option);
#endif
    fx_settings_request_save();
}

/* After a card load. A byte out of range, or no usable file, is the default. */
void x100t_options_loaded(int valid)
{
    unsigned int i;
    for (i = 0; i < OPT_COUNT; ++i) {
        unsigned int value = valid ? x100t_fx_file.options[i] : 0u;
        x100t_fx_options[i] = value < limits[i] ? value : 0u;
    }
#ifdef X100T_CUSTOM_BKT
    x100t_bkt_option(OPT_FRAME_1);      /* the frames; the bracket itself follows stock's drive (x100t_bkt_follow) */
#endif
#ifdef X100T_FILM_ROLL
    x100t_roll_label();
#endif
}

static const struct { unsigned char key; unsigned short setting; } looks[] = {
    {FX_STOCK_COLOR, 0x1a4}, {FX_STOCK_SHARPNESS, 0x1a5}, {FX_STOCK_HIGHLIGHT, 0x1a6}, {FX_STOCK_SHADOW, 0x1a7}, {FX_STOCK_NR, 0x16e},
};

int x100t_slot_look(int slot, struct fx_recipe *look)
{
    int (*read)(int, int, int, int) = (int (*)(int, int, int, int))PROFILE_READ;
    int (*map)(int, int, int, int) = (int (*)(int, int, int, int))MAP_SETTING_CODE;
    const struct fx_recipe *favorite;
    unsigned char *clear = (unsigned char *)look;
    unsigned int i;
    int value;
    for (i = 0; i < sizeof *look; ++i)
        clear[i] = 0;
    if (slot < 0 || slot > FX_CURRENT_SET)
        return 0;
    look->valid = 1;
    value = read(FILM_SETTING, 0, 0, slot);
    if (value >= 0 && value < 64) {
        look->film = (unsigned char)value;
        look->has_film = 1;
    }
    for (i = 0; i < sizeof looks / sizeof looks[0]; ++i) {
        value = map(looks[i].setting, read(looks[i].setting, 0, 0, slot), MAP_CODE_COLUMN, MAP_INPUT_COLUMN);
        if (value >= 0 && value < 16) {
            look->inputs[looks[i].key] = (signed char)value;
            look->stock_mask |= (unsigned short)(1u << looks[i].key);
        }
    }
    if (slot == FX_CURRENT_SET) {
        for (i = 0; i < FX_EFFECT_COUNT; ++i)
            look->values[i] = (unsigned char)x100t_fx_values[i];
        return 1;
    }
    favorite = fx_recipe_for(slot);
    if (favorite) {
        if (favorite->has_film) {
            look->film = favorite->film;
            look->has_film = 1;
        }
        for (i = 0; i < sizeof looks / sizeof looks[0]; ++i)
            if (favorite->stock_mask >> looks[i].key & 1u) {
                look->inputs[looks[i].key] = favorite->inputs[looks[i].key];
                look->stock_mask |= (unsigned short)(1u << looks[i].key);
            }
    }
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        look->values[i] = favorite ? favorite->values[i] : x100t_fx_file.sets[slot].present ? x100t_fx_file.sets[slot].values[i] : 0;
    return 1;
}

void x100t_photo_developing(const unsigned char *stage)
{
#ifdef X100T_CUSTOM_BKT
    int slot = x100t_bkt_slot(stage);
    if (slot >= 0) {
        struct fx_recipe look;
        x100t_slot_look(slot, &look);
        x100t_tone_frame[0] = look.values[FX_TONE_HL];
        x100t_tone_frame[1] = look.values[FX_TONE_SH];
    }
    x100t_tone_framed = slot >= 0;
#endif
#ifdef X100T_FILM_ROLL
    x100t_roll_photo(stage);
#endif
}

/* Every stock setting write and apply, before stock's (x100t_still_entry.S). Nonzero drops it. */
int x100t_stock_write(unsigned int setting)
{
#ifdef X100T_CUSTOM_BKT
    x100t_bkt_written(setting);
#endif
#ifdef X100T_FILM_ROLL
    return x100t_roll_holds(setting);
#else
    return 0;
#endif
}
