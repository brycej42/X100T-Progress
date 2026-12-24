/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Local X100T study: effect memory manager over Jake's lib/record-memory. Emulated RAM only. */
#include "x100t_fx_memory.h"

#define UNCACHED_ALIAS (1u << 30)

int fx_memory_acquire(struct fx_memory *memory, unsigned int minimum, unsigned int maximum,
                      const struct x70_record_memory_extent *forbidden, unsigned int forbidden_count)
{
    struct x70_record_memory_limits limits;
    int status;
    limits.minimum = minimum;
    limits.maximum = maximum;
    limits.excluded = forbidden;
    limits.excluded_count = forbidden_count;
    status = x70_record_memory_reserve(FX_MEMORY_GROUP, &limits, &memory->lease);
    if (status)
        return status;
    memory->base = (memory->lease.address & ~UNCACHED_ALIAS);
    memory->base = (memory->base + FX_MEMORY_ALIGN - 1) & ~(FX_MEMORY_ALIGN - 1);
    memory->bytes = memory->lease.bytes - (memory->base - (memory->lease.address & ~UNCACHED_ALIAS));
    memory->used = 0;
    return 0;
}

#ifdef X100T_PIPELINE_MEMORY
volatile unsigned int x100t_fx_memory_peak;
#endif
void *fx_memory_take(struct fx_memory *memory, unsigned int bytes)
{
    unsigned int size = (bytes + FX_MEMORY_ALIGN - 1) & ~(FX_MEMORY_ALIGN - 1);
    unsigned int at;
    if (!memory->lease.code || size < bytes || size > memory->bytes - memory->used)
        return 0;
    at = memory->base + memory->used;
    memory->used += size;
#ifdef X100T_PIPELINE_MEMORY
    if (memory->used > x100t_fx_memory_peak)        /* M81 Track E: the lease's high-water mark in this pass */
        x100t_fx_memory_peak = memory->used;
#endif
    return (void *)at;
}

void fx_memory_rewind(struct fx_memory *memory, unsigned int mark)
{
    if (mark <= memory->used)
        memory->used = mark;
}

int fx_memory_valid(const struct fx_memory *memory)
{
    return memory->lease.code ? x70_record_memory_check(&memory->lease) : -1;
}

int fx_memory_release(struct fx_memory *memory)
{
    int status = x70_record_memory_release(&memory->lease);
    if (!status) {
        memory->lease.code = 0;
        memory->base = memory->bytes = memory->used = 0;
    }
    return status;
}
