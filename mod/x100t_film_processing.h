/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Layouts shared by the adapter, its generated recipes and the Python loader. */
#ifndef X100T_FILM_PROCESSING_H
#define X100T_FILM_PROCESSING_H

#define FILM_FIRST 14
#define FILM_COUNT 10
/* Card films: one slot per file ID from 200 (Jake's FILM_USER_FIRST), native value 24 + ID - 200. Jake's range ends
 * at 215, sixteen IDs, all held by default; a build may hold fewer (X100T_CARD_FILM_CAPACITY.md). */
#ifndef FILM_CARDS
#define FILM_CARDS 16
#endif
#if FILM_CARDS < 1 || FILM_CARDS > 16
#error "FILM_CARDS must be 1 to 16: one slot per ID from 200 to 215"
#endif
#define FILM_CARD_ID_FIRST 200
#define FILM_CARD_ID_LAST 215
#define FILM_VALUE_LIMIT (FILM_FIRST + FILM_COUNT + FILM_CARDS)
#define FILM_GAIN_UNITY 0xff
#define FILM_GAIN_VALUE_COUNT 22
#define FILM_SITE_COUNT 12
#define FILM_GAIN_B_SITE 6
#define FILM_ADAPTER_MAGIC 0x54303031u
#define FILM_NO_TRIGGER 0xffffffffu

#ifndef __ASSEMBLER__
/* Same layout as Jake's struct film_recipe in lib/films/include/film_sims.h. */
struct film_recipe {
    short matrix[9];
    short chroma[4];
    unsigned char bounds[4];
    short corrections[5];
    unsigned short gains[5];
    unsigned char segments[9];
    unsigned char gain_source;
    unsigned short points[28];
};
_Static_assert(sizeof(struct film_recipe) == 116, "film_recipe size");
_Static_assert(__builtin_offsetof(struct film_recipe, gain_source) == 59, "gain_source offset");

/* The test writes trigger, film and sites; the adapter writes the rest. */
struct film_adapter_state {
    unsigned int magic;
    unsigned int trigger;
    unsigned int film;
    unsigned int unknown_site;
    unsigned int sites[FILM_SITE_COUNT];
    unsigned int calls[FILM_SITE_COUNT];
    unsigned int recipe_hits[FILM_SITE_COUNT];
    /* Scan context seen at the last gain hook: +0x104, +0x108, +0xe8, +0xec, +0x114. */
    unsigned int gain_context[2][5];
    unsigned int trace_count;
};
_Static_assert(sizeof(struct film_adapter_state) == 16 + 3 * 4 * FILM_SITE_COUNT + 44, "state size");
#endif /* __ASSEMBLER__ */

#endif
