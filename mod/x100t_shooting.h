/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M87 shooting tools (X100T_M87_CUSTOM_SETTINGS_BKT.md, X100T_M87_FILM_ROLL.md, X100T_M87_FRAMING.md): the global options
 * behind CUSTOM SETTINGS BKT, FILM ROLL and FRAMING STYLE, and the one reading of a C1-C7 slot they share.
 *
 * Options are neither effects nor recipe values: no slot, recipe or RESET carries them. They are one byte each in the
 * settings file's former reserved space, 0 by default, so earlier format 3 files read as every option at its default and
 * earlier builds keep the bytes as they find them. Live, they are value indices 48-63 (x100t_fx_values + 48 words). */
#ifndef X100T_SHOOTING_H
#define X100T_SHOOTING_H
#include "x100t_fx_settings.h"

enum fx_option {
    OPT_BKT, OPT_FRAME_1, OPT_FRAME_2, OPT_FRAME_3,     /* CUSTOM SETTINGS BKT: OFF/ON; each frame's slot, stored
                                                         * relative to its default (frame n: Cn), so 0 is C1, C2, C3 */
    OPT_FRAMING,                                        /* FRAMING STYLE: 0 BLACK, 1 LINE, 2 SEMI-TRANSPARENT, 3 OFF */
    OPT_ROLL_LENGTH, OPT_ROLL_RECIPE, OPT_ROLL_LOCK, OPT_ROLL_REVIEW, OPT_ROLL_COUNTER,
                                                        /* FILM ROLL: 0 36, 1 24, 2 12; 0 CURRENT, 1-7 C1-C7; 0 ON, 1 OFF;
                                                         * 0 OFF, 1 ON; 0 ON, 1 OFF */
    OPT_ROLL_STATE, OPT_ROLL_USED, OPT_ROLL_KEPT_REVIEW, /* not on a menu: the roll itself */
    OPT_COUNT
};
extern volatile unsigned int x100t_fx_options[FX_OPTION_COUNT];
void x100t_option_store(unsigned int option, unsigned int value);
void x100t_options_loaded(int valid);

/* The slot a frame (1-3) takes, 0-6. */
static inline unsigned int x100t_frame_slot(unsigned int frame, unsigned int stored)
{
    return (frame - 1u + stored) % 7u;
}

/* What C1-C7 slot 0-6 gives a photo: film, COLOR, SHARPNESS, HIGHLIGHT and SHADOW TONE, NOISE REDUCTION and the effects, as a
 * recipe of those keys alone. A slot with a favorite takes the favorite's values where it has them, as its recall does. */
int x100t_slot_look(int slot, struct fx_recipe *look);

/* CUSTOM SETTINGS BKT (x100t_custom_bracket.c) */
void x100t_bkt_option(unsigned int option);
void x100t_bkt_follow(void);
void x100t_bkt_written(unsigned int setting);
/* 0-6 for the stage of a custom bracket's frame, else -1 */
int x100t_bkt_slot(const unsigned char *stage);

/* C1-C7 names (x100t_fx_recipes.c): the shown name, or 0; a request (0 queued, else a refusal) and its outcome */
#define SLOT_NAME_BYTES 16
const char *x100t_slot_name(int slot);
int fx_slot_name_request(unsigned int slot, const volatile char *name, unsigned int n);
void fx_slot_named(int status);

/* Favorite protection (x100t_fx_recipes.c, X100T_FAVORITE_GUARD) */
int fx_favorite_holds(int slot);
void fx_favorite_replaced_texts(int slot);
void fx_favorite_release(int slot);

/* FILM ROLL (x100t_film_roll.c) */
int x100t_roll_locked(void);
int x100t_roll_holds(unsigned int setting);
void x100t_roll_command(unsigned int key);
void x100t_roll_tick(void);
void x100t_roll_label(void);
void x100t_roll_photo(const unsigned char *stage);
/* the frames left on a loaded roll, or -1 */
int x100t_roll_left(void);

/* Every photo's development, before stock's (x100t_develop_entry, the call at 0x117d380). */
void x100t_photo_developing(const unsigned char *stage);
/* x100t_tone.c: the half steps of the frame being developed, or (framed 0) the live ones */
extern volatile unsigned int x100t_tone_framed, x100t_tone_frame[2];
#endif
