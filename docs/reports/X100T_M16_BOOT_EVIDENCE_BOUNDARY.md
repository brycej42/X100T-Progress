# X100T milestone 16: boot evidence boundary

*FujiMod and the EXR II ROM research by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Precise boundary document; not a redo of M13–M15. **The X70 ROM is never used to fill X100T entries. No camera.**

## Partition

| Boot behavior | Partition |
|---|---|
| Loader entry, reset vectors, CP15/MPU setup | **OFFLINE-CLOSED FROM X100T MAIN FIRMWARE** |
| Kernel load addresses, load map, resident units | **OFFLINE-CLOSED** |
| SD/NAND/imaging/USB controller MMIO locations | **OFFLINE-CLOSED** (located in the X100T binary) |
| Updater erase/program primitives | **OFFLINE-CLOSED** |
| BSS-clear loop locations in code | **OFFLINE-REMAINING** |
| Overlay load/unload internals | **OFFLINE-REMAINING** |
| Reset / boot-source select | **PHYSICAL/ROM-BLOCKED** |
| DRAM bring-up (incl. `+0x200`) | **PHYSICAL/ROM-BLOCKED** |
| ROM load path, media selection | **PHYSICAL/ROM-BLOCKED** |
| Cache/MPU state at ROM handoff | **PHYSICAL/ROM-BLOCKED** |
| Recovery/fallback entry | **PHYSICAL/ROM-BLOCKED** |

## `+0x200` header (conservative statement, unchanged)

The X100T and X70 1 KiB ROM boot headers differ at exactly one word (`+0x200`: `0x04010001` → `0x04040001`). **That is the only claim promoted.** No semantic meaning is asserted for the X100T; the regression test (`tests/test_m13_boot_static.py`) checks only the byte difference and its location. The X70-ROM interpretation (a DRAM-array word) is RELATED CAMERA ONLY and does not promote an X100T conclusion.

## Boundary

The boot chain is OFFLINE-CLOSED from the loader's first instruction onward. Everything before it is PHYSICAL/ROM-BLOCKED on the missing X100T boot ROM. The boundary is sharp and is not crossed with X70 evidence.
