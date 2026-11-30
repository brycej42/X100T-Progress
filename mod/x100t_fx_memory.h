/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study: temporary effect memory leased from stock's image-resource manager. Data only:
 * a lease is never a place for code, and it lasts only for one pass. */
#ifndef X100T_FX_MEMORY_H
#define X100T_FX_MEMORY_H
#include "x70_record_memory.h"

#define FX_MEMORY_GROUP 0x22u
#define FX_MEMORY_ALIGN 32u

struct fx_memory {
    struct x70_record_memory lease;
    unsigned int base, bytes, used;
};

/* Forbidden ranges are physical. 0 on success; otherwise the reserve status and the handle stays empty. */
int fx_memory_acquire(struct fx_memory *memory, unsigned int minimum, unsigned int maximum,
                      const struct x70_record_memory_extent *forbidden, unsigned int forbidden_count);
/* Cached view of `bytes`, aligned to a cache line, or 0 when it does not fit. */
void *fx_memory_take(struct fx_memory *memory, unsigned int bytes);
/* Rewinds to `mark` so a later stage reuses the space. */
void fx_memory_rewind(struct fx_memory *memory, unsigned int mark);
/* 0 while stock's registry still records this lease. */
int fx_memory_valid(const struct fx_memory *memory);
/* The caller has stopped all use and cleaned its lines. 0 on success. */
int fx_memory_release(struct fx_memory *memory);
#endif
