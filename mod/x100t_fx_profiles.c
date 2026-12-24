/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study: effects follow stock's custom settings C1-C7. After Jake's stock_choice_persistence.c:
 * stock's one profile copy stays in charge, and effect values travel with it. Stock keeps film and its other
 * custom fields itself. Stock also previews by copying, so a copy alone is not a recall:
 *   SELECT popup, Q and Fn: apply -> copy(slot, 8); the close decides, and only sources 0x1c/0x1e cancel.
 *   EDIT/SAVE page: kind 1 enters with copy(slot, 8); kind 0x15 stages the settings from before entry;
 *   kind 0x53 saves with copy(8, slot); kind 0x52 resets with copy(slot, slot, 1); restore leaves the page.
 * Stock offers its save dialog only when its own settings differ from the slot, so a slot differing only in
 * effects gets none, and leaving is kind 2 either way. Choosing SAVE CURRENT SETTINGS is the request. Kind 2
 * then stores the staged effects only if stock's fields match the slot: a difference means the dialog was
 * shown and canceled. The fields are the 41 unconditional ones in stock's copy, read from its code.
 * Effects change in RAM at once, before the next photograph. Only a commit reaches the card. */
#include "x100t_fx_settings.h"
#include "x100t_shooting.h"

#define MAP_SETTING_CODE 0x8a1600u
#define PROFILE_READ 0x8a35b8u
#define CURRENT_PROFILE 0x914878u
#define CUSTOM_SAVE_SETTING 0x25
#define CUSTOM_SELECT_SETTING 0x24
#define CUSTOM_PAGE_SETTING 0x26
#define PROFILE_CURRENT_CODE 8
#define BASE_SLOT 7
#define KIND_ENTER 1
#define KIND_CANCEL 2
#define KIND_STAGE_CURRENT 0x15
#define EDIT_SLOT_CODE (*(volatile int *)0xcbc708u)
#define STAGE_MENU_CLOSE 2
#define STAGE_POPUP_CLOSE 0x11
#define SOURCE_CANCEL_A 0x1c
#define SOURCE_CANCEL_B 0x1e

enum { COUNT_PREVIEWS, COUNT_COMMITS, COUNT_CANCELS, COUNT_SLOT_SAVES, COUNT_SLOT_RESETS, COUNT_RECALL_EMPTY, COUNT_EFFECTS_ONLY };
extern volatile unsigned int x100t_fx_profile_counts[8];
extern void x100t_copy_original(int, int, int);

static unsigned char before_preview[FX_EFFECT_COUNT], before_edit[FX_EFFECT_COUNT];
/* Stock's custom slots and its snapshot leave out white balance shift, so a preview has to put it back itself. */
static unsigned char shift_before_preview[FX_SHIFT_COUNT];
static int previewing, editing, staged;

static void capture(unsigned char *target)
{
    unsigned int i;
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        target[i] = (unsigned char)x100t_fx_values[i];
}

static void publish(const unsigned char *source)
{
    unsigned int i;
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        x100t_fx_values[i] = source[i];
}

/* M66 SETTING CONTROL: a recall publishes only the values its slot or recipe owns; GLOBAL groups stay live. */
static void publish_owned(const unsigned char *source)
{
    unsigned int i, global = fx_global_values();
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        if (!(global >> i & 1u))
            x100t_fx_values[i] = source[i];
}

/* M66: a slot save stores the live values it owns and keeps its own stored value of every GLOBAL group (Off when the
 * slot never held one), so a GLOBAL control never overwrites a slot's value. */
static void store_owned(struct fx_set *set, const unsigned char *source)
{
    unsigned int i, global = fx_global_values();
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        set->values[i] = global >> i & 1u ? (set->present ? set->values[i] : 0) : source[i];
}

/* What the card should hold as current: never a preview or an edit in progress. */
void fx_profiles_committed(unsigned char *target)
{
    unsigned int i;
    const unsigned char *source = editing ? before_edit : previewing ? before_preview : 0;
    if (!source) {
        capture(target);
        return;
    }
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        target[i] = source[i];
}

static int slot_index(int code)
{
    if (code == PROFILE_CURRENT_CODE)
        return ((int (*)(void))CURRENT_PROFILE)();
    return ((int (*)(int, int, int, int))MAP_SETTING_CODE)(CUSTOM_SAVE_SETTING, code, 0, 1);
}

/* A slot saved before effects existed, or on another card, is stock's own look: effects Off. */
static void recall(int from)
{
    static const unsigned char off[FX_EFFECT_COUNT];
    struct fx_set *set = &x100t_fx_file.sets[from];
    const struct fx_recipe *recipe = fx_recipe_for(from);
    if (!editing)
        fx_recipe_active_clear();       /* M67: the live settings now come from a C slot, not RECIPES */
    if (!editing && !previewing) {
        capture(before_preview);
        fx_recipe_shift_capture(shift_before_preview);
        previewing = 1;
    }
    if (!editing && fx_recipe_shift_restore(shift_before_preview) && !recipe)
        fx_recipe_flush();
    if (recipe && !editing) {
        if (fx_recipe_apply_stock(recipe))
            publish_owned(recipe->values);
        else if (set->present)
            publish_owned(set->values);
        else
            publish_owned(off);
    } else if (set->present) {
        publish_owned(set->values);
    } else {
        publish_owned(off);
        ++x100t_fx_profile_counts[COUNT_RECALL_EMPTY];
    }
    if (!editing) {
        fx_film_fallback();
        fx_film_rows_follow();          /* M33: a recall into a hidden film keeps that film's picker row */
    }
    ++x100t_fx_profile_counts[COUNT_PREVIEWS];
}

