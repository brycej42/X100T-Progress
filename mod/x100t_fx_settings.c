/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study: effect settings on the card, through stock's storage requests, after Jake's lib/cardio.
 * Never touches stock settings or NAND. Without a valid file every effect is Off.
 *
 * Two files alternate, EFFECTS.BIN and EFFECTS.ALT, each one whole record with a generation and CRC. A save
 * overwrites only the older file, then reads it back and compares it. Load takes the newest valid file, so
 * an interrupted save leaves the previous settings in the other file. Stock has no rename request, and
 * nothing here deletes. A version 1 EFFECTS.BIN reads as generation 0. Emulated RAM only. */
#include "x100t_fx_settings.h"

#define MAGIC_V1 0x31535846u   /* FXS1 */
#define MAGIC 0x32535846u      /* FXS2 */
#define VERSION 2u
#define V1_BYTES 44
#define V1_VALUES 8
#define LIMITS {3, 2, 5, 3, 3, 3, 3, 11}   /* M47: halation strength includes ULTRA (4); clarity 0-10 */
#define VERIFY_FAILED (-3)

typedef void (*done1)(int status);
typedef void (*done2)(int status, int value);
int storage_open_file_async(done2 callback, const char *path, int mode);
int storage_read_async_wrapper(done2 callback, int handle, int size, void *buffer);
int storage_write_file_async(done2 callback, int handle, int size, const void *buffer);
int storage_entry_async(done1 callback, int handle, int zero1, int zero2);
int storage_submit_handle(done1 callback, int handle);
int storage_submit_name(done1 callback, const char *name, int zero);
int storage_current_drive_wrapper(void);

enum { IDLE, LOADING, SAVING };
/* Status words for tests, read by the host. */
extern volatile unsigned int x100t_fx_store[16];
enum { STORE_LOAD_PENDING, STORE_SAVE_PENDING, STORE_STATE, STORE_LOAD_STATUS, STORE_SAVE_STATUS, STORE_LOADS, STORE_SAVES, STORE_ENABLED,
       STORE_GENERATION, STORE_SOURCE, STORE_TARGET, STORE_VERIFY_FAILS, STORE_WAITS, STORE_GATE, STORE_TASK };
enum { GATE_CARD = 1, GATE_NOT_REC = 2 };
enum { SOURCE_NONE = 2 };

static const char *const names[2] = { "\\EFFECTS.BIN", "\\EFFECTS.ALT" };
static struct fx_settings_file candidate[2] __attribute__((aligned(32)));
static int read_bytes[2], read_result[2];
static char path[32];
static int handle, which, write_failed;

static unsigned int crc32(const unsigned char *data, unsigned int size)
{
    unsigned int crc = 0xffffffffu, i, bit;
    for (i = 0; i < size; ++i) {
        crc ^= data[i];
        for (bit = 0; bit < 8; ++bit)
            crc = crc >> 1 ^ (0xedb88320u & (0u - (crc & 1u)));
    }
    return ~crc;
}

static unsigned int file_crc(const struct fx_settings_file *file)
{
    return crc32((const unsigned char *)file, sizeof *file - 4);
}

static unsigned int v1_sum(const unsigned int *words)
{
    unsigned int i, total = 0x9e3779b9u;
    for (i = 0; i < 2 + V1_VALUES; ++i)
        total = (total ^ words[i]) * 16777619u;
    return total;
}

static void clear_file(struct fx_settings_file *file)
{
    unsigned char *bytes = (unsigned char *)file;
    unsigned int i;
    for (i = 0; i < sizeof *file; ++i)
        bytes[i] = 0;
    file->magic = MAGIC;
    file->version = VERSION;
    file->bytes = sizeof *file;
    file->sets_count = FX_SET_COUNT;
    file->set_bytes = sizeof file->sets[0];
}

