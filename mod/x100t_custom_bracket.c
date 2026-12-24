/* SPDX-License-Identifier: GPL-2.0-or-later */
/* CUSTOM SETTINGS BKT (M86: X100T_M86_CUSTOM_SETTINGS_BKT.md; M87 native controls: X100T_M87_CUSTOM_SETTINGS_BKT.md), an option
 * (X100T_CUSTOM_BKT=1): one exposure, three developments, each with its own C1-C7 slot. After the private upstream repository's
 * custom-settings-bkt (Jake Teton-Landis; its X100T port by itsties in a private upstream change): stock's FILM SIMULATION BKT clones the
 * captured stage twice, so each frame of the group can be given its slot's film and settings before any is developed.
 *
 * Stock's prepare step 0x119ea08 calls the clone routine 0x119e6e0 twice (0x119eb30, 0x119eb34). A stage is one frame of
 * the group: +0x16bc its number (1-3), +0x4a8 the drive mode (5, FILM SIMULATION BKT), +0x50c its film. Stock's stage import
 * (0x116df68) reads the film and the settings below from that stage for each development (runs m86-stg-dump-*). Exposure,
 * ISO, DYNAMIC RANGE and white balance belong to the one exposure and stay as it was taken.
 *
 * SHOOTING MENU > CUSTOM SETTINGS BKT has BRACKET (OFF, ON) and FRAME 1-3 (C1-C7). ON puts stock's DRIVE on FILM SIMULATION
 * BKT and makes the mod the owner of its three frames. Stock's DRIVE list writes its setting (0x248: 5 for FILM SIMULATION
 * BKT, as in the stage) at every step of the cursor (run m87-probe-drv); any such write that is not ours gives the
 * bracket back to stock and shows OFF, as does a drive changed any other way. So stock's own bracket is always one DRIVE
 * choice away and never changed.
 *
 * x100t_bkt: 0 nonzero: no custom bracket (stock's films); 1-3 the slot (1-7) of each frame, 0 for its own number; 4 frames
 * given a slot; 5 settings a slot held no usable value for (the frame keeps the exposure's); 6 passes that took a slot's
 * effects; 7 the last frame's stage. */
#include "x100t_shooting.h"

#define CLONE 0x119e6e0u
#define SELECTED_INDEX 0x11aa584u
#define CURRENT_CAPTURE 0x11acadcu
#define PROFILE_READ 0x8a35b8u
#define PROFILE_WRITE 0x8a9bb8u
#define PROFILE_CURRENT 0x914878u
#define APPLY_CURRENT_SETTINGS 0x107de90u
#define DRIVE_SETTING 0x248
#define STAGE_NUMBER 0x16bcu
#define STAGE_DRIVE 0x4a8u
#define STAGE_FILM 0x50cu
#define DRIVE_FILM_BRACKET 5u

volatile unsigned int x100t_bkt[8] = {1};

static const struct { unsigned short key, stage; } fields[] = {
#include "x100t_custom_bracket_fields.h"
};

/* 0-6 for C1-C7, or -1: the frame is not a bracket's. */
int x100t_bkt_slot(const unsigned char *stage)
{
    unsigned int number = *(const unsigned short *)(stage + STAGE_NUMBER), slot;
    if (x100t_bkt[0] || *(const unsigned int *)(stage + STAGE_DRIVE) != DRIVE_FILM_BRACKET || number - 1u > 2u)
        return -1;
    slot = x100t_bkt[number] ? x100t_bkt[number] : number;
    return slot <= FX_CURRENT_SET ? (int)slot - 1 : -1;
}

static void frame_settings(unsigned char *stage)
{
    struct fx_recipe look;
    int slot = x100t_bkt_slot(stage);
    unsigned int i;
    if (slot < 0)
        return;
    x100t_slot_look(slot, &look);
    if (look.has_film)
        *(unsigned int *)(stage + STAGE_FILM) = look.film;
    else
        ++x100t_bkt[5];
    for (i = 0; i < sizeof fields / sizeof fields[0]; ++i)
        if (look.stock_mask >> fields[i].key & 1u)
            *(unsigned int *)(stage + fields[i].stage) = (unsigned int)look.inputs[fields[i].key];
        else
            ++x100t_bkt[5];
    ++x100t_bkt[4];
    x100t_bkt[7] = (unsigned int)stage;
}

static unsigned char *current(void)
{
    return ((unsigned char *(*)(int))CURRENT_CAPTURE)(((int (*)(int))SELECTED_INDEX)(0));
}

/* Both clones copy the reference stage (frame 1, current before the first), so it gets its own slot only after them. */
static unsigned char *reference;

void x100t_bkt_clone_first(void)
{
    reference = current();
    ((void (*)(void))CLONE)();
    frame_settings(current());
}

void x100t_bkt_clone_last(void)
{
    ((void (*)(void))CLONE)();
    frame_settings(current());
    if (reference && *(const unsigned short *)(reference + STAGE_NUMBER) == 1)
        frame_settings(reference);
    else
        ++x100t_bkt[5];
    reference = 0;
}

static int drive(void)
{
    return ((int (*)(int, int, int, int))PROFILE_READ)(DRIVE_SETTING, 0, 0, FX_CURRENT_SET);
}

static int writing;

static void own(unsigned int on)
{
    x100t_bkt[0] = !on;
    if (x100t_fx_options[OPT_BKT] != on) {
        x100t_fx_options[OPT_BKT] = on;
        x100t_fx_file.options[OPT_BKT] = (unsigned char)on;
        fx_settings_request_save();
    }
}

/* A menu choice (x100t_option_store) or a card load. OFF leaves stock's DRIVE where it is only if it was not ours. */
void x100t_bkt_option(unsigned int option)
{
    unsigned int frame;
    for (frame = 1; frame <= 3u; ++frame)
        x100t_bkt[frame] = x100t_frame_slot(frame, x100t_fx_options[frame]) + 1u;
    if (option != OPT_BKT)
        return;
    {
        unsigned int on = x100t_fx_options[OPT_BKT];
        writing = 1;
        ((int (*)(int, int, int, int))PROFILE_WRITE)(DRIVE_SETTING, on ? (int)DRIVE_FILM_BRACKET : 0, 0,
                                                     ((int (*)(void))PROFILE_CURRENT)());
        writing = 0;
        fx_recipe_flush();
        ((void (*)(void))APPLY_CURRENT_SETTINGS)();
        x100t_bkt[0] = !on;
    }
}

/* Every 64th setting read (x100t_fx_settings.c): the bracket is the mod's only while stock's drive is the one it runs on. */
void x100t_bkt_follow(void)
{
    if (!x100t_fx_options[OPT_BKT])
        x100t_bkt[0] = 1;
    else if (drive() == (int)DRIVE_FILM_BRACKET)
        x100t_bkt[0] = 0;
    else
        own(0);
}

/* A stock write of a setting (x100t_stock_write). */
void x100t_bkt_written(unsigned int setting)
{
    if (setting == DRIVE_SETTING && !writing && x100t_fx_options[OPT_BKT])
        own(0);
}
