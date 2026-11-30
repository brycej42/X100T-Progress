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

#define TEXT_BYTES 4096
#define TOKENS 384
#define NAME_BYTES 13
#define SLOTS 7
#define CARD_FIRST_VALUE (FILM_FIRST + FILM_COUNT)
#define CARD_TABLES 8
#define CARD_TEXTS 6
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
/* M47: seven effect values make a recipe 38 bytes; the array lives at STATE + 0x2400 (still_effects.py). */
_Static_assert(sizeof(struct fx_recipe) == 38, "recipe layout read by still_effects.store");
extern volatile unsigned int x100t_fx_recipe_status[8];
extern volatile unsigned int x100t_fx_profile_counts[8];
#define COUNT_FILM_FALLBACK 7
enum { RECIPE_ASSIGNED, RECIPE_LOADED, RECIPE_REFUSED, RECIPE_SKIPPED_KEYS, FILMS_LOADED, FILMS_REFUSED, RECIPE_UNAVAILABLE, RECIPE_APPLIED };

/* Written by the host from the film menu's plan. */
struct card_table { unsigned int *children, *records, count; const unsigned int *rows; };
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
struct key { const char *name; const struct choice *choices; int index; };
static const struct key effect_keys[] = {
    {"grain_roughness", levels, FX_GRAIN_ROUGHNESS}, {"grain_size", sizes, FX_GRAIN_SIZE},
    {"halation_strength", strengths, FX_HALATION_STRENGTH}, {"halation_color", colors, FX_HALATION_COLOR},
    {"color_chrome_effect", levels, FX_CHROME_EFFECT}, {"color_chrome_fx_blue", levels, FX_CHROME_BLUE},
    {"halation_size", spreads, FX_HALATION_SIZE}, {0, 0, 0}
};

static char text[TEXT_BYTES] __attribute__((aligned(32)));
static jsmntok_t tokens[TOKENS];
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
    if (key == FX_STOCK_HIGHLIGHT || key == FX_STOCK_SHADOW) {
        /* Tones are numbers in the schema: 1.0 is an integer and 1.5 is unsupported, never rounded. */
        jsmntok_t whole = *token;
        for (i = token->start; i < token->end; ++i)
            if (text[i] == '.') {
                whole.end = i;
                if (i + 1 == token->end)
                    return NO_INPUT;
                for (++i; i < token->end; ++i)
                    if (text[i] != '0')
                        return NO_INPUT;
            }
        token = &whole;
        if (!read_int(token, &value))
            return NO_INPUT;
    } else if (!read_int(token, &value)) {
        return NO_INPUT;
    }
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
    if (key == FX_STOCK_HIGHLIGHT || key == FX_STOCK_SHADOW)
        return 2 - value;
    return value + 2;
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
    "grain_roughness", "grain_size", "color_chrome_effect", "color_chrome_fx_blue", "clarity", "d_range_priority", "stock_choices", 0 };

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

/* Everything is checked before the slot's recipe is published, so a refused file changes nothing. */
static void parse_recipe(struct fx_recipe *recipe)
{
    static struct fx_recipe candidate;
    int count = parse(), i, film = -1, layer;
    unsigned char *bytes = (unsigned char *)&candidate;
    for (i = 0; i < (int)sizeof candidate; ++i)
        bytes[i] = 0;
    if (count < 1 || tokens[0].type != JSMN_OBJECT)
        goto refused;
    layer = member(member(0, count, "overrides"), count, "exr2");
    if (!recipe_layer(&candidate, 0, layer, count, &film) || (layer >= 0 && !recipe_layer(&candidate, layer, -1, count, &film)))
        goto refused;
    /* A recipe naming a card film needs that film to have loaded. */
    if (film >= CARD_FIRST_VALUE && !(x100t_film_card_valid >> (film - CARD_FIRST_VALUE) & 1))
        goto refused;
    candidate.has_film = film >= 0;
    candidate.film = film < 0 ? 0 : (unsigned char)film;
    candidate.valid = 1;
    *recipe = candidate;
    ++x100t_fx_recipe_status[RECIPE_LOADED];
    return;
refused:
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

static void closed(int status)
{
    (void)status;
    if (card < FILM_CARDS) {
        if (read_length > 0 && read_length < TEXT_BYTES)
            parse_film(card);
        else
            ++x100t_fx_recipe_status[FILMS_REFUSED];
        next_film();
        return;
    }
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
            kept += !(key < BUILTIN_IDS && hidden_builtin >> key & 1) || (int)key == film || (int)key == also_keep;
        }
        for (i = 0, v = 0; i < count; ++i) {
            unsigned int key = pristine_children[t][i * 2];
            if (kept && key < BUILTIN_IDS && hidden_builtin >> key & 1 && (int)key != film && (int)key != also_keep)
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

unsigned int x100t_fx_slot_icon(int menu, int setting, int value, int word)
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
    films_ready = 1;
    finished();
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
    for (i = 0; i < FILM_CARDS; ++i)
        x100t_fx_tile_icons[CARD_FIRST_VALUE + i] = 0;
    for (i = 0; i < SLOTS; ++i) {
        x100t_fx_recipes[i].valid = 0;
        assigned[i][0] = 0;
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