static int in_range(const unsigned char *values)
{
    static const unsigned char limits[FX_EFFECT_COUNT] = LIMITS;
    unsigned int i;
    for (i = 0; i < FX_EFFECT_COUNT; ++i)
        if (values[i] >= limits[i])
            return 0;
    return 1;
}

/* A record is whole, or it is ignored. Version 1 becomes generation 0 of the current set. */
static int accept(struct fx_settings_file *file, int bytes)
{
    unsigned int i;
    if (bytes == V1_BYTES && file->magic == MAGIC_V1) {
        const unsigned int *words = (const unsigned int *)file;
        unsigned char values[FX_EFFECT_COUNT];
        if (words[1] != 1 || words[2 + V1_VALUES] != v1_sum(words))
            return -1;
        for (i = 0; i < V1_VALUES; ++i)
            if (words[2 + i] > 3 || (i >= FX_EFFECT_COUNT && words[2 + i]))
                return -2;
        for (i = 0; i < FX_EFFECT_COUNT; ++i)
            values[i] = (unsigned char)words[2 + i];
        if (!in_range(values))
            return -2;
        clear_file(file);
        file->sets[FX_CURRENT_SET].present = 1;
        for (i = 0; i < FX_EFFECT_COUNT; ++i)
            file->sets[FX_CURRENT_SET].values[i] = values[i];
        return 0;
    }
    if (bytes != (int)sizeof *file || file->magic != MAGIC || file->version != VERSION || file->bytes != sizeof *file ||
        file->sets_count != FX_SET_COUNT || file->set_bytes != sizeof file->sets[0] || file->checksum != file_crc(file))
        return -1;
    for (i = 0; i < FX_SET_COUNT; ++i)
        if (!in_range(file->sets[i].values))
            return -2;
    return 0;
}

static void make_path(const char *tail)
{
    static const char root[] = "C:\\FUJIMOD";
    unsigned int i = 0, j = 0;
    while (root[i]) {
        path[i] = root[i];
        ++i;
    }
    while (tail[j])
        path[i++] = tail[j++];
    path[i] = 0;
    path[0] = (char)storage_current_drive_wrapper();
}

static void finish(unsigned int word, int status)
{
    x100t_fx_store[word] = (unsigned int)status;
    x100t_fx_store[STORE_STATE] = IDLE;
}

static void read_next(void);

static int load_status;

static void load_complete(void)
{
    ++x100t_fx_store[STORE_LOADS];
    finish(STORE_LOAD_STATUS, load_status);
}

static void finish_load(void)
{
    int source = SOURCE_NONE, i;
    if (!read_result[0] && !read_result[1])
        source = candidate[1].generation > candidate[0].generation;
    else if (!read_result[0])
        source = 0;
    else if (!read_result[1])
        source = 1;
    clear_file(&x100t_fx_file);
    if (source != SOURCE_NONE) {
        const unsigned char *from = (const unsigned char *)&candidate[source];
        unsigned char *to = (unsigned char *)&x100t_fx_file;
        unsigned int k;
        for (k = 0; k < sizeof x100t_fx_file; ++k)
            to[k] = from[k];
        for (i = 0; i < FX_EFFECT_COUNT; ++i)
            x100t_fx_values[i] = x100t_fx_file.sets[FX_CURRENT_SET].values[i];
    }
    x100t_fx_store[STORE_SOURCE] = (unsigned int)source;
    x100t_fx_store[STORE_GENERATION] = x100t_fx_file.generation;
    x100t_fx_store[STORE_TARGET] = source == 0 ? 1 : 0;
    /* With neither file valid, a damaged one says more than a missing one. */
    load_status = source != SOURCE_NONE ? 0 : read_result[0] < 0 ? read_result[0] : read_result[1] < 0 ? read_result[1] : read_result[0];
    fx_films_load(load_complete);
}

