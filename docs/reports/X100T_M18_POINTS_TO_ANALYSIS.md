# X100T milestone 18: points-to analysis

*X100T research and development by Bryce Joles.*

2026-11-12. The bounded points-to layer. **HOST STATIC ANALYSIS. No camera.**

## What M18 resolves

**Immutable-firmware points-to only**: a load `ldr rb,[rt,#imm]` whose base `rt` is an EXACT address in a read-only resident region reads the actual firmware word (the pointed-to pointer). This resolves firmware-constant pointer tables and is the main source of M18's +929 NO_OVERLAP over M17. It is sound under the stated immutable-firmware assumption (`X100T_M18_ABSTRACT_MEMORY_MODEL.md`).

## What stays UNKNOWN (the dominant residual)

- **Pointers loaded from mutable RAM** (`LOADED_POINTER_TOP` = 167,393, 81% of UNKNOWN) → TOP, because an unknown writer (another function, interrupt, DMA, task) may reach the object. M18 does **not** do a general points-to for mutable globals (no write-set summarization across the program).
- Multi-hop chains through mutable memory → UNKNOWN.

## Soundness discipline

No points-to target is dropped to improve runtime: a mutable-memory load is TOP (the full unknown set), never a truncated finite set. The immutable-firmware read is the only case where a concrete pointer is produced, and only when the backing region is read-only in the model.

## Status

Bounded points-to for immutable firmware: **implemented** (+929 NO_OVERLAP). General points-to for mutable globals: **OFFLINE-REMAINING** — it needs per-object write-set summaries, and it is the single largest offline lever (81% of UNKNOWN).
