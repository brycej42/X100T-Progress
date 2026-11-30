# X100T milestone 15: boot-stage evidence boundary

*FujiMod and the EXR II ROM research by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Explicit boot provenance map. **The X100T boot ROM is unavailable; its column is never filled from the X70.** No camera.

## Evidence source per boot claim

Sources: `X100T_BOOT_ROM` (unavailable), `X100T_MAIN_FIRMWARE`, `X70_BOOT_ROM`, `RELATED_CAMERA_FIRMWARE`, `EMULATOR_IMPLEMENTATION`, `INFERENCE`.

| Claim | Knowable from X100T main firmware? | Evidence source | Status |
|---|---|---|---|
| DRAM initialization | No (ROM/board sets it) | X70_BOOT_ROM (interpretation only) | **BLOCKED** for X100T |
| Early RAM contents before loader | No | X100T_BOOT_ROM (unavailable) | **BLOCKED** |
| SD probing at boot | Partial (SD controller `0xfff44/48xxx` located in main firmware) | X100T_MAIN_FIRMWARE + X70_BOOT_ROM for the ROM-era probe | main-firmware part VERIFIED; ROM-era UNKNOWN |
| Boot media selection | No (ROM boot-source strap) | X70_BOOT_ROM | **BLOCKED** for X100T |
| Firmware source selection | No | X70_BOOT_ROM | **BLOCKED** |
| Firmware destination (load map) | Yes | X100T_MAIN_FIRMWARE (load map) | VERIFIED IN ORIGINAL X100T FIRMWARE |
| Cache state at handoff | No | X100T_BOOT_ROM | **BLOCKED** |
| MPU state at handoff | Loader sets regions 0–4 (main firmware); entry state no | X100T_MAIN_FIRMWARE (loader) + BLOCKED (entry) | partial |
| Exception vectors | Yes (loader) | X100T_MAIN_FIRMWARE | VERIFIED |
| Recovery entry | No | X100T_BOOT_ROM | **BLOCKED** |
| Fallback behavior | No | X100T_BOOT_ROM | **BLOCKED** |

Everything that requires pre-main-firmware (ROM) behavior is marked at the boundary and **not** filled from the X70.

## Header `+0x200` recheck (bytes/structure only)

Reconfirmed: the X100T and X70 1 KiB ROM boot headers differ in exactly one word at `+0x200` (`0x04010001` → `0x04040001`); little-endian; shared boot magic. Regression test `tests/test_m13_boot_static.py` asserts only the byte difference and location. The wording stands:

> "Word associated with DRAM initialization in the X70 ROM interpretation; X100T semantics unverified."

No X100T semantics are inferred from the X70 ROM. Claims D/E/F (X100T reads it / interprets it identically / physical meaning) remain **UNKNOWN / BLOCKED** (`X100T_M14_BOOT_HEADER_EVIDENCE.md`).

## Boundary statement

The boot chain is knowable from the X100T main firmware **from the loader's first instruction onward** (vectors, CP15/MPU setup, kernels, load map, SD/NAND controllers). Everything **before** that — reset, boot-source select, DRAM bring-up, ROM load, recovery/fallback — is BLOCKED on an X100T boot ROM that does not exist. The boundary is sharp and is not crossed with X70 evidence.