static void closed_read(int status)
{
    (void)status;
    if (x100t_fx_store[STORE_ENABLED] == 2)   /* Test: a damaged file. */
        candidate[which].magic ^= 1;
    read_result[which] = accept(&candidate[which], read_bytes[which]);
    read_next();
}
static void did_read(int status, int bytes)
{
    read_bytes[which] = status ? 0 : bytes;
    if (status)
        storage_submit_handle(closed_read, handle);
    else
        storage_entry_async(closed_read, handle, 0, 0);
}
static void opened_read(int status, int value)
{
    if (status) {
        read_result[which] = status;
        read_next();
        return;
    }
    handle = value;
    storage_read_async_wrapper(did_read, handle, sizeof candidate[0], &candidate[which]);
}
static void read_next(void)
{
    if (++which > 1) {
        finish_load();
        return;
    }
    make_path(names[which]);
    storage_open_file_async(opened_read, path, 0);
}

static void save_done(int status)
{
    if (!status) {
        x100t_fx_file.generation = candidate[1].generation;
        x100t_fx_file.sets[FX_CURRENT_SET] = candidate[1].sets[FX_CURRENT_SET];
        x100t_fx_store[STORE_GENERATION] = candidate[1].generation;
        x100t_fx_store[STORE_TARGET] ^= 1;
    }
    ++x100t_fx_store[STORE_SAVES];
    finish(STORE_SAVE_STATUS, status);
}

static void verified(int status)
{
    const unsigned char *a = (const unsigned char *)&candidate[0], *b = (const unsigned char *)&candidate[1];
    unsigned int i;
    (void)status;
    if (read_bytes[0] != (int)sizeof candidate[0]) {
        ++x100t_fx_store[STORE_VERIFY_FAILS];
        save_done(VERIFY_FAILED);
        return;
    }
    for (i = 0; i < sizeof candidate[0]; ++i) {
        if (a[i] != b[i]) {
            ++x100t_fx_store[STORE_VERIFY_FAILS];
            save_done(VERIFY_FAILED);
            return;
        }
    }
    save_done(0);
}
static void did_verify(int status, int bytes)
{
    read_bytes[0] = status ? 0 : bytes;
    if (status)
        storage_submit_handle(verified, handle);
    else
        storage_entry_async(verified, handle, 0, 0);
}
static void opened_verify(int status, int value)
{
    if (status) {
        save_done(status);
        return;
    }
    handle = value;
    storage_read_async_wrapper(did_verify, handle, sizeof candidate[0], &candidate[0]);
}

static void closed_write(int status)
{
    if (status || write_failed) {
        save_done(status ? status : write_failed);
        return;
    }
    make_path(names[x100t_fx_store[STORE_TARGET]]);
    storage_open_file_async(opened_verify, path, 0);
}
static void did_write(int status, int bytes)
{
    write_failed = status ? status : bytes != (int)sizeof candidate[1] ? VERIFY_FAILED : 0;
    if (write_failed)
        storage_submit_handle(closed_write, handle);
    else
        storage_entry_async(closed_write, handle, 0, 0);
}
static void opened_write(int status, int value)
{
    if (status) {
        save_done(status);
        return;
    }
    handle = value;
    storage_write_file_async(did_write, handle, sizeof candidate[1], &candidate[1]);
}
static void made_folder(int status)
{
    (void)status;   /* An existing folder is not a failure; the open reports a real one. */
    make_path(names[x100t_fx_store[STORE_TARGET]]);
    storage_open_file_async(opened_write, path, 1);
}

static void pack(void)
{
    const unsigned char *from = (const unsigned char *)&x100t_fx_file;
    unsigned char *to = (unsigned char *)&candidate[1];
    unsigned int i;
    for (i = 0; i < sizeof candidate[1]; ++i)
        to[i] = from[i];
    fx_profiles_committed(candidate[1].sets[FX_CURRENT_SET].values);
    candidate[1].sets[FX_CURRENT_SET].present = 1;
    candidate[1].generation = x100t_fx_file.generation + 1;
    candidate[1].checksum = file_crc(&candidate[1]);
}

void fx_settings_request_save(void)
{
    x100t_fx_store[STORE_SAVE_PENDING] = 1;
}

