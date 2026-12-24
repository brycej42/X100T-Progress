/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study: named recipes, read from Jake's card layout. FUJIMOD/SETTINGS.JSN assigns files to c1-c7
 * and FUJIMOD/RECIPES/ holds them. Film names are Jake's film identities; effect keys are Taylor's recipe schema,
 * plus halation_strength, halation_color and halation_size (M47), which that schema does not have. clarity is the
 * schema's integer -5..+5 (M47: applied; earlier bodies accepted only 0). A slot's recipe supplies its
 * film, effects and the native settings at recall. Keys this body does not apply yet mark the recipe partial.
 * A file that fails to parse leaves its slot as stock.
 *
 * Card films use Jake's schema and numbering: the listing (x100t_fx_directory.c) finds FUJIMOD/FILMS/NNN*.JSN or .JSO,
 * and ID NNN from 200 is native value 24 + NNN - 200 here, FILM_CARDS of them. Each starts from its `base` and replaces
 * the groups it carries. A valid file fills the adapter's table and publishes its rows. Without one there is no row,
 * and a saved value falls back to PROVIA. A recipe names a card film by its loaded file name, as Jake's identity
 * lookup does. Emulated RAM only. */
#define JSMN_STATIC
#define JSMN_STRICT
#include "jsmn.h"
#include "x100t_fx_settings.h"
#include "x100t_film_processing.h"
#include "x100t_text_entry.h"
#include "x100t_shooting.h"
extern volatile unsigned int x100t_fx_text[64];

#define TEXT_BYTES 4096
#define TOKENS 384
#define NAME_BYTES 13
#define SLOTS 7
#define CARD_FIRST_VALUE (FILM_FIRST + FILM_COUNT)
#define CARD_TABLES 8
#define CARD_TEXTS 8          /* M66: the seven picker labels (6 before M66 left the seventh unwritten) and RAW CONVERSION's */
#define CARD_NAME_CHARS 27
#define CARD_LINE_CHARS 30
#define RECORD_WORDS 8
#define MENU_END 0x7ffffffeu

typedef void (*done1)(int status);
typedef void (*done2)(int status, int value);
int storage_open_file_async(done2 callback, const char *path, int mode);
int storage_read_async_wrapper(done2 callback, int handle, int size, void *buffer);
int storage_entry_async(done1 callback, int handle, int zero1, int zero2);
int storage_submit_handle(done1 callback, int handle);
int storage_current_drive_wrapper(void);

extern struct fx_recipe x100t_fx_recipes[SLOTS];
/* M47: seven effect values made a recipe 38 bytes; M55: eleven make it 42; M56: thirteen, 44. The array lives at
 * STATE + 0x2400 (still_effects.py RECIPE_BYTES). */
_Static_assert(sizeof(struct fx_recipe) == 54, "recipe layout read by still_effects.store");     /* M64: twenty values; M72: twenty-two; M79: twenty-three; M82: twenty-four, in the byte that was padding */
extern volatile unsigned int x100t_fx_recipe_status[8];
extern volatile unsigned int x100t_fx_profile_counts[8];
#define COUNT_FILM_FALLBACK 7
enum { RECIPE_ASSIGNED, RECIPE_LOADED, RECIPE_REFUSED, RECIPE_SKIPPED_KEYS, FILMS_LOADED, FILMS_REFUSED, RECIPE_UNAVAILABLE, RECIPE_APPLIED };

/* Written by the host from the film menu's plan. */
/* M66: flags bit 0 (CARD_TABLE_KEYS_NOT_FILMS): the table's keys are not film values (RAW CONVERSION's picker, keys 0-19
 * then card films 24-39), so built-in hiding, which reads keys as film values, leaves its base rows alone. */
#define CARD_TABLE_KEYS_NOT_FILMS 1u
struct card_table { unsigned int *children, *records, count; const unsigned int *rows; unsigned int flags; };
struct card_slot { unsigned short *text[CARD_TEXTS]; unsigned short *lines[3]; unsigned int icon; };
struct card_plan { unsigned int tables; struct card_table table[CARD_TABLES]; struct card_slot slot[FILM_CARDS]; };
extern const struct card_plan x100t_fx_card_plan;
extern struct film_recipe x100t_film_card_recipes[FILM_CARDS];
extern volatile unsigned int x100t_film_card_valid;
#define FX_TILE_ICONS 64   /* Indexed by native film value; x100t_tile_film bounds it with the same number. */
_Static_assert(FILM_VALUE_LIMIT <= FX_TILE_ICONS, "every film value needs a tile icon entry");
extern volatile unsigned int x100t_fx_tile_icons[FX_TILE_ICONS];
const char *fx_card_file(int index);
void fx_directory_scan(void (*callback)(int status));

extern const char *const x100t_film_source_names[];
extern const struct film_recipe x100t_film_sources[];
struct choice { const char *name; int value; };
static const struct choice films[] = {
    {"Provia", 0}, {"Velvia", 3}, {"Astia", 1}, {"Classic Chrome", 13}, {"Pro Neg. Hi", 12}, {"Pro Neg. Std", 11},
    {"Monochrome STD", 7}, {"Monochrome", 7}, {"Monochrome Yellow", 9}, {"Monochrome Red", 8}, {"Monochrome Green", 10}, {"Sepia", 5},
    {"Eterna", 14}, {"Classic Negative", 15}, {"Eterna Bleach Bypass", 16}, {"Nostalgic Negative", 17}, {"Reala Ace", 18},
    {"Acros", 20}, {"Acros Yellow", 21}, {"Acros Red", 22}, {"Acros Green", 23}, {0, 0}
};
static const struct choice levels[] = { {"Off", 0}, {"Weak", 1}, {"Strong", 2}, {0, 0} };
static const struct choice sizes[] = { {"Small", 0}, {"Large", 1}, {0, 0} };
static const struct choice strengths[] = { {"Off", 0}, {"Weak", 1}, {"Medium", 2}, {"Strong", 3}, {"Ultra", 4}, {0, 0} };
/* M47: a recipe without halation_size keeps REALISTIC, the spread every earlier recipe produced. */
static const struct choice spreads[] = { {"Realistic", 0}, {"Medium", 1}, {"Large", 2}, {0, 0} };
static const struct choice colors[] = { {"Warm", 0}, {"Red", 1}, {"Neutral", 2}, {0, 0} };
/* M55 LIGHT LEAKS: FujiMod's recipe schema spells these in lower case (settings/generated/recipe-file.schema.json). */
static const struct choice leak_levels[] = { {"off", 0}, {"subtle", 1}, {"strong", 2}, {0, 0} };
static const struct choice leak_colors[] = { {"warm", 0}, {"red", 1}, {"rainbow", 2}, {0, 0} };
static const struct choice leak_expired[] = { {"off", 0}, {"on", 1}, {0, 0} };
/* M56 FILM BORDERS, FujiMod's schema enums. */
static const struct choice border_styles[] = { {"negative", 0}, {"slide", 1}, {"instant", 2}, {"thin", 3}, {"conversion", 4}, {0, 0} };
/* M57 DATE STAMP, FujiMod's schema enums (recipe-file.schema.json: date_stamp, _style, _format, _corner). */
static const struct choice stamp_styles[] = { {"orange", 0}, {"white", 1}, {"yellow", 2}, {0, 0} };
static const struct choice stamp_formats[] = { {"year_month_day", 0}, {"day_month_year", 1}, {"month_day_year", 2}, {"time", 3}, {0, 0} };
static const struct choice stamp_corners[] = { {"right", 0}, {"left", 1}, {0, 0} };
/* M79 VIGNETTE: FujiMod's tone_effects text as its tone_text.c writes VIGNETTE alone ("" for none). A text naming any
 * other tone effect (rolloff, shadows, highlights, balance) is one this body cannot apply. */
static const struct choice vignette_texts[] = { {"", 0}, {"vignette weak", 1}, {"vignette medium", 2}, {"vignette strong", 3}, {0, 0} };
/* M82 SMOOTH SKIN EFFECT: FujiMod's schema key smooth_skin (recipe-file.schema.json at a private upstream change c7d37600). */
static const struct choice skin_levels[] = { {"off", 0}, {"weak", 1}, {"strong", 2}, {0, 0} };
struct key { const char *name; const struct choice *choices; int index; };
static const struct key effect_keys[] = {
    {"grain_roughness", levels, FX_GRAIN_ROUGHNESS}, {"grain_size", sizes, FX_GRAIN_SIZE},
    {"halation_strength", strengths, FX_HALATION_STRENGTH}, {"halation_color", colors, FX_HALATION_COLOR},
    {"color_chrome_effect", levels, FX_CHROME_EFFECT}, {"color_chrome_fx_blue", levels, FX_CHROME_BLUE},
    {"halation_size", spreads, FX_HALATION_SIZE}, {"light_leaks", leak_levels, FX_LEAKS},
    {"light_leaks_color", leak_colors, FX_LEAKS_COLOR}, {"light_leaks_expired", leak_expired, FX_LEAKS_EXPIRED},
    {"film_borders", leak_expired, FX_BORDERS}, {"film_borders_style", border_styles, FX_BORDERS_STYLE},
    {"date_stamp", leak_expired, FX_STAMP}, {"date_stamp_style", stamp_styles, FX_STAMP_STYLE},
    {"date_stamp_format", stamp_formats, FX_STAMP_FORMAT}, {"date_stamp_corner", stamp_corners, FX_STAMP_CORNER},
    {"negative", leak_expired, FX_NEGATIVE},            /* M58 NEGATIVE, FujiMod's schema: off, on */
    {"tone_effects", vignette_texts, FX_VIGNETTE},
    {"smooth_skin", skin_levels, FX_SMOOTH_SKIN}, {0, 0, 0}             /* M82 */
};

static char text[TEXT_BYTES] __attribute__((aligned(32)));
static jsmntok_t tokens[TOKENS];

/* M64 MONOCHROMATIC COLOR: FujiMod's monochromatic_color, "WC +2 MG -1" as Fuji and recipe sites write it, "" for
 * none (recipe-file.schema.json, 40 characters at most). The grammar is that of Taylor Chapman's tone_text.c,
 * restricted to WC and MG: words and signed one-digit numbers, separated by anything else; case is ignored; the words
 * "monochromatic", "color", "toning" and the like are ignored; WC or MG takes the number after it. Any other word,
 * a number without WC or MG before it, or two digits refuses the text; nothing is guessed. Stored as CLARITY: 0, 1-9
 * for +1..+9, 10-18 for -1..-9. */
static int mono_alnum(char c)
{
    return (unsigned int)((c | 32) - 'a') < 26u || (unsigned int)(c - '0') < 10u;
}
static int mono_word(int start, int length, const char *word)
{
    int k;
    for (k = 0; k < length && word[k] && (text[start + k] | 32) == word[k]; ++k)
        ;
    return k == length && !word[k];
}
static int mono_text(const jsmntok_t *value, unsigned char *wc, unsigned char *mg)
{
    static const char *const ignored[] = {"highlight", "split", "toning", "monochromatic", "color", "colour", "tone",
                                          "effects", 0};
    int i, key = 0, steps[2] = {0, 0};
    if (value->type != JSMN_STRING || value->end - value->start > 40)
        return 0;
    for (i = value->start; i < value->end;) {
        int sign = 0, word, length, k, skip = 0;
        if (!mono_alnum(text[i]) && text[i] != '+' && text[i] != '-') {
            ++i;
            continue;
        }
        if (text[i] == '+' || text[i] == '-')
            sign = text[i++] == '-' ? -1 : 1;
        for (word = i; i < value->end && mono_alnum(text[i]); ++i)
            ;
        length = i - word;
        if (sign || (length && (unsigned int)(text[word] - '0') < 10u)) {
            if (length != 1 || (unsigned int)(text[word] - '0') >= 10u || !key)
                return 0;
            steps[key - 1] = sign < 0 ? '0' - text[word] : text[word] - '0';
            key = 0;
        } else if (mono_word(word, length, "wc")) {
            key = 1;
        } else if (mono_word(word, length, "mg")) {
            key = 2;
        } else {
            for (k = 0; ignored[k]; ++k)
                skip |= mono_word(word, length, ignored[k]);
            if (!skip)
                return 0;
        }
    }
    *wc = (unsigned char)(steps[0] >= 0 ? steps[0] : 9 - steps[0]);
    *mg = (unsigned char)(steps[1] >= 0 ? steps[1] : 9 - steps[1]);
    return 1;
}
static char assigned[SLOTS][NAME_BYTES];
static char path[48];
static int handle, slot, read_length, card, cards_published;
/* FujiMod hide-films, card films only (local emulator study). SETTINGS.JSN {"films": {"hidden": [IDs]}} is FujiMod's
 * saved set of stable film IDs; this body applies card IDs 200..215 (their picker rows are not published) and ignores
 * built-in IDs 0..23. A hidden film still loads, so recipes and stock's fallback behave as before, and the film the
 * camera is set to keeps its row, as FujiMod's hide-films does. */
static unsigned int hidden_cards;
/* M29: built-in films too. IDs 0..23 are the film values of the base picker rows (stock and added). The base rows of
 * every picker table are copied once before the first publish and rebuilt from that copy on every publish, so a reload
 * with another set restores them exactly. No default set: an absent "films" key hides nothing (FujiMod's own default
 * hides MONOCHROME, ACROS and SEPIA; this study keeps every row unless asked). */
#define BUILTIN_IDS 24
#define BASE_ROWS_MAX 40
static unsigned int hidden_builtin;
static int pristine_ready;
static unsigned int visible_rows[CARD_TABLES];
static unsigned int pristine_children[CARD_TABLES][BASE_ROWS_MAX * 2];
static unsigned int pristine_records[CARD_TABLES][BASE_ROWS_MAX * RECORD_WORDS];
static int read_int(const jsmntok_t *token, int *out);
static void (*finished)(void);
static int films_ready;

static int lower(int c) { return c >= 'A' && c <= 'Z' ? c + 32 : c == '-' ? ' ' : c; }

/* Case and hyphen insensitive, as Jake's recipes_equal. */
static int same(const jsmntok_t *token, const char *name)
{
    int i;
    for (i = token->start; i < token->end && *name; ++i, ++name)
        if (lower(text[i]) != lower(*name))
            return 0;
    return i == token->end && !*name;
}

/* Keys and schema enums are exact, as in Jake's generated parsers. */
static int exact(const jsmntok_t *token, const char *name)
{
    int i;
    for (i = token->start; i < token->end && *name; ++i, ++name)
        if (text[i] != *name)
            return 0;
    return i == token->end && !*name;
}

static int find_exact(const jsmntok_t *token, const struct choice *choices)
{
    for (; choices->name; ++choices)
        if (exact(token, choices->name))
            return choices->value;
    return -1;
}

/* M83 (B-26, X100T_M83_PARTIAL_RECIPES.md): tone_effects is FujiMod's list of tone effects, "vignette weak, rolloff
 * strong, ...", items separated by commas (recipe-file.schema.json; empty means every tone effect is off). VIGNETTE's
 * item applies; any other item names a tone effect this body does not have, which makes the recipe partial. Returns
 * VIGNETTE's value (0 when no item names it), or -1 for a malformed list (an empty item, or VIGNETTE named twice). */
static int tone_list(const jsmntok_t *token, int *other)
{
    int position = token->start, vignette = -1;
    *other = 0;
    if (token->start == token->end)
        return 0;
    while (position <= token->end) {
        jsmntok_t item = *token;
        int choice;
        while (position < token->end && text[position] == ' ')
            ++position;
        item.start = position;
        while (position < token->end && text[position] != ',')
            ++position;
        item.end = position;
        while (item.end > item.start && text[item.end - 1] == ' ')
            --item.end;
        if (item.end == item.start)
            return -1;
        choice = find_exact(&item, vignette_texts);
        if (choice > 0) {
            if (vignette >= 0)
                return -1;
            vignette = choice;
        } else {
            *other = 1;
        }
        ++position;                                 /* past the comma, or past the end */
    }
    return vignette < 0 ? 0 : vignette;
}

static int find(const jsmntok_t *token, const struct choice *choices)
{
    for (; choices->name; ++choices)
        if (same(token, choices->name))
            return choices->value;
    return -1;
}

/* The token after a value, skipping everything inside it. */
static int after(int index, int count)
{
    int end = tokens[index].end;
    ++index;
    while (index < count && tokens[index].start < end)
        ++index;
    return index;
}

/* jsmn accepts missing and doubled separators. Between tokens the text must be white space and exactly what JSON puts there. */
static int outer_start(int index) { return tokens[index].start - (tokens[index].type == JSMN_STRING); }
static int outer_end(int index) { return tokens[index].end + (tokens[index].type == JSMN_STRING); }

static int gap(int from, int to, char separator)
{
    int seen = !separator;
    for (; from < to; ++from) {
        if (separator && !seen && text[from] == separator)
            seen = 1;
        else if ((unsigned char)text[from] > 32)
            return 0;
    }
    return seen;
}

static int separators_valid(int count)
{
    int index;
    for (index = 0; index < count; ++index) {
        int object = tokens[index].type == JSMN_OBJECT, end = tokens[index].end, child = index + 1, position = tokens[index].start + 1, first = 1;
        if (!object && tokens[index].type != JSMN_ARRAY)
            continue;
        while (child < count && tokens[child].start < end) {
            if (!gap(position, outer_start(child), first ? 0 : ','))
                return 0;
            first = 0;
            if (object) {
                int value = child + 1;
                if (tokens[child].type != JSMN_STRING || value >= count || tokens[value].start >= end || !gap(outer_end(child), outer_start(value), ':'))
                    return 0;
                child = value;
            }
            position = outer_end(child);
            child = after(child, count);
        }
        if (!gap(position, end - 1, 0))
            return 0;
    }
    return 1;
}

static int parse(void)
{
    jsmn_parser parser;
    int count, i;
    jsmn_init(&parser);
    count = jsmn_parse(&parser, text, (unsigned int)read_length, tokens, TOKENS);
    /* jsmn stops at the end of the input, not of the value: nothing may follow the document. */
    if (count > 0)
        for (i = tokens[0].end; i < read_length; ++i)
            if ((unsigned char)text[i] > ' ')
                return -1;
    return count > 0 && !separators_valid(count) ? -1 : count;
}

