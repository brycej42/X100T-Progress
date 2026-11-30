# X100T milestone 13 final report

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles.*

2026-11-11. Static and emulator research only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.** No installable firmware, no boot file, no card, no commit or push.

Evidence classes used: VERIFIED IN ORIGINAL X100T FIRMWARE · VERIFIED ON PHYSICAL X100T HARDWARE (never used — none exists) · VERIFIED ON RELATED HARDWARE ONLY · VERIFIED IN EMULATION · MEASURED HOST RESULT · UPSTREAM SOURCE FACT · INFERRED · UNKNOWN · BLOCKED · UNSUPPORTED.

## A. Reproduced baseline

Suite at start: 1,320 passed, 0 failed, 0 skipped (`reports/pytest-m13-baseline.log`). Firmware SHA-256 `8c84b29e…f3dd3d` verified. Sources identical to the milestone-12 end record. Reference checkout `HEAD `<private rev>`, status and submodules unchanged; `origin/main` had moved again (cause not inferred, no Git network op run). Default adapter `reports/film-processing/build/manifest.json` = `50524cd0…`, the qualified sixteen-film build.

## B. Public upstream research (read-only)

FujiMod's public tracker lists the X100T 1.11 as: Static analysis **Done**; Emulator **2 of 15**; Camera **Needs an owner**; FujiMod **Not yet**; SD card and install **Not yet**. The X70 1.10 is **Done** across every track (FujiMod 28 of 28, SD boot and camera done, real on-hardware work). The X-E2S 1.11 has only static analysis Done. The recovery page offers **no** X100T recovery image. So the public state agrees with ours: X100T static analysis is complete; nothing physical is done.

## C. Original X100T boot chain

Loader (vectors at `0x20`, CP15 setup `0x18c4`/`0x1a58`–`0x1a90`, MPU regions 0–4), two kernels (`0x40000`/`0xd0000`), resident units 2–5, overlay arena `0x1980000`–`0x1f40000`, app entries `0x9413dc`/`0x10c1f08`: **VERIFIED IN ORIGINAL X100T FIRMWARE**. Reaches REC (UI 3 / system 1) in emulation. Full stage table in `X100T_M13_BOOT_CHAIN.md`.

## D. X100T boot ROM availability

**BLOCKED.** No X100T ROM captured or obtained. Stages 0–3 (reset, boot-source select, clock/DRAM init, ROM load) are UNKNOWN for X100T. New finding (VERIFIED IN ORIGINAL X100T FIRMWARE): the X100T and X70 1 KiB ROM boot headers differ in exactly one word — `+0x200`, `0x04010001` (X70) → `0x04040001` (X100T) — a DRAM-controller parameter streamed into `0xfff99000` by the ROM initializer. X70 DRAM bring-up is therefore not reusable unchecked.

## E. X70 comparison

Shared: kernel addresses, vector form, CP15 sequence, MPU use, FF80 gate `0xf7` and limits, service USB IDs `0x4cb:0xff80`, 150/151 app80 entries. Different and not reusable: loader bytes (5,351/262,144 differ), DRAM header (one word), app entries, unit sizes, normal USB PID, NAND `max_pages_per_call` (31 vs 63). Family sharing proves nothing on its own; the X70's physical results do not transfer.

## F. SD boot feasibility

Package layout, load map, destinations, alignment and entry points are VERIFIED IN ORIGINAL X100T CODE; a working SD boot is **BLOCKED** (no ROM, no run; `sd-boot.json` lists four unresolved gaps). The X70 has a demonstrated SD boot; the X100T does not inherit it.

## G. FF80 and service research

X100T app80 table at `0x1396040` (150 entries, hash `c88d32b4…`), dispatcher `0x10e08b8`, gate `0xf7`, limits 256 B read / 1 write — all matching the X70 and marked `emulator_confirmed: strict`, meaning located statically, not run on a camera. Memory read via `service_media_memory_word` (`0x24`); destructive `erase_storage` (`0x28`) and `format_storage` (`0x31`) present. A read function is not proof of hardware access, not arbitrary RAM execution, and may have side effects (the gate byte, storage ops). No command was sent to any camera.

## H. Executable memory mapping

Full map in `X100T_M13_MEMORY_MAP.md`. The candidate execution gap `0x4d0000`–`0x640000` is unclaimed by the two known allocators and shows no modeled-device write across boot/menu/shot/playback/bracket/power-off, but its ownership is UNKNOWN. `0x7c0000`–`0x840000` is rejected (Traditional Chinese fonts). No region is safe.

## I. DMA ownership

UNKNOWN and a primary blocker. The emulator maps all RAM for DMA, so no modeled write ≠ no hardware DMA. NAND read-path code located (`nand_read_transfer` `0x9b30c0`); descriptor chains and destination ranges not traced to the candidate. No SAFE DMA classification assigned.

## J. MPU and cache behavior

Loader region 0 is `0x303` (XN clear) over 1 GiB; runtime guards at `0x8a0700`/`0x8a0724`. Stock cache maintenance (ICIALLU, Cortex-R4 whole-D, DCCMVAC/ICIMVAU, barriers) is known. The emulator models **no** cache, so code-in-RAM that works there can run stale on hardware. Real CCSIDR geometry and entry MPU/cache state are UNKNOWN.

## K. Current mod memory requirements

MEASURED: image 270,048 bytes (66,496 code, 203,520 zero buffers), 57,632 free of 327,680. Of `.bss`, 148,180 bytes are rebuildable caches, 43,008 per-pass scratch, 10,240 parser. Only ~66.5 KB must be executable.

## L. Potential memory architecture improvements

A conceptual separated layout (`X100T_M13_MOD_MEMORY_LAYOUT.md`) moves caches/scratch/parser to stock lease classes, cutting the executable requirement to ~66.5 KB. **Not implemented**: it frees no needed RAM and does not create a safe address; the rebuild cost is ~4.8%/pass and lease head-room beside Halation is unresolved.

## M. Recovery capabilities and limitations

No established physical X100T recovery. Every route (cold reset, SD update, FF80/JIG, ROM-SD payload, factory) is UNKNOWN or depends on intact firmware. F07/F08/F09 could be unrecoverable without hardware repair. The X30 precedent (no registered boot ROM asset, "update complete" ≠ bootable) stands.

## N. Relevant failure scenarios

Fifteen classes F01–F15 in `X100T_M13_RECOVERY_FAILURE_MATRIX.md`, each with its recovery dependence and X100T evidence (all UNKNOWN or risk). Loader error traps dead-loop at `0x1f40`+.

## O. Emulator crash status

Open defect, not fixed. Minimal pair `ra0` (restored once at boot, survives) / `sa0` (same guest state, no restore, segfaults). Cause host-side, exact fault BLOCKED (no native stack on Windows). `X100T_M13_EMULATOR_CRASH_STATUS.md`.

## P. Remaining hardware blockers

1. X100T boot ROM (contents, entry state, boot-source). 2. DMA ownership of the candidate range. 3. MPU/cache state on handoff + real geometry. 4. An independent recovery entry surviving F07/F08/F09. 5. Update interruption/transaction semantics.

## Q. Hardware safety matrix

14 rows, verdict **PHYSICAL TESTING NOT READY**: rows 2 (boot ROM) and 10 (nonpersistent execution) BLOCKED, row 14 (emulator crash) FAIL/open, the rest UNKNOWN for hardware. No row is PASS. `X100T_M13_HARDWARE_SAFETY_CASE.md`.

## R. Future validation prerequisites

Phased plan (`X100T_M13_FUTURE_VALIDATION_PLAN.md`): Phase 0 static close-out (safe now), then ROM verification, memory architecture, read-only nonpersistent execution, restoration, limited feature, stability — each gated on independent review and separate authorization. No persistent write before restoration is proven; no flashing as a first test. None authorized now.

## S. Test counts and source evidence

Final suite **1,324 passed, 0 failed, 0 skipped** (`reports/pytest-m13-final.log`): baseline 1,320 plus 4 host static boot tests. Static facts reproduced by `reports/m13_boot_static.py` (DAT hashes verified). No feature code changed. Firmware `8c84b29e…` unchanged.

## T. Workspace integrity

Reference checkout `HEAD `<private rev>`, tracked status and submodules unchanged, 0 files changed outside `.git` (uncapped scan). Development sources: 13 reports, 1 script, 1 test added; no mod source modified. Records in `records/m13-end`. No commit, push or Git network operation; `git --no-optional-locks` used.

## U. Next recommended milestone

Phase 0 static close-out: trace BSS clearing and the allocator, overlay load/unload, NAND DMA descriptors, and version/calibration stores — all offline — then pursue a read-only X100T boot ROM capture on an owner's camera as Phase 1. Do not begin any hardware step without separate authorization.

## V. Final physical testing readiness verdict

**PHYSICAL TESTING NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.** The sixteen-film feature work does not change this. Physical readiness requires X100T hardware evidence that does not yet exist.

*Credits: Jake Teton-Landis (FujiMod original development, EXR II boot/recovery research); Taylor Chapman (contributed implementations); Christopher Rudmin and MariMul (upstream imaging research); Bryce Joles (X100T project research, testing, validation and development).*
