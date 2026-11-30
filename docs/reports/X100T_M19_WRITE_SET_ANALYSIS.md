# X100T milestone 19: write-set analysis

*X100T research and development by Bryce Joles.*

2026-11-12. Per-object may-write analysis for mutable globals (Section E). **HOST STATIC ANALYSIS. No camera.**

## Target

M18's LOADED_POINTER_TOP = 167,393 (of 206,388 UNKNOWN). Resolving a loaded pointer soundly requires knowing every writer of the loaded-from object, then forwarding only when all writers store candidate-excluding values.

## The "no writer" rule (Section E2)

**NO WRITER FOUND ≠ IMMUTABLE.** An object is immutable only if its class is inherently read-only or writer discovery is exhaustive under a closed-world assumption. For mutable RAM globals, the writer set must include: direct/indexed/writeback/block stores, memcpy/memset routines, allocator init, overlay loaders, callee side effects, **indirect calls, callbacks, interrupt/exception handlers, and DMA masters**. Several of these (indirect calls, interrupts, DMA) are **not** resolvable offline for the X100T.

## Why the class largely stays UNKNOWN

For a mutable global loaded as a pointer base, the may-write set almost always includes at least one **unknown writer** (an unresolved indirect call, an interrupt handler, or a DMA/external master whose ownership is UNKNOWN project-wide). Under Section E2/E3, an unknown writer forces the loaded value to stay TOP. So the sound result for most of LOADED_POINTER_TOP is **UNKNOWN** — not because the analysis is weak, but because the firmware's mutable globals are genuinely reachable by writers the offline model cannot bound.

## What M19 implements

M19's analyzer applies the conservative rule directly: **every load from a non-immutable (mutable/unknown) object returns TOP**, which is the sound result of "unknown writer may exist". It does **not** attempt a precise write-set forward for mutable globals, because the dominant case (unknown writer present) yields TOP anyway. A precise write-set forward would only help the narrow subset of mutable globals provably written **only** by bounded, candidate-excluding, synchronous stores with **no** async/indirect/DMA writer — a subset that writer discovery would have to prove exhaustively.

## Conclusion

Per-object write-set closure for mutable globals is **OFFLINE-REMAINING**, and for the large fraction of globals reachable by indirect/interrupt/DMA writers it is **effectively UNKNOWN** even with more analysis. M19 keeps those loads UNKNOWN (sound), and documents that the headline LOADED_POINTER_TOP class is not an easy offline win — a correction to any expectation that it would fall quickly.