/* Stock's own view of the settings, for tests. */
#define PROFILE_READ_VALUE 0x8a35b8u
static const unsigned short watched[] = { 0x193, 0x2f, 0x1a4, 0x1a5, 0x1a6, 0x1a7, 0x16e, 0x199, 0x16c, 0x16d, 0x1ab, 0x1ac, 0x1b1, 0x1b2, 0x1af, 0x1b0 };
extern volatile unsigned int x100t_fx_readback[16];
/* The ISO profile value, then whether stock's menu disables each dynamic range row. */
#define ISO_PROFILE_KEY 0x1d0
#define DR_SETTING 0x199
#define MENU_ROW_STATE 0x10857a0u
extern volatile unsigned int x100t_fx_diagnostics[8];
/* AUTO1 to AUTO3 in P mode: base, maximum, minimum shutter. Plain profile reads, like the rest of this readback. */
static const unsigned short auto_watched[9] = { 0x1de, 0x1df, 0x1e0, 0x1eb, 0x1ec, 0x1ed, 0x1f8, 0x1f9, 0x1fa };
extern volatile unsigned int x100t_fx_auto_readback[9];

static void read_back(void)
{
    static int reading, wait;
    unsigned int i;
    if (reading || ++wait & 0x3f)
        return;
    reading = 1;
    for (i = 0; i < 16; ++i)
        x100t_fx_readback[i] = (unsigned int)((int (*)(int, int, int, int))PROFILE_READ_VALUE)(watched[i], 0, 0, FX_CURRENT_SET);
    x100t_fx_diagnostics[0] = (unsigned int)((int (*)(int, int, int, int))PROFILE_READ_VALUE)(ISO_PROFILE_KEY, 0, 0, FX_CURRENT_SET);
    for (i = 0; i < 9; ++i)
        x100t_fx_auto_readback[i] = (unsigned int)((int (*)(int, int, int, int))PROFILE_READ_VALUE)(auto_watched[i], 0, 0, FX_CURRENT_SET);
/* Test builds only: calling the menu state routine from this tick as well as from recall freezes stock's UI. */
#ifdef FX_DR_ROW_DIAGNOSTICS
    for (i = 0; i < 4; ++i)
        x100t_fx_diagnostics[1 + i] = (unsigned int)((int (*)(int, unsigned int))MENU_ROW_STATE)(DR_SETTING, i);
#endif
    reading = 0;
    fx_film_fallback();
}

/* A load waits until stock is in REC (the bytes the host tests also read: UI mode 3, system mode 1) and stock's own media
 * check passes, as Jake's X70 loader waits for an idle REC and a mounted card. Checked every 64th tick, on the tick
 * stock already makes; there is no timer or loop of our own. The task that starts the load is recorded for tests. */
#define UI_MODE_BYTE 0xcb7df4u
#define SYSTEM_MODE_BYTE 0xca3fc4u
int storage_check_media_ready(int zero);
int dispatch_current_task(void);

static int load_ready(void)
{
    static unsigned int wait;
    unsigned int reason = 0;
    if (++wait & 0x3f)
        return 0;
    if (*(volatile unsigned char *)UI_MODE_BYTE != 3 || *(volatile unsigned char *)SYSTEM_MODE_BYTE != 1)
        reason = GATE_NOT_REC;
    else if (storage_check_media_ready(0))
        reason = GATE_CARD;
    x100t_fx_store[STORE_GATE] = reason;
    if (reason) {
        ++x100t_fx_store[STORE_WAITS];
        return 0;
    }
    x100t_fx_store[STORE_TASK] = (unsigned int)dispatch_current_task();
    return 1;
}

