/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M87 FILM ROLL (X100T_M87_FILM_ROLL.md), an option (X100T_FILM_ROLL=1): a roll of 12, 24 or 36 exposures on one recipe,
 * after the host models of M85 and M86 (reports/m86_tools/film_roll_model.py). An original design for this camera.
 *
 * SHOOTING MENU > FILM ROLL: its first row shows the roll (ROLL OFF, ROLL 24 LEFT) and lists START ROLL, FINISH ROLL and
 * CANCEL ROLL; then ROLL LENGTH, FILM RECIPE (CURRENT or C1-C7), LOCK RECIPE, IMAGE REVIEW and FRAME COUNTER.
 *
 * COUNTING. Stock develops every photograph through one call (0x117d380 to 0x116e848) with the photo's capture stage; that call
 * is the count. FILM SIMULATION, CUSTOM SETTINGS, ISO and WHITE BALANCE BKT develop one acquisition three times (stage
 * +0x16bc is 1, 2, 3), so only frame 1 counts; AE and DYNAMIC RANGE BKT and CONTINUOUS acquire each frame, so each counts.
 * RAW+JPEG is one development. A RAW CONVERSION's stage has mode 9 at +0x78 and never counts; RESIZE, CROP and transfers
 * develop nothing.
 *
 * STATE. Three option bytes (state, frames used, the review setting to put back) and the 24-byte record of what the
 * recipe replaced, in the settings file: written once per exposure with stock's own two-file alternation, so a cut of
 * power leaves the roll as it was one frame earlier at worst and a roll belongs to the card it is shot on.
 *
 * END. The last frame or FINISH ROLL ends the roll and keeps the recipe (its last photo may still be encoding, so nothing
 * it reads changes); CANCEL ROLL ends it and puts back the film, COLOR, SHARPNESS, tones, NOISE REDUCTION and effects that
 * START ROLL replaced. All three put IMAGE DISP. back. No photo is ever touched. */
#include "x100t_shooting.h"
#include "x100t_text_entry.h"

#define PROFILE_READ 0x8a35b8u
/* ui_apply_setting: the live copy the shutter reads, and the profile */
#define APPLY_SETTING 0x10810bcu
#define APPLY_CURRENT_SETTINGS 0x107de90u
#define STAGE_NUMBER 0x16bcu
#define STAGE_DRIVE 0x4a8u
#define STAGE_MODE 0x78u
#define MODE_CONVERSION 9u
#define DRIVE_FILM_BRACKET 5u
#define DRIVE_ISO_BRACKET 8u
#define DRIVE_WB_BRACKET 9u
#define REVIEW_SETTING X100T_REVIEW_SETTING     /* IMAGE DISP. */
#define REVIEW_OFF X100T_REVIEW_OFF

enum { ROLL_NONE, ROLL_ACTIVE, ROLL_COMPLETE, ROLL_FINISHED, ROLL_CANCELED };
enum { KEY_START, KEY_FINISH, KEY_CANCEL };
enum { ROLL_MAGIC = 0x52, PRIOR_BYTES = 24 };

/* 0 developments seen, 1 counted, 2 not counted (a bracket's frame 2 or 3), 3 conversions, 4 writes refused by the lock,
 * 5 starts, 6 ends, 7 starts whose recipe could not be applied */
volatile unsigned int x100t_roll_report[8];
extern volatile unsigned int x100t_roll_plan[4];        /* 0 the row label's text address */

static volatile unsigned int unlocked;

static unsigned int length(void)
{
    static const unsigned char frames[3] = {36, 24, 12};
    return frames[x100t_fx_options[OPT_ROLL_LENGTH] < 3u ? x100t_fx_options[OPT_ROLL_LENGTH] : 0u];
}

static int active(void)
{
    return x100t_fx_options[OPT_ROLL_STATE] == ROLL_ACTIVE;
}

static void keep(unsigned int option, unsigned int value)
{
    x100t_fx_options[option] = value;
    x100t_fx_file.options[option] = (unsigned char)value;
}

/* The frames left while a roll is loaded, else -1. FRAME COUNTER (OPT_ROLL_COUNTER) shows them over live view (x100t_framing.c). */
int x100t_roll_left(void)
{
    unsigned int used = x100t_fx_options[OPT_ROLL_USED];
    return active() ? (int)(length() - (used < length() ? used : length())) : -1;
}

