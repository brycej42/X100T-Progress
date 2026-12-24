/* SPDX-License-Identifier: GPL-2.0-or-later */
/* M72 half-step HIGHLIGHT TONE and SHADOW TONE (X100T_M72_HALF_STEP_TONE.md). An original approximation: FujiMod's
 * half-step mathematics are not known, and this is not presented as them.
 *
 * Stock (X100T 1.11, X100T_M71_REGISTER_WRITERS.md): 0x93b4cc(key, out) copies the 22 u16 gains (9 fractional bits,
 * 0x200 = 1.0) of the keyed tone grid entry at 0xb6289c to out. Keys 0-99 are HL index * 20 + SH index * 4 + variant,
 * level index order (0, -1, -2, +1, +2). Stock's own two-key blend 0x109bf18 mixes entries per field as
 * a + (((b - a) * t + 0x40) >> 7), stored as 16 bits.
 *
 * Half steps: values 1-4 of FX_TONE_HL / FX_TONE_SH are -1.5, -0.5, +0.5, +1.5. Each is stored with its lower integer
 * neighbor (the anchor: -2, -1, 0, +1) in stock's own setting, and selects the halfway mix (t = 64) of the anchor's and the
 * next level's entries, for the same variant and the other control's level. The mix applies only when the key stock
 * looked up carries the anchor's level, so a stock value changed elsewhere (another control, C1-C7, a recipe, a reset)
 * is never overridden: the half step then has no effect, and the menu shows stock's value (x100t_fx_tone_key). */
#include "x100t_fx_settings.h"
#include "x100t_shooting.h"

#define STOCK_TONE_LOOKUP 0x93b4ccu
/* Three tone-indexed key ranges (M72, X100T_M72_HALF_STEP_TONE.md):
 *   0-99    HL index * 20 + SH index * 4 + variant (M71);
 *   100-199 the same layout (HL levels move only fields HL moves in 0-99, SH likewise; Velvia shoots from it: keys
 *           161 / 181 at HL +1 / +2);
 *   200-224 200 + HL index * 5 + SH index, each entry equal to key 100 + 4 * (key - 200) (variant 0 of the second
 *           block); 7 lookups per shot use it (215 at HL +1, 205 at HL -1, 202 at SH -2).
 * Keys 225-235 are not indexed by tone and are left as stock. */
#define BLOCK_KEYS 100u
#define MIX_KEYS 200u
#define SMALL_KEYS 225u
#define FIELDS 22u
#ifndef HALF
#define HALF 64             /* the halfway weight of stock's 7-bit blend; tests/host/tone_host.c builds others as controls */
#endif

/* level index (ORDER) of each half value's anchor and of the next level, values 1-4 */
static const unsigned char anchor_index[5] = {0, 2, 1, 0, 3};
static const unsigned char next_index[5] = {0, 1, 0, 3, 4};

/* Report: 0 lookups seen, 1 lookups mixed, 2 last key, 3 last HL step, 4 last SH step, 5 refused keys (>= 225 with a
 * half step selected), 6 lookups suspended (RAW development), 7 last refused key. */
volatile unsigned int x100t_fx_tone[8];
volatile unsigned int x100t_fx_tone_suspended;
#ifdef X100T_CUSTOM_BKT
volatile unsigned int x100t_tone_framed, x100t_tone_frame[2];
#endif

#ifdef X100T_TONE_HOST     /* tests/host/tone_host.c: the stock grid read from a file */
void x100t_tone_host_lookup(unsigned int key, unsigned short *out);
#define lookup x100t_tone_host_lookup
#else
static void lookup(unsigned int key, unsigned short *out)
{
    ((void (*)(unsigned int, unsigned short *))STOCK_TONE_LOOKUP)(key, out);
}
#endif

void x100t_fx_tone_mix(const unsigned short *a, const unsigned short *b, unsigned short *out)
{
    unsigned int i;
    for (i = 0; i < FIELDS; ++i) {
        int d = (int)b[i] - (int)a[i];
        out[i] = (unsigned short)(a[i] + ((d * HALF + 0x40) >> 7));
    }
}

