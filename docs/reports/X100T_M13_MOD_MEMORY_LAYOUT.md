# X100T milestone 13: mod memory layout

*FujiMod and `lib/record-memory` by Jake Teton-Landis. Grain and Color Chrome by Taylor Chapman. X100T research and development by Bryce Joles.*

2026-11-11. MEASURED HOST RESULT (sizes) plus static placement facts. Extends `X100T_CODE_SIZE_AUDIT.md`, `X100T_M12_EFFECT_TABLE_ANALYSIS.md`, `X100T_M11_BUFFER_LIFETIME_ANALYSIS.md`. **No new relocation was implemented. No executable physical address is claimed.**

## Current image composition (sixteen-film default, MEASURED)

| Class | Bytes | Needs an executable location? | Lifetime |
|---|---|---|---|
| `.text` (code + folded `.rodata`) | 66,496 | **Yes** | Resident |
| `.data` (initialized writable) | 12 | No (writable) | Resident |
| `.ARM.exidx` | 16 | No | Resident |
| `.bss` zero buffers | 203,520 | No (writable) | Mixed (caches + scratch) |
| **Image total** | **270,048** | | |
| Allocation | 327,680 | | 57,632 free |

The `.bss` splits (from `X100T_M11_BUFFER_LIFETIME_ANALYSIS.md`):

| Sub-class | Bytes | Lifetime |
|---|---|---|
| Caches rebuildable from settings (chrome tables 50,372; halation 36,168; grain patterns 32,768; filtered 16,384; grain table 8,192; template bins 4,096) | 148,180 | Between shots |
| Per-call/per-pass scratch (canvas 30,720; lanes 12,288) | 43,008 | One pass |
| Parser buffers (tokens 6,144; text 4,096) | 10,240 | One load |
| Small state | ~2,100 | Resident |

Only ~66 KB is executable code; ~75% of the footprint is working memory that need not live in executable memory.

## Conceptual map 1: current emulator image (single region)

```
0x4d0000 ┌───────────────────────────────┐  (4-film build; 16-film build around 0x5a0000)
         │ .text  code+rodata   ~66.5 KB │  executable
         │ .data  12 B                   │
         │ .bss   caches        148.2 KB │  writable, persistent between shots
         │ .bss   scratch        43.0 KB │  writable, one pass
         │ .bss   parser         10.2 KB │  writable, one load
         │ .bss   state          ~2.1 KB │
0x600000 └───────────────────────────────┘  (within the 0x4d0000–0x640000 candidate gap)
```

Everything is one contiguous blob in the candidate gap. Placement requirement: one executable, writable region of ~270 KB. Unresolved physical dependency: the whole gap's ownership (DMA, hardware) is UNKNOWN.

## Conceptual map 2: optimized separated code-and-data design

```
Executable, read-only after load:
  [ .text  ~66.5 KB ]               <- the only part that must be executable

Writable, non-executable (stock allocation classes):
  caches   148.2 KB  -> a persistent stock lease (group 0x22, holds Halation planes today)
  scratch   43.0 KB  -> a per-pass lease (freed at pass end)
  parser    10.2 KB  -> taken at load, freed after
  state     ~2.1 KB  -> small resident writable
```

| Component | Placement requirement | Exact size | Unresolved physical dependency |
|---|---|---|---|
| Code | One executable region | ~66.5 KB | Executable-region verification (the core blocker) |
| Persistent caches | A lease that outlives a pass | 148.2 KB | Lease head-room beside Halation's ~2.4 MB per pass; rebuild timing (measured ~31 M instr/pass, `X100T_M12_EFFECT_PERFORMANCE.md`) |
| Per-pass scratch | Pass lease | 43.0 KB | Editing Taylor's grain path; exact-output preservation |
| Parser | Load-time lease | 10.2 KB | None beyond coupling |
| State | Resident writable | ~2.1 KB | None |

This design cuts the executable requirement from ~270 KB to ~66.5 KB. It does **not** create a safe execution address; it only shrinks what must be placed there. It was **not implemented** (milestone 12 decided the saving was not worthwhile without a placement need; the lease rebuild cost ~4.8%/pass and head-room is unresolved).

## Film editor requirement (planning input, not implemented)

`X100T_FILM_EDITOR_MINIMAL_ARCHITECTURE.md` estimates a minimal popup editor at **8–11 KB of code** plus under 0.5 KB new writable state, reusing the existing 4 KB parser text buffer and one 116-byte `struct film_recipe`. It fits in the 57,632 free bytes without any table move. If more code space were needed, map-2's scratch overlay (12,288 bytes, exact) is the first reserve. The editor was **not** started (milestone 13 prioritizes the physical path; the editor must not enlarge the image before placement is verified).

## Rule kept

No significant new memory relocation was implemented without verified allocation ownership, and no physical address was fabricated for the optimized design. The sixteen-film feature set, effects output and recipe behavior are unchanged (`X100T_M12_DEFAULT_ENABLEMENT.md`).