int x100t_roll_locked(void)
{
    return active() && !x100t_fx_options[OPT_ROLL_LOCK] && !unlocked;
}

/* A stock setting write or apply (x100t_still_entry.S): the locked roll's film, COLOR, SHARPNESS, tones and NOISE REDUCTION. */
int x100t_roll_holds(unsigned int setting)
{
    if (!x100t_roll_locked() ||
        (setting != 0x193u && setting != 0x2fu && setting != 0x16eu && setting - 0x1a4u > 3u))
        return 0;
    ++x100t_roll_report[4];
    return 1;
}

/* ROLL OFF, ROLL 24 LEFT, ROLL COMPLETE */
void x100t_roll_label(void)
{
    volatile unsigned short *to = (volatile unsigned short *)x100t_roll_plan[0];
    int left = x100t_roll_left();
    const char *tail = left >= 0 ? " LEFT" : x100t_fx_options[OPT_ROLL_STATE] == ROLL_COMPLETE ? "COMPLETE" : "OFF";
    unsigned int n = 0, i;
    static const char head[] = "ROLL ";
    if (!to)
        return;
    for (i = 0; head[i]; ++i)
        to[n++] = (unsigned short)(0xe100u + (unsigned char)head[i]);
    if (left >= 0) {
        if (left >= 10)
            to[n++] = (unsigned short)(0xe100u + '0' + (unsigned int)left / 10u);
        to[n++] = (unsigned short)(0xe100u + '0' + (unsigned int)left % 10u);
    }
    for (i = 0; tail[i]; ++i)
        to[n++] = (unsigned short)(0xe100u + (unsigned char)tail[i]);
    to[n] = 0;
}

static int review(void)
{
    return ((int (*)(int, int, int, int))PROFILE_READ)(REVIEW_SETTING, 0, 0, FX_CURRENT_SET);
}

/* Stock's menu applies the list's number, not the stored code: CONTINUOUS 0 is stored as 3, 1.5 SEC 3 as 0, 0.5 SEC 2 as 1 and
 * OFF 5 as 5 (run m87-probe-disp). Storing the code alone left the review on (run m87-roll-review-pass2). */
static void set_review(int code)
{
    ((void (*)(int, int))APPLY_SETTING)(REVIEW_SETTING, code >= 0 && code <= 3 ? 3 - code : code);
    fx_recipe_flush();
}

/* The look a recipe replaces, 24 bytes: the magic, the film, five inputs, then the effects as five bits each. */
static const unsigned char keys[5] = {FX_STOCK_COLOR, FX_STOCK_SHARPNESS, FX_STOCK_HIGHLIGHT, FX_STOCK_SHADOW, FX_STOCK_NR};
_Static_assert(7 + (FX_EFFECT_COUNT * 5 + 7) / 8 <= PRIOR_BYTES, "the replaced look fits the file's roll record");

static void prior_save(void)
{
    struct fx_recipe look;
    unsigned char *to = x100t_fx_file.roll;
    unsigned int i, bit;
    x100t_slot_look(FX_CURRENT_SET, &look);
    for (i = 0; i < PRIOR_BYTES; ++i)
        to[i] = 0;
    to[0] = ROLL_MAGIC;
    to[1] = look.film;
    for (i = 0; i < 5u; ++i)
        to[2 + i] = look.stock_mask >> keys[i] & 1u ? (unsigned char)(look.inputs[keys[i]] + 1) : 0;
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        for (bit = 0; bit < 5u; ++bit)
            if (look.values[i] >> bit & 1u)
                to[7 + (i * 5u + bit) / 8u] |= (unsigned char)(1u << (i * 5u + bit) % 8u);
}