void fx_settings_tick(void)
{
    read_back();
    if (!x100t_fx_store[STORE_ENABLED] || x100t_fx_store[STORE_STATE] != IDLE)
        return;
    if (x100t_fx_store[STORE_LOAD_PENDING] && load_ready()) {
        x100t_fx_store[STORE_LOAD_PENDING] = 0;
        x100t_fx_store[STORE_STATE] = LOADING;
        which = -1;
        read_next();
    } else if (x100t_fx_store[STORE_SAVE_PENDING]) {
        x100t_fx_store[STORE_SAVE_PENDING] = 0;
        x100t_fx_store[STORE_STATE] = SAVING;
        write_failed = 0;
        pack();
        make_path("");
        storage_submit_name(made_folder, path, 0);
    }
}

/* M46: OK on one of our pages. Stock's UI picks the OK handler per page setting: MOVIE SET-UP's handler (0xfde3d8)
 * sends the open event for every row, so a value row's node becomes current and the page screen draws its choices;
 * AF's (0xfdd440) does the same for its nested page. An unknown page setting gets the generic handler, which sends the
 * open event and the page follow-up (0xfdd360) or the return event and the popup follow-up (0xfdd3c8). x100t_ok_entry,
 * at 0xfdd3c8, continues at stock's open sequence while the current node is one of our page roots; inside an open
 * choice list (the current node is a value row) OK keeps stock's return, which confirms the choice. The menu manager
 * holds the current node at MANAGER (read as 0xf5c2b0 reads it). */
#define MANAGER 0xc8c0e0u
#define GROUP_ROOT(group) (*(const unsigned int *)(0xb5929cu + 4 * (group)))
extern volatile unsigned int x100t_fx_pages[8];
int x100t_fx_ok_opens(void)
{
    unsigned int node = *(volatile unsigned int *)MANAGER, i;
    for (i = 0; i < 4 && x100t_fx_pages[i]; ++i)
        if (node && node == GROUP_ROOT(x100t_fx_pages[i]))
            return 1;
    return 0;
}

/* M46 page screen. Stock's UI shows a page through a screen bound to one group (screen 0x41c draws group 0x2e: its
 * callback 0x19d7f0c passes the constant to the page-screen draw 0x19e6b98). All our pages use that screen; its group
 * comes from here: the manager's current node's group when it is one of our pages, else the screen's own 0x2e. */
#define PAGE_SCREEN_GROUP 0x2eu
unsigned int x100t_fx_page_screen_group(void)
{
    const unsigned int *node = *(const unsigned int *const *)MANAGER;
    unsigned int i;
    if (node)
        for (i = 0; i < 4 && x100t_fx_pages[i]; ++i)
            if (node[0] == x100t_fx_pages[i])
                return node[0];
    return PAGE_SCREEN_GROUP;
}

/* Stock's list icons are font glyphs inside a row's label. Ours are vectors in the bitmap catalog, so
 * the row's one grid draw becomes two pixel draws: the icon, then the label one icon advance to its right. */
#define GRID_DRAW 0x19aa858u
#define PIXEL_DRAW 0x19aaac4u
#define GRID_WIDTH 20
#define GRID_HEIGHT 24
#define ROW_ICON_X 4
#define ROW_ICON_Y 9
#define ROW_TEXT_ADVANCE 48
#define PIXEL_MODE_METRIC 3
#define ROW_ICONS 4
extern const unsigned int x100t_fx_row_icons[ROW_ICONS * 2];

void x100t_fx_row_grid(int column, int row, unsigned int id, int mode)
{
    typedef void (*pixel_draw)(int, int, unsigned int, int, unsigned int, unsigned short, unsigned short);
    unsigned int i;
    for (i = 0; i < ROW_ICONS; ++i) {
        if (id == x100t_fx_row_icons[i * 2]) {
            int x = (column - 1) * GRID_WIDTH, y = (row - 1) * GRID_HEIGHT;
            ((pixel_draw)PIXEL_DRAW)(x + ROW_ICON_X, y + ROW_ICON_Y, x100t_fx_row_icons[i * 2 + 1], 0, PIXEL_MODE_METRIC, 100, 100);
            ((pixel_draw)PIXEL_DRAW)(x + ROW_TEXT_ADVANCE, y, id, 0, PIXEL_MODE_METRIC, 0, 0);
            return;
        }
    }
    ((void (*)(int, int, unsigned int, int))GRID_DRAW)(column, row, id, mode);
}