/* A plain 8.3 name: a card file must not reach outside its folder. */
static int file_name_valid(const jsmntok_t *file)
{
    int i, length = file->end - file->start;
    if (file->type != JSMN_STRING || length < 1 || length >= NAME_BYTES)
        return 0;
    for (i = file->start; i < file->end; ++i) {
        char c = text[i];
        if (!((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_' || c == '-' || c == '.'))
            return 0;
    }
    return 1;
}

#ifdef X100T_SLOT_NAMES
/* M87 CUSTOM SETTING NAMES (X100T_M87_CUSTOM_PROFILE_NAMES.md): SETTINGS.JSN's "custom_names" member, {"c3": "STREET"}, beside
 * "recipes". 1-15 characters the stock keyboard offers, no space at either end; anything else leaves that slot without
 * a name. Slots keep their C1-C7 identity everywhere; a name is only shown after it. */
static char slot_names[SLOTS][SLOT_NAME_BYTES];
static int rename_character(char c);

static int slot_name_valid(const char *name, unsigned int n)
{
    unsigned int i;
    if (!n || n >= SLOT_NAME_BYTES || name[0] == ' ' || name[n - 1] == ' ')
        return 0;
    for (i = 0; i < n; ++i)
        if (!rename_character(name[i]))
            return 0;
    return 1;
}

static void slot_name_parse(const jsmntok_t *key, const jsmntok_t *value)
{
    int number = key->end - key->start == 2 && text[key->start] == 'c' ? text[key->start + 1] - '1' : -1;
    unsigned int i, n = (unsigned int)(value->end - value->start);
    if (number < 0 || number >= SLOTS || value->type != JSMN_STRING || !slot_name_valid(&text[value->start], n))
        return;
    for (i = 0; i < SLOT_NAME_BYTES; ++i)
        slot_names[number][i] = i < n ? text[value->start + (int)i] : 0;
}

const char *x100t_slot_name(int slot)
{
    return slot >= 0 && slot < SLOTS && slot_names[slot][0] ? slot_names[slot] : 0;
}
#endif

static void parse_assignments(void)
{
    int count = parse(), index = 1, i;
    if (count < 1 || tokens[0].type != JSMN_OBJECT)
        return;
    while (index + 1 < count) {
        int value = index + 1;
        if (exact(&tokens[index], "recipes") && tokens[value].type == JSMN_OBJECT) {
            int inner = value + 1, end = after(value, count);
            while (inner + 1 < end) {
                const jsmntok_t *name = &tokens[inner], *file = &tokens[inner + 1];
                int number = name->end - name->start == 2 && text[name->start] == 'c' ? text[name->start + 1] - '1' : -1;
                if (number >= 0 && number < SLOTS && file_name_valid(file)) {
                    for (i = 0; i < file->end - file->start; ++i)
                        assigned[number][i] = text[file->start + i];
                    assigned[number][i] = 0;
                    ++x100t_fx_recipe_status[RECIPE_ASSIGNED];
                }
                inner = after(inner + 1, count);
            }
#ifdef X100T_SLOT_NAMES
        } else if (exact(&tokens[index], "custom_names") && tokens[value].type == JSMN_OBJECT) {
            int inner = value + 1, end = after(value, count);
            while (inner + 1 < end) {
                slot_name_parse(&tokens[inner], &tokens[inner + 1]);
                inner = after(inner + 1, count);
            }
#endif
        } else if (exact(&tokens[index], "films") && tokens[value].type == JSMN_OBJECT) {
            int member_at = value + 1, members_end = after(value, count);
            while (member_at + 1 < members_end) {
                int list = member_at + 1;
                if (exact(&tokens[member_at], "hidden") && tokens[list].type == JSMN_ARRAY) {
                    int element = list + 1, end = after(list, count), id;
                    while (element < end) {
                        if (read_int(&tokens[element], &id) && id >= 200 && id < 200 + FILM_CARDS)
                            hidden_cards |= 1u << (id - 200);
                        else if (read_int(&tokens[element], &id) && id >= 0 && id < BUILTIN_IDS)
                            hidden_builtin |= 1u << id;
                        element = after(element, count);
                    }
                }
                member_at = after(list, count);
            }
        }
        index = after(value, count);
    }
}

static int read_int(const jsmntok_t *token, int *out)
{
    int i = token->start, negative = 0, value = 0;
    if (token->type != JSMN_PRIMITIVE)
        return 0;
    if (text[i] == '-') {
        negative = 1;
        ++i;
    }
    /* JSON has no leading zeros. */
    if (i >= token->end || (text[i] == '0' && i + 1 < token->end))
        return 0;
    for (; i < token->end; ++i) {
        if (text[i] < '0' || text[i] > '9' || value > 1000000)
            return 0;
        value = value * 10 + text[i] - '0';
    }
    *out = negative ? -value : value;
    return 1;
}

/* An exact-length integer array within limits, stored as 1 or 2 byte elements. */
static int read_array(int index, void *target, int count, int width, int low, int high)
{
    int i, next = index + 1, value;
    if (tokens[index].type != JSMN_ARRAY || tokens[index].size != count)
        return 0;
    for (i = 0; i < count; ++i, ++next) {
        if (!read_int(&tokens[next], &value) || value < low || value > high)
            return 0;
        if (width == 1)
            ((unsigned char *)target)[i] = (unsigned char)value;
        else
            ((unsigned short *)target)[i] = (unsigned short)value;
    }
    return 1;
}

/* The value of a key inside an object, or -1. */
static int member(int object, int count, const char *name)
{
    int index = object + 1, end;
    if (object < 0 || tokens[object].type != JSMN_OBJECT)
        return -1;
    end = after(object, count);
    while (index + 1 < end) {
        if (exact(&tokens[index], name))
            return index + 1;
        index = after(index + 1, count);
    }
    return -1;
}

static int token_equal(const jsmntok_t *a, const jsmntok_t *b)
{
    int i, length = a->end - a->start;
    if (length != b->end - b->start)
        return 0;
    for (i = 0; i < length; ++i)
        if (text[a->start + i] != text[b->start + i])
            return 0;
    return 1;
}

/* Keys are strings, and none repeats: Jake's generated parsers refuse both. */
static int keys_valid(int object, int count)
{
    int index = object + 1, end = after(object, count), previous;
    while (index < end) {
        if (index + 1 >= end || tokens[index].type != JSMN_STRING)
            return 0;
        for (previous = object + 1; previous < index; previous = after(previous + 1, count))
            if (token_equal(&tokens[previous], &tokens[index]))
                return 0;
        index = after(index + 1, count);
    }
    return 1;
}

static int listed(const jsmntok_t *key, const char *const *names)
{
    for (; *names; ++names)
        if (exact(key, *names))
            return 1;
    return 0;
}

/* Every key is one of these. */
static int keys_allowed(int object, int count, const char *const *names)
{
    int index = object + 1, end = after(object, count);
    if (!keys_valid(object, count))
        return 0;
    for (; index < end; index = after(index + 1, count))
        if (!listed(&tokens[index], names))
            return 0;
    return 1;
}

static int string_within(int value, int limit)
{
    return tokens[value].type == JSMN_STRING && tokens[value].end - tokens[value].start <= limit;
}

static void write_label(unsigned short *target, int token, int limit)
{
    int i = 0, position;
    if (token >= 0 && tokens[token].type == JSMN_STRING)
        for (position = tokens[token].start; position < tokens[token].end && i < limit; ++position)
            if (text[position] >= 32 && text[position] < 127)
                target[i++] = (unsigned short)(0xe100 + text[position]);
    target[i] = 0;
}

static void publish_rows(int index)
{
    unsigned int t, w;
    for (t = 0; t < x100t_fx_card_plan.tables; ++t) {
        const struct card_table *table = &x100t_fx_card_plan.table[t];
        unsigned int at = visible_rows[t] + (unsigned int)cards_published;
        table->children[at * 2] = (unsigned int)(CARD_FIRST_VALUE + index);
        table->children[at * 2 + 1] = 0;
        table->children[at * 2 + 2] = MENU_END;
        table->children[at * 2 + 3] = 0;
        for (w = 0; w < RECORD_WORDS; ++w) {
            table->records[at * RECORD_WORDS + w] = table->rows[index * RECORD_WORDS + w];
            table->records[(at + 1) * RECORD_WORDS + w] = 0xffffffffu;
        }
    }
    ++cards_published;
}

/* Native settings. Inputs are the third column of stock's code table, and stock's map gives the stored code.
 * X100T's tables are read from its firmware (reports/setting_tables.py). Values outside the range are refused,
 * never rounded, as in Jake's format.c. */
#define MAP_SETTING_CODE 0x8a1600u
#define SETTING_CODE_EXISTS 0x8b5304u
#define SETTING_AVAILABLE 0x8a1b9cu
#define SETTING_MENU_STATE 0x10857a0u
#define MENU_ROW_DISABLED 2
/* As stock's profile copy: raw writes, then one flush, not its one-setting setter, which rereads and rewrites the whole
 * settings body through the backup store for each key. A raw write lives only in RAM until the flush: the next setter
 * would reload the body over it. */
#define PROFILE_WRITE 0x8a9bb8u
#define PROFILE_FLUSH 0x8a2c7cu
#define PROFILE_CURRENT 0x914878u
#define APPLY_CURRENT_SETTINGS 0x107de90u
#define READ_PROFILE_VALUE 0x8a35b8u
#define RECORD_MODE_WORD 0xca2704u
#define MAP_ROW_COLUMN 0
#define MAP_CODE_COLUMN 1
#define MAP_INPUT_COLUMN 3
/* Stock's ISO: one generic code table on ISO_SETTING, and a per-mode profile key chosen by stock's save routine. The
 * availability table is asked about ISO_AVAILABLE_SETTING, by table row. */
#define ISO_SETTING 0x1ce
#define ISO_AVAILABLE_SETTING 0x1d5
#define ISO_SAVE 0x91530cu
#define ISO_LIVE_WORD 0xca2788u
#define WB_SETTING 0x16c
#define FILM_SETTING 0x193
#define FILM_SET_SETTING 0x2f
#define WB_TUNING_SETTING 0x1a8
#define WB_TUNING_RED_SETTING 0x1a9
#define WB_TUNING_BLUE_SETTING 0x1aa
#define WB_KELVIN_INPUT 10
#define ACROS_FIRST 20
#define ACROS_LAST 23
#define NO_INPUT (-100)
static const unsigned char color_inputs[5] = {4, 5, 0, 3, 2};
struct native_key { const char *name; unsigned short setting; };
/* Shift settings depend on the white balance, so they have none here. */
static const struct native_key native_keys[FX_STOCK_COUNT] = {
    {"iso", ISO_SETTING}, {"dynamic_range", 0x199}, {"white_balance", WB_SETTING}, {"wb_kelvin", 0x16d}, {"white_balance_red", 0}, {"white_balance_blue", 0},
    {"highlight", 0x1a6}, {"shadow", 0x1a7}, {"color", 0x1a4}, {"sharpness", 0x1a5}, {"high_iso_nr", 0x16e}
};
static const struct choice dynamic_ranges[] = { {"DR100", 1}, {"DR200", 2}, {"DR400", 3}, {"DR-Auto", 0}, {0, 0} };
/* Newer automatic modes and a third custom slot have no input here, so they are refused. */
static const struct choice white_balances[] = {
    {"Auto", 0}, {"Daylight", 1}, {"Shade", 2}, {"Fluorescent 1", 3}, {"Fluorescent 2", 4}, {"Fluorescent 3", 5},
    {"Incandescent", 6}, {"Underwater", 7}, {"Custom 1", 8}, {"Custom 2", 9}, {"Kelvin", WB_KELVIN_INPUT}, {0, 0}
};
static const unsigned short kelvins[31] = {2500, 2550, 2650, 2700, 2800, 2850, 2950, 3000, 3100, 3200, 3300, 3400, 3600, 3700, 3800, 4000,
    4200, 4300, 4500, 4800, 5000, 5300, 5600, 5900, 6300, 6700, 7100, 7700, 8300, 9100, 10000};
/* X100T keeps each white balance's red and blue next to each other; X70 keeps them 11 apart. */
static const unsigned short wb_red_settings[11] = {0x1ab, 0x1b1, 0x1b3, 0x1b5, 0x1b7, 0x1b9, 0x1bb, 0x1bd, 0x1ad, 0, 0x1af};

/* The values stock's ISO menu offers here, with their input column. Others in the schema have no row or no menu entry. */
struct iso_value { unsigned short number; unsigned char input; };
static const struct iso_value iso_values[] = {
    {100, 8}, {200, 10}, {250, 11}, {320, 12}, {400, 13}, {500, 14}, {640, 15}, {800, 16}, {1000, 17}, {1250, 18}, {1600, 19}, {2000, 20},
    {2500, 21}, {3200, 22}, {4000, 23}, {5000, 24}, {6400, 25}, {12800, 27}, {25600, 28}, {51200, 29}, {0, 0}
};

/* ISO AUTO CONTROL: the values stock's three popups offer, with their input column. */
static const struct iso_value auto_bases[] = {
    {200, 10}, {250, 11}, {320, 12}, {400, 13}, {500, 14}, {640, 15}, {800, 16}, {1000, 17}, {1250, 18}, {1600, 19}, {2000, 20}, {2500, 21},
    {3200, 22}, {4000, 23}, {5000, 24}, {6400, 25}, {0, 0}
};
static const struct iso_value auto_maximums[] = { {400, 1}, {800, 2}, {1600, 3}, {3200, 4}, {6400, 5}, {0, 0} };
static const struct iso_value auto_shutters[] = { {4, 0}, {8, 1}, {15, 2}, {30, 3}, {40, 4}, {60, 5}, {80, 6}, {100, 7}, {125, 8}, {0, 0} };
static const char *const auto_fields[3] = { "base", "maximum", "min_shutter_denominator" };

static int listed_value(const struct iso_value *row, int number)
{
    for (; row->number; ++row)
        if (row->number == number)
            return row->input;
    return -1;
}

static int native_input(int key, const jsmntok_t *token)
{
    int value, i;
    if (key == FX_STOCK_DR || key == FX_STOCK_WB) {
        int input = token->type == JSMN_STRING ? find_exact(token, key == FX_STOCK_DR ? dynamic_ranges : white_balances) : -1;
        return input < 0 ? NO_INPUT : input;
    }
    if (!read_int(token, &value))
        return NO_INPUT;
    if (key == FX_STOCK_ISO) {
        const struct iso_value *row = iso_values;
        for (; row->number; ++row)
            if (row->number == value)
                return row->input;
        return NO_INPUT;
    }
    if (key == FX_STOCK_KELVIN) {
        for (i = 0; i < 31; ++i)
            if (kelvins[i] == value)
                return i;
        return NO_INPUT;
    }
    if (key == FX_STOCK_RED || key == FX_STOCK_BLUE)
        return value >= -9 && value <= 9 ? value : NO_INPUT;
    if (value < -2 || value > 2)
        return NO_INPUT;
    if (key == FX_STOCK_COLOR)
        return color_inputs[value + 2];
    return value + 2;
}

/* M72: HIGHLIGHT and SHADOW are numbers in the schema, -2 to +2 in half steps. 1.0 is the integer 1; 1.5 is a half step
 * (X100T_M72_TONE_RECIPE_COMPATIBILITY.md), stored as its lower integer neighbor's stock input and the mod's half value
 * (1-4 for -1.5, -0.5, +0.5, +1.5; 0 for an integer). Any other fraction, an exponent or a value out of range refuses the
 * file: nothing is rounded or substituted. */
static int tone_input(const jsmntok_t *token, unsigned char *half)
{
    jsmntok_t whole = *token;
    int i, value, twice, odd = 0;
    for (i = token->start; i < token->end; ++i)
        if (text[i] == '.') {
            whole.end = i;
            if (i + 1 == token->end)
                return NO_INPUT;
            if (text[i + 1] == '5')
                odd = 1;
            else if (text[i + 1] != '0')
                return NO_INPUT;
            for (i += 2; i < token->end; ++i)
                if (text[i] != '0')
                    return NO_INPUT;
        }
    if (!read_int(&whole, &value) || value < -2 || value > 2)
        return NO_INPUT;
    twice = 2 * value + (odd ? (text[token->start] == '-' ? -1 : 1) : 0);
    if (twice < -4 || twice > 4)
        return NO_INPUT;
    if (!odd) {
        *half = 0;
        return 2 - value;
    }
    *half = (unsigned char)((twice + 5) / 2);
    return 2 - (twice - 1) / 2;
}


/* stock_choices, as Jake's schema: named extensions that mods register on a stock setting. No extension owner
 * exists on this body, so every entry is an uninstalled extension. As on Jake's X70, its name is kept and
 * nothing is applied. No entry is ever turned into a setting ID, a key or an address. Entries naming a
 * dedicated recipe field contradict that field and refuse the file. film_simulation is also Jake's film
 * preference extension, which travels beside the stock film field, so it is allowed. */
#define STOCK_CHOICE_LIMIT 6
static const char *const stock_choice_keys[] = { "values", 0 };
static const char *const stock_choice_fields[] = { "setting", "value", "stock", 0 };
static const char *const dedicated_fields[] = { "iso", "dynamic_range", "white_balance", "wb_kelvin", "white_balance_red", "white_balance_blue",
    "highlight", "shadow", "color", "sharpness", "high_iso_nr", "exposure_compensation_thirds", "auto_iso1", "auto_iso2", "auto_iso3",
    "grain_roughness", "grain_size", "color_chrome_effect", "color_chrome_fx_blue", "clarity", "d_range_priority", "stock_choices", "monochromatic_color", 0 };

/* Entries in a valid stock_choices object, or -1. */
static int stock_choices_entries(int object, int count)
{
    int values, item, end, entries = 0, previous[STOCK_CHOICE_LIMIT], i;
    if (object < 0 || tokens[object].type != JSMN_OBJECT || !keys_allowed(object, count, stock_choice_keys))
        return -1;
    values = member(object, count, "values");
    if (values < 0)
        return 0;
    if (tokens[values].type != JSMN_ARRAY || tokens[values].size > STOCK_CHOICE_LIMIT)
        return -1;
    end = after(values, count);
    for (item = values + 1; item < end; item = after(item, count)) {
        int setting, value, stock, number;
        if (tokens[item].type != JSMN_OBJECT || !keys_allowed(item, count, stock_choice_fields))
            return -1;
        setting = member(item, count, "setting");
        value = member(item, count, "value");
        stock = member(item, count, "stock");
        if (setting < 0 || !string_within(setting, 63) || tokens[setting].end == tokens[setting].start)
            return -1;
        if (value >= 0 && !string_within(value, 63))
            return -1;
        if (stock >= 0 && (!read_int(&tokens[stock], &number) || number < 0 || number > 65535))
            return -1;
        if (listed(&tokens[setting], dedicated_fields))
            return -1;
        for (i = 0; i < entries; ++i)
            if (token_equal(&tokens[previous[i]], &tokens[setting]))
                return -1;
        previous[entries++] = setting;
    }
    return entries;
}
struct text_key { const char *name; int limit; };
static const struct text_key recipe_texts[] = { {"name", 63}, {"author", 127}, {"description", 511}, {"source_url", 255}, {"source_attribution", 127}, {0, 0} };

/* Jake's film_identity_lookup for card films: a loaded card film is named by its file name, letter case aside.
 * Only films that loaded count, so a recipe naming one that is missing or failed is refused like any unknown film. */
static int loaded_card(const jsmntok_t *token)
{
    int index, i, length = token->end - token->start;
    for (index = 0; index < FILM_CARDS; ++index) {
        const char *name = fx_card_file(index);
        if (!name || !(x100t_film_card_valid >> index & 1))
            continue;
        for (i = 0; i < length && name[i]; ++i) {
            int a = text[token->start + i], b = name[i];
            if (a >= 'a' && a <= 'z')
                a -= 32;
            if (b >= 'a' && b <= 'z')
                b -= 32;
            if (a != b)
                break;
        }
        if (i == length && !name[i])
            return CARD_FIRST_VALUE + index;
    }
    return -1;
}

/* One layer of a recipe: the file, or its overrides.exr2. A key the override replaces is never read here, so a
 * value this body cannot express can carry a supported one for it, as in Jake's resolver. */
static int recipe_layer(struct fx_recipe *candidate, int object, int replacing, int count, int *film)
{
    int index = object + 1, end = after(object, count), i;
    if (!keys_valid(object, count))
        return 0;
    for (; index < end; index = after(index + 1, count)) {
        const jsmntok_t *key = &tokens[index], *value = &tokens[index + 1];
        const struct key *known = effect_keys;
        const struct text_key *label = recipe_texts;
        int found = 0, number, skip = 0, other = replacing + 1, other_end = replacing < 0 ? 0 : after(replacing, count);
        for (; replacing >= 0 && other + 1 < other_end; other = after(other + 1, count))
            skip |= token_equal(&tokens[other], key);
        if (skip)
            continue;
        if (exact(key, "overrides")) {
            /* Only the root has them, and each processor's are an object. */
            int inner, inner_end = after(index + 1, count);
            if (value->type != JSMN_OBJECT || object != 0 || !keys_valid(index + 1, count))
                return 0;
            for (inner = index + 2; inner + 1 < inner_end; inner = after(inner + 1, count))
                if (tokens[inner + 1].type != JSMN_OBJECT)
                    return 0;
            continue;
        }
        if (exact(key, "v")) {
            if (!read_int(value, &number) || number != 1)
                return 0;
            continue;
        }
        for (; label->name; ++label)
            if (exact(key, label->name)) {
                if (!string_within(index + 1, label->limit))
                    return 0;
                found = 1;
            }
        /* This body has neither control, so anything but their neutral value is unsupported, as on Jake's X70. */
        if (exact(key, "d_range_priority")) {
            if (!(value->type == JSMN_STRING && exact(value, "Off")))
                return 0;
            continue;
        }
        if (exact(key, "monochromatic_color")) {      /* M64 */
            if (!mono_text(value, &candidate->values[FX_MONO_WC], &candidate->values[FX_MONO_MG]))
                return 0;
            found = 1;
            continue;
        }
        if (exact(key, "tone_effects")) {             /* M79: VIGNETTE alone applies; M83: the list's other items are skipped */
            int other, choice;
            if (value->type != JSMN_STRING || !string_within(index + 1, 96))
                return 0;
            choice = tone_list(value, &other);
            if (choice < 0)
                return 0;
            candidate->values[FX_VIGNETTE] = (unsigned char)choice;
            if (other) {
                candidate->partial = 1;
                ++x100t_fx_recipe_status[RECIPE_SKIPPED_KEYS];
            }
            continue;
        }
        if (exact(key, "clarity")) {
            if (!read_int(value, &number) || number < -5 || number > 5)
                return 0;
            candidate->values[FX_CLARITY] = (unsigned char)(number >= 0 ? number : 5 - number);
            found = 1;
            continue;
        }
        if (exact(key, "film_simulation")) {
            *film = value->type == JSMN_STRING ? find(value, films) : -1;
            if (*film < 0 && value->type == JSMN_STRING)
                *film = loaded_card(value);
            if (*film < 0)
                return 0;
            found = 1;
        }
        for (; known->name; ++known) {
            if (exact(key, known->name)) {
                int choice = value->type == JSMN_STRING ? find_exact(value, known->choices) : -1;
                if (choice < 0)
                    return 0;
                candidate->values[known->index] = (unsigned char)choice;
                found = 1;
            }
        }
        for (i = 0; i < 3; ++i) {
            static const char *const presets[3] = { "auto_iso1", "auto_iso2", "auto_iso3" };
            if (exact(key, presets[i])) {
                int inner, inner_end = after(index + 1, count), field;
                if (value->type != JSMN_OBJECT || !keys_valid(index + 1, count))
                    return 0;
                for (inner = index + 2; inner + 1 < inner_end; inner = after(inner + 1, count)) {
                    int input = -1;
                    for (field = 0; field < 3 && !exact(&tokens[inner], auto_fields[field]); ++field)
                        ;
                    if (field == 3 || !read_int(&tokens[inner + 1], &number))
                        return 0;
                    input = listed_value(field == 0 ? auto_bases : field == 1 ? auto_maximums : auto_shutters, number);
                    if (input < 0)
                        return 0;
                    candidate->auto_inputs[i * 3 + field] = (signed char)input;
                    candidate->auto_mask |= (unsigned short)(1u << (i * 3 + field));
                }
                found = 1;
            }
        }
        for (i = 0; i < FX_STOCK_COUNT; ++i) {
            if (exact(key, native_keys[i].name)) {
                int input;
                /* Negative ISO selects AUTO1 to AUTO3. */
                if (i == FX_STOCK_ISO && read_int(value, &number) && number >= -3 && number <= -1) {
                    candidate->auto_preset = (unsigned char)-number;
                    candidate->stock_mask |= 1u << i;
                    found = 1;
                    continue;
                }
                if (i == FX_STOCK_HIGHLIGHT || i == FX_STOCK_SHADOW)
                    input = tone_input(value, &candidate->values[i == FX_STOCK_HIGHLIGHT ? FX_TONE_HL : FX_TONE_SH]);
                else
                    input = native_input(i, value);
                if (input == NO_INPUT)
                    return 0;
                candidate->inputs[i] = (signed char)input;
                candidate->stock_mask |= 1u << i;
                found = 1;
            }
        }
        /* Unsupported here: stock derives compensation from the physical dial's key flags and re-applies it from them
         * (X100T_EXPOSURE_COMPENSATION_TRACE.md). A written value would fight the dial. Validated, never applied. */
        if (exact(key, "exposure_compensation_thirds")) {
            if (!read_int(value, &number) || number < -9 || number > 9)
                return 0;
            candidate->partial = 1;
            ++x100t_fx_recipe_status[RECIPE_SKIPPED_KEYS];
            continue;
        }
        if (exact(key, "stock_choices")) {
            int entries = stock_choices_entries(index + 1, count);
            if (entries < 0)
                return 0;
            candidate->retained_choices = (unsigned char)entries;
            if (entries) {
                candidate->partial = 1;
                ++x100t_fx_recipe_status[RECIPE_SKIPPED_KEYS];
            }
            continue;
        }
        if (!found)
            return 0;
    }
    return 1;
}

/* Everything is checked before the slot's recipe is published, so a refused file changes nothing. M49: the check is
 * shared with the library (parse_into), which counts on its own; *count is the parsed token count. */
static int parse_into(struct fx_recipe *recipe, int *count_out)
{
    static struct fx_recipe candidate;
    int count = parse(), i, film = -1, layer;
    unsigned char *bytes = (unsigned char *)&candidate;
    *count_out = count;
    for (i = 0; i < (int)sizeof candidate; ++i)
        bytes[i] = 0;
    if (count < 1 || tokens[0].type != JSMN_OBJECT)
        return 0;
    layer = member(member(0, count, "overrides"), count, "exr2");
    if (!recipe_layer(&candidate, 0, layer, count, &film) || (layer >= 0 && !recipe_layer(&candidate, layer, -1, count, &film)))
        return 0;
    /* A recipe naming a card film needs that film to have loaded. */
    if (film >= CARD_FIRST_VALUE && !(x100t_film_card_valid >> (film - CARD_FIRST_VALUE) & 1))
        return 0;
    candidate.has_film = film >= 0;
    candidate.film = film < 0 ? 0 : (unsigned char)film;
    candidate.valid = 1;
    *recipe = candidate;
    return 1;
}

static void parse_recipe(struct fx_recipe *recipe)
{
    int count;
    if (parse_into(recipe, &count))
        ++x100t_fx_recipe_status[RECIPE_LOADED];
    else
        ++x100t_fx_recipe_status[RECIPE_REFUSED];
}

/* Rules stock's availability table does not hold. Its menus gray a row through a separate routine: dynamic range by
 * ISO, Color on black and white films. Stock has no idea the adapter's ACROS films are black and white, so Color is
 * held back here as it is on stock's. A shift and Kelvin have no row of their own. */
static void profile_write(int id, int code)
{
    ((int (*)(int, int, int, int))PROFILE_WRITE)(id, code, 0, ((int (*)(void))PROFILE_CURRENT)());
}

void fx_recipe_flush(void)
{
    ((void (*)(void))PROFILE_FLUSH)();
}

static int stock_also_allows(int key, int id, int input, int film)
{
    int (*map)(int, int, int, int) = (int (*)(int, int, int, int))MAP_SETTING_CODE;
    if (key == FX_STOCK_RED || key == FX_STOCK_BLUE || key == FX_STOCK_KELVIN)
        return 1;
    if (key == FX_STOCK_COLOR && film >= ACROS_FIRST && film <= ACROS_LAST)
        return 0;
    return ((int (*)(int, unsigned int))SETTING_MENU_STATE)(id, (unsigned int)map(id, input, MAP_INPUT_COLUMN, MAP_ROW_COLUMN)) != MENU_ROW_DISABLED;
}


/* Everything a recall writes, as it was after stock's copy, so a refused recipe can leave exactly the stock slot. */
#define ISO_KEY_TABLE 0xabcdbcu
#define MODE_OVERRIDE 0x9148c0u
#define ISO_READ_ROW 0x915294u
#define AUTO_ROW_FIRST 28
#define SAVED_MAX 48
/* Fault simulation for X100T_RECIPE_TRANSACTION_QUALIFICATION.md: a build with FX_FAIL_STAGE=n refuses at stage n.
 * Normal builds define nothing and these compile to nothing. */
#ifdef FX_FAIL_STAGE
#define FAIL_AT(n) do { if (FX_FAIL_STAGE == (n)) goto refused; } while (0)
#else
#define FAIL_AT(n) do { } while (0)
#endif
struct saved_value { unsigned short id; unsigned char code; };
static struct saved_value saved[SAVED_MAX];
static int saved_count;
enum { RESULT_RECALLS, RESULT_REQUESTED, RESULT_ACCEPTED, RESULT_PARTIAL, RESULT_COMPLETE, RESULT_ROLLED_BACK, RESULT_AUTO_REQUESTED, RESULT_AUTO_ACCEPTED };
extern volatile unsigned int x100t_fx_recipe_result[8];
/* Base, maximum and minimum shutter: stock's per-mode key tables and their code tables. */
static const unsigned int preset_keys[3] = { 0xabc644u, 0xabc05cu, 0xabcba0u };
static const unsigned short preset_settings[3] = { 0x1d7, 0x1e4, 0x1f1 };

static int overridden_mode(int mode)
{
    return ((int (*)(int))MODE_OVERRIDE)(mode);
}

static void remember(int id)
{
    int i;
    for (i = 0; i < saved_count; ++i)
        if (saved[i].id == id)
            return;
    if (saved_count < SAVED_MAX) {
        saved[saved_count].id = (unsigned short)id;
        saved[saved_count].code = (unsigned char)((int (*)(int, int, int, int))READ_PROFILE_VALUE)(id, 0, 0, FX_CURRENT_SET);
        ++saved_count;
    }
}

static void recipe_write(int id, int code)
{
    remember(id);
    profile_write(id, code);
}

static void roll_back(void)
{
    int i;
    for (i = 0; i < saved_count; ++i)
        profile_write(saved[i].id, saved[i].code);
    fx_recipe_flush();
    ((void (*)(void))APPLY_CURRENT_SETTINGS)();
}

static int allowed(int setting, int input, int mode)
{
    int (*map)(int, int, int, int) = (int (*)(int, int, int, int))MAP_SETTING_CODE;
    if (!((int (*)(int, int, int, int))SETTING_CODE_EXISTS)(setting, input, MAP_INPUT_COLUMN, MAP_CODE_COLUMN) ||
        !((int (*)(int, int, int))SETTING_AVAILABLE)(mode, setting, input))
        return 0;
    return ((int (*)(int, unsigned int))SETTING_MENU_STATE)(setting, (unsigned int)map(setting, input, MAP_INPUT_COLUMN, MAP_ROW_COLUMN)) != MENU_ROW_DISABLED;
}

/* As stock's own recall does: the value goes into the profile through the routine stock's menu uses, and its apply step
 * carries it to the live state. Stock's read of the saved row then proves it arrived, AUTO rows included. */
static int apply_iso(const struct fx_recipe *recipe, int mode)
{
    int (*map)(int, int, int, int) = (int (*)(int, int, int, int))MAP_SETTING_CODE;
    int row, input = recipe->inputs[FX_STOCK_ISO];
    if (recipe->auto_preset) {
        row = AUTO_ROW_FIRST + recipe->auto_preset - 1;
    } else {
        if (!((int (*)(int, int, int, int))SETTING_CODE_EXISTS)(ISO_SETTING, input, MAP_INPUT_COLUMN, MAP_ROW_COLUMN))
            return 0;
        row = map(ISO_SETTING, input, MAP_INPUT_COLUMN, MAP_ROW_COLUMN);
    }
    if (!((int (*)(int, int, int))SETTING_AVAILABLE)(mode, ISO_AVAILABLE_SETTING, row) ||
        ((int (*)(int, unsigned int))SETTING_MENU_STATE)(ISO_SETTING, (unsigned int)row) == MENU_ROW_DISABLED)
        return 0;
    remember((int)*(const volatile unsigned int *)(ISO_KEY_TABLE + 4u * (unsigned int)overridden_mode(mode)));
    ((void (*)(int, int))ISO_SAVE)(mode, row);
    ((void (*)(void))APPLY_CURRENT_SETTINGS)();
    if (((int (*)(int))ISO_READ_ROW)(mode) != row)
        return 0;
    return recipe->auto_preset || *(volatile int *)ISO_LIVE_WORD == input;
}

/* A recall applies the whole recipe or none of it. Every key is checked against stock's tables and rules, in the mode and
 * film stock has now and with the recipe's ISO live, since dynamic range depends on it. A key stock refuses for a conflict
 * puts back everything written and the slot stays as stock made it. Color on a black and white film is the exception:
 * stock grays it out and it has no effect, so it is skipped and counted. Returns 0 when rolled back. */
int fx_recipe_apply_stock(const struct fx_recipe *recipe)
{
    int (*map)(int, int, int, int) = (int (*)(int, int, int, int))MAP_SETTING_CODE;
    int (*exists)(int, int, int, int) = (int (*)(int, int, int, int))SETTING_CODE_EXISTS;
    int (*available)(int, int, int) = (int (*)(int, int, int))SETTING_AVAILABLE;
    int mode = *(volatile int *)RECORD_MODE_WORD, i, wb, film, ids[FX_STOCK_COUNT], codes[FX_STOCK_COUNT];
    unsigned int accepted = 0, auto_accepted = 0;
    saved_count = 0;
    ++x100t_fx_recipe_result[RESULT_RECALLS];
    x100t_fx_recipe_result[RESULT_REQUESTED] = recipe->stock_mask;
    x100t_fx_recipe_result[RESULT_AUTO_REQUESTED] = recipe->auto_mask;
    x100t_fx_recipe_result[RESULT_PARTIAL] = recipe->partial;
    x100t_fx_recipe_result[RESULT_COMPLETE] = 0;
    /* Stock's copy has run and its apply step follows, so the film lands with the rest of the slot. */
    if (recipe->has_film) {
        recipe_write(FILM_SETTING, recipe->film);
        recipe_write(FILM_SET_SETTING, recipe->film);
    }
    FAIL_AT(1);
    /* Presets first, so selecting an AUTO row applies the recipe's values. */
    for (i = 0; i < 9; ++i) {
        int field = i % 3, key;
        if (!(recipe->auto_mask >> i & 1))
            continue;
        key = (int)*(const volatile unsigned int *)(preset_keys[field] + 4u * (unsigned int)(overridden_mode(mode) * 3 + i / 3));
        if (!key || !allowed(preset_settings[field], recipe->auto_inputs[i], mode))
            goto refused;
        recipe_write(key, map(preset_settings[field], recipe->auto_inputs[i], MAP_INPUT_COLUMN, MAP_CODE_COLUMN));
        auto_accepted |= 1u << i;
        ++x100t_fx_recipe_status[RECIPE_APPLIED];
    }
    FAIL_AT(2);
    fx_recipe_flush();
    FAIL_AT(3);
    film = ((int (*)(int, int, int, int))READ_PROFILE_VALUE)(FILM_SETTING, 0, 0, FX_CURRENT_SET);
    /* The profile is full, but the live state stock's menu rules read follows only in this step, which stock runs again
     * after the copy. Without it, the rules see the slot visited before. */
    ((void (*)(void))APPLY_CURRENT_SETTINGS)();
    FAIL_AT(4);
    if (recipe->stock_mask >> FX_STOCK_ISO & 1) {
        if (!apply_iso(recipe, mode))
            goto refused;
        accepted |= 1u << FX_STOCK_ISO;
        ++x100t_fx_recipe_status[RECIPE_APPLIED];
        FAIL_AT(5);
    }
    if (recipe->stock_mask >> FX_STOCK_WB & 1)
        wb = recipe->inputs[FX_STOCK_WB];
    else
        wb = map(WB_SETTING, ((int (*)(int, int, int, int))READ_PROFILE_VALUE)(WB_SETTING, 0, 0, FX_CURRENT_SET), MAP_CODE_COLUMN, MAP_INPUT_COLUMN);
    for (i = FX_STOCK_DR; i < FX_STOCK_COUNT; ++i) {
        int shift = i == FX_STOCK_RED || i == FX_STOCK_BLUE, table, id, input = recipe->inputs[i];
        if (!(recipe->stock_mask >> i & 1))
            continue;
        id = native_keys[i].setting;
        table = id;
        if (shift) {
            id = wb >= 0 && wb <= WB_KELVIN_INPUT && wb_red_settings[wb] ? wb_red_settings[wb] + (i == FX_STOCK_BLUE) : 0;
            table = i == FX_STOCK_BLUE ? WB_TUNING_BLUE_SETTING : WB_TUNING_RED_SETTING;
        }
        if (id && exists(table, input, MAP_INPUT_COLUMN, MAP_CODE_COLUMN) && available(mode, shift ? WB_TUNING_SETTING : id, input) &&
            stock_also_allows(i, id, input, film)) {
            ids[i] = id;
            codes[i] = map(table, input, MAP_INPUT_COLUMN, MAP_CODE_COLUMN);
            accepted |= 1u << i;
        } else if (i == FX_STOCK_COLOR) {
            ++x100t_fx_recipe_status[RECIPE_UNAVAILABLE];
        } else {
            goto refused;
        }
    }
    for (i = FX_STOCK_DR; i < FX_STOCK_COUNT; ++i)
        if (accepted >> i & 1) {
            recipe_write(ids[i], codes[i]);
            ++x100t_fx_recipe_status[RECIPE_APPLIED];
            FAIL_AT(6);
        }
    FAIL_AT(7);
    fx_recipe_flush();
    x100t_fx_recipe_result[RESULT_ACCEPTED] = accepted;
    x100t_fx_recipe_result[RESULT_AUTO_ACCEPTED] = auto_accepted;
    x100t_fx_recipe_result[RESULT_COMPLETE] = accepted == recipe->stock_mask && auto_accepted == recipe->auto_mask && !recipe->partial;
    return 1;
refused:
    ++x100t_fx_recipe_status[RECIPE_UNAVAILABLE];
    roll_back();
    ++x100t_fx_recipe_result[RESULT_ROLLED_BACK];
    x100t_fx_recipe_result[RESULT_ACCEPTED] = 0;
    x100t_fx_recipe_result[RESULT_AUTO_ACCEPTED] = 0;
    return 0;
}

#define WB_SHIFT_FIRST 0x1ab

void fx_recipe_shift_capture(unsigned char *target)
{
    int i;
    for (i = 0; i < FX_SHIFT_COUNT; ++i)
        target[i] = (unsigned char)((int (*)(int, int, int, int))READ_PROFILE_VALUE)(WB_SHIFT_FIRST + i, 0, 0, FX_CURRENT_SET);
}

/* True when something changed and needs a flush. */
int fx_recipe_shift_restore(const unsigned char *source)
{
    int i, changed = 0;
    for (i = 0; i < FX_SHIFT_COUNT; ++i)
        if (((int (*)(int, int, int, int))READ_PROFILE_VALUE)(WB_SHIFT_FIRST + i, 0, 0, FX_CURRENT_SET) != source[i]) {
            profile_write(WB_SHIFT_FIRST + i, source[i]);
            changed = 1;
        }
    return changed;
}

static int film_source(int value)
{
    int i;
    if (value < 0 || tokens[value].type != JSMN_STRING)
        return -1;
    for (i = 0; x100t_film_source_names[i]; ++i)
        if (same(&tokens[value], x100t_film_source_names[i]))
            return i;
    return -1;
}

/* An absent or empty group keeps the base's values. */
static int read_group(int object, int count, const char *key, void *target, int length, int width, int low, int high)
{
    int value = member(object, count, key);
    if (value >= 0 && tokens[value].type == JSMN_ARRAY && !tokens[value].size)
        return 1;
    return value < 0 || read_array(value, target, length, width, low, high);
}

static const char *const film_keys[] = { "name", "author", "description", "icon", "base", "matrix", "chroma", "luma", "tone_curve", "overrides", 0 };
static const char *const luma_keys[] = { "bounds", "shift", "gain", 0 };
static const char *const curve_keys[] = { "combined", "red", "green", "blue", 0 };
static const char *const channel_keys[] = { "widths", "points", "table", 0 };

static int channel_valid(int curve, const char *name, int count)
{
    int channel = member(curve, count, name), table;
    if (channel < 0)
        return 1;
    if (tokens[channel].type != JSMN_OBJECT || !keys_allowed(channel, count, channel_keys))
        return 0;
    table = member(channel, count, "table");
    return table < 0 || string_within(table, 27);
}

/* One layer of a film: the file, or its overrides.exr2. A group present replaces the whole array. */
static int film_layer(struct film_recipe *film, int object, int count)
{
    int luma, curve, combined, table, value;
    static const struct text_key texts[] = { {"name", 27}, {"author", 127}, {"description", 511}, {"icon", 27}, {"base", 27}, {0, 0} };
    const struct text_key *label = texts;
    if (!keys_allowed(object, count, film_keys))
        return 0;
    for (; label->name; ++label) {
        value = member(object, count, label->name);
        if (value >= 0 && !string_within(value, label->limit))
            return 0;
    }
    value = member(object, count, "icon");
    if (value >= 0 && !exact(&tokens[value], "custom") && film_source(value) < 0)
        return 0;
    luma = member(object, count, "luma");
    curve = member(object, count, "tone_curve");
    if ((luma >= 0 && (tokens[luma].type != JSMN_OBJECT || !keys_allowed(luma, count, luma_keys))) ||
        (curve >= 0 && (tokens[curve].type != JSMN_OBJECT || !keys_allowed(curve, count, curve_keys))))
        return 0;
    if (!channel_valid(curve, "combined", count) || !channel_valid(curve, "red", count) || !channel_valid(curve, "green", count) ||
        !channel_valid(curve, "blue", count))
        return 0;
    combined = member(curve, count, "combined");
    if (!read_group(object, count, "matrix", film->matrix, 9, 2, -4096, 4095) ||
        !read_group(object, count, "chroma", film->chroma, 4, 2, -4096, 4095) ||
        !read_group(luma, count, "bounds", film->bounds, 4, 1, 0, 255) ||
        !read_group(luma, count, "shift", film->corrections, 5, 2, -1024, 2047) ||
        !read_group(luma, count, "gain", film->gains, 5, 2, 0, 1023) ||
        !read_group(combined, count, "widths", film->segments, 9, 1, 0, 8) ||
        !read_group(combined, count, "points", film->points, 28, 2, 0, 16383))
        return 0;
    table = member(combined, count, "table");
    if (table >= 0 && tokens[table].end > tokens[table].start) {
        value = film_source(table);
        if (value < 0)
            return 0;
        film->gain_source = x100t_film_sources[value].gain_source;
    }
    /* Per-channel curves are not applied here or by Jake's loader, and need a combined one. */
    if ((member(curve, count, "red") >= 0 || member(curve, count, "green") >= 0 || member(curve, count, "blue") >= 0) &&
        member(combined, count, "points") < 0)
        return 0;
    return 1;
}

static void parse_film(int index)
{
    static struct film_recipe candidate;
    const struct card_slot *plan = &x100t_fx_card_plan.slot[index];
    int count = parse(), base, overrides, layer, name, description, i, total = 0;
    unsigned int t;
    if (count < 1 || tokens[0].type != JSMN_OBJECT)
        goto refused;
    overrides = member(0, count, "overrides");
    if (overrides >= 0 && (tokens[overrides].type != JSMN_OBJECT || !keys_valid(overrides, count)))
        goto refused;
    layer = member(overrides, count, "exr2");
    if (layer >= 0 && tokens[layer].type != JSMN_OBJECT)
        goto refused;
    /* As in Jake's film_parse: start from the base, PROVIA by default. */
    base = member(layer, count, "base");
    if (base < 0)
        base = member(0, count, "base");
    i = base < 0 ? 0 : film_source(base);
    if (i < 0)
        goto refused;
    candidate = x100t_film_sources[i];
    if (!film_layer(&candidate, 0, count) || (layer >= 0 && !film_layer(&candidate, layer, count)))
        goto refused;
    /* The same checks as Jake's film_parse: segments cover the curve and bounds ascend. */
    for (i = 0; i < 9; ++i)
        total += 1 << candidate.segments[i];
    if (total != 256)
        goto refused;
    for (i = 1; i < 4; ++i)
        if (candidate.bounds[i] < candidate.bounds[i - 1])
            goto refused;
    x100t_film_card_recipes[index] = candidate;
    x100t_film_card_valid |= 1u << index;
    name = member(layer, count, "name");
    if (name < 0)
        name = member(0, count, "name");
    description = member(layer, count, "description");
    if (description < 0)
        description = member(0, count, "description");
    for (t = 0; t < CARD_TEXTS && plan->text[t]; ++t)
        write_label(plan->text[t], name, CARD_NAME_CHARS);
    for (t = 0; t < 3 && plan->lines[t]; ++t)
        write_label(plan->lines[t], t ? -1 : description, CARD_LINE_CHARS);
    x100t_fx_tile_icons[CARD_FIRST_VALUE + index] = plan->icon;
    ++x100t_fx_recipe_status[FILMS_LOADED];
    return;
refused:
    ++x100t_fx_recipe_status[FILMS_REFUSED];
}

static void make_path(const char *folder, const char *name)
{
    static const char root[] = "C:\\FUJIMOD\\";
    unsigned int i = 0, j = 0;
    while (root[i]) {
        path[i] = root[i];
        ++i;
    }
    while (folder[j])
        path[i++] = folder[j++];
    for (j = 0; name[j]; ++j)
        path[i++] = name[j];
    path[i] = 0;
    path[0] = (char)storage_current_drive_wrapper();
}

static void next_recipe(void);
static void next_film(void);

/* M49 RECIPES (X100T_M49_NATIVE_RECIPES.md, X100T_M49_RECIPE_STORAGE.md). After the C1-C7 recipes, FUJIMOD\RECIPES is
 * listed (x100t_fx_directory.c, first LIBRARY_MAX in name order) and each listed file is read and checked by the same
 * parser as a slot's recipe. A file that fails or names a card film that did not load is counted and left out. M83
 * (B-26, X100T_M83_PARTIAL_RECIPES.md): a file with keys this body does not apply (partial) is counted and listed; it
 * applies everything this body has, and RENAME and DUPLICATE keep its text whole. Each kept recipe's name, with its
 * favorite slot, goes into its position's reserved texts; the RECIPES row is listed only when one is kept. The parsed
 * records stay in this file's table (LIBRARY_MAX x 38 bytes): applying a row reads nothing from the card. */
#define LIBRARY_MAX 32
#define LIBRARY_LABEL_CHARS 27
#ifdef X100T_SLOT_NAMES
#define SLOT_LIST_CHARS 15             /* stock's C1-C7 lists put the film icon after "C1  " and 11 characters (run m87-flow-names-pass3) */
#endif
struct library_plan {
    unsigned int *children, *records, *pair_at, *record_at, pair[2], record[RECORD_WORDS], terminator[RECORD_WORDS];
    unsigned short *texts[LIBRARY_MAX][2];
    unsigned int first_text, last_text;     /* the reserved texts' IDs, for the row value (x100t_fx_settings.c) */
};
extern const struct library_plan x100t_fx_library_plan;
/* listed, loaded, refused, partial, beyond the limit, applied, apply refused, last applied (position + 1), stage,
 * entries seen, names ignored, listing status, rows published */
extern volatile unsigned int x100t_fx_library[16];
enum { LIB_LISTED, LIB_LOADED, LIB_REFUSED, LIB_PARTIAL, LIB_BEYOND, LIB_APPLIED, LIB_APPLY_REFUSED, LIB_LAST, LIB_STAGE,
       LIB_ROWS = 12 };
enum { STAGE_IDLE, STAGE_LISTING, STAGE_READING, STAGE_READY };
unsigned int fx_library_listed(void);
const char *fx_library_file(unsigned int index);
unsigned int fx_library_highest_saved(void);
/* M50 actions (X100T_M50_NATIVE_RECIPE_MANAGEMENT.md), STATE + 0x27c0, 64 words: written by the host plan, then the
 * mod's save report. */
extern volatile unsigned int x100t_fx_actions[128];
enum { ACT_SAVE_NODE, ACT_SAVE_NOTE, ACT_SAVE_PAIRS = 2, ACT_SAVES = 22, ACT_SAVE_FULL, ACT_SAVE_FAILED, ACT_SAVE_STATUS,
       ACT_SAVE_NUMBER, ACT_SAVE_PLANNED, ACT_SAVE_STAGE, ACT_SAVE_BYTES, ACT_SAVE_PAIR, ACT_SAVE_RECORD = 32,
       ACT_SAVE_OMITTED = 40,
       /* FAVORITE RECIPES: its node, the dialog's question and note texts, its text pairs, the seven slot labels, its
        * SHOOTING list pair and record, then its report */
       ACT_FAV_NODE = 41, ACT_FAV_QUESTION, ACT_FAV_NOTE, ACT_FAV_PAIRS, ACT_FAV_LABELS = 64, ACT_FAV_PAIR = 71,
       ACT_FAV_RECORD = 73, ACT_FAV_ASSIGNED = 81, ACT_FAV_REMOVED, ACT_FAV_REFUSED, ACT_FAV_FAILED, ACT_FAV_STATUS,
       ACT_FAV_STAGE, ACT_FAV_SLOT, ACT_FAV_BYTES };
void fx_directory_scan_library(void (*callback)(int status));
/* M53: DUPLICATE RECIPE (words 0-63) and DELETE RECIPE (64-127); layout with the operations at the end of this file. */
extern volatile unsigned int x100t_fx_manage[128];
/* M64: UPDATE RECIPE's words, one manage block of their own (STATE + 0x1400); layout at the end of this file. */
extern volatile unsigned int x100t_fx_update[64];
/* M67: UNSELECT RECIPE (words 0-63) and COMPARE WITH CURRENT (64-127), the same layout (STATE + 0x1800). */
extern volatile unsigned int x100t_fx_select[128];
#define MANAGE_LIST_PAIR 24
#define MANAGE_LIST_RECORD 26
#define MANAGE_LIST_CHILDREN 34
#define MANAGE_CREATIVE_PAIR 48    /* M56: CREATIVE EFFECTS' SHOOTING list pair (48, 49) and record (50-57) */
static struct fx_recipe library[LIBRARY_MAX];
static char library_files[LIBRARY_MAX][NAME_BYTES];     /* M50: each position's file, for inserting a saved recipe */
/* M67 (X100T_M67_ACTIVE_RECIPE.md): the recipe RECIPES last applied, by its file name on this card, or empty. Session
 * only: a cold boot, a card load (insert or replace), deleting that file, UNSELECT RECIPE and any C1-C7 recall clear it;
 * changing a live setting keeps it (COMPARE WITH CURRENT shows the difference). Mirrored for the host at
 * x100t_fx_select[ACTIVE_WORDS]. */
#define ACTIVE_WORDS 48
static void copy_name(char *to, const char *from);
#ifdef X100T_FAVORITE_GUARD
static char active_file[16];            /* M87: NAME_BYTES, zero to the end of the four report words */
#else
static char active_file[NAME_BYTES];    /* as every image before M87; words 3's bytes 1 and 2 are read past it */
#endif
static void active_set(const char *file)
{
    unsigned int i;
    copy_name(active_file, file);
    for (i = 0; i < 4u; ++i)
        x100t_fx_select[ACTIVE_WORDS + i] = (unsigned int)(unsigned char)active_file[i * 4] |
            (unsigned int)(unsigned char)active_file[i * 4 + 1] << 8 | (unsigned int)(unsigned char)active_file[i * 4 + 2] << 16 |
            (unsigned int)(unsigned char)(i * 4 + 3 < NAME_BYTES ? active_file[i * 4 + 3] : 0) << 24;
}
void fx_recipe_active_clear(void)
{
    active_set(0);
}
static unsigned int library_count;
static int library_entry = -1;
static void next_library(void);
static void parse_library(void);
static void favorite_labels(void);
static void library_listed(int status);

#ifdef X100T_FAVORITE_GUARD
/* M87 (X100T_M87_FAVORITE_PROTECTION.md): FAVORITE RECIPES and CUSTOM SETTING NAMES rewrite SETTINGS.JSN, and power lost during that
 * write leaves it cut short. The text being replaced is first written to SETTINGS.BAK, which is read only when SETTINGS.JSN
 * is there but is no JSON object. */
static int settings_backup;
static int settings_usable(void)
{
    return read_length > 0 && read_length < TEXT_BYTES && parse() > 0 && tokens[0].type == JSMN_OBJECT;
}
#endif

static void opened(int status, int value);
static void closed(int status)
{
    (void)status;
    if (library_entry >= 0) {
        if (read_length > 0 && read_length < TEXT_BYTES)
            parse_library();
        else
            ++x100t_fx_library[LIB_REFUSED];
        next_library();
        return;
    }
    if (card < FILM_CARDS) {
        if (read_length > 0 && read_length < TEXT_BYTES)
            parse_film(card);
        else
            ++x100t_fx_recipe_status[FILMS_REFUSED];
        next_film();
        return;
    }
#ifdef X100T_FAVORITE_GUARD
    if (slot < 0 && !settings_backup && read_length < TEXT_BYTES && !settings_usable()) {
        settings_backup = 1;
        make_path("", "SETTINGS.BAK");
        storage_open_file_async(opened, path, 0);
        return;
    }
#endif
    if (read_length > 0 && read_length < TEXT_BYTES) {
        if (slot < 0)
            parse_assignments();
        else
            parse_recipe(&x100t_fx_recipes[slot]);
    } else if (slot >= 0) {
        ++x100t_fx_recipe_status[RECIPE_REFUSED];
    }
    next_recipe();
}
static void did_read(int status, int bytes)
{
    read_length = status ? 0 : bytes;
    if (status)
        storage_submit_handle(closed, handle);
    else
        storage_entry_async(closed, handle, 0, 0);
}
static void opened(int status, int value)
{
    if (status) {
        if (library_entry >= 0) {
            ++x100t_fx_library[LIB_REFUSED];
            next_library();
            return;
        }
        if (card < FILM_CARDS) {
            next_film();
            return;
        }
        if (slot >= 0)
            ++x100t_fx_recipe_status[RECIPE_REFUSED];
        next_recipe();
        return;
    }
    handle = value;
    storage_read_async_wrapper(did_read, handle, TEXT_BYTES, text);
}

/* Rows publish once SETTINGS.JSN has been read (or found absent), in ID order, skipping hidden films. */
static void capture_base_rows(void)
{
    unsigned int t, i;
    if (pristine_ready)
        return;
    for (t = 0; t < x100t_fx_card_plan.tables; ++t) {
        const struct card_table *table = &x100t_fx_card_plan.table[t];
        for (i = 0; i < table->count && i < BASE_ROWS_MAX; ++i) {
            pristine_children[t][i * 2] = table->children[i * 2];
            pristine_children[t][i * 2 + 1] = table->children[i * 2 + 1];
            for (unsigned int w = 0; w < RECORD_WORDS; ++w)
                pristine_records[t][i * RECORD_WORDS + w] = table->records[i * RECORD_WORDS + w];
        }
    }
    pristine_ready = 1;
}

/* M36: while a C1-C7 slot is edited, its stored film is kept too (-1: none). See fx_film_rows_follow_slot. */
static int also_keep = -1;

/* Base rows from the copy, skipping hidden built-in films except the film the camera is set to (and also_keep); never
 * all of them. */
static void publish_base_rows(int film)
{
    unsigned int t, i, w, v;
    capture_base_rows();
    for (t = 0; t < x100t_fx_card_plan.tables; ++t) {
        const struct card_table *table = &x100t_fx_card_plan.table[t];
        unsigned int count = table->count, kept = 0;
        if (count > BASE_ROWS_MAX) {
            visible_rows[t] = count;               /* not copied: leave the table as stock built it */
            continue;
        }
        for (i = 0; i < count; ++i) {
            unsigned int key = pristine_children[t][i * 2];
            kept += !(key < BUILTIN_IDS && hidden_builtin >> key & 1) || (int)key == film || (int)key == also_keep ||
                    table->flags & CARD_TABLE_KEYS_NOT_FILMS;
        }
        for (i = 0, v = 0; i < count; ++i) {
            unsigned int key = pristine_children[t][i * 2];
            if (kept && !(table->flags & CARD_TABLE_KEYS_NOT_FILMS) && key < BUILTIN_IDS && hidden_builtin >> key & 1 &&
                (int)key != film && (int)key != also_keep)
                continue;
            table->children[v * 2] = key;
            table->children[v * 2 + 1] = pristine_children[t][i * 2 + 1];
            for (w = 0; w < RECORD_WORDS; ++w)
                table->records[v * RECORD_WORDS + w] = pristine_records[t][i * RECORD_WORDS + w];
            ++v;
        }
        table->children[v * 2] = MENU_END;
        table->children[v * 2 + 1] = 0;
        for (w = 0; w < RECORD_WORDS; ++w)
            table->records[v * RECORD_WORDS + w] = 0xffffffffu;
        visible_rows[t] = v;
    }
}

static void publish_cards(void)
{
    int i, film = ((int (*)(int, int, int, int))READ_PROFILE_VALUE)(FILM_SETTING, 0, 0, FX_CURRENT_SET);
    publish_base_rows(film);
    for (i = 0; i < FILM_CARDS; ++i)
        if (x100t_film_card_valid >> i & 1 && (!(hidden_cards >> i & 1) || film == CARD_FIRST_VALUE + i ||
                                               also_keep == CARD_FIRST_VALUE + i))
            publish_rows(i);
}

/* M33 fix: rows follow the film the camera is set to. publish_cards runs once per load and keeps the then-current
 * film's row even when it is hidden, but a later recall (a recipe or a C1-C7 slot copy) into a hidden film left that
 * film without a row in all four pickers, so stock opened them on another film (run m33-prefix-hide3-c1: set to Sepia,
 * picker on Velvia). The rows are rebuilt from the pristine copy (captured once per boot, never from a filtered table),
 * so the order stays stock's and no row repeats. Before the load finishes there is nothing to rebuild: publish_cards
 * runs at its end with the film current then. */
void fx_film_rows_follow(void)
{
    also_keep = -1;
    if (!films_ready)
        return;
    cards_published = 0;
    publish_cards();
}

/* M36 fix: while a C1-C7 slot is edited, its film picker opens on the film stored in that slot, not on the live film.
 * When that stored film was hidden it had no row, so the picker opened on its first row and OK would silently replace
 * the slot's film (run m36-custom-hidden-stored: C1 stores hidden Velvia, the picker opened on PROVIA). During the edit
 * the rows keep the slot's stored film as well as the live one; fx_film_rows_follow drops it again after the edit. */
void fx_film_rows_follow_slot(int edited)
{
    also_keep = edited >= 0 && edited < FX_CURRENT_SET
        ? ((int (*)(int, int, int, int))READ_PROFILE_VALUE)(FILM_SETTING, 0, 0, edited) : -1;
    if (!films_ready)
        return;
    cards_published = 0;
    publish_cards();
}

/* M38 fix: the custom-setting slot lists (EDIT/SAVE and SELECT CUSTOM SETTING) take each slot's icon from stock's
 * menu-record lookup 0xf5a6a4(0x25, 0x193, stored film, 1) (call sites SLOT_ICON_SITES in still_effects.py). That
 * lookup searches the picker's published rows and, for a film it does not find, returns row 0's record: with a hidden
 * film stored in a slot, the list showed the first visible film's icon (runs m37-c1-ok, m38-trace-hidden-velvia: C1
 * stores hidden Velvia, shows PROVIA). For a picker whose rows the mod publishes, the record now comes from the stored
 * film's own row, hidden or not: the pristine stock row of a built-in film, or a valid card film's row. A film with no
 * row (a value no picker lists, or a card film whose file is not loaded) gets 0, which stock draws as no icon, never
 * another film's. Rows, their order and the stored values are not touched; any other lookup goes to stock unchanged. */
#define MENU_RECORD_LOOKUP 0xf5a6a4u
#define MENU_NODES 0xb5929cu           /* stock's node table, indexed by menu (the lookup's first load) */
#define NODE_SETTING 2                 /* node words: setting at +8, children at +0x20, records at +0x24 */
#define NODE_CHILDREN 8
#define NODE_CHILD_SCAN 64

static const unsigned int *setting_children(int menu, int setting)
{
    const unsigned int *node = ((const unsigned int *const *)MENU_NODES)[menu], *children;
    unsigned int i;
    if (!node)
        return 0;
    if ((int)node[NODE_SETTING] == setting)
        return (const unsigned int *)node[NODE_CHILDREN];
    children = (const unsigned int *)node[NODE_CHILDREN];
    for (i = 0; children && i < NODE_CHILD_SCAN && children[i * 2] != MENU_END; ++i) {
        const unsigned int *child = (const unsigned int *)children[i * 2 + 1];
        if (child && (int)child[NODE_SETTING] == setting && child[NODE_CHILDREN])
            return (const unsigned int *)child[NODE_CHILDREN];
    }
    return 0;
}

X100T_ARM_ENTRY unsigned int x100t_fx_slot_icon(int menu, int setting, int value, int word)
{
    typedef unsigned int (*lookup)(int, int, int, int);
    const unsigned int *children;
    unsigned int t, i;
    if (setting != FILM_SETTING || word < 0 || word >= RECORD_WORDS || !pristine_ready ||
        !(children = setting_children(menu, setting)))
        return ((lookup)MENU_RECORD_LOOKUP)(menu, setting, value, word);
    for (t = 0; t < x100t_fx_card_plan.tables; ++t) {
        const struct card_table *table = &x100t_fx_card_plan.table[t];
        if (table->children != children)
            continue;
        if (table->count > BASE_ROWS_MAX)          /* not copied: stock's own rows, never filtered */
            break;
        for (i = 0; i < table->count; ++i)
            if ((int)pristine_children[t][i * 2] == value)
                return pristine_records[t][i * RECORD_WORDS + word];
        if (value >= CARD_FIRST_VALUE && value < CARD_FIRST_VALUE + FILM_CARDS &&
            x100t_film_card_valid >> (value - CARD_FIRST_VALUE) & 1)
            return table->rows[(value - CARD_FIRST_VALUE) * RECORD_WORDS + word];
        return 0;
    }
    return ((lookup)MENU_RECORD_LOOKUP)(menu, setting, value, word);
}

static void next_recipe(void)
{
    if (slot < 0)
        publish_cards();
    while (++slot < SLOTS) {
        if (assigned[slot][0]) {
            unsigned int i;
            for (i = 0; i < NAME_BYTES; ++i)
                x100t_fx_file.sets[slot].recipe[i] = assigned[slot][i];
            make_path("RECIPES\\", assigned[slot]);
            storage_open_file_async(opened, path, 0);
            return;
        }
    }
    x100t_fx_library[LIB_STAGE] = STAGE_LISTING;
    fx_directory_scan_library(library_listed);
}

/* The library's label: the recipe's name (printable ASCII; anything else is dropped, as card film names are), else its
 * file name, then its favorite slot when SETTINGS.JSN pins this file, cut to the reserved text. */
static int same_file(const char *a, const char *b)
{
    int i;
    for (i = 0; i < NAME_BYTES; ++i) {
        int x = a[i] >= 'a' && a[i] <= 'z' ? a[i] - 32 : a[i], y = b[i] >= 'a' && b[i] <= 'z' ? b[i] - 32 : b[i];
        if (x != y)
            return 0;
        if (!x)
            return 1;
    }
    return 1;
}

/* M73 (X100T_M73_RECIPE_IMPROVEMENTS.md): FujiMod's "opening RECIPES selects the loaded recipe". Stock places an option
 * list's cursor on the row whose key its setting-to-key translation gives (x100t_translate_entry; the setting read does
 * not place it, plan-e). RECIPES' keys are library positions,
 * so its value is the active recipe's position; with none active, or its file no longer listed, 0 (the first row, as
 * before M73). Every other recipe action row still reads 0. Nothing is applied or written: OK still applies the row
 * under the cursor (x100t_fx_commit), BACK still leaves everything as it was. */
unsigned int x100t_fx_action_value(unsigned int setting)
{
    unsigned int i;
    if (fx_text_key(setting, &i))       /* M76: the text-entry page's rows */
        return i;
    if (setting != FX_RECIPE_SETTING || !active_file[0])
        return 0;
    for (i = 0; i < library_count; ++i)
        if (same_file(active_file, library_files[i]))
            return i;
    return 0;
}

/* M76 RENAME RECIPE (x100t_text_entry.c): each library row's display name as its file holds it, when every character
 * is one the text-entry page offers (A-Z, 0-9, '-', '.', space) and it fits RENAME_BYTES - 1; else its length is -1 and
 * the recipe is not opened for renaming (its name is never truncated or rewritten). A file without a name starts empty. */
#define RENAME_BYTES 25
static char rename_names[LIBRARY_MAX][RENAME_BYTES];
static signed char rename_lengths[LIBRARY_MAX];

static int rename_character(char c)
{
    return (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '-' || c == '.' || c == ' ';
}

static void rename_capture(unsigned int position, int token)
{
    int n, i;
    rename_names[position][0] = 0;
    rename_lengths[position] = 0;
    if (token < 0)
        return;
    n = tokens[token].end - tokens[token].start;
    if (tokens[token].type != JSMN_STRING || n < 0 || n >= RENAME_BYTES) {
        rename_lengths[position] = -1;
        return;
    }
    for (i = 0; i < n; ++i) {
        if (!rename_character(text[tokens[token].start + i])) {
            rename_names[position][0] = 0;
            rename_lengths[position] = -1;
            return;
        }
        rename_names[position][i] = text[tokens[token].start + i];
    }
    rename_names[position][n] = 0;
    rename_lengths[position] = (signed char)n;
}

static void rename_move(unsigned int to, unsigned int from)
{
    unsigned int i;
    for (i = 0; i < RENAME_BYTES; ++i)
        rename_names[to][i] = rename_names[from][i];
    rename_lengths[to] = rename_lengths[from];
}

int fx_rename_name(unsigned int position, char *name, unsigned int limit)
{
    int i;
    if (position >= library_count || rename_lengths[position] < 0 || (unsigned int)rename_lengths[position] > limit)
        return -1;
    for (i = 0; i < rename_lengths[position]; ++i)
        name[i] = rename_names[position][i];
    name[i] = 0;
    return rename_lengths[position];
}

static void library_label(unsigned int position, int count, const char *file)
{
    unsigned short *first = x100t_fx_library_plan.texts[position][0], *second = x100t_fx_library_plan.texts[position][1];
    int favorite = -1, i, n, name = member(0, count, "name"), limit;
    rename_capture(position, name);
    for (i = 0; i < SLOTS; ++i)
        if (assigned[i][0] && same_file(assigned[i], file))
            favorite = i;
    limit = favorite >= 0 ? LIBRARY_LABEL_CHARS - 4 : LIBRARY_LABEL_CHARS;
    if (!first || !second)
        return;
    write_label(first, name, limit);
    if (!first[0]) {
        for (n = 0; file[n] && n < limit; ++n)
            first[n] = (unsigned short)(0xe100 + file[n]);
        first[n] = 0;
    }
    for (n = 0; first[n]; ++n)
        ;
    if (favorite >= 0) {
        first[n++] = 0xe100 + ' ';
        first[n++] = 0xe100 + ' ';
        first[n++] = 0xe100 + 'C';
        first[n++] = (unsigned short)(0xe100 + '1' + favorite);
    }
    first[n] = 0;
    for (i = 0; i <= n; ++i)
        second[i] = first[i];
}

static void copy_name(char *to, const char *from)
{
    int i;
    for (i = 0; i < NAME_BYTES; ++i)
        to[i] = from && i < NAME_BYTES - 1 ? from[i] : 0;
    for (i = 0; i < NAME_BYTES && to[i]; ++i)
        ;
    for (; i < NAME_BYTES; ++i)
        to[i] = 0;
}

static void parse_library(void)
{
    struct fx_recipe candidate;
    int count;
    if (library_count >= LIBRARY_MAX || !parse_into(&candidate, &count)) {
        ++x100t_fx_library[LIB_REFUSED];
        return;
    }
    if (candidate.partial)
        ++x100t_fx_library[LIB_PARTIAL];        /* M83: counted and listed (B-26) */
    library[library_count] = candidate;
    library_label(library_count, count, fx_library_file((unsigned int)library_entry));
    copy_name(library_files[library_count], fx_library_file((unsigned int)library_entry));
    ++library_count;
    ++x100t_fx_library[LIB_LOADED];
}

#if defined(X100T_OPTIONS) || defined(X100T_SLOT_NAMES)
/* M87: rows the host lists after NAME RECIPE (child key, node, record), ended by a 0 node. */
#define EXTRA_ROWS 4
#define EXTRA_WORDS (2 + RECORD_WORDS)
extern volatile unsigned int x100t_extra_rows[EXTRA_ROWS * EXTRA_WORDS + 8];
#endif
/* Children 0..count-1 in the RECIPES node; the SHOOTING list's RECIPES row only while there is one. */
static void publish_library(void)
{
    const struct library_plan *plan = &x100t_fx_library_plan;
    unsigned int i, w;
    if (!plan->children || !plan->pair_at || !plan->record_at)
        return;
    for (i = 0; i < library_count; ++i) {
        plan->children[i * 2] = i;
        plan->children[i * 2 + 1] = 0;
    }
    plan->children[library_count * 2] = MENU_END;
    plan->children[library_count * 2 + 1] = 0;
    {
        /* M50: SAVE CURRENT SETTINGS follows RECIPES and stays listed while RECIPES is not (x100t_fx_actions). */
        unsigned int *pair = plan->pair_at, *record = plan->record_at;
        if (library_count) {
            pair[0] = plan->pair[0];
            pair[1] = plan->pair[1];
            for (w = 0; w < RECORD_WORDS; ++w)
                record[w] = plan->record[w];
            pair += 2;
            record += RECORD_WORDS;
        }
        if (x100t_fx_actions[ACT_SAVE_PAIR]) {
            pair[0] = x100t_fx_actions[ACT_SAVE_PAIR];
            pair[1] = x100t_fx_actions[ACT_SAVE_PAIR + 1];
            for (w = 0; w < RECORD_WORDS; ++w)
                record[w] = x100t_fx_actions[ACT_SAVE_RECORD + w];
            pair += 2;
            record += RECORD_WORDS;
        }
        if (x100t_fx_actions[ACT_FAV_PAIR]) {
            pair[0] = x100t_fx_actions[ACT_FAV_PAIR];
            pair[1] = x100t_fx_actions[ACT_FAV_PAIR + 1];
            for (w = 0; w < RECORD_WORDS; ++w)
                record[w] = x100t_fx_actions[ACT_FAV_RECORD + w];
            pair += 2;
            record += RECORD_WORDS;
        }
        if (library_count) {
            unsigned int k;
            for (k = 0; k < 3; ++k) {           /* M53: DUPLICATE RECIPE, DELETE RECIPE; M64: UPDATE RECIPE: the library's rows as choices */
                volatile unsigned int *manage = k == 2 ? x100t_fx_update : &x100t_fx_manage[k * 64];
                unsigned int *children = (unsigned int *)manage[MANAGE_LIST_CHILDREN];
                if (!manage[MANAGE_LIST_PAIR] || !children)
                    continue;
                for (i = 0; i < library_count; ++i) {
                    children[i * 2] = i;
                    children[i * 2 + 1] = 0;
                }
                children[library_count * 2] = MENU_END;
                children[library_count * 2 + 1] = 0;
                pair[0] = manage[MANAGE_LIST_PAIR];
                pair[1] = manage[MANAGE_LIST_PAIR + 1];
                for (w = 0; w < RECORD_WORDS; ++w)
                    record[w] = manage[MANAGE_LIST_RECORD + w];
                pair += 2;
                record += RECORD_WORDS;
            }
        }
        if (x100t_fx_manage[MANAGE_CREATIVE_PAIR]) {     /* M56: CREATIVE EFFECTS, always the last row */
            pair[0] = x100t_fx_manage[MANAGE_CREATIVE_PAIR];
            pair[1] = x100t_fx_manage[MANAGE_CREATIVE_PAIR + 1];
            for (w = 0; w < RECORD_WORDS; ++w)
                record[w] = x100t_fx_manage[MANAGE_CREATIVE_PAIR + 2 + w];
            pair += 2;
            record += RECORD_WORDS;
        }
        if (library_count) {
            unsigned int k;
            for (k = 0; k < 2; ++k) {           /* M67: UNSELECT RECIPE, COMPARE WITH CURRENT, after CREATIVE EFFECTS */
                volatile unsigned int *manage = &x100t_fx_select[k * 64];
                unsigned int *children = (unsigned int *)manage[MANAGE_LIST_CHILDREN];
                if (!manage[MANAGE_LIST_PAIR] || !children)
                    continue;
                for (i = 0; i < library_count; ++i) {
                    children[i * 2] = i;
                    children[i * 2 + 1] = 0;
                }
                children[library_count * 2] = MENU_END;
                children[library_count * 2 + 1] = 0;
                pair[0] = manage[MANAGE_LIST_PAIR];
                pair[1] = manage[MANAGE_LIST_PAIR + 1];
                for (w = 0; w < RECORD_WORDS; ++w)
                    record[w] = manage[MANAGE_LIST_RECORD + w];
                pair += 2;
                record += RECORD_WORDS;
            }
        }
        /* M76: NAME RECIPE (M77: always listed; its RECIPE row lists NEW RECIPE, key 0, then the library's rows, keys
         * 1..n), or the development-only TEXT ENTRY page, last */
        if (x100t_fx_text[TEXT_PAIR + 1]) {
            unsigned int *children = (unsigned int *)x100t_fx_text[TEXT_RECIPE_CHILDREN];
            if (children) {
                for (i = 0; i <= library_count; ++i) {
                    children[i * 2] = i;
                    children[i * 2 + 1] = 0;
                }
                children[(library_count + 1) * 2] = MENU_END;
                children[(library_count + 1) * 2 + 1] = 0;
            }
            pair[0] = x100t_fx_text[TEXT_PAIR];
            pair[1] = x100t_fx_text[TEXT_PAIR + 1];
            for (w = 0; w < RECORD_WORDS; ++w)
                record[w] = x100t_fx_text[TEXT_RECORD + w];
            pair += 2;
            record += RECORD_WORDS;
        }
#if defined(X100T_OPTIONS) || defined(X100T_SLOT_NAMES)
        {
            unsigned int k;                 /* M87: CUSTOM SETTINGS BKT, FILM ROLL, FRAMING STYLE, CUSTOM SETTING NAMES */
            for (k = 0; k < EXTRA_ROWS && x100t_extra_rows[k * EXTRA_WORDS + 1]; ++k) {
                pair[0] = x100t_extra_rows[k * EXTRA_WORDS];
                pair[1] = x100t_extra_rows[k * EXTRA_WORDS + 1];
                for (w = 0; w < RECORD_WORDS; ++w)
                    record[w] = x100t_extra_rows[k * EXTRA_WORDS + 2 + w];
                pair += 2;
                record += RECORD_WORDS;
            }
        }
#endif
        favorite_labels();
        pair[0] = MENU_END;
        pair[1] = 0;
        for (w = 0; w < RECORD_WORDS; ++w)
            record[w] = plan->terminator[w];
    }
    x100t_fx_library[LIB_ROWS] = library_count;
}

static void next_library(void)
{
    const char *file;
    while ((file = fx_library_file((unsigned int)++library_entry)) != 0) {
        make_path("RECIPES\\", file);
        storage_open_file_async(opened, path, 0);
        return;
    }
    library_entry = -1;
    publish_library();
    x100t_fx_library[LIB_STAGE] = STAGE_READY;
    films_ready = 1;
    finished();
}

static void library_listed(int status)
{
    (void)status;                       /* a missing folder lists nothing; the count is all that is used */
    x100t_fx_library[LIB_LISTED] = fx_library_listed();
    x100t_fx_library[LIB_STAGE] = STAGE_READING;
    library_entry = -1;
    next_library();
}

/* OK on a RECIPES row (x100t_fx_commit). The stock part is all or nothing (fx_recipe_apply_stock rolls back), then
 * stock's apply step runs as it does after a recall's copy, then the effects. The live settings change only here. */
/* M50 SAVE CURRENT SETTINGS. The live settings become a new recipe file, RECnnnnn.JSN, one above the highest number the
 * folder held at its last listing, never an existing file: the save first opens the name for reading and stops if it
 * opens. The text is the same recipe object the host editor writes (version 1, one key per line), from the live values
 * through the inverse of this file's own tables, so reading it back gives the same inputs. A value with no recipe form
 * (an AUTO ISO, a film without a picker name) is left out and counted: applying the recipe then leaves that setting
 * as it is. The write follows the settings file's route (folder, create, write, close, read back, compare). Only a
 * verified file joins the library, in file-name order, at once; a failed write leaves the library and every other file
 * as they were. A partly written file stays on the card and is refused at the next load, as any truncated file is. */
#define SAVE_TEXT_BYTES TEXT_BYTES     /* a recipe text, or SETTINGS.JSN rewritten (M50 favorites) */
int storage_write_file_async(done2 callback, int handle, int size, const void *buffer);
int storage_submit_name(done1 callback, const char *name, int zero);
int storage_check_media_ready(int zero);
enum { SAVE_IDLE, SAVE_PENDING, SAVE_WRITING };
enum { SAVE_OK, SAVE_FULL = -20, SAVE_NO_CARD = -21, SAVE_EXISTS = -22, SAVE_SERIALIZE = -23, SAVE_VERIFY = -24,
       SAVE_PARSE = -25, SAVE_NUMBERS = -26, SAVE_BUSY = -27 };
static char save_text[SAVE_TEXT_BYTES];
/* M77 naming at creation: the display name of the save the NAME RECIPE page queued (0: an ordinary save, titled
 * with its file name), and whether the outcome goes back to the page. */
static char save_name[RENAME_BYTES];
static int save_named;
static unsigned int save_length, save_number, save_written;
static char save_file[NAME_BYTES];
static void (*save_finished)(void);
static void duplicate_saved(void);           /* M83: the save path tells a DUPLICATE apart (B-26) */

static unsigned int put(unsigned int at, const char *s)
{
    while (*s && at < SAVE_TEXT_BYTES - 1)
        save_text[at++] = *s++;
    return at;
}

static unsigned int put_int(unsigned int at, int value)
{
    char digits[12];
    int n = 0;
    unsigned int v = value < 0 ? (unsigned int)-value : (unsigned int)value;
    if (value < 0)
        at = put(at, "-");
    do {
        digits[n++] = (char)('0' + v % 10);
        v /= 10;
    } while (v && n < 11);
    while (n && at < SAVE_TEXT_BYTES - 1)
        save_text[at++] = digits[--n];
    return at;
}

/* M72: a tone's stock input (2 - level) and half value (1-4 for -1.5, -0.5, +0.5, +1.5); the half step is written only
 * while stock holds its lower neighbor (input 5 - half), as the menu shows it and capture uses it. */
static unsigned int put_tone(unsigned int at, int input, unsigned int half)
{
    if (half < 1u || half > 4u || input != 5 - (int)half)
        return put_int(at, 2 - input);
    at = put(at, half <= 2u ? "-" : "");
    at = put(at, half == 1u || half == 4u ? "1" : "0");
    return put(at, ".5");
}

static unsigned int put_key(unsigned int at, const char *key)
{
    at = put(at, ",\n \"");
    at = put(at, key);
    return put(at, "\": ");
}

static unsigned int put_string(unsigned int at, const char *key, const char *value)
{
    at = put_key(at, key);
    at = put(at, "\"");
    at = put(at, value);
    return put(at, "\"");
}

static const char *choice_name(const struct choice *choices, int value)
{
    for (; choices->name; ++choices)
        if (choices->value == value)
            return choices->name;
    return 0;
}

static int profile(int setting)
{
    return ((int (*)(int, int, int, int))READ_PROFILE_VALUE)(setting, 0, 0, FX_CURRENT_SET);
}

static int input_of(int table, int code)
{
    return ((int (*)(int, int, int, int))MAP_SETTING_CODE)(table, code, MAP_CODE_COLUMN, MAP_INPUT_COLUMN);
}

static void file_name(char *out, unsigned int number)
{
    int i;
    out[0] = 'R';
    out[1] = 'E';
    out[2] = 'C';
    for (i = 7; i >= 3; --i) {
        out[i] = (char)('0' + number % 10);
        number /= 10;
    }
    out[8] = '.';
    out[9] = 'J';
    out[10] = 'S';
    out[11] = 'N';
    out[12] = 0;
}

/* Returns the text length, or 0. The display name is the title given (M64: UPDATE RECIPE keeps the recipe's own). */
/* M66: `keep` (or 0) supplies the values of `keep_mask` instead of the live ones: UPDATE RECIPE keeps the recipe's own
 * value of every GLOBAL group (SETTING CONTROL). */
static unsigned int serialize_titled(const char *title, const unsigned char *keep, unsigned int keep_mask)
{
    unsigned int at, omitted = 0, i;
    int film = profile(FILM_SETTING), wb, input, mode = *(volatile int *)RECORD_MODE_WORD;
    const char *name;
    at = put(0, "{\n \"v\": 1");
    at = put_string(at, "name", title);
    /* Film: a picker name, or a loaded card film's file. */
    name = film >= CARD_FIRST_VALUE && film < CARD_FIRST_VALUE + FILM_CARDS && x100t_film_card_valid >> (film - CARD_FIRST_VALUE) & 1
        ? fx_card_file(film - CARD_FIRST_VALUE) : choice_name(films, film);
    if (name)
        at = put_string(at, "film_simulation", name);
    else
        ++omitted;
    name = choice_name(dynamic_ranges, input_of(0x199, profile(0x199)));
    if (name)
        at = put_string(at, "dynamic_range", name);
    else
        ++omitted;
    wb = input_of(WB_SETTING, profile(WB_SETTING));
    name = choice_name(white_balances, wb);
    if (name) {
        at = put_string(at, "white_balance", name);
        if (wb == WB_KELVIN_INPUT) {
            input = input_of(0x16d, profile(0x16d));
            if (input >= 0 && input < 31) {
                at = put_key(at, "wb_kelvin");
                at = put_int(at, kelvins[input]);
            } else {
                ++omitted;
            }
        }
        if (wb >= 0 && wb <= WB_KELVIN_INPUT && wb_red_settings[wb]) {
            int red = input_of(WB_TUNING_RED_SETTING, profile(wb_red_settings[wb]));
            int blue = input_of(WB_TUNING_BLUE_SETTING, profile(wb_red_settings[wb] + 1));
            if (red >= -9 && red <= 9 && blue >= -9 && blue <= 9) {
                at = put_key(at, "white_balance_red");
                at = put_int(at, red);
                at = put_key(at, "white_balance_blue");
                at = put_int(at, blue);
            } else {
                ++omitted;
            }
        }
    } else {
        ++omitted;
    }
    /* Tones: input 2 - value, with the mod's half step while it is in effect (M72); color through its own column;
     * sharpness and NR: value + 2. */
    input = input_of(0x1a6, profile(0x1a6));
    if (input >= 0 && input <= 4) { at = put_key(at, "highlight"); at = put_tone(at, input, x100t_fx_values[FX_TONE_HL]); } else ++omitted;
    input = input_of(0x1a7, profile(0x1a7));
    if (input >= 0 && input <= 4) { at = put_key(at, "shadow"); at = put_tone(at, input, x100t_fx_values[FX_TONE_SH]); } else ++omitted;
    input = input_of(0x1a4, profile(0x1a4));
    for (i = 0; i < 5 && color_inputs[i] != input; ++i)
        ;
    if (i < 5) { at = put_key(at, "color"); at = put_int(at, (int)i - 2); } else ++omitted;
    input = input_of(0x1a5, profile(0x1a5));
    if (input >= 0 && input <= 4) { at = put_key(at, "sharpness"); at = put_int(at, input - 2); } else ++omitted;
    input = input_of(0x16e, profile(0x16e));
    if (input >= 0 && input <= 4) { at = put_key(at, "high_iso_nr"); at = put_int(at, input - 2); } else ++omitted;
    /* ISO only when it is a manual value: an AUTO row has no applied recipe form on this body. */
    if (((int (*)(int))ISO_READ_ROW)(mode) < AUTO_ROW_FIRST) {
        int live = *(volatile int *)ISO_LIVE_WORD;
        const struct iso_value *row = iso_values;
        for (; row->number && row->input != live; ++row)
            ;
        if (row->number) { at = put_key(at, "iso"); at = put_int(at, row->number); } else ++omitted;
    } else {
        ++omitted;
    }
    for (i = 0; i < FX_EFFECT_COUNT; ++i) {
        unsigned int value = keep && keep_mask >> i & 1u ? keep[i] : x100t_fx_values[i];
        const struct key *key = effect_keys;
        if (i == FX_MONO_WC) {                          /* M64: one key for both values, upstream's canonical text */
            unsigned int mg = keep && keep_mask >> FX_MONO_MG & 1u ? keep[FX_MONO_MG] : x100t_fx_values[FX_MONO_MG];
            char mono[16];
            int k = 0, w = value <= 9 ? (int)value : 9 - (int)value, g = mg <= 9 ? (int)mg : 9 - (int)mg;
            if (value > 18 || mg > 18) { ++omitted; continue; }
            if (w || g) {
                const int both[2] = {w, g};
                int j;
                for (j = 0; j < 2; ++j) {
                    mono[k++] = j ? ' ' : 'W';
                    if (j) { mono[k++] = 'M'; mono[k++] = 'G'; } else mono[k++] = 'C';
                    mono[k++] = ' ';
                    if (both[j]) mono[k++] = both[j] < 0 ? '-' : '+';
                    mono[k++] = (char)('0' + (both[j] < 0 ? -both[j] : both[j]));
                }
            }
            mono[k] = 0;
            at = put_string(at, "monochromatic_color", mono);
            continue;
        }
        if (i == FX_MONO_MG || i == FX_TONE_HL || i == FX_TONE_SH)   /* M72: tones are written with highlight and shadow */
            continue;
        if (i == FX_CLARITY) {
            if (value > 10) { ++omitted; continue; }
            at = put_key(at, "clarity");
            at = put_int(at, value <= 5 ? (int)value : 5 - (int)value);
            continue;
        }
        while (key->name && key->index != (int)i)       /* M57: the parser's table names every effect key once */
            ++key;
        name = key->name ? choice_name(key->choices, (int)value) : 0;
        if (name)
            at = put_string(at, key->name, name);
        else
            ++omitted;
    }
    at = put(at, "\n}\n");
    x100t_fx_actions[ACT_SAVE_OMITTED] = omitted;
    return at < SAVE_TEXT_BYTES - 1 ? at : 0;
}

static unsigned int serialize(unsigned int number)
{
    char title[NAME_BYTES];
    file_name(title, number);
    title[8] = 0;
    return serialize_titled(title, 0, 0u);
}

/* The dialog's note: the file the save will create, or why it cannot. */
static void save_note(const char *text)
{
    unsigned short *note = (unsigned short *)x100t_fx_actions[ACT_SAVE_NOTE];
    int i;
    if (!note)
        return;
    for (i = 0; text[i] && i < LIBRARY_LABEL_CHARS; ++i)
        note[i] = (unsigned short)(0xe100 + text[i]);
    note[i] = 0;
}

/* M50 fix: the menu plan lists RECIPES; until a load publishes the library (no card, or before the first load) the
 * rows must already say what the library holds, so the first settings tick publishes them once (run m50-save-nocard:
 * with no card the RECIPES row was listed with an empty list). */
void fx_library_publish_once(void)
{
    static int published;
    if (published)
        return;
    published = 1;
    if (!films_ready && library_entry < 0)
        publish_library();
}

/* M77 fix: the next number counts the recipes this session saved as well as the last listing (next_number, as
 * DUPLICATE has since M53). With the listing alone a second save before a rescan planned the first save's name again
 * and was refused at the existence probe (run m77-n-twice: status -22, nothing overwritten). */
static unsigned int next_number(void);

void fx_recipe_save_prepare(void)
{
    char note[24] = "AS ", file[NAME_BYTES];
    unsigned int number = next_number(), i;
    if (storage_check_media_ready(0)) {
        save_note("NO CARD");
        x100t_fx_actions[ACT_SAVE_PLANNED] = 0;
        return;
    }
    if (library_count >= LIBRARY_MAX) {
        save_note("LIBRARY FULL: 32 RECIPES");
        x100t_fx_actions[ACT_SAVE_PLANNED] = 0;
        return;
    }
    if (number > 99999) {
        save_note("NO FREE RECIPE NUMBER");
        x100t_fx_actions[ACT_SAVE_PLANNED] = 0;
        return;
    }
    file_name(file, number);
    for (i = 0; file[i]; ++i)
        note[3 + i] = file[i];
    note[3 + i] = 0;
    save_note(note);
    x100t_fx_actions[ACT_SAVE_PLANNED] = number;
}

/* OK on OK: the save waits for the settings tick, when no other card request is in flight. */
void fx_recipe_save_request(void)
{
    if (!x100t_fx_actions[ACT_SAVE_PLANNED]) {
        int full = library_count >= LIBRARY_MAX, card = !storage_check_media_ready(0);
        ++x100t_fx_actions[full ? ACT_SAVE_FULL : ACT_SAVE_FAILED];
        x100t_fx_actions[ACT_SAVE_STATUS] = (unsigned int)(!card ? SAVE_NO_CARD : full ? SAVE_FULL : SAVE_NUMBERS);
        return;
    }
    save_number = x100t_fx_actions[ACT_SAVE_PLANNED];
    x100t_fx_actions[ACT_SAVE_STAGE] = SAVE_PENDING;
}

int fx_recipe_save_pending(void)
{
    return x100t_fx_actions[ACT_SAVE_STAGE] == SAVE_PENDING;
}

static void save_done(int status)
{
    x100t_fx_actions[ACT_SAVE_STATUS] = (unsigned int)status;
    if (status)
        ++x100t_fx_actions[ACT_SAVE_FAILED];
    else
        ++x100t_fx_actions[ACT_SAVES];
    x100t_fx_actions[ACT_SAVE_STAGE] = SAVE_IDLE;
    x100t_fx_actions[ACT_SAVE_PLANNED] = 0;
    if (save_named) {
        save_named = 0;
        fx_text_saved(status);
    }
    save_finished();
}

/* A verified file joins the library at its file-name position; the rows after it move down one. */
static int file_before(const char *a, const char *b)
{
    int i;
    for (i = 0; i < NAME_BYTES && (a[i] || b[i]); ++i) {
        int x = a[i] >= 'a' && a[i] <= 'z' ? a[i] - 32 : a[i], y = b[i] >= 'a' && b[i] <= 'z' ? b[i] - 32 : b[i];
        if (x != y)
            return x < y;
    }
    return 0;
}

static void insert_saved(const struct fx_recipe *recipe, int count)
{
    unsigned int at, i, k;
    for (at = 0; at < library_count && !file_before(save_file, library_files[at]); ++at)
        ;
    for (i = library_count; i > at; --i) {
        library[i] = library[i - 1];
        copy_name(library_files[i], library_files[i - 1]);
        rename_move(i, i - 1);
        for (k = 0; k < 2; ++k) {
            unsigned short *to = x100t_fx_library_plan.texts[i][k], *from = x100t_fx_library_plan.texts[i - 1][k];
            unsigned int n;
            if (!to || !from)
                continue;
            for (n = 0; n <= LIBRARY_LABEL_CHARS && from[n]; ++n)
                to[n] = from[n];
            to[n] = 0;
        }
    }
    library[at] = *recipe;
    copy_name(library_files[at], save_file);
    library_label(at, count, save_file);
    ++library_count;
    publish_library();
    ++x100t_fx_library[LIB_LOADED];
}

static void save_verified(int status)
{
    struct fx_recipe candidate;
    int count;
    unsigned int i;
    (void)status;
    if (read_length != (int)save_length) {
        save_done(SAVE_VERIFY);
        return;
    }
    for (i = 0; i < save_length; ++i)
        if (text[i] != save_text[i]) {
            save_done(SAVE_VERIFY);
            return;
        }
    text[save_length] = 0;
    /* M83 (B-26): SAVE CURRENT SETTINGS writes only what this body expresses, so its text must parse whole; a DUPLICATE
     * copies a listed recipe's text as it is, keys this body does not apply included. */
    if (!parse_into(&candidate, &count) || (candidate.partial && save_finished != duplicate_saved) || library_count >= LIBRARY_MAX) {
        save_done(SAVE_PARSE);
        return;
    }
    insert_saved(&candidate, count);
    x100t_fx_actions[ACT_SAVE_NUMBER] = save_number;
    save_done(SAVE_OK);
}
static void save_did_verify(int status, int bytes)
{
    read_length = status ? 0 : bytes;
    if (status)
        storage_submit_handle(save_verified, handle);
    else
        storage_entry_async(save_verified, handle, 0, 0);
}
static void save_opened_verify(int status, int value)
{
    if (status) {
        save_done(status);
        return;
    }
    handle = value;
    storage_read_async_wrapper(save_did_verify, handle, TEXT_BYTES, text);
}
static void save_closed(int status)
{
    if (status || save_written != save_length) {
        save_done(status ? status : SAVE_VERIFY);
        return;
    }
    make_path("RECIPES\\", save_file);
    storage_open_file_async(save_opened_verify, path, 0);
}
static void save_did_write(int status, int bytes)
{
    save_written = status ? 0 : (unsigned int)bytes;
    x100t_fx_actions[ACT_SAVE_BYTES] = save_written;
    if (status)
        storage_submit_handle(save_closed, handle);
    else
        storage_entry_async(save_closed, handle, 0, 0);
}
static void save_opened_write(int status, int value)
{
    if (status) {
        save_done(status);
        return;
    }
    handle = value;
    storage_write_file_async(save_did_write, handle, (int)save_length, save_text);
}
static void save_made_recipes(int status)
{
    (void)status;   /* an existing folder is not a failure; the open reports a real one */
    make_path("RECIPES\\", save_file);
    storage_open_file_async(save_opened_write, path, 1);
}
static void save_made_root(int status)
{
    (void)status;
    make_path("RECIPES", "");
    storage_submit_name(save_made_recipes, path, 0);
}
static void save_probe_closed(int status)
{
    (void)status;
    save_done(SAVE_EXISTS);
}
static void save_probed(int status, int value)
{
    if (!status) {                      /* the name opened: it exists, and is never replaced */
        handle = value;
        storage_entry_async(save_probe_closed, handle, 0, 0);
        return;
    }
    make_path("", "");
    path[10] = 0;                       /* "C:\\FUJIMOD" without its separator */
    storage_submit_name(save_made_root, path, 0);
}

/* From the settings tick, with the store idle; done runs once, whatever happens. */
void fx_recipe_save_run(void (*done)(void))
{
    save_finished = done;
    x100t_fx_actions[ACT_SAVE_STAGE] = SAVE_WRITING;
    if (storage_check_media_ready(0)) {
        save_done(SAVE_NO_CARD);
        return;
    }
    save_length = save_named ? serialize_titled(save_name, 0, 0u) : serialize(save_number);
    if (!save_length) {
        save_done(SAVE_SERIALIZE);
        return;
    }
    file_name(save_file, save_number);
    make_path("RECIPES\\", save_file);
    storage_open_file_async(save_probed, path, 0);
}

/* M50 FAVORITE RECIPES (C1-C7). A favorite is what it has been since M24: SETTINGS.JSN "recipes": {"cN": "FILE.JSN"},
 * a reference that a C1-C7 recall applies. Stock's custom slots are not touched. OK on a slot assigns the recipe last
 * applied from RECIPES (replacing the slot's recipe, which the dialog names), or removes the slot's recipe when that
 * recipe is the one last applied. The change is written by rewriting SETTINGS.JSN with only its "recipes" member
 * replaced (every other byte kept), then read back and compared; only then do the slot's recipe in RAM and the labels
 * change. With no SETTINGS.JSN the file is created. A file over 4,095 bytes or one that does not parse is refused. */
enum { FAV_IDLE, FAV_PENDING, FAV_WRITING };
enum { FAV_OK, FAV_NO_RECIPE = -30, FAV_NO_CARD = -31, FAV_SETTINGS = -32, FAV_TOO_LONG = -33, FAV_VERIFY = -34, FAV_BUSY = -35 };
static int fav_slot = -1, fav_remove;
static char fav_file[NAME_BYTES];

static void put_text(unsigned short *target, const char *a, const char *b, unsigned int limit)
{
    unsigned int n = 0;
    if (!target)
        return;
    for (; a && *a && n < limit; ++a)
        target[n++] = (unsigned short)(0xe100 + (unsigned char)*a);
    for (; b && *b && n < limit; ++b)
        target[n++] = (unsigned short)(0xe100 + (unsigned char)*b);
    target[n] = 0;
}

static int position_of(const char *file)
{
    unsigned int i;
    for (i = 0; i < library_count; ++i)
        if (file[0] && same_file(library_files[i], file))
            return (int)i;
    return -1;
}

/* A library label's name part: its glyphs up to a favorite suffix "  Cn". */
static void relabel(unsigned int position)
{
    unsigned int k, n, i;
    int favorite = -1;
    for (i = 0; i < SLOTS; ++i)
        if (assigned[i][0] && same_file(assigned[i], library_files[position]))
            favorite = (int)i;
    for (k = 0; k < 2; ++k) {
        unsigned short *label = x100t_fx_library_plan.texts[position][k];
        if (!label)
            continue;
        for (n = 0; n <= LIBRARY_LABEL_CHARS && label[n]; ++n)
            ;
        if (n >= 4 && label[n - 4] == 0xe100 + ' ' && label[n - 3] == 0xe100 + ' ' && label[n - 2] == 0xe100 + 'C' &&
            label[n - 1] >= 0xe100 + '1' && label[n - 1] <= 0xe100 + '7')
            n -= 4;
        if (favorite >= 0) {
            if (n > LIBRARY_LABEL_CHARS - 4)
                n = LIBRARY_LABEL_CHARS - 4;
            label[n++] = 0xe100 + ' ';
            label[n++] = 0xe100 + ' ';
            label[n++] = 0xe100 + 'C';
            label[n++] = (unsigned short)(0xe100 + '1' + favorite);
        }
        label[n] = 0;
    }
}

/* A library position's name part, without its favorite suffix. */
static inline __attribute__((always_inline)) unsigned int name_part(const unsigned short *name)
{
    unsigned int m;
    for (m = 0; name && name[m] && m < LIBRARY_LABEL_CHARS; ++m)
        ;
    if (m >= 4 && name[m - 4] == 0xe100 + ' ' && name[m - 2] == 0xe100 + 'C')
        m -= 4;
    return m;
}

#if defined(X100T_OPTIONS) || defined(X100T_SLOT_NAMES)
/* M87: the C1-C7 choices of the mod's own lists, "C3  STREET": the slot's name, else its favorite's, else "C3" alone; and
 * stock's SELECT and EDIT/SAVE CUSTOM SETTING rows, whose record names our text only while the slot has a name (stock's own,
 * translated, label otherwise). Plan (x100t_slot_plan, shooting_menu.py): 0-6 the choice texts, 7 and 8 the two lists'
 * records, 9-15 and 16-22 our label IDs for them, 23 and 24 their first text's address, 25 the step to the next. */
#define STOCK_SELECT_TEXT 0x4beu
#define STOCK_EDIT_TEXT 0x4cdu
extern volatile unsigned int x100t_slot_plan[32];
static void slot_labels(void)
{
    unsigned int s, n;
    for (s = 0; s < SLOTS; ++s) {
        unsigned short *label = (unsigned short *)x100t_slot_plan[s];
        int position = position_of(assigned[s]);
        char head[5] = "C1  ";
        const char *name = 0;
        head[1] = (char)('1' + s);
#ifdef X100T_SLOT_NAMES
        name = x100t_slot_name((int)s);
        if (x100t_slot_plan[7]) {
            volatile unsigned int *select = (volatile unsigned int *)x100t_slot_plan[7], *change = (volatile unsigned int *)x100t_slot_plan[8];
            put_text((unsigned short *)(x100t_slot_plan[23] + s * x100t_slot_plan[25]), head, name, SLOT_LIST_CHARS);
            put_text((unsigned short *)(x100t_slot_plan[24] + s * x100t_slot_plan[25]), head, name, SLOT_LIST_CHARS);
            select[s * RECORD_WORDS + 1] = name ? x100t_slot_plan[9 + s] : STOCK_SELECT_TEXT + s;
            change[s * RECORD_WORDS + 1] = name ? x100t_slot_plan[16 + s] : STOCK_EDIT_TEXT + s;
        }
#endif
        if (!label)
            continue;
        if (name || position < 0) {
            if (!name && !assigned[s][0])
                head[2] = 0;
            put_text(label, head, name ? name : assigned[s], LIBRARY_LABEL_CHARS);
            continue;
        }
        put_text(label, head, 0, LIBRARY_LABEL_CHARS);
        {
            const unsigned short *from = x100t_fx_library_plan.texts[position][0];
            unsigned int m = name_part(from);
            for (n = 4; n - 4 < m && n < LIBRARY_LABEL_CHARS; ++n)
                label[n] = from[n - 4];
            label[n] = 0;
        }
    }
}
#endif

/* "C1  NAME" from the library label's name part, the file name when the file is not in the library, or "C1  NONE". */
static void favorite_labels(void)
{
    unsigned int s, n;
#if defined(X100T_OPTIONS) || defined(X100T_SLOT_NAMES)
    slot_labels();
#endif
    for (s = 0; s < SLOTS; ++s) {
        unsigned short *label = (unsigned short *)x100t_fx_actions[ACT_FAV_LABELS + s];
        int position = position_of(assigned[s]);
        char head[5] = "C1  ";
        if (!label)
            continue;
        head[1] = (char)('1' + s);
        if (!assigned[s][0]) {
            put_text(label, head, "NONE", LIBRARY_LABEL_CHARS);
            continue;
        }
        if (position < 0) {
            put_text(label, head, assigned[s], LIBRARY_LABEL_CHARS);
            continue;
        }
        put_text(label, head, 0, LIBRARY_LABEL_CHARS);
        {
            const unsigned short *name = x100t_fx_library_plan.texts[position][0];
            unsigned int m = name_part(name);
            for (n = 4; name && n - 4 < m && n < LIBRARY_LABEL_CHARS; ++n)
                label[n] = name[n - 4];
            label[n] = 0;
        }
    }
}

#ifdef X100T_FAVORITE_GUARD
/* M87 (X100T_M87_FAVORITE_PROTECTION.md): the favorite a confirmation is about to replace, by name (its file name when it is not
 * in the library); " > NEW" follows when the whole fits. */
static void replaced_note(unsigned short *note, int slot, const unsigned short *with)
{
    int position = position_of(assigned[slot]);
    unsigned int n = 0, m, i;
    if (!note)
        return;
    if (position < 0) {
        put_text(note, assigned[slot], 0, LIBRARY_LABEL_CHARS);
        n = LIBRARY_LABEL_CHARS;
    } else {
        const unsigned short *from = x100t_fx_library_plan.texts[position][0];
        for (m = name_part(from); n < m; ++n)
            note[n] = from[n];
        note[n] = 0;
    }
    m = with ? name_part(with) : 0;
    if (!m || n + 3 + m > LIBRARY_LABEL_CHARS)
        return;
    note[n++] = 0xe100 + ' ';
    note[n++] = 0xe100 + '>';
    note[n++] = 0xe100 + ' ';
    for (i = 0; i < m; ++i)
        note[n++] = with[i];
    note[n] = 0;
}

void fx_favorite_request(void);

int fx_favorite_holds(int slot)
{
    return slot >= 0 && slot < SLOTS && assigned[slot][0] != 0;
}

/* Stock's own SAVE CURRENT SETTINGS confirmation for a slot that has a favorite (x100t_fx_reset_text). */
void fx_favorite_replaced_texts(int slot)
{
    char words[12] = "REPLACE C1?";
    words[9] = (char)('1' + slot);
    put_text((unsigned short *)x100t_fx_actions[ACT_FAV_QUESTION], words, 0, LIBRARY_LABEL_CHARS);
    replaced_note((unsigned short *)x100t_fx_actions[ACT_FAV_NOTE], slot, 0);
}

/* The slot now holds saved settings the user confirmed, so its favorite, which would win every recall, is removed. The
 * recipe file stays in the library. A failed write leaves the favorite as it was. */
void fx_favorite_release(int slot)
{
    if (!fx_favorite_holds(slot))
        return;
    fav_slot = slot;
    fav_remove = 1;
    fav_file[0] = 0;
    fx_favorite_request();
}
#endif

/* The confirmation's question and note for slot `slot` (the slot's choice key). */
void fx_favorite_prepare(int slot)
{
    unsigned short *question = (unsigned short *)x100t_fx_actions[ACT_FAV_QUESTION];
    unsigned short *note = (unsigned short *)x100t_fx_actions[ACT_FAV_NOTE];
    unsigned int last = x100t_fx_library[LIB_LAST], n;
    char words[24];
    const char *head;
    fav_slot = slot >= 0 && slot < SLOTS ? slot : -1;
    fav_remove = 0;
    fav_file[0] = 0;
    if (fav_slot < 0 || !last || last > library_count) {
        put_text(question, "APPLY A RECIPE FIRST", 0, LIBRARY_LABEL_CHARS);
        put_text(note, "NOTHING WILL CHANGE", 0, LIBRARY_LABEL_CHARS);
        fav_slot = -1;
        return;
    }
    copy_name(fav_file, library_files[last - 1]);
    fav_remove = assigned[fav_slot][0] && same_file(assigned[fav_slot], fav_file);
    head = fav_remove ? "REMOVE FROM C" : assigned[fav_slot][0] ? "REPLACE C" : "ASSIGN TO C";
    for (n = 0; head[n]; ++n)
        words[n] = head[n];
    words[n++] = (char)('1' + fav_slot);
#ifdef X100T_FAVORITE_GUARD
    if (!fav_remove && assigned[fav_slot][0]) {         /* M87: REPLACE C3?, then what is replaced and what replaces it */
        words[n++] = '?';
        words[n] = 0;
        put_text(question, words, 0, LIBRARY_LABEL_CHARS);
        replaced_note(note, fav_slot, x100t_fx_library_plan.texts[last - 1][0]);
        return;
    }
#endif
    words[n++] = ' ';
    words[n++] = 'O';
    words[n++] = 'K';
    words[n++] = '?';
    words[n] = 0;
    put_text(question, words, 0, LIBRARY_LABEL_CHARS);
    if (note) {
        const unsigned short *name = x100t_fx_library_plan.texts[last - 1][0];
        for (n = 0; name && name[n] && n < LIBRARY_LABEL_CHARS; ++n)
            note[n] = name[n];
        note[n] = 0;
    }
}

void fx_favorite_request(void)
{
    if (fav_slot < 0) {
        ++x100t_fx_actions[ACT_FAV_REFUSED];
        x100t_fx_actions[ACT_FAV_STATUS] = (unsigned int)FAV_NO_RECIPE;
        return;
    }
#ifdef X100T_SLOT_NAMES
    if (x100t_fx_actions[ACT_FAV_STAGE] != FAV_IDLE) {          /* a name is being written */
        ++x100t_fx_actions[ACT_FAV_REFUSED];
        x100t_fx_actions[ACT_FAV_STATUS] = (unsigned int)FAV_BUSY;
        return;
    }
#endif
    x100t_fx_actions[ACT_FAV_SLOT] = (unsigned int)fav_slot;
    x100t_fx_actions[ACT_FAV_STAGE] = FAV_PENDING;
}

#ifdef X100T_SLOT_NAMES
static int fav_naming;
static char names_new[SLOTS][SLOT_NAME_BYTES];
void fx_slot_named(int status);

/* CUSTOM SETTING NAMES' SET (x100t_text_entry.c): an empty text removes the name. 0 queued, else a refusal. */
int fx_slot_name_request(unsigned int slot, const volatile char *name, unsigned int n)
{
    unsigned int s, i;
    char next[SLOT_NAME_BYTES];
    if (x100t_fx_actions[ACT_FAV_STAGE] != FAV_IDLE)
        return FAV_BUSY;
    for (i = 0; i < SLOT_NAME_BYTES; ++i)
        next[i] = i < n ? name[i] : 0;
    if (slot >= SLOTS || (n && !slot_name_valid(next, n)))
        return FAV_SETTINGS;
    for (s = 0; s < SLOTS; ++s)
        for (i = 0; i < SLOT_NAME_BYTES; ++i)
            names_new[s][i] = s == slot ? next[i] : slot_names[s][i];
    fav_naming = 1;
    fav_remove = 0;
    fav_slot = (int)slot;
    x100t_fx_actions[ACT_FAV_STAGE] = FAV_PENDING;
    return 0;
}
#endif

int fx_favorite_pending(void)
{
    return x100t_fx_actions[ACT_FAV_STAGE] == FAV_PENDING;
}

static void fav_done(int status)
{
    x100t_fx_actions[ACT_FAV_STATUS] = (unsigned int)status;
    if (status)
        ++x100t_fx_actions[ACT_FAV_FAILED];
    x100t_fx_actions[ACT_FAV_STAGE] = FAV_IDLE;
#ifdef X100T_SLOT_NAMES
    if (fav_naming) {
        fav_naming = 0;
        fx_slot_named(status);
    }
#endif
    save_finished();
}

/* The new SETTINGS.JSN: the old text with its "recipes" member's value (M87: or "custom_names"') replaced, or the member
 * added, as save_text. */
#ifdef X100T_SLOT_NAMES
static int fav_naming;                  /* the pending write is a C1-C7 name, not a favorite */
static char names_new[SLOTS][SLOT_NAME_BYTES];
#define FAV_MEMBER (fav_naming ? "custom_names" : "recipes")
#define FAV_VALUE(s) (fav_naming ? names_new[s] : slots[s])
static unsigned int fav_member(unsigned int at, const char *before)
{
    at = put(at, before);
    at = put(at, FAV_MEMBER);
    return put(at, "\": ");
}
#define fav_only(at) fav_member(at, "{\n \"")
#define fav_added(at, empty) fav_member(at, empty ? "\"" : ",\n \"")
#else
#define FAV_MEMBER "recipes"
#define FAV_VALUE(s) slots[s]
#define fav_only(at) put(at, "{\n \"recipes\": ")
#define fav_added(at, empty) put(at, empty ? "\"recipes\": " : ",\n \"recipes\": ")
#endif
static unsigned int fav_recipes_object(unsigned int at, const char (*slots)[NAME_BYTES])
{
    unsigned int s, first = 1;
    at = put(at, "{");
    for (s = 0; s < SLOTS; ++s) {
        char key[4] = "c1";
        if (!FAV_VALUE(s)[0])
            continue;
        key[1] = (char)('1' + s);
        at = put(at, first ? "\n  \"" : ",\n  \"");
        at = put(at, key);
        at = put(at, "\": \"");
        at = put(at, FAV_VALUE(s));
        at = put(at, "\"");
        first = 0;
    }
    return put(at, first ? "}" : "\n }");
}

static char fav_slots[SLOTS][NAME_BYTES];

static unsigned int fav_rewrite(int have_text)
{
    unsigned int at = 0, i;
    int count, value = -1, k;
    for (k = 0; k < SLOTS; ++k)
        copy_name(fav_slots[k], assigned[k]);
#ifdef X100T_SLOT_NAMES
    if (fav_naming)
        ;
    else
#endif
    if (fav_remove)
        fav_slots[fav_slot][0] = 0;
    else
        copy_name(fav_slots[fav_slot], fav_file);
    if (!have_text) {
        at = fav_only(0);
        at = fav_recipes_object(at, (const char (*)[NAME_BYTES])fav_slots);
        at = put(at, "\n}\n");
        return at < SAVE_TEXT_BYTES - 1 ? at : 0;
    }
    count = parse();
    if (count < 1 || tokens[0].type != JSMN_OBJECT)
        return 0;
    for (k = 1; k + 1 < count; k = after(k + 1, count))
        if (exact(&tokens[k], FAV_MEMBER)) {
            value = k + 1;
            break;
        }
    if (value >= 0) {
        for (i = 0; i < (unsigned int)tokens[value].start; ++i)
            save_text[at++] = text[i];
        at = fav_recipes_object(at, (const char (*)[NAME_BYTES])fav_slots);
        for (i = (unsigned int)tokens[value].end; i < (unsigned int)read_length && at < SAVE_TEXT_BYTES - 1; ++i)
            save_text[at++] = text[i];
    } else {
        unsigned int close = (unsigned int)tokens[0].end - 1, j;
        int empty = 1;
        for (j = (unsigned int)tokens[0].start + 1; j < close; ++j)
            if ((unsigned char)text[j] > ' ')
                empty = 0;
        for (i = 0; i < close; ++i)
            save_text[at++] = text[i];
        at = fav_added(at, empty);
        at = fav_recipes_object(at, (const char (*)[NAME_BYTES])fav_slots);
        at = put(at, "\n");
        for (i = close; i < (unsigned int)read_length && at < SAVE_TEXT_BYTES - 1; ++i)
            save_text[at++] = text[i];
    }
    return at < SAVE_TEXT_BYTES - 1 ? at : 0;
}

static void fav_applied(void)
{
    int k, position;
    unsigned int i;
#ifdef X100T_SLOT_NAMES
    if (fav_naming) {
        for (k = 0; k < SLOTS; ++k)
            for (i = 0; i < SLOT_NAME_BYTES; ++i)
                slot_names[k][i] = names_new[k][i];
        favorite_labels();
        return;
    }
#endif
    for (k = 0; k < SLOTS; ++k) {
        int changed = !same_file(assigned[k], fav_slots[k]) || (!assigned[k][0]) != (!fav_slots[k][0]);
        if (!changed)
            continue;
        copy_name(assigned[k], fav_slots[k]);
        for (i = 0; i < NAME_BYTES; ++i)
            x100t_fx_file.sets[k].recipe[i] = assigned[k][i];
        position = position_of(assigned[k]);
        if (!assigned[k][0])
            x100t_fx_recipes[k].valid = 0;
        else if (position >= 0)
            x100t_fx_recipes[k] = library[position];
    }
    for (i = 0; i < library_count; ++i)
        relabel(i);
    favorite_labels();
    ++x100t_fx_actions[fav_remove ? ACT_FAV_REMOVED : ACT_FAV_ASSIGNED];
}

static void fav_verified(int status)
{
    unsigned int i;
    (void)status;
    if (read_length != (int)save_length) {
        fav_done(FAV_VERIFY);
        return;
    }
    for (i = 0; i < save_length; ++i)
        if (text[i] != save_text[i]) {
            fav_done(FAV_VERIFY);
            return;
        }
    fav_applied();
    fav_done(FAV_OK);
}
static void fav_did_verify(int status, int bytes)
{
    read_length = status ? 0 : bytes;
    if (status)
        storage_submit_handle(fav_verified, handle);
    else
        storage_entry_async(fav_verified, handle, 0, 0);
}
static void fav_opened_verify(int status, int value)
{
    if (status) {
        fav_done(status);
        return;
    }
    handle = value;
    storage_read_async_wrapper(fav_did_verify, handle, TEXT_BYTES, text);
}
static void fav_closed(int status)
{
    if (status || save_written != save_length) {
        fav_done(status ? status : FAV_VERIFY);
        return;
    }
    make_path("", "SETTINGS.JSN");
    storage_open_file_async(fav_opened_verify, path, 0);
}
static void fav_did_write(int status, int bytes)
{
    save_written = status ? 0 : (unsigned int)bytes;
    x100t_fx_actions[ACT_FAV_BYTES] = save_written;
    if (status)
        storage_submit_handle(fav_closed, handle);
    else
        storage_entry_async(fav_closed, handle, 0, 0);
}
static void fav_opened_write(int status, int value)
{
    if (status) {
        fav_done(status);
        return;
    }
    handle = value;
    storage_write_file_async(fav_did_write, handle, (int)save_length, save_text);
}
static void fav_write(int have_text)
{
    save_length = fav_rewrite(have_text);
    if (!save_length) {
        fav_done(have_text ? FAV_SETTINGS : FAV_TOO_LONG);
        return;
    }
    make_path("", "SETTINGS.JSN");
    storage_open_file_async(fav_opened_write, path, 1);
}
#ifdef X100T_FAVORITE_GUARD
static void fav_opened_backup(int status, int value);
static void fav_backup_closed(int status)
{
    if (status || save_written != (unsigned int)read_length) {     /* SETTINGS.JSN has not been touched */
        fav_done(status ? status : FAV_VERIFY);
        return;
    }
    fav_write(1);
}
static void fav_backup_did_write(int status, int bytes)
{
    save_written = status ? 0 : (unsigned int)bytes;
    if (status)
        storage_submit_handle(fav_backup_closed, handle);
    else
        storage_entry_async(fav_backup_closed, handle, 0, 0);
}
static void fav_backup_opened(int status, int value)
{
    if (status) {
        fav_done(status);
        return;
    }
    handle = value;
    storage_write_file_async(fav_backup_did_write, handle, read_length, text);
}
#endif
static void fav_closed_read(int status)
{
    (void)status;
#ifdef X100T_FAVORITE_GUARD
    if (read_length < TEXT_BYTES) {
        int usable = settings_usable();
        if (usable && settings_backup) {            /* read from the backup, which stays until SETTINGS.JSN is whole again */
            fav_write(1);
            return;
        }
        if (usable || !settings_backup) {
            settings_backup = 1;
            make_path("", "SETTINGS.BAK");
            storage_open_file_async(usable ? fav_backup_opened : fav_opened_backup, path, usable);
            return;
        }
    }
#endif
    if (read_length <= 0 || read_length >= TEXT_BYTES) {
        fav_done(read_length >= TEXT_BYTES ? FAV_TOO_LONG : FAV_SETTINGS);
        return;
    }
    fav_write(1);
}
static void fav_did_read(int status, int bytes)
{
    read_length = status ? 0 : bytes;
    if (status)
        storage_submit_handle(fav_closed_read, handle);
    else
        storage_entry_async(fav_closed_read, handle, 0, 0);
}
#ifdef X100T_FAVORITE_GUARD
static void fav_opened_backup(int status, int value)
{
    if (status) {
        fav_done(FAV_SETTINGS);
        return;
    }
    handle = value;
    storage_read_async_wrapper(fav_did_read, handle, TEXT_BYTES, text);
}
#endif
static void fav_write_new(int status)
{
    (void)status;   /* an existing folder is not a failure; the open reports a real one */
    fav_write(0);
}
static void fav_opened_read(int status, int value)
{
    if (status) {                       /* no SETTINGS.JSN yet: the save creates one with this member only */
        make_path("", "");
        path[10] = 0;
        storage_submit_name(fav_write_new, path, 0);
        return;
    }
    handle = value;
    storage_read_async_wrapper(fav_did_read, handle, TEXT_BYTES, text);
}

void fx_favorite_run(void (*done)(void))
{
    save_finished = done;
    x100t_fx_actions[ACT_FAV_STAGE] = FAV_WRITING;
    if (storage_check_media_ready(0)) {
        fav_done(FAV_NO_CARD);
        return;
    }
#ifdef X100T_FAVORITE_GUARD
    settings_backup = 0;
#endif
    make_path("", "SETTINGS.JSN");
    storage_open_file_async(fav_opened_read, path, 0);
}

int fx_library_apply(unsigned int position)
{
    const struct fx_recipe *recipe;
    unsigned int i, global;
    if (!films_ready || position >= library_count || !library[position].valid) {
        ++x100t_fx_library[LIB_APPLY_REFUSED];
        return 0;
    }
    recipe = &library[position];
#ifdef X100T_FILM_ROLL
    if (x100t_roll_locked()) {          /* M87: a locked roll's recipe */
        ++x100t_fx_library[LIB_APPLY_REFUSED];
        return 0;
    }
#endif
    if (!fx_recipe_apply_stock(recipe)) {
        ++x100t_fx_library[LIB_APPLY_REFUSED];
        return 0;
    }
    ((void (*)(void))APPLY_CURRENT_SETTINGS)();
    global = fx_global_values();                    /* M66 SETTING CONTROL: GLOBAL groups stay as they are */
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        if (!(global >> i & 1u))
            fx_settings_changed(i, recipe->values[i]);
    fx_film_fallback();
    fx_film_rows_follow();
    ++x100t_fx_library[LIB_APPLIED];
    x100t_fx_library[LIB_LAST] = position + 1;
    active_set(library_files[position]);       /* M67: the active recipe */
    return 1;
}

/* Slots in ID order, each with the one file that claimed it. Rows publish in this order. */
static void next_film(void)
{
    while (++card < FILM_CARDS) {
        const char *name = fx_card_file(card);
        if (name) {
            make_path("FILMS\\", name);
            storage_open_file_async(opened, path, 0);
            return;
        }
    }
    slot = -1;
#ifdef X100T_FAVORITE_GUARD
    settings_backup = 0;
#endif
    make_path("", "SETTINGS.JSN");
    storage_open_file_async(opened, path, 0);
}

static void films_listed(int status)
{
    (void)status;
    card = -1;
    next_film();
}

/* A load replaces the last one: its card films, their rows and tile icons, and the recipes leave before anything is
 * read, so a film that fails now cannot keep an old row or recipe. Processing of a selected card film follows stock
 * until its file loads again, as in Jake's film_loader.c. */
static void forget(void)
{
    unsigned int t, w;
    int i;
    films_ready = 0;
    also_keep = -1;
    x100t_film_card_valid = 0;
    for (t = 0; t < x100t_fx_card_plan.tables; ++t) {
        const struct card_table *table = &x100t_fx_card_plan.table[t];
        unsigned int i;
        if (pristine_ready && table->count <= BASE_ROWS_MAX)     /* undo any built-in hiding of the last load */
            for (i = 0; i < table->count; ++i) {
                table->children[i * 2] = pristine_children[t][i * 2];
                table->children[i * 2 + 1] = pristine_children[t][i * 2 + 1];
                for (w = 0; w < RECORD_WORDS; ++w)
                    table->records[i * RECORD_WORDS + w] = pristine_records[t][i * RECORD_WORDS + w];
            }
        table->children[table->count * 2] = MENU_END;
        table->children[table->count * 2 + 1] = 0;
        for (w = 0; w < RECORD_WORDS; ++w)
            table->records[table->count * RECORD_WORDS + w] = 0xffffffffu;
        visible_rows[t] = table->count;
    }
    cards_published = 0;
    hidden_cards = 0;
    hidden_builtin = 0;
    library_count = 0;                  /* M49: the library leaves with the rest and is listed again */
    active_set(0);                      /* M67: a recipe of the card that was there is no longer active */
    library_entry = -1;
    publish_library();
    for (i = 0; i < FILM_CARDS; ++i)
        x100t_fx_tile_icons[CARD_FIRST_VALUE + i] = 0;
    for (i = 0; i < SLOTS; ++i) {
        x100t_fx_recipes[i].valid = 0;
        assigned[i][0] = 0;
#ifdef X100T_SLOT_NAMES
        slot_names[i][0] = 0;
#endif
    }
}

/* The listing first, then the films it found, then SETTINGS.JSN and the recipes it assigns. */
void fx_films_load(void (*done)(void))
{
    finished = done;
    forget();
    fx_directory_scan(films_listed);
}

/* A saved card film whose file is gone: selection and labels follow what processing already does, PROVIA.
 * The slot keeps its value, so the film returns with its card. */
void fx_film_fallback(void)
{
    int film;
    if (!films_ready)
        return;
    film = ((int (*)(int, int, int, int))READ_PROFILE_VALUE)(FILM_SETTING, 0, 0, FX_CURRENT_SET);
    if (film < CARD_FIRST_VALUE || film >= CARD_FIRST_VALUE + FILM_CARDS || x100t_film_card_valid >> (film - CARD_FIRST_VALUE) & 1)
        return;
    profile_write(FILM_SETTING, 0);
    profile_write(FILM_SET_SETTING, 0);
    fx_recipe_flush();
    ++x100t_fx_profile_counts[COUNT_FILM_FALLBACK];
}

const struct fx_recipe *fx_recipe_for(int index)
{
    return index >= 0 && index < SLOTS && x100t_fx_recipes[index].valid ? &x100t_fx_recipes[index] : 0;
}

/* M53 DUPLICATE RECIPE and DELETE RECIPE (X100T_M53_NATIVE_RECIPE_EDITOR.md): two action rows after FAVORITE RECIPES,
 * listed while the library holds a recipe, whose choices are the library's own rows (the same label texts). OK on a
 * recipe opens stock's confirmation; OK on OK queues the operation for the settings tick.
 * - DUPLICATE: the chosen file's bytes, read whole, are written as the next free RECnnnnn.JSN through SAVE CURRENT
 *   SETTINGS' route (probe, create, write, close, read back, compare, insert). Every field is kept, including any this
 *   body does not apply; the display name is the original's (equal names are allowed, as on the host). The original is
 *   only read.
 * - DELETE: refused while a favorite (C1-C7) names the file, so SETTINGS.JSN never holds a broken reference; the note
 *   says which slot. Otherwise stock's path delete request (0x99a4a8, X70's storage_request_delete_path, 39 of 40 words
 *   equal), then the file must fail to open; only then does the row leave the library. A failed delete changes nothing.
 * Words per action in x100t_fx_manage (base 0 DUPLICATE, 64 DELETE): node, title, question and note text addresses,
 * text pairs (4-23), SHOOTING list pair (24, 25) and record (26-33), children (34); report from 40. M64: UPDATE RECIPE's
 * block is x100t_fx_update, the same layout, with its own report words from 48 (bytes written, restores, UPDATE.BAK
 * delete status, step: 1 backup, 2 replace). */
void storage_request_delete_path(void (*callback)(int), const char *path);
enum { MAN_NODE, MAN_TITLE, MAN_QUESTION, MAN_NOTE, MAN_PAIRS, MAN_PAIR = 24, MAN_RECORD = 26, MAN_CHILDREN = 34,
       MAN_DONE = 40, MAN_REFUSED, MAN_FAILED, MAN_STATUS, MAN_STAGE, MAN_POSITION, MAN_NUMBER, MAN_PLANNED,
       MAN_STRIDE = 64 };
enum { MANAGE_DUPLICATE, MANAGE_DELETE, MANAGE_UPDATE, MANAGE_UNSELECT, MANAGE_COMPARE };     /* M67: the last two */
enum { MAN_OK, MAN_NO_CARD = -40, MAN_FULL = -41, MAN_FAVORITE = -42, MAN_READ = -43, MAN_STILL_THERE = -44,
       MAN_NO_RECIPE = -45, MAN_NUMBERS = -46, MAN_VERIFY = -47, MAN_BACKUP = -48, MAN_RESTORE = -49, MAN_SERIALIZE = -50,
       MAN_NOT_CURRENT = -51, MAN_BUSY = -52 };     /* M67 */
enum { MAN_UPDATE_BYTES = 48, MAN_UPDATE_RESTORES, MAN_UPDATE_BAK, MAN_UPDATE_STAGE_WORD, MAN_GLOBAL_KEPT };
static int manage_kind = -1, manage_pending;
static unsigned int manage_position;
/* M76 RENAME RECIPE: an UPDATE RECIPE transaction whose new text is the original with only its name replaced */
static int rename_active;
static char rename_to[RENAME_BYTES];
static unsigned int rename_to_length;
static void (*manage_finished)(void);

static volatile unsigned int *manage_words(int kind)
{
    return kind == MANAGE_UPDATE ? x100t_fx_update : kind > MANAGE_UPDATE ? &x100t_fx_select[(kind - MANAGE_UNSELECT) * MAN_STRIDE] :
        &x100t_fx_manage[kind * MAN_STRIDE];
}

static void manage_note(int kind, const char *a, const char *b)
{
    put_text((unsigned short *)manage_words(kind)[MAN_NOTE], a, b, LIBRARY_LABEL_CHARS);
}

static int favorite_of(const char *file)
{
    int i;
    for (i = 0; i < SLOTS; ++i)
        if (assigned[i][0] && same_file(assigned[i], file))
            return i;
    return -1;
}

/* The next free number: above the highest RECnnnnn.JSN seen on the card and in the library. */
static unsigned int next_number(void)
{
    unsigned int best = fx_library_highest_saved(), i, n, k;
    for (i = 0; i < library_count; ++i) {
        const char *f = library_files[i];
        if ((f[0] | 32) != 'r' || (f[1] | 32) != 'e' || (f[2] | 32) != 'c' || f[8] != '.')
            continue;
        for (n = 0, k = 3; k < 8 && f[k] >= '0' && f[k] <= '9'; ++k)
            n = n * 10 + (unsigned int)(f[k] - '0');
        if (k == 8 && n > best)
            best = n;
    }
    return best + 1;
}

/* M67 UNSELECT RECIPE (X100T_M67_ACTIVE_RECIPE.md): its choices are the library's rows; OK on the active recipe's row
 * clears the active recipe and nothing else (no setting, file, favorite or GLOBAL value changes). On any other row,
 * or with none active, the note names the active recipe (or says there is none) and OK is refused. */
static void unselect_prepare(int position)
{
    if (!active_file[0])
        manage_note(MANAGE_UNSELECT, "NO RECIPE IS SELECTED", 0);
    else if (!same_file(active_file, library_files[position]))
        manage_note(MANAGE_UNSELECT, "SELECTED: ", active_file);
    else {
        manage_note(MANAGE_UNSELECT, "FILE ", active_file);
        x100t_fx_select[MAN_PLANNED] = 1;
    }
}

/* M67 COMPARE WITH CURRENT (X100T_M67_RECIPE_COMPARISON.md), read only. The live settings are written as SAVE CURRENT
 * SETTINGS would write them (serialize_titled; nothing is saved) and read back by the recipe parser, then compared with
 * the chosen recipe. A stock value the recipe does not hold is not compared (applying the recipe leaves that setting as
 * it is), nor an AUTO ISO (it has no applied form here); an effect value it does not hold reads as its default, as
 * applying it does (M57). A difference in a GLOBAL group (SETTING CONTROL) is counted apart: applying the recipe would
 * not change it. The question gives the counts, the note the items. Nothing is applied or written. Report from word 48
 * of its block: differing items, GLOBAL items (bit masks in compare_names order), comparisons made. */
#define COMPARE_ITEMS 22
#define COMPARE_REPORT 48
static const char *const compare_names[COMPARE_ITEMS] = {
    "FILM", "ISO", "DR", "WB", "WB SHIFT", "HIGHLIGHT", "SHADOW", "COLOR", "SHARPNESS", "NR",
    "GRAIN", "HALATION", "CHROME", "FX BLUE", "CLARITY", "LEAKS", "BORDERS", "STAMP", "NEGATIVE", "MONO", "VIGNETTE",
    "SMOOTH SKIN"};                                                     /* M82 */
static const unsigned char stock_item[FX_STOCK_COUNT] = {1, 2, 3, 3, 4, 4, 5, 6, 7, 8, 9};
static const unsigned char effect_item[FX_EFFECT_COUNT] = {10, 10, 11, 11, 12, 13, 11, 14, 15, 15, 15, 16, 16, 17, 17, 17, 17,
                                                           18, 19, 19, 5, 6,    /* M72: half steps compare as HIGHLIGHT, SHADOW */
                                                           20,                  /* M79 VIGNETTE */
                                                           21};                 /* M82 SMOOTH SKIN */

static unsigned int put_count(char *to, unsigned int at, unsigned int n)
{
    if (n >= 10u)
        to[at++] = (char)('0' + n / 10u);
    to[at++] = (char)('0' + n % 10u);
    return at;
}

static unsigned int put_chars(char *to, unsigned int at, const char *s)
{
    while (*s)
        to[at++] = *s++;
    return at;
}

static unsigned int items(unsigned int mask)
{
    unsigned int n = 0;
    for (; mask; mask &= mask - 1u)
        ++n;
    return n;
}

/* The items' names in order while they fit, leaving room for " +n" for the rest. */
static void compare_list(char *to, unsigned int mask)
{
    unsigned int at = 0, left = 0, i, n;
    for (i = 0; i < COMPARE_ITEMS; ++i) {
        if (!(mask >> i & 1u))
            continue;
        for (n = 0; compare_names[i][n]; ++n)
            ;
        if (!left && at + (at ? 2u : 0u) + n + 3u <= LIBRARY_LABEL_CHARS) {
            if (at)
                at = put_chars(to, at, ", ");
            at = put_chars(to, at, compare_names[i]);
        } else {
            ++left;
        }
    }
    if (left) {
        at = put_chars(to, at, " +");
        at = put_count(to, at, left);
    }
    to[at] = 0;
}

static void compare_texts(const char *question, const char *note)
{
    volatile unsigned int *report = x100t_fx_select + MAN_STRIDE;
    put_text((unsigned short *)report[MAN_QUESTION], question, 0, LIBRARY_LABEL_CHARS);
    put_text((unsigned short *)report[MAN_NOTE], note, 0, LIBRARY_LABEL_CHARS);
}

static void compare_prepare(int position)
{
    volatile unsigned int *report = x100t_fx_select + MAN_STRIDE;
    const struct fx_recipe *recipe = &library[position];
    struct fx_recipe live;
    unsigned int differ = 0, global = 0, global_mask = fx_global_values(), i, at, length;
    unsigned int omitted = x100t_fx_actions[ACT_SAVE_OMITTED];
    int count;
    char question[LIBRARY_LABEL_CHARS + 1], note[LIBRARY_LABEL_CHARS + 1];
    if (!films_ready || manage_pending || x100t_fx_actions[ACT_SAVE_STAGE] != SAVE_IDLE || x100t_fx_actions[ACT_FAV_STAGE] != FAV_IDLE) {
        report[MAN_STATUS] = (unsigned int)MAN_BUSY;          /* the card's text buffers are in use */
        compare_texts("NOT COMPARED", "THE CARD IS BUSY");
        return;
    }
    if (!recipe->valid) {
        report[MAN_STATUS] = (unsigned int)MAN_NO_RECIPE;
        compare_texts("NOT COMPARED", "RECIPE NOT LOADED");
        return;
    }
    length = serialize_titled("", 0, 0u);
    x100t_fx_actions[ACT_SAVE_OMITTED] = omitted;            /* SAVE's report is not this */
    for (i = 0; i < length; ++i)
        text[i] = save_text[i];
    text[length] = 0;
    read_length = (int)length;
    if (!length || !parse_into(&live, &count)) {
        report[MAN_STATUS] = (unsigned int)MAN_SERIALIZE;
        compare_texts("NOT COMPARED", "LIVE SETTINGS UNREADABLE");
        return;
    }
    if (recipe->has_film && (!live.has_film || live.film != recipe->film))
        differ |= 1u;
    for (i = 0; i < FX_STOCK_COUNT; ++i)
        if (recipe->stock_mask >> i & 1u && !(i == FX_STOCK_ISO && recipe->auto_preset) &&
            (!(live.stock_mask >> i & 1u) || live.inputs[i] != recipe->inputs[i]))
            differ |= 1u << stock_item[i];
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        if (recipe->values[i] != x100t_fx_values[i]) {
            if (global_mask >> i & 1u)
                global |= 1u << effect_item[i];
            else
                differ |= 1u << effect_item[i];
        }
    report[COMPARE_REPORT] = differ;
    report[COMPARE_REPORT + 1] = global;
    ++report[COMPARE_REPORT + 2];
    report[MAN_STATUS] = MAN_OK;
    if (!differ && !global) {
        at = put_chars(question, 0, "SAME AS CURRENT");
    } else {
        at = put_count(question, 0, items(differ));
        at = put_chars(question, at, " DIFFERENT");
        if (global) {
            at = put_chars(question, at, ", ");
            at = put_count(question, at, items(global));
            at = put_chars(question, at, " GLOBAL");
        }
    }
    question[at] = 0;
    compare_list(note, differ ? differ : global);
    compare_texts(question, note);
}

void fx_manage_prepare(int kind, int position)
{
    volatile unsigned int *report = manage_words(kind);
    char file[NAME_BYTES];
    int favorite;
    manage_kind = kind;
    manage_position = (unsigned int)position;
    report[MAN_POSITION] = (unsigned int)position;
    report[MAN_PLANNED] = 0;
    if (storage_check_media_ready(0)) {
        manage_note(kind, "NO CARD", 0);
        return;
    }
    if (position < 0 || (unsigned int)position >= library_count) {
        manage_note(kind, "NO RECIPE", 0);
        return;
    }
    if (kind == MANAGE_UNSELECT) {
        unselect_prepare(position);
        return;
    }
    if (kind == MANAGE_COMPARE) {
        compare_prepare(position);
        return;
    }
    if (kind == MANAGE_DUPLICATE) {
        unsigned int number = next_number();
        if (library_count >= LIBRARY_MAX) {
            manage_note(kind, "LIBRARY FULL: 32 RECIPES", 0);
            return;
        }
        if (number > 99999) {
            manage_note(kind, "NO FREE RECIPE NUMBER", 0);
            return;
        }
        file_name(file, number);
        manage_note(kind, "AS ", file);
        report[MAN_PLANNED] = number;
        return;
    }
    if (kind == MANAGE_UPDATE) {        /* M64: a favorite's file is updated too; C1-C7 keep naming it */
        manage_note(kind, "FILE ", library_files[position]);
        report[MAN_PLANNED] = 1;
        return;
    }
    favorite = favorite_of(library_files[position]);
    if (favorite >= 0) {
        char slot[3] = {'C', (char)('1' + favorite), 0};
        manage_note(kind, slot, " USES IT: REMOVE IT FIRST");
        return;
    }
    manage_note(kind, "FILE ", library_files[position]);
    report[MAN_PLANNED] = 1;
}

void fx_manage_request(int kind)
{
    volatile unsigned int *report = manage_words(kind);
    if (kind == MANAGE_COMPARE) {               /* M67: read only; OK closes the comparison */
        ++report[MAN_DONE];
        return;
    }
    if (kind == MANAGE_UNSELECT) {              /* M67: clears the active recipe, nothing else */
        if (kind != manage_kind || !report[MAN_PLANNED]) {
            ++report[MAN_REFUSED];
            report[MAN_STATUS] = (unsigned int)MAN_NOT_CURRENT;
            return;
        }
        active_set(0);
        report[MAN_PLANNED] = 0;
        report[MAN_STATUS] = MAN_OK;
        ++report[MAN_DONE];
        return;
    }
    if (kind != manage_kind || !report[MAN_PLANNED]) {
        int favorite = manage_position < library_count ? favorite_of(library_files[manage_position]) : -1;
        ++report[MAN_REFUSED];
        report[MAN_STATUS] = (unsigned int)(storage_check_media_ready(0) ? MAN_NO_CARD : favorite >= 0 && kind == MANAGE_DELETE ?
                                            MAN_FAVORITE : manage_position >= library_count ? MAN_NO_RECIPE : MAN_FULL);
        return;
    }
    manage_pending = 1;
    report[MAN_STAGE] = SAVE_PENDING;
}

int fx_manage_pending(void)
{
    return manage_pending;
}

static void manage_done(int status)
{
    volatile unsigned int *report = manage_words(manage_kind);
    report[MAN_STATUS] = (unsigned int)status;
    ++report[status ? MAN_FAILED : MAN_DONE];
    report[MAN_STAGE] = SAVE_IDLE;
    report[MAN_PLANNED] = 0;
    manage_pending = 0;
    if (rename_active) {
        rename_active = 0;
        fx_text_renamed(status);
    }
    manage_finished();
}

/* M76 RENAME RECIPE (SET on its page, x100t_text_entry.c): queued as an UPDATE RECIPE of that row whose new text is the
 * original with its name replaced (rename_serialize), so it takes UPDATE's whole contract: UPDATE.BAK written and
 * verified first, the file replaced, read back, compared and parsed, the original rewritten on any failure, and only a
 * verified file changes the library row and the C1-C7 recipes that name it. Its words report as UPDATE's; the outcome
 * also reaches the page (fx_text_renamed). */
int fx_rename_request(unsigned int position, const volatile char *name, unsigned int length)
{
    unsigned int i;
    if (manage_pending)
        return MAN_BUSY;
    if (storage_check_media_ready(0))
        return MAN_NO_CARD;
    if (position >= library_count)
        return MAN_NO_RECIPE;
    if (!length || length >= RENAME_BYTES)
        return MAN_SERIALIZE;
    for (i = 0; i < length; ++i) {
        if (!rename_character(name[i]))
            return MAN_SERIALIZE;
        rename_to[i] = name[i];
    }
    rename_to[length] = 0;
    rename_to_length = length;
    rename_active = 1;
    manage_kind = MANAGE_UPDATE;
    manage_position = position;
    x100t_fx_update[MAN_POSITION] = position;
    x100t_fx_update[MAN_PLANNED] = 1;
    x100t_fx_update[MAN_STAGE] = SAVE_PENDING;
    manage_pending = 1;
    return 0;
}

/* M77: whether a library recipe other than `except` already has this exact name. Names the page cannot show (cached
 * as -1) hold a character outside its set, so they never equal a name it entered. */
int fx_name_taken(const volatile char *name, unsigned int length, int except)
{
    unsigned int position, i;
    for (position = 0; position < library_count; ++position) {
        if ((int)position == except || rename_lengths[position] != (int)length)
            continue;
        for (i = 0; i < length && rename_names[position][i] == name[i]; ++i)
            ;
        if (i == length)
            return 1;
    }
    return 0;
}

/* M77 naming at creation: SAVE CURRENT SETTINGS with a display name. The file is the next free RECnnnnn.JSN exactly as
 * an ordinary save (fx_recipe_save_prepare: never an existing name; the open is probed first), so the storage identity
 * stays separate from the name, and the text is the same recipe object with "name" set to the entered text. The
 * outcome reaches the page (fx_text_saved) as well as SAVE's own words. */
int fx_save_named_request(const volatile char *name, unsigned int length)
{
    unsigned int i;
    if (x100t_fx_actions[ACT_SAVE_STAGE] != SAVE_IDLE || save_named)
        return SAVE_BUSY;
    if (!length || length >= RENAME_BYTES)
        return SAVE_SERIALIZE;
    for (i = 0; i < length; ++i) {
        if (!rename_character(name[i]))
            return SAVE_SERIALIZE;
        save_name[i] = name[i];
    }
    save_name[length] = 0;
    fx_recipe_save_prepare();
    if (!x100t_fx_actions[ACT_SAVE_PLANNED])
        return storage_check_media_ready(0) ? SAVE_NO_CARD : library_count >= LIBRARY_MAX ? SAVE_FULL : SAVE_NUMBERS;
    save_named = 1;
    fx_recipe_save_request();
    return 0;
}

/* DUPLICATE: the save route reports through SAVE's words; this records the outcome as the duplicate's. */
static void duplicate_saved(void)
{
    int status = (int)x100t_fx_actions[ACT_SAVE_STATUS];
    x100t_fx_manage[MAN_NUMBER] = status ? 0 : save_number;
    manage_done(status);
}
static void duplicate_read(int status)
{
    unsigned int i;
    (void)status;
    if (read_length <= 0 || read_length >= SAVE_TEXT_BYTES) {
        manage_done(MAN_READ);
        return;
    }
    save_length = (unsigned int)read_length;
    for (i = 0; i < save_length; ++i)
        save_text[i] = text[i];
    save_text[save_length] = 0;
    save_number = x100t_fx_manage[MAN_PLANNED];
    save_finished = duplicate_saved;
    x100t_fx_actions[ACT_SAVE_STAGE] = SAVE_WRITING;
    file_name(save_file, save_number);
    make_path("RECIPES\\", save_file);
    storage_open_file_async(save_probed, path, 0);
}
static void duplicate_did_read(int status, int bytes)
{
    read_length = status ? 0 : bytes;
    if (status)
        storage_submit_handle(duplicate_read, handle);
    else
        storage_entry_async(duplicate_read, handle, 0, 0);
}
static void duplicate_opened(int status, int value)
{
    if (status) {
        manage_done(MAN_READ);
        return;
    }
    handle = value;
    storage_read_async_wrapper(duplicate_did_read, handle, TEXT_BYTES, text);
}

/* DELETE: the file must be gone (fail to open) before the row leaves the library. */
static void delete_remove_row(void)
{
    unsigned int i, k, n;
    if (same_file(active_file, library_files[manage_position]))
        active_set(0);                  /* M67 */
    for (i = manage_position; i + 1 < library_count; ++i) {
        library[i] = library[i + 1];
        copy_name(library_files[i], library_files[i + 1]);
        rename_move(i, i + 1);
        for (k = 0; k < 2; ++k) {
            unsigned short *to = x100t_fx_library_plan.texts[i][k], *from = x100t_fx_library_plan.texts[i + 1][k];
            if (!to || !from)
                continue;
            for (n = 0; n <= LIBRARY_LABEL_CHARS && from[n]; ++n)
                to[n] = from[n];
            to[n] = 0;
        }
    }
    --library_count;
    library_files[library_count][0] = 0;
    publish_library();
}
static void delete_probe_closed(int status)
{
    (void)status;
    manage_done(MAN_STILL_THERE);
}
static void delete_probed(int status, int value)
{
    if (!status) {                      /* it still opens: the delete did not happen */
        handle = value;
        storage_entry_async(delete_probe_closed, handle, 0, 0);
        return;
    }
    delete_remove_row();
    manage_done(MAN_OK);
}
static void deleted(int status)
{
    if (status) {
        manage_done(status);
        return;
    }
    make_path("RECIPES\\", library_files[manage_position]);
    storage_open_file_async(delete_probed, path, 0);
}

/* M64 UPDATE RECIPE (X100T_M64_RECIPE_UPDATE.md): the chosen recipe's file gets the live settings, written as SAVE
 * CURRENT SETTINGS writes a new one, under the same RECnnnnn.JSN (or other) file name and with the recipe's own display
 * name. The original is read whole first and kept: written to RECIPES\UPDATE.BAK (read back and compared) before the
 * file is replaced, and in memory, so a write or verify failure rewrites the original bytes and the library row is
 * unchanged. Only a verified file replaces the row (and the C1-C7 recipes that name it); then UPDATE.BAK is deleted.
 * A power cut while the file is replaced leaves UPDATE.BAK on the card, which the library never lists (it is not a
 * .JSN), holding the original for the host. */
#define UPDATE_NAME_BYTES 64
static char update_original[TEXT_BYTES];
static unsigned int update_length;
static char update_name[UPDATE_NAME_BYTES];
static int update_status;

static void update_bak_path(void)
{
    make_path("RECIPES\\", "UPDATE.BAK");
}

/* The recipe's display name, raw from its JSON string (escapes kept), or the file title when it has none. */
static int update_take_name(int count)
{
    int token = member(0, count, "name"), n, i;
    if (token < 0 || tokens[token].type != JSMN_STRING) {
        for (i = 0; i < 8 && library_files[manage_position][i] && library_files[manage_position][i] != '.'; ++i)
            update_name[i] = library_files[manage_position][i];
        update_name[i] = 0;
        return 1;
    }
    n = tokens[token].end - tokens[token].start;
    if (n < 0 || n >= UPDATE_NAME_BYTES)
        return 0;
    for (i = 0; i < n; ++i)
        update_name[i] = text[tokens[token].start + i];
    update_name[n] = 0;
    return 1;
}

/* Last: UPDATE.BAK is deleted (a failure to delete it is reported, the update stands). */
static void update_bak_deleted(int status)
{
    x100t_fx_update[MAN_UPDATE_BAK] = (unsigned int)status;
    manage_done(update_status);
}
static void update_clean(int status)
{
    update_status = status;
    update_bak_path();
    storage_request_delete_path(update_bak_deleted, path);
}

/* The restore after a failed replace: the original bytes back, read back and compared. */
static void update_restore_verified(int status)
{
    unsigned int i;
    (void)status;
    if (read_length != (int)update_length) {
        manage_done(MAN_RESTORE);
        return;
    }
    for (i = 0; i < update_length; ++i)
        if (text[i] != update_original[i]) {
            manage_done(MAN_RESTORE);
            return;
        }
    update_clean(update_status);    /* restored: the library row and the file are the original's */
}
static void update_restore_did_read(int status, int bytes)
{
    read_length = status ? 0 : bytes;
    if (status)
        storage_submit_handle(update_restore_verified, handle);
    else
        storage_entry_async(update_restore_verified, handle, 0, 0);
}
static void update_restore_opened_read(int status, int value)
{
    if (status) {
        manage_done(MAN_RESTORE);
        return;
    }
    handle = value;
    storage_read_async_wrapper(update_restore_did_read, handle, TEXT_BYTES, text);
}
static void update_restore_closed(int status)
{
    if (status || save_written != update_length) {
        manage_done(MAN_RESTORE);
        return;
    }
    make_path("RECIPES\\", library_files[manage_position]);
    storage_open_file_async(update_restore_opened_read, path, 0);
}
static void update_restore_did_write(int status, int bytes)
{
    save_written = status ? 0 : (unsigned int)bytes;
    if (status)
        storage_submit_handle(update_restore_closed, handle);
    else
        storage_entry_async(update_restore_closed, handle, 0, 0);
}
static void update_restore_opened(int status, int value)
{
    if (status) {
        manage_done(MAN_RESTORE);
        return;
    }
    handle = value;
    storage_write_file_async(update_restore_did_write, handle, (int)update_length, update_original);
}
static void update_restore(int status)
{
    update_status = status;
    ++x100t_fx_update[MAN_UPDATE_RESTORES];
    make_path("RECIPES\\", library_files[manage_position]);
    storage_open_file_async(update_restore_opened, path, 1);
}

/* The replaced file, read back: it must equal what was written and parse whole; only then does the row change. */
static void update_replaced(int status)
{
    struct fx_recipe candidate;
    int count, k;
    unsigned int i;
    (void)status;
    if (read_length != (int)save_length) {
        update_restore(MAN_VERIFY);
        return;
    }
    for (i = 0; i < save_length; ++i)
        if (text[i] != save_text[i]) {
            update_restore(MAN_VERIFY);
            return;
        }
    text[save_length] = 0;
    /* M83 (B-26): UPDATE writes the live settings, which parse whole; RENAME keeps a partial recipe's other keys. */
    if (!parse_into(&candidate, &count) || (candidate.partial && !rename_active)) {
        update_restore(MAN_VERIFY);
        return;
    }
    library[manage_position] = candidate;
    library_label(manage_position, count, library_files[manage_position]);
    for (k = 0; k < SLOTS; ++k)
        if (assigned[k][0] && same_file(assigned[k], library_files[manage_position]))
            x100t_fx_recipes[k] = candidate;
    publish_library();
    favorite_labels();
    x100t_fx_update[MAN_UPDATE_BYTES] = save_length;
    update_clean(MAN_OK);
}
static void update_replace_did_read(int status, int bytes)
{
    read_length = status ? 0 : bytes;
    if (status)
        storage_submit_handle(update_replaced, handle);
    else
        storage_entry_async(update_replaced, handle, 0, 0);
}
static void update_replace_opened_read(int status, int value)
{
    if (status) {
        update_restore(MAN_VERIFY);
        return;
    }
    handle = value;
    storage_read_async_wrapper(update_replace_did_read, handle, TEXT_BYTES, text);
}
static void update_replace_closed(int status)
{
    if (status || save_written != save_length) {
        update_restore(status ? status : MAN_VERIFY);
        return;
    }
    make_path("RECIPES\\", library_files[manage_position]);
    storage_open_file_async(update_replace_opened_read, path, 0);
}
static void update_replace_did_write(int status, int bytes)
{
    save_written = status ? 0 : (unsigned int)bytes;
    if (status)
        storage_submit_handle(update_replace_closed, handle);
    else
        storage_entry_async(update_replace_closed, handle, 0, 0);
}
static void update_replace_opened(int status, int value)
{
    if (status) {
        update_restore(status);     /* the open may have truncated it */
        return;
    }
    handle = value;
    storage_write_file_async(update_replace_did_write, handle, (int)save_length, save_text);
}

/* UPDATE.BAK, read back: it must hold the original exactly before the file is replaced. */
static void update_bak_verified(int status)
{
    unsigned int i;
    (void)status;
    if (read_length != (int)update_length) {
        manage_done(MAN_BACKUP);
        return;
    }
    for (i = 0; i < update_length; ++i)
        if (text[i] != update_original[i]) {
            manage_done(MAN_BACKUP);
            return;
        }
    x100t_fx_update[MAN_UPDATE_STAGE_WORD] = 2;
    make_path("RECIPES\\", library_files[manage_position]);
    storage_open_file_async(update_replace_opened, path, 1);
}
static void update_bak_did_read(int status, int bytes)
{
    read_length = status ? 0 : bytes;
    if (status)
        storage_submit_handle(update_bak_verified, handle);
    else
        storage_entry_async(update_bak_verified, handle, 0, 0);
}
static void update_bak_opened_read(int status, int value)
{
    if (status) {
        manage_done(MAN_BACKUP);
        return;
    }
    handle = value;
    storage_read_async_wrapper(update_bak_did_read, handle, TEXT_BYTES, text);
}
static void update_bak_closed(int status)
{
    if (status || save_written != update_length) {
        manage_done(MAN_BACKUP);
        return;
    }
    update_bak_path();
    storage_open_file_async(update_bak_opened_read, path, 0);
}
static void update_bak_did_write(int status, int bytes)
{
    save_written = status ? 0 : (unsigned int)bytes;
    if (status)
        storage_submit_handle(update_bak_closed, handle);
    else
        storage_entry_async(update_bak_closed, handle, 0, 0);
}
static void update_bak_opened(int status, int value)
{
    if (status) {
        manage_done(MAN_BACKUP);
        return;
    }
    handle = value;
    storage_write_file_async(update_bak_did_write, handle, (int)update_length, update_original);
}

/* M76 RENAME RECIPE: the original's bytes with only the name string's content replaced, or, in a file without a name,
 * "name" inserted as the object's first member. Every other byte (values, unknown keys, spacing) is kept. 0 when the
 * name is not a string or the text would not fit. */
static unsigned int rename_serialize(int count)
{
    int token = member(0, count, "name");
    unsigned int from, to, at = 0, i;
    if (token >= 0 && tokens[token].type != JSMN_STRING)
        return 0;
    from = token >= 0 ? (unsigned int)tokens[token].start : (unsigned int)tokens[0].start + 1;
    to = token >= 0 ? (unsigned int)tokens[token].end : from;
    if (update_length - (to - from) + rename_to_length + 12 >= SAVE_TEXT_BYTES)
        return 0;
    for (i = 0; i < from; ++i)
        save_text[at++] = update_original[i];
    if (token < 0)
        at = put(at, "\"name\": \"");
    for (i = 0; i < rename_to_length; ++i)
        save_text[at++] = rename_to[i];
    if (token < 0)
        at = put(at, tokens[0].size ? "\", " : "\"");
    for (i = to; i < update_length; ++i)
        save_text[at++] = update_original[i];
    return at;
}

/* The original, read whole: kept, its name taken, the new text serialized under that name; then UPDATE.BAK. */
static void update_read(int status)
{
    unsigned int i;
    int count;
    (void)status;
    if (read_length <= 0 || read_length >= TEXT_BYTES) {
        manage_done(MAN_READ);
        return;
    }
    update_length = (unsigned int)read_length;
    for (i = 0; i < update_length; ++i)
        update_original[i] = text[i];
    text[update_length] = 0;
    count = parse();
    if (count < 1 || tokens[0].type != JSMN_OBJECT || !update_take_name(count)) {
        manage_done(MAN_READ);
        return;
    }
    if (rename_active)
        save_length = rename_serialize(count);
    else {
        const struct fx_recipe *own = manage_position < library_count && library[manage_position].valid ? &library[manage_position] : 0;
        unsigned int global = own ? fx_global_values() : 0u, kept = 0, i;
        for (i = 0; i < FX_EFFECT_COUNT; ++i)
            kept += global >> i & 1u;
        x100t_fx_update[MAN_GLOBAL_KEPT] = kept;      /* M66: values kept from the recipe (GLOBAL groups) */
        save_length = serialize_titled(update_name, own ? own->values : 0, global);
    }
    if (!save_length) {
        manage_done(MAN_SERIALIZE);
        return;
    }
    x100t_fx_update[MAN_UPDATE_STAGE_WORD] = 1;
    update_bak_path();
    storage_open_file_async(update_bak_opened, path, 1);
}
static void update_did_read(int status, int bytes)
{
    read_length = status ? 0 : bytes;
    if (status)
        storage_submit_handle(update_read, handle);
    else
        storage_entry_async(update_read, handle, 0, 0);
}
static void update_opened(int status, int value)
{
    if (status) {
        manage_done(MAN_READ);
        return;
    }
    handle = value;
    storage_read_async_wrapper(update_did_read, handle, TEXT_BYTES, text);
}

void fx_manage_run(void (*done)(void))
{
    volatile unsigned int *report = manage_words(manage_kind);
    manage_finished = done;
    report[MAN_STAGE] = SAVE_WRITING;
    if (storage_check_media_ready(0)) {
        manage_done(MAN_NO_CARD);
        return;
    }
    if (manage_position >= library_count) {
        manage_done(MAN_NO_RECIPE);
        return;
    }
    make_path("RECIPES\\", library_files[manage_position]);
    if (manage_kind == MANAGE_UPDATE) {
        report[MAN_UPDATE_STAGE_WORD] = 0;
        storage_open_file_async(update_opened, path, 0);
        return;
    }
    if (manage_kind == MANAGE_DUPLICATE) {
        if (library_count >= LIBRARY_MAX) {
            manage_done(MAN_FULL);
            return;
        }
        storage_open_file_async(duplicate_opened, path, 0);
        return;
    }
    if (favorite_of(library_files[manage_position]) >= 0) {
        manage_done(MAN_FAVORITE);
        return;
    }
    storage_request_delete_path(deleted, path);
}
