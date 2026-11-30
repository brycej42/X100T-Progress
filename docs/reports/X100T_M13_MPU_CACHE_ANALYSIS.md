# X100T milestone 13: MPU and cache analysis

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static CP15 decode (`reports/cp15_census.py`, `reports/memory-forensics/cp15.json`) and emulated stock. Extends `X100T_DMA_AND_CACHE_RESEARCH.md` and `X100T_EXECUTABLE_MEMORY_FORENSICS.md`. **The emulator models no physical cache. No hardware.**

## Protection unit: MPU, not MMU (VERIFIED IN ORIGINAL X100T FIRMWARE)

The X100T is a Cortex-R4F-family core with an **MPU**: region registers, no page tables. The loader writes regions 0–4; the application writes guard regions 5–7.

### Loader MPU table (`reports/boot/mpu-regions.json`)

| Region | Base | Size | Access word | Meaning |
|---|---|---|---|---|
| 0 | `0x0` | 1 GiB | `0x303` | RW, **XN clear** (executable), cacheable |
| 1 | `0x40000000` | 1 GiB | `0x30c` | RW, non-cacheable alias |
| 2 | `0x80000000` | 2 GiB | `0x305` | RW, other type |
| 3 | `0xfff00000` | device | `0x30c` | Device window |
| 4 | `0xffff0000` | 64 KiB | `0x303` | High memory |

These are the loader's values, **not** the final hardware map. Grade: VERIFIED as the loader's writes; the entry state from ROM and any later change are UNKNOWN.

### Runtime guard windows (VERIFIED IN ORIGINAL X100T FIRMWARE)

All 8 application MPU register writes are in two routines:
- `0x8a0700`: sets RGNR, DRACR = 3 (AP = 0, **no access**), DRBAR, DRSR = size<<1 | 1 | subregions<<8.
- `0x8a0724`: clears a region's size/access/base.

Their caller `0x9dc8ec` builds the subregion mask from an address range; `0x9dc8fc` clears regions 5–7. Purpose (INFERRED, strong): fault access to overlay ranges still loading, then release as sections finish. One prefetch abort is seen at boot in emulation.

## Cache operations in stock code (VERIFIED IN ORIGINAL X100T FIRMWARE)

| Operation | Sites | Detail |
|---|---|---|
| SCTLR I/C disable | `0x8a0498`/`0x8a04a0` | clear I (`0x1000`) or C (`0x4`) with DSB/ISB |
| SCTLR I/C enable | `0x8a04c0` | ICIALLU, then Cortex-R4 whole-D (`c15,c5,0`) for C, then enable |
| Whole-cache clean+invalidate | `0x42634` | before the encoder; conditional set/way code present |
| Maintenance by address | DCIMVAC, DCCMVAC, DCCIMVAC, ICIMVAU | 3 sites each |
| CCSIDR (geometry) reads | 3 | emulator answers 0; **hardware value UNKNOWN** |
| TCM region registers | none in scanned app units | loader not scanned |

## Execution requirements vs emulator limitation

| Requirement to run code placed in RAM | Stock provides the primitive? | Emulator exercises it? | Hardware status |
|---|---|---|---|
| Region executable (XN clear) | Region 0 is `0x303`, XN clear | Code at `0x5a0000` executes after stock MPU setup | **UNKNOWN**: ROM/hardware final AP and XN unmeasured |
| D-cache clean to PoU before execute | DCCMVAU-class present | not exercised (no cache model) | **UNKNOWN**: stale lines cannot appear in the emulator |
| I-cache invalidate | ICIMVAU/ICIALLU present | not exercised | **UNKNOWN** |
| Barriers (DSB/ISB) | present | runs, no effect | **UNKNOWN** |
| Branch-predictor flush | not surveyed | — | UNKNOWN |

## The decisive caveat

**A region executing in the emulator does not establish reliable execution on hardware.** The emulator has no cache model, so code written as data and then executed appears to work with no maintenance; on hardware the same sequence without a correct D-clean-to-PoU and I-invalidate can execute stale bytes (`research/firmware-failure-model.md` F03). The X100T's real CCSIDR geometry, write-buffer timing and DMA/cache coherence are all UNKNOWN. Stock's own maintenance sequence is known and would be the model to follow, but it has not been exercised against a cache in this project.

No cache setting was invented; the emulator was not configured to simulate a successful physical execution.
