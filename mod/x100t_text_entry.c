/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study, M76 Track A (X100T_M76_NATIVE_KEYBOARD.md): a caller-owned text-entry context built from the
 * camera's own menu primitives.
 *
 * Stock's keyboard engine (0x107b2c4 and its family) belongs to the wireless application's state machine and stores
 * through the wireless-name settings 0xb0/0xb1 (X100T_M62_NATIVE_KEYBOARD.md), so it is not used. Instead a native
 * page (stock's page screen, rows, lists, fonts and keys) holds the text:
 *   NAME       the text being edited, drawn by stock as the first row's label and as its one list entry (reserved
 *              texts the mod rewrites, glyph 0xe100 + character, as the recipe labels);
 *   CHARACTER  a list of the characters stock's keyboard offers (A-Z, 0-9, '-', '.', space); OK appends one;
 *   DELETE     LAST CHARACTER or ALL CHARACTERS;
 *   SET        the edited text becomes the caller's.
 * OK in a list reaches x100t_fx_commit with (setting, key), so each OK acts once; stock's own writes of these action
 * settings are ignored (FX_SLOT_ACTION). Leaving the page with BACK without SET discards the edit.
 *
 * Two callers, chosen at build time:
 * - NAME RECIPE (the default build): a RECIPE row lists NEW RECIPE (M77) and then the library. OK on a recipe starts
 *   the edit from its name, unless that name holds a character the page does not offer (it is then not opened: never
 *   truncated or rewritten); SET asks x100t_fx_recipes.c to rename that recipe's file through UPDATE RECIPE's
 *   transaction. OK on NEW RECIPE starts an empty edit; SET saves the current settings as a new recipe file under the
 *   next free RECnnnnn.JSN name, titled with the text, through SAVE CURRENT SETTINGS' route (M50: probed, created,
 *   written, read back, compared, parsed). Either way a name another recipe already has is refused (TEXT_DUPLICATE):
 *   the storage file name stays unique and separate from the display name, and no existing file is ever replaced.
 * - CUSTOM SETTING NAMES (X100T_SLOT_NAMES=1, M87): a second page on the same engine with a block of its own. Its first
 *   row, SLOT, lists C1-C7; OK starts the edit from the slot's name, SET stores it (an empty text removes it).
 * - TEXT ENTRY (X100T_FX_DEFINES=X100T_TEXT_ENTRY_DIAGNOSTIC; never the default): no RECIPE row; entering the page
 *   starts the edit from the set text and SET only stores it, so the engine is validated on its own. */
#include "x100t_text_entry.h"

extern volatile unsigned int x100t_fx_text[64];
#ifdef X100T_SLOT_NAMES
#include "x100t_shooting.h"
extern volatile unsigned int x100t_names_text[64];
/* Both pages use the functions below, which take their page's block. It is an argument, not shared state: setting reads
 * (fx_text_tick) and menu commits run on different tasks. */
#define NAMING (T == x100t_names_text)
#define PAGE volatile unsigned int *T
#define PAGE_ volatile unsigned int *T,
#define OF_PAGE T
#define OF_PAGE_ T,
#else
#define T x100t_fx_text
#define PAGE void
#define PAGE_
#define OF_PAGE
#define OF_PAGE_
#endif
#define MANAGER 0xc8c0e0u
#define GROUP_ROOT(group) (*(const unsigned int *)(0xb5929cu + 4 * (group)))

static const char characters[TEXT_CHARACTERS + 1] = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-. ";

static volatile char *edit(PAGE) { return (volatile char *)&T[TEXT_EDIT]; }
static volatile char *done(PAGE) { return (volatile char *)&T[TEXT_DONE]; }

static unsigned int limit(PAGE)
{
    unsigned int max = T[TEXT_MAX];
    return max && max <= ENTRY_BYTES - 1 ? max : ENTRY_BYTES - 1;
}

/* The NAME row's label and its list entry: the edited text, glyph by glyph, then 0. */
static void publish(PAGE)
{
    unsigned int k, n = T[TEXT_LENGTH];
    for (k = TEXT_ROW_LABEL; k <= TEXT_LIST_LABEL; ++k) {
        volatile unsigned short *to = (volatile unsigned short *)T[k];
        unsigned int i;
        if (!to)
            continue;
        for (i = 0; i < n && i < ENTRY_BYTES - 1; ++i)
            to[i] = (unsigned short)(0xe100u + (unsigned char)edit(OF_PAGE)[i]);
        to[i] = 0;
    }
    ++T[TEXT_PUBLISHED];
}

static void copy(volatile char *to, volatile const char *from, unsigned int n)
{
    unsigned int i;
    for (i = 0; i < ENTRY_BYTES; ++i)
        to[i] = i < n ? from[i] : 0;
}

static void set_length(PAGE_ unsigned int n)
{
    copy(edit(OF_PAGE), edit(OF_PAGE), n);
    T[TEXT_LENGTH] = n;
}