/* A row's value. Stock's aligned draw has no path to the added film icons, so they are placed where stock's
 * right-aligned values end, after Jake's x70_resources_tree_aligned_resource. Everything else is stock's. */
#define ALIGNED_DRAW 0x19ab6e8u
#define LAST_STOCK_BITMAP 0xff000bf1u
#define VALUE_END 617
#define FILM_ICON_SIZE 36
#define FILM_ICON_Y 6

void x100t_fx_row_value(int column, int columns, int row, int rows, int halign, int valign, unsigned int id, short option,
                        unsigned short scale_x, unsigned short scale_y)
{
    if (id > LAST_STOCK_BITMAP) {
        ((void (*)(int, int, unsigned int, int, unsigned int, unsigned short, unsigned short))PIXEL_DRAW)(
            VALUE_END - FILM_ICON_SIZE, (row - 1) * GRID_HEIGHT + FILM_ICON_Y, id, 0, PIXEL_MODE_METRIC, 100, 100);
        return;
    }
    ((void (*)(int, int, int, int, int, int, unsigned int, short, unsigned short, unsigned short))ALIGNED_DRAW)(
        column, columns, row, rows, halign, valign, id, option, scale_x, scale_y);
}

/* A slot page's value is an item whose x is stock's right-align sentinel, which only stock's text path resolves.
 * An added film's icon is placed at this page's value edge instead. Offsets are X100T's, from drawer 0x19ab788. */
#define ITEM_DRAW 0x19ab788u
#define ITEM_Y 0xe
#define PAGE_VALUE_END 580

void x100t_fx_tree_item(unsigned char *item)
{
    unsigned int id = *(unsigned int *)item;
    if (id > LAST_STOCK_BITMAP) {
        ((void (*)(int, int, unsigned int, int, unsigned int, unsigned short, unsigned short))PIXEL_DRAW)(
            PAGE_VALUE_END - FILM_ICON_SIZE, *(short *)(item + ITEM_Y) + FILM_ICON_Y, id, 0, PIXEL_MODE_METRIC, 100, 100);
        return;
    }
    ((void (*)(unsigned char *))ITEM_DRAW)(item);
}

/* M46 tab column. Stock's drawer (0x19ecdc0) draws its SHOOTING tabs, then its three SETUP tabs, one icon per call of
 * TAB_ICON_DRAW at grid rows 3, 5, 7, ..., into eight fixed slots (rows 3 to 17). With the sixth SHOOTING tab the
 * installer raises stock's count to 6 and routes both calls here. The sixth tab's icon is the derived stock icon for
 * the column theme stock uses (word TAB_THEME, read as the drawer reads it), selected when stock's cursor is on it.
 * Nine tabs exceed the eight slots: the window keeps every tab reachable by moving one slot down while the cursor is
 * on SETUP 3, the only tab outside the first eight. With any other count (one in some modes, three in PLAYBACK)
 * stock's drawing is unchanged. The thunks pass stock's count, the drawer's local at fp - 0xa8. */
#define TAB_ICON_DRAW 0x19aaab0u
#define TAB_MENU 0x1839824u          /* stock menu state: +4 menu group, +0x1f tab within the group */
#define TAB_THEME 0x18397f0u
#define TAB_GROUP_SHOOTING 0x1u
#define TAB_GROUP_PLAYBACK 0x30u
#define TAB_GROUP_SETUP 0x42u
#define TAB_FIRST_ROW 3
#define TAB_LAST_ROW 17
#define TAB_SIXTH 5
#define TAB_SETUP_LAST 2
enum { TAB_COLUMN_COUNT = 6 };
extern volatile unsigned int x100t_fx_tab_column[8];   /* (selected, normal) per theme, then the SHOOTING count */

