/* SPDX-License-Identifier: GPL-2.0-or-later */
/* PLAYBACK FILM ICONS, X100T 1.11 (M86, X100T_M86_PLAYBACK_ICONS.md). Opt-in (X100T_PLAYBACK_ICONS=1).
 *
 * After upstream a private upstream change by Chris Rudmin (decomp/mods/lib/films/playback_icon.c): stock's playback screens ask,
 * film by film, whether the shown photo has that film (0x1a06580, photo record +0x16c) and draw one sprite at the
 * first match. An added or card film matches none, so the screens drew no film. Here the first question of each screen
 * answers yes for such a photo, and that block's sprite takes the film's own icon.
 *
 * The film is the photo's: stock's MakerNote decoder stores it with that photo (the default case, x100t_raw_tag:
 * 0x100 | film value from FilmMode 0xf100 + n). The shooting film is never read. A card film's FilmMode names its slot,
 * and x100t_fx_tile_icons holds an icon only for a slot whose film is loaded; without one stock's answer stands. */
#define PLAYBACK_RECORD (*(volatile const unsigned int *volatile *)0xc5f174u)
#define PHOTO_FILM_WORD (0x16cu / 4u)
#define ADDED_FILM 0x100u               /* RAW_CODE, x100t_fx_settings.c */
#define TILE_ICONS 64u                  /* FX_TILE_ICONS, x100t_fx_recipes.c */

extern int STOCK_PLAYBACK_BLOCKED(void);
extern int STOCK_PLAYBACK_FILM(int film);
extern int STOCK_DRAW_SPRITE(void *packet, unsigned int a, unsigned int b, unsigned int c);
extern volatile unsigned int x100t_fx_tile_icons[TILE_ICONS];

/* icon of the sprite stock draws next, icons answered, the last photo's film code */
volatile unsigned int x100t_playback_film_report[3];

int x100t_playback_film_first(int film)
{
    volatile const unsigned int *record = PLAYBACK_RECORD;
    unsigned int code, icon = 0;
    if (STOCK_PLAYBACK_BLOCKED() != 1 && record[0] != 4u) {     /* stock's own two refusals */
        code = record[PHOTO_FILM_WORD];
        x100t_playback_film_report[2] = code;
        if ((code & ~0xffu) == ADDED_FILM && (code & 0xffu) < TILE_ICONS)
            icon = x100t_fx_tile_icons[code & 0xffu];
    }
    x100t_playback_film_report[0] = icon;
    return icon ? 1 : STOCK_PLAYBACK_FILM(film);
}

/* The packet: +0 key, +0xc x, +0xe y, +0x14 width, +0x16 height. The icons are square, so the sprite keeps its height
 * and is centered in stock's width. */
struct sprite {
    unsigned int key, words[2];
    short x, y;
    unsigned int word4;
    unsigned short width, height;
};
_Static_assert(__builtin_offsetof(struct sprite, x) == 0xc && __builtin_offsetof(struct sprite, width) == 0x14, "packet");

int x100t_playback_film_draw(struct sprite *packet, unsigned int a, unsigned int b, unsigned int c)
{
    unsigned int icon = x100t_playback_film_report[0];
    if (icon) {
        packet->key = icon;
        packet->x = (short)(packet->x + ((int)packet->width - (int)packet->height) / 2);
        packet->width = packet->height;
        x100t_playback_film_report[0] = 0;
        ++x100t_playback_film_report[1];
    }
    return STOCK_DRAW_SPRITE(packet, a, b, c);
}
