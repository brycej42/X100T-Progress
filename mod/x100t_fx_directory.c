/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study: card film discovery. FUJIMOD\FILMS is listed through stock's find-first and find-next packets,
 * after Jake's lib/directory, files only, and each name is classified by Jake's film_file_id
 * (lib/film-storage/film_parse.c): NNN*.JSN or NNN*.JSO, 7 to 12 characters, NNN a film ID from 200 to 215.
 * Each ID from 200 has one slot on this body, FILM_CARDS of them; two files with one ID both stay out, as in Jake's
 * film_loader.c. Only the names are kept here; the settings loader then reads each claimed file.
 * storage_send_request_packet, storage_check_media_ready and dispatch_current_task match X70 word for word;
 * the packet codes and payload layout are proved by this listing running, not by X70. */
#include "x100t_film_processing.h"

#define DETAILS_BYTES 0x68
#define NAME_FIELD 48
#define FIND_FIRST 0x2c06
#define FIND_NEXT 0x2c07
#define NAME_CHARS 13
#define MAX_SCANNED 1024   /* entries walked per listing; nothing is kept per entry, so only time grows */

typedef void (*scan_done)(int status);
struct request { unsigned short code; unsigned char category, length; unsigned int size; void *payload; };
int storage_send_request_packet(struct request *request);
int storage_check_media_ready(int zero);
int dispatch_current_task(void);
int storage_current_drive_wrapper(void);

struct find_first { scan_done callback; void *context; char path[32], pattern[16]; unsigned int option; };
struct find_next { scan_done callback; unsigned int context; };

/* For tests: the listing's end status, what it saw, and the name claimed by each slot. */
struct directory_report {
    volatile int status;
    volatile unsigned int seen, candidates, duplicates, ignored, beyond, claimed, duplicated;
    char names[FILM_CARDS][NAME_CHARS];
};
extern struct directory_report x100t_fx_directory;
static struct find_first first;
static struct find_next next;
static unsigned char details[DETAILS_BYTES] __attribute__((aligned(32)));
static scan_done done;
static int scanning;
/* M49: the same walk lists FUJIMOD\RECIPES for the native library (fx_directory_scan_library). The listing in progress
 * classifies each entry with its own routine and counts with its own counters. */
static void (*classify)(const char *name, int length);
static volatile unsigned int *seen_count, *ignored_count;
#define LIBRARY_MAX 32
extern volatile unsigned int x100t_fx_library[16];
enum { LIBRARY_SEEN = 9, LIBRARY_IGNORED, LIBRARY_LISTING, LIBRARY_BEYOND = 4 };
static struct { unsigned int count; char names[LIBRARY_MAX][NAME_CHARS]; } recipe_listing;

static int send(unsigned int code, void *payload, unsigned int size)
{
    struct request message;
    message.code = (unsigned short)code;
    message.category = (unsigned char)dispatch_current_task();
    message.length = 0x69;
    message.size = size;
    message.payload = payload;
    return storage_send_request_packet(&message);
}

/* The last path component of the entry: NAME.EXT, or the directory form NAME    EXT. Returns the full length, which
 * may exceed what out holds; out keeps at most NAME_CHARS - 1 characters. */
static int entry_name(char *out)
{
    int end = 0, start = 0, dot = 0, i, n = 0;
    while (end < NAME_FIELD && details[end])
        ++end;
    for (i = 0; i < end; ++i)
        if (details[i] == '\\' || details[i] == ':')
            start = i + 1;
    for (i = start; i < end; ++i)
        dot |= details[i] == '.';
    for (i = start; i < end; ++i) {
        if (!dot && i == start + 8) {
            if (n < NAME_CHARS - 1)
                out[n] = '.';
            ++n;
        }
        /* Padding exists only in the directory form. */
        if (dot || details[i] != ' ') {
            if (n < NAME_CHARS - 1)
                out[n] = (char)details[i];
            ++n;
        }
    }
    if (!dot && n && n <= NAME_CHARS - 1 && out[n - 1] == '.')
        --n;
    out[n < NAME_CHARS - 1 ? n : NAME_CHARS - 1] = 0;
    return n;
}

static int extension(const char *at, const char *want)
{
    int i;
    for (i = 0; i < 3; ++i) {
        char c = at[i];
        if (c >= 'a' && c <= 'z')
            c = (char)(c - 32);
        if (c != want[i])
            return 0;
    }
    return 1;
}