static int tab_window(void)
{
    unsigned int group = *(volatile unsigned int *)(TAB_MENU + 4);
    unsigned int tab = *(volatile unsigned char *)(TAB_MENU + 0x1f);
    return group == TAB_GROUP_SETUP && tab == TAB_SETUP_LAST ? 1 : 0;
}

static int tab_column_active(int count)
{
    return x100t_fx_tab_column[TAB_COLUMN_COUNT] != 0 && (unsigned int)count == x100t_fx_tab_column[TAB_COLUMN_COUNT];
}

void x100t_fx_tab_shooting(int column, int row, unsigned int id, int count)
{
    if (tab_column_active(count)) {
        unsigned int group = *(volatile unsigned int *)(TAB_MENU + 4);
        if ((row - TAB_FIRST_ROW) / 2 == TAB_SIXTH && group != TAB_GROUP_PLAYBACK) {
            unsigned int word = *(volatile unsigned int *)TAB_THEME, theme = word == 0 ? 1 : word == 2 ? 2 : 0;
            int selected = group == TAB_GROUP_SHOOTING && *(volatile unsigned char *)(TAB_MENU + 0x1f) == TAB_SIXTH;
            id = x100t_fx_tab_column[theme * 2 + (selected ? 0 : 1)];
        }
        row -= 2 * tab_window();
        if (row < TAB_FIRST_ROW)
            return;
    }
    ((void (*)(int, int, unsigned int))TAB_ICON_DRAW)(column, row, id);
}

void x100t_fx_tab_setup(int column, int row, unsigned int id, int count)
{
    if (tab_column_active(count)) {
        row -= 2 * tab_window();
        if (row > TAB_LAST_ROW)
            return;
    }
    ((void (*)(int, int, unsigned int))TAB_ICON_DRAW)(column, row, id);
}

/* M46 page settings. A page row has no value of its own: stock's translation for MOVIE SET-UP's setting 0x17d
 * (0x108eefc) asks the menu manager for the page's visible child key (0xf5a2b0: group, setting, index 0) in modes 1
 * and 0x10, and answers END, no value, otherwise. Our pages do the same through the same routine. */
#define PAGE_NO_VALUE 0x7ffffffeu
#define GROUP_ROOTS 0xb5929cu
#define NODE_SETTING 2
#define NODE_CHILDREN 8
extern volatile unsigned int x100t_fx_pages[8];       /* page groups, 0-terminated, then their title texts (STATE + 0xb00) */
/* The key stock's row reader (0xf59ee0) looks up among the page's children: a child with a node there marks the
 * row as an entry to a deeper page, so stock draws its arrow and no value, as for its own nested pages (AF's
 * RELEASE/FOCUS PRIORITY, group 0x2d). Stock answers it through 0xf5a2b0, whose search starts from the current
 * group's root; ours is answered from the page node itself: its first child key. */
unsigned int x100t_fx_page_translate(int mode, int group, int setting)
{
    unsigned int i;
    (void)group;
    if (mode != 1 && mode != 0x10)
        return PAGE_NO_VALUE;
    for (i = 0; i < 4 && x100t_fx_pages[i]; ++i) {
        const unsigned int *node = *(const unsigned int *const *)(GROUP_ROOTS + 4 * x100t_fx_pages[i]);
        if (node && node[NODE_SETTING] == (unsigned int)setting && node[NODE_CHILDREN])
            return *(const unsigned int *)node[NODE_CHILDREN];
    }
    return PAGE_NO_VALUE;
}

/* M46: the page drawer's value lookup (call 0x19ead6c of 0xf5a6a4). A row that opens one of our pages has no value;
 * stock suppresses its own nested rows' values per setting (0x19f8750), so ours answer no text, which the item
 * drawer skips. Every other row is stock's lookup. */
