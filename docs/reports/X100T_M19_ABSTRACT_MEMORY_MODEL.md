# X100T milestone 19: abstract memory model

*X100T research and development by Bryce Joles.*

2026-11-12. Object model design and what M19 implements. **HOST STATIC ANALYSIS. No camera.**

## Object classes (design)

ROM_IMAGE_OBJECT, READONLY_FIRMWARE_TABLE, MUTABLE_GLOBAL, GLOBAL_ARRAY_OR_STRUCT, STACK_FRAME, STACK_SLOT_OR_STACK_RANGE, PROVEN_HEAP_OBJECT, ALLOCATOR_POOL, OVERLAY_OBJECT, MMIO_OBJECT, DMA_OR_EXTERNAL_OBJECT, UNKNOWN_MEMORY.

## What M19 implements vs designs

| Element | Status |
|---|---|
| Object+offset pointer domain (exact object + interval offset) | **implemented** for the immutable-firmware class (resolved reads) |
| Read-only firmware table reads | **implemented** (M18 carried forward, re-audited) |
| MUTABLE_GLOBAL object identity + write-sets | **designed**; a bounded per-object may-write analysis is sketched (`X100T_M19_WRITE_SET_ANALYSIS.md`) but **not** run to a program-wide fixpoint — most mutable-global loads stay TOP |
| Strong vs weak updates, partial writes, field sensitivity | **designed**; the implemented analyzer uses the conservative rule (mutable load = TOP, i.e. always weak/unknown) |
| Stack object identity | **designed**; implemented conservatively (sp/fp-relative = TOP) |

## Honest scope

M19 did **not** build a full object-sensitive points-to with per-object write-set fixpoints at firmware scale. It implements: the immutable-firmware object reads (re-audited), the post-indexed-access soundness fix, and the conservative "mutable = TOP" rule. The dominant LOADED_POINTER_TOP class is **not** largely resolved — because resolving it soundly requires the write-set fixpoint that is **OFFLINE-REMAINING** (and, for DMA/interrupt-written globals, may stay UNKNOWN regardless). This is the correct, honest outcome: the milestone explicitly values UNKNOWN over a false NO_OVERLAP.