/* Jake's film_file_id, without its range: the ID, or -1. */
int fx_card_id(const char *name, int length)
{
    int i;
    if (length < 7 || length > 12)
        return -1;
    for (i = 0; i < 3; ++i)
        if (name[i] < '0' || name[i] > '9')
            return -1;
    if (name[length - 4] != '.' || !(extension(name + length - 3, "JSN") || extension(name + length - 3, "JSO")))
        return -1;
    return (name[0] - '0') * 100 + (name[1] - '0') * 10 + (name[2] - '0');
}

/* The file to read for a slot, or 0 when no file or two files claim its ID. */
const char *fx_card_file(int index)
{
    if (index < 0 || index >= FILM_CARDS || !(x100t_fx_directory.claimed >> index & 1) || x100t_fx_directory.duplicated >> index & 1)
        return 0;
    return x100t_fx_directory.names[index];
}

static void finish(int status)
{
    x100t_fx_directory.status = status;
    scanning = 0;
    done(status);
}

/* One entry: classify its name and claim its slot. */
void fx_directory_entry(const char *name, int length)
{
    int id = fx_card_id(name, length), slot, i;
    if (id < FILM_CARD_ID_FIRST || id > FILM_CARD_ID_LAST) {
        ++x100t_fx_directory.ignored;
        return;
    }
    slot = id - FILM_CARD_ID_FIRST;
    if (slot >= FILM_CARDS) {
        ++x100t_fx_directory.beyond;
        return;
    }
    ++x100t_fx_directory.candidates;
    if (x100t_fx_directory.claimed >> slot & 1) {
        x100t_fx_directory.duplicates += x100t_fx_directory.duplicated >> slot & 1 ? 1 : 2;
        x100t_fx_directory.duplicated |= 1u << slot;
        return;
    }
    x100t_fx_directory.claimed |= 1u << slot;
    for (i = 0; i < NAME_CHARS; ++i)
        x100t_fx_directory.names[slot][i] = i < length ? name[i] : 0;
}

/* M49: a recipe file is NAME.JSN, an 8.3 name of letters, digits, '_' and '-' (as the card exchange's file names, within
 * 8.3). The first LIBRARY_MAX in name order are kept, whatever order the card lists them in; the rest are counted. */
static int upper(int c) { return c >= 'a' && c <= 'z' ? c - 32 : c; }

static int name_before(const char *a, const char *b)
{
    int i;
    for (i = 0; i < NAME_CHARS && (a[i] || b[i]); ++i)
        if (upper(a[i]) != upper(b[i]))
            return upper(a[i]) < upper(b[i]);
    return 0;
}