#define RECORD_LOOKUP 0xf5a6a4u
#define PAGE_FIRST_SETTING 0x3f0u
#define PAGE_SETTING_COUNT 3u
unsigned int x100t_fx_page_value(int group, unsigned int setting, unsigned int key, int word)
{
    if (setting - PAGE_FIRST_SETTING < PAGE_SETTING_COUNT)
        return 0;
    return ((unsigned int (*)(int, unsigned int, unsigned int, int))RECORD_LOOKUP)(group, setting, key, word);
}

/* M46 page titles. Stock's title switch (0x19eddf0) sends our groups here (x100t_page_title_entry, group in r7); the
 * title is drawn by stock's own title drawer, whose grid draw (0x19e2af4) comes to x100t_fx_title_grid. */
#define TITLE_DRAW 0x19e2a8cu
void x100t_fx_page_title(unsigned int group)
{
    unsigned int i;
    for (i = 0; i < 4 && x100t_fx_pages[i]; ++i)
        if (x100t_fx_pages[i] == group)
            ((void (*)(unsigned int, int))TITLE_DRAW)(x100t_fx_pages[4 + i], 0);
}

void x100t_fx_title_grid(int column, int row, unsigned int id)
{
    x100t_fx_row_grid(column, row, id, 1);
}

__attribute__((naked)) void x100t_page_title_entry(void)
{
    __asm__ volatile("mov r0, r7\n\tbl x100t_fx_page_title\n\tb menu_title_done\n");
}

__attribute__((naked)) void x100t_tab_shooting_entry(void)
{
    __asm__ volatile("ldr r3, [fp, #-0xa8]\n\tb x100t_fx_tab_shooting\n");
}

__attribute__((naked)) void x100t_tab_setup_entry(void)
{
    __asm__ volatile("ldr r3, [fp, #-0xa8]\n\tb x100t_fx_tab_setup\n");
}

/* Stock's commit site reads the cursor report. Ours is captured here, then stock continues. */
#define REPORT_READ 0x8a13c4u
#define REPORT_COLLECT 0x8a0d84u
extern volatile unsigned int x100t_fx_reports[1 + 8 * 16];
int x100t_fx_commit(int first, int second, int event, int code)
{
    unsigned int report[11], i, row;
    int result = ((int (*)(int, int))REPORT_READ)(first, second);
    for (i = 0; i < 11; ++i)
        report[i] = 0;
    ((int (*)(unsigned int *))REPORT_COLLECT)(report);
    /* Event 0x11 with key 0x1f is OK in a popup; 0x1c is BACK, which leaves the value alone. */
    if ((event & 0xff) == 0x11 && (((unsigned int)event >> 16) & 0xff) == 0x1f &&
        report[3] >= FX_FIRST_SETTING && report[3] < FX_FIRST_SETTING + FX_EFFECT_COUNT)
        fx_settings_changed(report[3] - FX_FIRST_SETTING, report[4]);
    row = x100t_fx_reports[0];
    if (report[3] >= FX_FIRST_SETTING || (row && x100t_fx_reports[1 + (row - 1) * 8 + 1] >= FX_FIRST_SETTING)) {
        if (row < 16) {
            x100t_fx_reports[1 + row * 8] = (unsigned int)first;
            x100t_fx_reports[1 + row * 8 + 1] = report[3];
            x100t_fx_reports[1 + row * 8 + 2] = report[4];
            x100t_fx_reports[1 + row * 8 + 3] = report[5];
            x100t_fx_reports[1 + row * 8 + 4] = report[6];
            x100t_fx_reports[1 + row * 8 + 5] = (unsigned int)event;
            x100t_fx_reports[1 + row * 8 + 6] = (unsigned int)code;
            x100t_fx_reports[1 + row * 8 + 7] = (unsigned int)second;
            x100t_fx_reports[0] = row + 1;
        }
    }
    return result;
}

void fx_settings_changed(unsigned int index, unsigned int value)
{
    if (index < FX_SETTING_COUNT && x100t_fx_values[index] != value) {
        x100t_fx_values[index] = value;
        fx_settings_request_save();
    }
}