/* Called on every setting read (fx_settings_tick). Entering the page (its root or one of its rows becomes the menu
 * manager's current node) starts a new edit: TEXT ENTRY's from the set text, RENAME RECIPE's empty, with no recipe. */
static void page_tick(PAGE)
{
    const unsigned int *node = *(const unsigned int *const *)MANAGER;
    unsigned int group = T[TEXT_GROUP], inside;
    if (!group)
        return;
    inside = node && ((unsigned int)node == GROUP_ROOT(group) || node[0] == group);
    if (inside && !T[TEXT_INSIDE]) {
#ifdef X100T_TEXT_ENTRY_DIAGNOSTIC
        unsigned int n = T[TEXT_DONE_LENGTH];
        copy(edit(OF_PAGE), done(OF_PAGE), n > limit(OF_PAGE) ? 0 : n);
        T[TEXT_LENGTH] = n > limit(OF_PAGE) ? 0 : n;
#else
        set_length(OF_PAGE_ 0);
        T[TEXT_POSITION] = 0;
#endif
        T[TEXT_LAST_KEY] = 0;
        ++T[TEXT_ENTRIES];
        publish(OF_PAGE);
    }
    T[TEXT_INSIDE] = inside;
}

void fx_text_tick(void)
{
#ifdef X100T_SLOT_NAMES
    page_tick(x100t_names_text);
    page_tick(x100t_fx_text);
#else
    page_tick();
#endif
}

/* The page row a setting belongs to (TEXT_ROWS: RECIPE), or -1. */
static int page_row(PAGE_ unsigned int setting)
{
    if (!T[TEXT_GROUP])
        return -1;
    if (T[TEXT_RECIPE_SETTING] && setting == T[TEXT_RECIPE_SETTING])
        return TEXT_ROWS;
    return setting - T[TEXT_FIRST_SETTING] < TEXT_ROWS ? (int)(setting - T[TEXT_FIRST_SETTING]) : -1;
}

#ifdef X100T_SLOT_NAMES
#define PAGE_OF(setting) volatile unsigned int *T = page_row(x100t_names_text, setting) >= 0 ? x100t_names_text : x100t_fx_text
#else
#define PAGE_OF(setting) (void)0
#endif

/* The cursor key of each row's list (x100t_fx_action_value): CHARACTER opens on the last character chosen, RECIPE on
 * the recipe chosen. */
int fx_text_key(unsigned int setting, unsigned int *key)
{
    PAGE_OF(setting);
    int row = page_row(OF_PAGE_ setting);
    if (row < 0)
        return 0;
    *key = row == TEXT_ROW_CHARACTER ? T[TEXT_LAST_KEY] :
           row == TEXT_ROWS && T[TEXT_POSITION] ? T[TEXT_POSITION] - 1 : 0;
    return 1;
}

static void refuse(PAGE_ int status)
{
    ++T[TEXT_REFUSED];
    T[TEXT_RENAME_STATUS] = (unsigned int)status;
}

/* M78 duplicate-name semantics (X100T_M78_RECIPE_STORAGE.md): a recipe identified by its file keeps the name it already
 * has. DUPLICATE copies a recipe's text, name included, and a card may hold two files with one name, so a SET that leaves
 * a recipe's own name unchanged is never refused as a duplicate of the other; a changed name still is. */
static int own_name(PAGE_ unsigned int position, unsigned int n)
{
    char name[ENTRY_BYTES];
    unsigned int i;
    if (position == TEXT_NEW || position < 2u || fx_rename_name(position - 2u, name, limit(OF_PAGE)) != (int)n)
        return 0;
    for (i = 0; i < n && name[i] == edit(OF_PAGE)[i]; ++i)
        ;
    return i == n;
}