/* The level step (in keys) a half value adds to a key whose level index is `index`, or 0. */
static int step(unsigned int half, unsigned int index, int unit)
{
    if (half == 0u || half > 4u || index != anchor_index[half])
        return 0;
    return ((int)next_index[half] - (int)index) * unit;
}

/* Called after every stock grid lookup (x100t_tone_lookup_entry). */
void x100t_fx_tone_after(unsigned int key, unsigned short *out)
{
#ifdef X100T_CUSTOM_BKT     /* M87: a custom bracket's frame takes its own slot's half steps (x100t_photo_developing) */
    unsigned int hl = x100t_tone_framed ? x100t_tone_frame[0] : x100t_fx_values[FX_TONE_HL],
                 sh = x100t_tone_framed ? x100t_tone_frame[1] : x100t_fx_values[FX_TONE_SH];
#else
    unsigned int hl = x100t_fx_values[FX_TONE_HL], sh = x100t_fx_values[FX_TONE_SH];
#endif
    unsigned short a[FIELDS], b[FIELDS], c[FIELDS], d[FIELDS];
    int dh, ds;
    unsigned int i;
    ++x100t_fx_tone[0];
    if (!hl && !sh)
        return;
    if (x100t_fx_tone_suspended) {
        ++x100t_fx_tone[6];
        return;
    }
    if (key < MIX_KEYS) {
        dh = step(hl, key % BLOCK_KEYS / 20u, 20);
        ds = step(sh, key % 20u / 4u, 4);
    } else if (key < SMALL_KEYS) {
        dh = step(hl, (key - MIX_KEYS) / 5u, 5);
        ds = step(sh, (key - MIX_KEYS) % 5u, 1);
    } else {
        ++x100t_fx_tone[5];
        x100t_fx_tone[7] = key;
        return;
    }
    if (!dh && !ds)
        return;
    for (i = 0; i < FIELDS; ++i)
        a[i] = out[i];
    if (dh && ds) {             /* both: the HL mix at the anchor SH and at the next SH, then their SH mix */
        lookup(key + (unsigned int)dh, b);
        lookup(key + (unsigned int)ds, c);
        lookup(key + (unsigned int)(dh + ds), d);
        x100t_fx_tone_mix(a, b, a);
        x100t_fx_tone_mix(c, d, c);
        x100t_fx_tone_mix(a, c, out);
    } else {
        lookup(key + (unsigned int)(dh + ds), b);
        x100t_fx_tone_mix(a, b, out);
    }
    ++x100t_fx_tone[1];
    x100t_fx_tone[2] = key;
    x100t_fx_tone[3] = (unsigned int)dh;
    x100t_fx_tone[4] = (unsigned int)ds;
}

/* The picker's keys: stock 0-4 are +2..-2 (stored input 2 - level); the mod adds 5-8 for -1.5, -0.5, +0.5, +1.5, whose
 * value rows are their anchors' (keys 4, 3, 2, 1), so stock stores the anchor. Half value v is key 4 + v. */
static unsigned int index_of(unsigned int setting)
{
    return setting == FX_TONE_HL_SETTING ? FX_TONE_HL : FX_TONE_SH;
}

/* Apply (x100t_apply_entry): a stock key clears the half step; an added key selects it. */
void x100t_fx_tone_chosen(unsigned int setting, unsigned int key)
{
    unsigned int value = key >= 5u && key <= 8u ? key - 4u : 0u;
#ifdef X100T_FILM_ROLL
    if (x100t_roll_locked())        /* M87: stock's write of the whole step is refused with it */
        return;
#endif
    if (key <= 8u && x100t_fx_values[index_of(setting)] != value)
        fx_settings_changed(index_of(setting), value);
}

/* Translate (x100t_translate_entry): stock's key for the stored value, or the half key while it is in effect. */
unsigned int x100t_fx_tone_key(unsigned int key, unsigned int setting)
{
    unsigned int half = x100t_fx_values[index_of(setting)];
    if (half >= 1u && half <= 4u && key == 9u - (4u + half))
        return 4u + half;
    return key;
}