static int prior_look(struct fx_recipe *look)
{
    const unsigned char *from = x100t_fx_file.roll;
    unsigned char *clear = (unsigned char *)look;
    unsigned int i, bit;
    for (i = 0; i < sizeof *look; ++i)
        clear[i] = 0;
    if (from[0] != ROLL_MAGIC)
        return 0;
    look->valid = look->has_film = 1;
    look->film = from[1];
    for (i = 0; i < 5u; ++i)
        if (from[2 + i]) {
            look->inputs[keys[i]] = (signed char)(from[2 + i] - 1);
            look->stock_mask |= (unsigned short)(1u << keys[i]);
        }
    for (i = 0; i < FX_EFFECT_COUNT; ++i) {
        for (bit = 0; bit < 5u; ++bit)
            look->values[i] |= (unsigned char)((from[7 + (i * 5u + bit) / 8u] >> (i * 5u + bit) % 8u & 1u) << bit);
        if (look->values[i] >= fx_limits[i])
            look->values[i] = 0;
    }
    return 1;
}

static int apply(const struct fx_recipe *look)
{
    unsigned int i, ok;
    unlocked = 1;
    ok = (unsigned int)fx_recipe_apply_stock(look);
    if (ok) {
        ((void (*)(void))APPLY_CURRENT_SETTINGS)();
        for (i = 0; i < FX_EFFECT_COUNT; ++i)
            fx_settings_changed(i, look->values[i]);
        fx_film_fallback();
        fx_film_rows_follow();
    }
    unlocked = 0;
    return (int)ok;
}

static void end(unsigned int state)
{
    struct fx_recipe look;
    if (!active())
        return;
    keep(OPT_ROLL_STATE, state);
    if (x100t_fx_options[OPT_ROLL_KEPT_REVIEW])
        set_review((int)x100t_fx_options[OPT_ROLL_KEPT_REVIEW] - 1);
    keep(OPT_ROLL_KEPT_REVIEW, 0);
    if (state == ROLL_CANCELED && prior_look(&look))
        apply(&look);
    ++x100t_roll_report[6];
    x100t_roll_label();
    fx_settings_request_save();
}

void x100t_roll_command(unsigned int key)
{
    struct fx_recipe look;
    unsigned int slot = x100t_fx_options[OPT_ROLL_RECIPE];
    if (key == KEY_FINISH || key == KEY_CANCEL) {
        end(key == KEY_FINISH ? ROLL_FINISHED : ROLL_CANCELED);
        return;
    }
    if (key != KEY_START || active())
        return;
    prior_save();
    if (slot && (!x100t_slot_look((int)slot - 1, &look) || !apply(&look))) {
        ++x100t_roll_report[7];
        return;
    }
    keep(OPT_ROLL_USED, 0);
    keep(OPT_ROLL_KEPT_REVIEW, 0);
    if (!x100t_fx_options[OPT_ROLL_REVIEW] && review() != REVIEW_OFF) {
        keep(OPT_ROLL_KEPT_REVIEW, (unsigned int)review() + 1u);
        set_review(REVIEW_OFF);
    }
    keep(OPT_ROLL_STATE, ROLL_ACTIVE);
    ++x100t_roll_report[5];
    x100t_roll_label();
    fx_settings_request_save();
}

static int full(void)
{
    return x100t_fx_options[OPT_ROLL_USED] >= length();
}

/* Every 64th setting read, on the UI task: a roll whose last frame was developed ends here, not in the capture task, and at
 * the next power-on if power was lost between the two. */
void x100t_roll_tick(void)
{
    if (active() && full())
        end(ROLL_COMPLETE);
}

/* A photo's development (x100t_photo_developing), on stock's capture task. */
void x100t_roll_photo(const unsigned char *stage)
{
    unsigned int number = *(const unsigned short *)(stage + STAGE_NUMBER), drive = *(const unsigned int *)(stage + STAGE_DRIVE);
    ++x100t_roll_report[0];
    if (!active() || full())
        return;
    if (*(const unsigned int *)(stage + STAGE_MODE) == MODE_CONVERSION) {
        ++x100t_roll_report[3];
        return;
    }
    if (number > 1u && (drive == DRIVE_FILM_BRACKET || drive == DRIVE_ISO_BRACKET || drive == DRIVE_WB_BRACKET)) {
        ++x100t_roll_report[2];
        return;
    }
    ++x100t_roll_report[1];
    keep(OPT_ROLL_USED, x100t_fx_options[OPT_ROLL_USED] + 1u);
    x100t_roll_label();
    fx_settings_request_save();
}