int fx_recipe_file_name(const char *name, int length)
{
    int i, dot = -1;
    if (length < 5 || length > NAME_CHARS - 1)
        return 0;
    for (i = 0; i < length; ++i) {
        char c = name[i];
        if (c == '.') {
            if (dot >= 0)
                return 0;
            dot = i;
        } else if (!((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_' || c == '-')) {
            return 0;
        }
    }
    return dot >= 1 && dot <= 8 && dot == length - 4 && extension(name + dot + 1, "JSN");
}

/* M50: saved recipes are named RECnnnnn.JSN. The highest number in the whole folder, listed or not, so a new name is
 * never one the card already holds (the save also probes before it writes). */
static unsigned int highest_saved;
unsigned int fx_library_highest_saved(void) { return highest_saved; }

static void note_saved_number(const char *name, int length)
{
    unsigned int i, number = 0;
    if (length != 12 || upper(name[0]) != 'R' || upper(name[1]) != 'E' || upper(name[2]) != 'C' || name[8] != '.')
        return;
    for (i = 3; i < 8; ++i) {
        if (name[i] < '0' || name[i] > '9')
            return;
        number = number * 10 + (unsigned int)(name[i] - '0');
    }
    if (extension(name + 9, "JSN") && number > highest_saved)
        highest_saved = number;
}

static void recipe_list_entry(const char *name, int length)
{
    unsigned int at, i;
    note_saved_number(name, length);
    if (!fx_recipe_file_name(name, length)) {
        ++x100t_fx_library[LIBRARY_IGNORED];
        return;
    }
    for (at = 0; at < recipe_listing.count && !name_before(name, recipe_listing.names[at]); ++at)
        ;
    if (at >= LIBRARY_MAX) {
        ++x100t_fx_library[LIBRARY_BEYOND];
        return;
    }
    if (recipe_listing.count == LIBRARY_MAX)
        ++x100t_fx_library[LIBRARY_BEYOND];        /* the last one leaves */
    else
        ++recipe_listing.count;
    for (i = recipe_listing.count - 1; i > at; --i)
        for (length = 0; length < NAME_CHARS; ++length)
            recipe_listing.names[i][length] = recipe_listing.names[i - 1][length];
    for (i = 0; i < NAME_CHARS; ++i)
        recipe_listing.names[at][i] = name[i] && i < NAME_CHARS - 1 ? name[i] : 0;
    for (i = 0; i < NAME_CHARS && name[i]; ++i)
        ;
    for (; i < NAME_CHARS; ++i)
        recipe_listing.names[at][i] = 0;
}

static void film_entry(const char *name, int length)
{
    if (length > NAME_CHARS - 1)
        ++x100t_fx_directory.ignored;
    else
        fx_directory_entry(name, length);
}

unsigned int fx_library_listed(void) { return recipe_listing.count; }
const char *fx_library_file(unsigned int index) { return index < recipe_listing.count ? recipe_listing.names[index] : 0; }

static void entry(int status)
{
    char name[NAME_CHARS];
    int length;
    if (status) {
        finish(status);
        return;
    }
    ++*seen_count;
    length = entry_name(name);
    if (length > NAME_CHARS - 1)
        ++*ignored_count;
    else
        classify(name, length);
    if (*seen_count >= MAX_SCANNED) {
        /* Stock has one cursor: a bounded walk still ends through its own terminal status. */
        finish(-1);
        return;
    }
    next.callback = entry;
    next.context = (unsigned int)details;
    status = storage_check_media_ready(0);
    if (!status)
        status = send(FIND_NEXT, &next, sizeof next);
    if (status)
        finish(status);
}

void fx_directory_reset(void)
{
    unsigned char *bytes = (unsigned char *)&x100t_fx_directory;
    unsigned int i;
    for (i = 0; i < sizeof x100t_fx_directory; ++i)
        bytes[i] = 0;
}

/* Lists one folder once and calls back with the listing's end status. Every outcome calls back exactly once. */
static void scan(const char *folder, void (*callback)(int status))
{
    static const char pattern[] = "*.*";
    unsigned int i;
    int status;
    done = callback;
    status = storage_check_media_ready(0);
    if (status) {
        finish(status);
        return;
    }
    for (i = 0; i < sizeof first.path; ++i)
        first.path[i] = 0;
    for (i = 0; i < sizeof first.pattern; ++i)
        first.pattern[i] = 0;
    for (i = 0; folder[i] && i < sizeof first.path - 1; ++i)
        first.path[i] = folder[i];
    first.path[0] = (char)storage_current_drive_wrapper();
    for (i = 0; pattern[i]; ++i)
        first.pattern[i] = pattern[i];
    first.callback = entry;
    first.context = details;
    first.option = 0;
    scanning = 1;
    status = send(FIND_FIRST, &first, sizeof first);
    if (status)
        finish(status);
}

void fx_directory_scan(void (*callback)(int status))
{
    if (scanning) {
        callback(-2);
        return;
    }
    fx_directory_reset();
    x100t_fx_directory.status = 1;
    classify = film_entry;
    seen_count = &x100t_fx_directory.seen;
    ignored_count = &x100t_fx_directory.ignored;
    scan("C:\\FUJIMOD\\FILMS", callback);
}

/* M49: FUJIMOD\RECIPES, for the native recipe_listing. The listing's end status is in x100t_fx_library[LIBRARY_LISTING]. */
static scan_done listing_done;
static void listing_finished(int status)
{
    x100t_fx_library[LIBRARY_LISTING] = (unsigned int)status;
    listing_done(status);
}

void fx_directory_scan_library(void (*callback)(int status))
{
    if (scanning) {
        callback(-2);
        return;
    }
    recipe_listing.count = 0;
    highest_saved = 0;
    classify = recipe_list_entry;
    seen_count = &x100t_fx_library[LIBRARY_SEEN];
    ignored_count = &x100t_fx_library[LIBRARY_IGNORED];
    listing_done = callback;
    scan("C:\\FUJIMOD\\RECIPES", listing_finished);
}
