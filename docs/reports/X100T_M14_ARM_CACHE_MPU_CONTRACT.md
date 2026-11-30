# X100T milestone 14: ARM cache and MPU contract

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Static CP15 evidence (`reports/memory-forensics/cp15.json`) and `firmware.json`. Consolidates `X100T_M13_MPU_CACHE_ANALYSIS.md` with the architecture-identity evidence. **The emulator models no physical cache. No camera.**

## Architecture identity, from evidence (not assumed)

| Evidence | Finding | Grade |
|---|---|---|
| Registry ISA | "ARMv7 ARM state; Cortex-R4F" (`firmware.json` `cpu`) | registry fact |
| Whole-D-cache op | `c15,c5,0` (DCCISW-class Cortex-R4 whole-cache) at `0x8a04c0` | VERIFIED IN ORIGINAL X100T FIRMWARE |
| Cache-lockdown CP15 | ROM uses `mcr p15,0,rX,c9,c12` (performance/lockdown) | VERIFIED ON RELATED HARDWARE (X70 ROM) |
| Protection | MPU region registers, no page tables | VERIFIED IN ORIGINAL X100T FIRMWARE |
| TCM region registers | none written in scanned app units | VERIFIED (absence in scan) |

The `c15,c5,0` whole-cache operation is Cortex-R4-specific, so the Cortex-R4F identity is **supported by the firmware's own instructions**, not only by the registry label. The official Arm Cortex-R4 TRM is the applicable reference once identity is established; the uncached alias `0x40000000` is registry-inferred from X70 family, **not verified on X100T** (`firmware.json` says so).

## Cache and barrier operations in stock code (VERIFIED IN ORIGINAL X100T FIRMWARE)

| Operation | Sites | Detail |
|---|---|---|
| SCTLR I/C disable | `0x8a0498`/`0x8a04a0` | clear I (`0x1000`) or C (`0x4`) with DSB/ISB |
| SCTLR I/C enable | `0x8a04c0` | ICIALLU, then whole-D `c15,c5,0`, then enable |
| Whole clean+invalidate | `0x42634` | before the encoder |
| By-address maintenance | DCIMVAC, DCCMVAC, DCCIMVAC, ICIMVAU | 3 sites each |
| Barriers | DSB/DMB/ISB | around the above |
| MPU region set / clear | `0x8a0700` / `0x8a0724` | runtime overlay guards |

## The execution-coherency contract (the decisive point)

Code bytes present in RAM are **not** proof they execute correctly on hardware. On a cached ARM R4F, instructions written as data require, before execution:

1. D-cache clean to the point of unification (DCCMVAU-class) over the written range,
2. I-cache invalidate (ICIMVAU / ICIALLU) over the same range,
3. a DSB then ISB.

Stock provides all of these primitives, but **this project has never exercised them against a cache**: the emulator has no cache model, so:

- successful emulator execution of code at `0x5a0000` **cannot** verify physical cache coherency, and
- the absence of cache failures in emulation **cannot** lower physical risk.

For DMA buffers, stock wraps transfers with its whole-cache sequence (documented), but per-transfer clean/invalidate was not isolated for the NAND path in `X100T_M14_NAND_DMA.md`.

## Candidate `0x4d0000`–`0x640000` execution attributes

| Requirement | Status |
|---|---|
| Region executable (XN clear) | Loader region 0 is `0x303` (XN clear) over 1 GiB; code runs there in emulation | hardware final AP/XN **UNKNOWN** |
| Real CCSIDR geometry | CCSIDR read 3×; emulator answers 0 | **UNKNOWN** |
| Correct maintenance for written code | stock sequence known, not exercised | **UNKNOWN** on hardware |
| Entry MPU/cache state from ROM | — | **UNKNOWN / BLOCKED** (no X100T ROM) |

No cache setting was invented; the emulator was not configured to simulate a successful physical execution. Cache and MPU execution attributes remain **physical safety blockers**.
