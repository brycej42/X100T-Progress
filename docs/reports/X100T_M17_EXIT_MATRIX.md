# X100T milestone 17: offline exit matrix

*X100T research and development by Bryce Joles.*

2026-11-11. Each major question in exactly one class. **No camera.**

## OFFLINE-CLOSED (scoped)

| Question | Evidence |
|---|---|
| Can a sound per-access NO_OVERLAP proof be produced for the candidate? | **Yes** — 79,648 records proven NO_OVERLAP with a 32-bit sound domain + full byte footprint (`X100T_M17_REGISTER_ARITHMETIC.md`). |
| Any definite CPU overlap into the candidate among analyzed paths? | **None** (0 OVERLAP; 1 MAY_OVERLAP = imprecision artifact at `0x9b2560`). |
| Is the M15/M16 allocator-count delta meaningful? | **No** — it is detection-heuristic noise (123-site window sensitivity) (`X100T_M17_ALLOCATOR_RECONCILIATION.md`). |
| Are the DMA controllers located in the X100T binary? | **Yes** — NAND/SD/imaging/USB re-validated. |
| Is the SD `\|0x40000000` a physical uncached alias? | **No** — software transform + MPU attribute VERIFIED; physical identity UNKNOWN/BLOCKED. |

## OFFLINE-REMAINING (available analysis could improve the answer)

| Question | Next analysis |
|---|---|
| Resolve the 209,007 UNKNOWN CPU bases | interprocedural callsite summaries; points-to for loaded pointers; tighter loop-induction bounds; raise the function-size cap |
| Close the allocator inventory | interprocedural global resolution of the UNRESOLVED_GLOBAL_BUCKET; bound the pointer-returning clusters |
| Decode SD/imaging/USB DMA descriptor fields | descriptor-builder trace |
| Updater verify/metadata/commit stages, A/B/journal | post-program stage trace |

## PHYSICAL-BLOCKED (needs unmeasured X100T hardware / boot ROM)

| Question | Why |
|---|---|
| Boot-ROM / DRAM semantics (`+0x200`) | no X100T ROM |
| Physical alias identity (`A` ≡ `A\|0x40000000`) | SoC decode |
| Hardware-capable DMA sets; unmodeled masters | SoC/controller data |
| Physical cache under code injection | emulator cacheless |
| Service entry/exit; recovery; updater interruption outcome | X100T session / hardware / faithful updater emulator (unavailable) |
| Per-component host-crash attribution | no native single-component reset/stack |

No difficult-but-offline problem was parked as PHYSICAL-BLOCKED (the UNKNOWN CPU bases are OFFLINE-REMAINING with concrete next steps); no hardware-only fact is claimed OFFLINE-CLOSED.
