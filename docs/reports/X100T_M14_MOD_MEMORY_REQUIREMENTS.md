# X100T milestone 14: mod memory requirements

*FujiMod and `lib/record-memory` by Jake Teton-Landis. Grain and Color Chrome by Taylor Chapman. X100T research and development by Bryce Joles.*

2026-11-11. MEASURED HOST RESULT from the current sixteen-film build ELF (`reports/grain-arm/build/m12d-fx-all-d3/fx.elf`), `llvm`/elftools section headers. Extends `X100T_M13_MOD_MEMORY_LAYOUT.md`. **No physical addresses assigned. No relocation implemented.**

## Exact composition (MEASURED, linker section headers)

| Section | Bytes | Class | Addr |
|---|---|---|---|
| `.text` (code + folded `.rodata` constants) | **66,480** | executable instructions + read-only constants | `0x5a0010` |
| `.ARM.exidx` | 16 | unwind index (non-exec) | `0x5a0000` |
| `.data` | 12 | initialized writable | `0x5b03c0` |
| `.bss` | 203,520 | zero-filled state | `0x5b03e0` |
| **Sum** | **270,028** | | |
| Published image | 270,048 | includes alignment padding (+20) | from `0x5a0000` |

`.bss` sub-classes (from `X100T_M11_BUFFER_LIFETIME_ANALYSIS.md`): persistent caches 148,180 (chrome 50,372; halation 36,168; grain patterns 32,768; filtered 16,384; grain table 8,192; template bins 4,096); per-pass scratch 43,008 (canvas 30,720; lanes 12,288); parser 10,240 (tokens 6,144; text 4,096); small state ~2,092. These reconcile to 203,520 within the small-state remainder.

## Conceptual layouts (no physical addresses)

| # | Layout | Executable | Immutable (RO const) | Long-lived writable | Transient peak | Alignment | Cache need | DMA exposure | Stock-allocator dep |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Current contiguous image | 66,480 (incl. const) | — (folded in .text) | 193,280 (caches+state) | +43,008 scratch | 4 KiB region | clean+inv before exec | none observed | none |
| 2 | Separated exec + immutable + writable | ~62 KB code | ~4.5 KB const | 148,180 caches + ~2 KB state | 43,008 scratch | code page-aligned | same | none | none |
| 3 | Minimal exec + stock-allocated transient | ~62 KB code | ~4.5 KB const | ~2 KB state | 191,188 from a lease per pass | code page-aligned | clean+inv per pass | lease RAM is cacheable | resource lease (group 0x22) |
| 4 | Lazy-generated tables | ~62 KB code | ~4.5 KB const | ~2 KB state + on-demand | tables rebuilt in a lease | same | per rebuild | same | lease + rebuild timing |

Layout 3/4 cut long-lived writable to ~2 KB but add ~31 M guest instructions/pass to rebuild caches (`X100T_M12_EFFECT_PERFORMANCE.md`) and depend on lease head-room beside Halation's ~2.4 MB. Only ~66.5 KB ever needs to be executable in any layout.

## Rules kept

- Exact linker values used (66,480, not "~66.5 KB") where available; "~66.5 KB" remains a convenient round figure in prose only.
- No conceptual layout is assigned a physical address, and none is implemented.
- Film rendering, sixteen-film functionality and effects output are unchanged (`X100T_M12_DEFAULT_ENABLEMENT.md`); this report measures, it does not modify.