void x100t_fx_copy(int source, int target, int use_default)
{
    int from = slot_index(source), to = slot_index(target);
    unsigned int i;
#ifdef X100T_FILM_ROLL
    if (x100t_roll_locked())
        return;                         /* M87: a locked roll's recipe: no C1-C7 recall, and so no save of one either */
#endif
    x100t_copy_original(source, target, use_default);
    if (from < 0 || from > FX_CURRENT_SET || to < 0 || to > FX_CURRENT_SET)
        return;
    if (to == FX_CURRENT_SET && from != FX_CURRENT_SET && !use_default) {
        recall(from);
    } else if (to != FX_CURRENT_SET) {
        struct fx_set *set = &x100t_fx_file.sets[to];
        staged = 0;
        if (use_default) {
            set->present = 0;
            for (i = 0; i < FX_FILE_VALUES; ++i)     /* M57: every stored value, known to this build or not */
                set->values[i] = 0;
            ++x100t_fx_profile_counts[COUNT_SLOT_RESETS];
        } else {
            unsigned char live[FX_EFFECT_COUNT];
            capture(live);
            store_owned(set, live);
            set->present = 1;
            ++x100t_fx_profile_counts[COUNT_SLOT_SAVES];
#ifdef X100T_FAVORITE_GUARD
            fx_favorite_release(to);    /* M87: the user confirmed REPLACE Cn? */
#endif
        }
        fx_settings_request_save();
    }
}

/* BASE copies nothing: stock restores its own snapshot, and effects return to where they began. */
void x100t_fx_mode(int slot)
{
    if (slot == BASE_SLOT && previewing) {
        publish(before_preview);
        if (fx_recipe_shift_restore(shift_before_preview))
            fx_recipe_flush();
    }
}

static const unsigned short custom_fields[] = {
    0x16c, 0x16d, 0x16e, 0x2f, 0x193, 0x199, 0x19f, 0x1a4, 0x1a5, 0x1a6, 0x1a7, 0x1d0, 0x1d1, 0x1d3, 0x1db, 0x1dc, 0x1dd, 0x1de, 0x1df, 0x1e0, 0x1e1,
    0x1e2, 0x1e3, 0x1e8, 0x1e9, 0x1ea, 0x1eb, 0x1ec, 0x1ed, 0x1ee, 0x1ef, 0x1f0, 0x1f5, 0x1f6, 0x1f7, 0x1f8, 0x1f9, 0x1fa, 0x1fb, 0x1fc, 0x1fd
};

static int stock_matches(int slot)
{
    typedef int (*profile_read)(int, int, int, int);
    unsigned int i;
    for (i = 0; i < sizeof custom_fields / sizeof custom_fields[0]; ++i)
        if (((profile_read)PROFILE_READ)(custom_fields[i], 0, 0, slot) != ((profile_read)PROFILE_READ)(custom_fields[i], 0, 0, FX_CURRENT_SET))
            return 0;
    return 1;
}

static void store_staged(void)
{
    int slot = slot_index(EDIT_SLOT_CODE);
    if (slot >= 0 && slot < FX_CURRENT_SET && stock_matches(slot)) {
        struct fx_set *set = &x100t_fx_file.sets[slot];
        store_owned(set, before_edit);
        set->present = 1;
        ++x100t_fx_profile_counts[COUNT_EFFECTS_ONLY];
        fx_settings_request_save();
    }
}

void x100t_fx_kind(int kind)
{
    if (kind == KIND_ENTER) {
        capture(before_edit);
        editing = 1;
        staged = 0;
        fx_film_rows_follow_slot(slot_index(EDIT_SLOT_CODE));    /* M36: the edited slot's film keeps its row */
    } else if (kind == KIND_STAGE_CURRENT && editing) {
        publish(before_edit);
        staged = 1;
    } else if (kind == KIND_CANCEL) {
        if (staged)
            store_staged();
        staged = 0;
    }
}

void x100t_fx_restore(void)
{
    if (editing) {
        publish(before_edit);
        editing = staged = 0;
    }
}

static void context_close(int stage, int source, int setting);

/* M35 fix: when a popup or menu closes, picker rows follow the film the camera is now set to. A film chosen directly
 * in a picker (or through Q) changed nothing the M33 recall hook sees, so a hidden film the camera had just left kept
 * its row until the next recall (run m34-pick-up). Runs after the preview restore below, so a canceled C1-C7 preview
 * leaves rows for the film stock restored. */
void x100t_fx_context(int stage, int menu, int source, int setting)
{
    (void)menu;
    context_close(stage, source, setting);
    if (stage == STAGE_MENU_CLOSE || stage == STAGE_POPUP_CLOSE) {
        if (editing)                    /* M36: inside a C1-C7 edit the slot's stored film keeps its row */
            fx_film_rows_follow_slot(slot_index(EDIT_SLOT_CODE));
        else
            fx_film_rows_follow();
    }
}

static void context_close(int stage, int source, int setting)
{
    /* With nothing for stock to save, the page closes without its restore. */
    if (stage == STAGE_POPUP_CLOSE && setting == CUSTOM_PAGE_SETTING)
        x100t_fx_restore();
    if (!previewing || (stage != STAGE_MENU_CLOSE && stage != STAGE_POPUP_CLOSE))
        return;
    previewing = 0;
    if (setting == CUSTOM_SELECT_SETTING && (source == SOURCE_CANCEL_A || source == SOURCE_CANCEL_B)) {
        publish(before_preview);
        if (fx_recipe_shift_restore(shift_before_preview))
            fx_recipe_flush();
        ++x100t_fx_profile_counts[COUNT_CANCELS];
    } else {
        ++x100t_fx_profile_counts[COUNT_COMMITS];
        fx_settings_request_save();
    }
}
