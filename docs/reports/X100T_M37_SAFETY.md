# X100T milestone 37: targeted memory-safety regression (Gate 7)

*X100T research and development by Bryce Joles.*

2026-11-20. **NO SAFE REGION VERIFIED. No camera.**

The research-only candidate is [0x4D0000, 0x600000). The stock-used language bank, [0x600000, 0x640000), is excluded.

| Finding | M36 | M37 | New evidence (independent of earlier methods?) |
|---|---|---|---|
| Flash sites not proven | 10 UNKNOWN | **10 not proven**: 7 CONDITIONAL_BOUND, 1 OBSERVED_OUTSIDE, 2 UNKNOWN | F03 r4 observed and indirect targets audited (dynamic + structural); F05 resolved to static section_table data; five unreferenced functions (static reference search over all units, including data). See `X100T_M37_FLASH_SITES.md` |
| F16 lower edge | ends exactly at 0x4D0000 | unchanged | — |
| Section-table assumption A | strengthened statically (constant references) | **strengthened, not proven**: no constant-address and no locally derived table-pointer store into the protected data; 490,397 stores unbounded | a pointer-provenance method (new), plus a relaxed method that found the one real boot store (outside the protected data). See `X100T_M37_SECTION_TABLE.md` |
| Register writes | 15 UNKNOWN | unchanged | — |
| DMA | the maps reach the candidate | unchanged | — |
| Values | 1 bounded / 44 UNKNOWN / 1 UNSAFE_ESCAPE (a stack-slot address, not a proven candidate pointer) | unchanged | — |
| ABI | 1,028 held UNKNOWN; 301 AAPCS-conditional sites unproven | unchanged | — |

## Watch controls and coverage

M37 ran **no new whole-candidate stock memory watch**, because the brief asks not to repeat the same method. The M35 stock sessions stand: 0 candidate writes, with positive controls (a DMA write via a patched language row; mod CPU stores) and one recorded saturation (2,000,000 records in the mod runs).

The M37 stock sessions (the flash trace and the Fn1 movie session) used read-only instruction and MMIO observers, not memory watches.

The M37 Gate 1 runs load the mod. Its writes are inside the candidate **by design** and are not stock evidence.

## The emulator crash found in M37

The P3 change-to-Provia flow crashed the native emulator during `--halt` (access violation 0xC0000005) at the same point twice (instruction 12,725,350,000). This is an emulator fault, not a firmware write. Whether the mod is involved is in `X100T_M37_PICKER_CONFIRMATION.md`.

Zero observed stock writes do not establish a safe physical region.
