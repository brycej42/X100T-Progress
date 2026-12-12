/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study, M76 Track A: the native text-entry page (x100t_text_entry.c, X100T_M76_NATIVE_KEYBOARD.md). */
#ifndef X100T_TEXT_ENTRY_H
#define X100T_TEXT_ENTRY_H

/* x100t_fx_text (STATE + 0x1a00, 64 words).
 * Plan, written by the host: 0 the page's group, 1-2 the NAME row's two reserved texts (row label, list entry), 3 the
 * length limit, 4 the first row setting (NAME; CHARACTER, DELETE and SET follow), 5-6 the SHOOTING list's pair for the
 * page's row and 24-31 its record (publish_library lists it), 7 the RECIPE row's setting and 8 its children (NAME
 * RECIPE; 0 on the development-only TEXT ENTRY page). M77: the RECIPE list's first entry (key 0) is NEW RECIPE; key
 * k > 0 is library position k - 1. TEXT_POSITION is the chosen key + 1 (0 none, TEXT_NEW the new recipe).
 * State and report: 9-22. Text: 32-47 the edited text, 48-63 the set text (TEXT ENTRY's prefill and result; RENAME
 * RECIPE's last requested name), each up to ENTRY_BYTES - 1 characters and a 0. */
enum { TEXT_GROUP, TEXT_ROW_LABEL, TEXT_LIST_LABEL, TEXT_MAX, TEXT_FIRST_SETTING, TEXT_PAIR, TEXT_RECIPE_SETTING = 7,
       TEXT_RECIPE_CHILDREN,
       TEXT_LENGTH, TEXT_DONE_LENGTH, TEXT_LAST_KEY, TEXT_INSIDE, TEXT_ENTRIES, TEXT_INSERTS, TEXT_DELETES, TEXT_COMMITS,
       TEXT_REFUSED, TEXT_PUBLISHED, TEXT_POSITION, TEXT_RENAME_STATUS, TEXT_RENAMES, TEXT_SAVES,
       TEXT_RECORD = 24, TEXT_EDIT = 32, TEXT_DONE = 48 };
enum { TEXT_ROW_TEXT, TEXT_ROW_CHARACTER, TEXT_ROW_DELETE, TEXT_ROW_SET, TEXT_ROWS };
/* TEXT_RENAME_STATUS: 0 done, a MAN_* status of the transaction (x100t_fx_recipes.c), or one of these */
enum { TEXT_RENAME_PENDING = 1, TEXT_SAVE_PENDING = 2, TEXT_NO_RECIPE = -60, TEXT_EMPTY = -61, TEXT_EDGE_SPACE = -62,
       TEXT_UNSUPPORTED = -63, TEXT_DUPLICATE = -64 };
/* TEXT_POSITION of the RECIPE list's NEW RECIPE entry (M77) */
#define TEXT_NEW 1u
#define ENTRY_BYTES 64
#define TEXT_CHARACTERS 39

void fx_text_tick(void);
int fx_text_key(unsigned int setting, unsigned int *key);
void fx_text_commit(unsigned int setting, unsigned int key);
/* RENAME RECIPE (x100t_fx_recipes.c): a library recipe's name when every character is one the page offers (else -1);
 * the rename request (0 queued, else a MAN_* refusal); its outcome. */
int fx_rename_name(unsigned int position, char *name, unsigned int limit);
int fx_rename_request(unsigned int position, const volatile char *name, unsigned int length);
void fx_text_renamed(int status);
/* M77 naming at creation (x100t_fx_recipes.c): whether another library recipe already has the name (`except`: the
 * position being renamed, or -1); a save of the current settings as a new recipe with that name (0 queued, else a
 * SAVE_* refusal); its outcome (0 saved, else a SAVE_* status). */
int fx_name_taken(const volatile char *name, unsigned int length, int except);
int fx_save_named_request(const volatile char *name, unsigned int length);
void fx_text_saved(int status);
#endif