/* OK in one of the page's lists (x100t_fx_commit). */
void fx_text_commit(unsigned int setting, unsigned int key)
{
    PAGE_OF(setting);
    unsigned int n = T[TEXT_LENGTH];
    switch (page_row(OF_PAGE_ setting)) {
    case TEXT_ROWS: {                   /* RECIPE: NEW RECIPE starts empty; a recipe starts from its name */
        char name[ENTRY_BYTES];
        int length;
#ifdef X100T_SLOT_NAMES
        if (NAMING) {                   /* SLOT: C1-C7, from the name the slot has, or empty */
            const char *from = x100t_slot_name((int)key);
            for (length = 0; from && from[length]; ++length)
                ;
            copy(edit(OF_PAGE), from ? from : "", (unsigned int)length);
            T[TEXT_LENGTH] = (unsigned int)length;
            T[TEXT_POSITION] = key < 7u ? key + 1 : 0;
            T[TEXT_RENAME_STATUS] = 0;
            break;
        }
#endif
        if (key == 0) {
            set_length(OF_PAGE_ 0);
            T[TEXT_POSITION] = TEXT_NEW;
            T[TEXT_RENAME_STATUS] = 0;
            break;
        }
        length = fx_rename_name(key - 1, name, limit(OF_PAGE));
        if (length < 0) {               /* not opened: the name is left as it is */
            set_length(OF_PAGE_ 0);
            T[TEXT_POSITION] = 0;
            refuse(OF_PAGE_ TEXT_UNSUPPORTED);
            break;
        }
        copy(edit(OF_PAGE), name, (unsigned int)length);
        T[TEXT_LENGTH] = (unsigned int)length;
        T[TEXT_POSITION] = key + 1;
        T[TEXT_RENAME_STATUS] = 0;
        break;
    }
    case TEXT_ROW_CHARACTER:
        if (key >= TEXT_CHARACTERS || n >= limit(OF_PAGE)) {
            ++T[TEXT_REFUSED];
            return;
        }
        edit(OF_PAGE)[n] = characters[key];
        edit(OF_PAGE)[n + 1] = 0;
        T[TEXT_LENGTH] = n + 1;
        T[TEXT_LAST_KEY] = key;
        ++T[TEXT_INSERTS];
        break;
    case TEXT_ROW_DELETE:
        if (key > 1) {
            ++T[TEXT_REFUSED];
            return;
        }
        set_length(OF_PAGE_ key == 1 || !n ? 0 : n - 1);
        ++T[TEXT_DELETES];
        break;
    case TEXT_ROW_SET:
#ifdef X100T_SLOT_NAMES
        if (NAMING) {
            int status = !T[TEXT_POSITION] ? TEXT_NO_RECIPE :
                         n && (edit(OF_PAGE)[0] == ' ' || edit(OF_PAGE)[n - 1] == ' ') ? TEXT_EDGE_SPACE :
                         fx_slot_name_request(T[TEXT_POSITION] - 1, edit(OF_PAGE), n);
            if (status) {
                refuse(OF_PAGE_ status);
                return;
            }
            T[TEXT_RENAME_STATUS] = TEXT_RENAME_PENDING;
            copy(done(OF_PAGE), edit(OF_PAGE), n);
            T[TEXT_DONE_LENGTH] = n;
            ++T[TEXT_COMMITS];
            break;
        }
#endif
        if (!n) {                       /* an empty text is refused; the caller's text is kept */
            refuse(OF_PAGE_ TEXT_EMPTY);
            return;
        }
#ifndef X100T_TEXT_ENTRY_DIAGNOSTIC
        if (!T[TEXT_POSITION]) {
            refuse(OF_PAGE_ TEXT_NO_RECIPE);
            return;
        }
        if (edit(OF_PAGE)[0] == ' ' || edit(OF_PAGE)[n - 1] == ' ') {     /* a name never starts or ends with a space */
            refuse(OF_PAGE_ TEXT_EDGE_SPACE);
            return;
        }
        {
            unsigned int position = T[TEXT_POSITION];
            int status;
            if (!own_name(OF_PAGE_ position, n) && fx_name_taken(edit(OF_PAGE), n, position == TEXT_NEW ? -1 : (int)position - 2)) {
                refuse(OF_PAGE_ TEXT_DUPLICATE);
                return;
            }
            status = position == TEXT_NEW ? fx_save_named_request(edit(OF_PAGE), n)
                                          : fx_rename_request(position - 2, edit(OF_PAGE), n);
            if (status) {
                refuse(OF_PAGE_ status);
                return;
            }
            T[TEXT_RENAME_STATUS] = position == TEXT_NEW ? TEXT_SAVE_PENDING : TEXT_RENAME_PENDING;
        }
#endif
        copy(done(OF_PAGE), edit(OF_PAGE), n);
        T[TEXT_DONE_LENGTH] = n;
        ++T[TEXT_COMMITS];
        break;
    default:
        return;
    }
    publish(OF_PAGE);
}

/* The rename's outcome (x100t_fx_recipes.c, manage_done): 0, or the transaction's MAN_* status. */
void fx_text_renamed(int status)
{
    x100t_fx_text[TEXT_RENAME_STATUS] = (unsigned int)status;
    ++x100t_fx_text[TEXT_RENAMES];
}

/* M77: the named save's outcome (x100t_fx_recipes.c, save_done): 0, or a SAVE_* status. A saved recipe is then in the
 * library under its new file; the RECIPE list's choice returns to none. */
void fx_text_saved(int status)
{
    x100t_fx_text[TEXT_RENAME_STATUS] = (unsigned int)status;
    ++x100t_fx_text[TEXT_SAVES];
    if (!status)
        x100t_fx_text[TEXT_POSITION] = 0;
}

#ifdef X100T_SLOT_NAMES
/* A name's outcome (x100t_fx_recipes.c, fav_done): 0, or the settings file write's FAV_* status. */
void fx_slot_named(int status)
{
    x100t_names_text[TEXT_RENAME_STATUS] = (unsigned int)status;
    ++x100t_names_text[TEXT_RENAMES];
}
#endif
