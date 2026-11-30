# X100T milestone 14 final report

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. fffw by tiredboffin. X100T research, testing, validation and development by Bryce Joles.*

2026-11-11. Offline Phase 0 close-out: static and emulator only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.** No installable firmware, boot file, card, or hardware payload; no commit, fetch or push; no non-open firmware-mod code copied.

## A. Baseline reproduction

Firmware SHA-256 `8c84b29e…f3dd3d` verified before parsing. Baseline suite **1,324 passed, 0 failed, 0 skipped** (`reports/pytest-m14-baseline.log`). Tool versions: Python 3.14.8, capstone 5.0.7. Sources identical to the M13 end record. Reference checkout `HEAD `<private rev>`, status/submodules unchanged; `origin/main` moved again (cause not interpreted, no Git network op). Records in `records/m14-start`.

## B. Upstream evidence audit

Crawl 2026-11-11. Public tracker: X100T static analysis **Done**, Emulator **2 of 15**, Camera **Needs an owner**, FujiMod/SD **Not yet** — no X100T physical result. X70 **Done** across all tracks (related hardware only). No X100T recovery image. fffw `ffre` is "unpublished, abandoned", partial on XE2, not X100T. The mod itself is not open source; none copied. `X100T_M14_UPSTREAM_EVIDENCE_AUDIT.md`.

## C. Startup initialization map

1,341 clear/copy loops mapped (`X100T_M14_STARTUP_INITIALIZATION.md`). Two large zero ranges (`0xbde520`–`0xf52b00`, `0x152e2e0`–`0x1977800`), **neither overlapping the candidate**. The 10 movw/movt constants numerically inside the candidate are all non-pointers (comparison bounds, offsets, a 23-bit mask `0x7fffff`, stored data). Six negative controls pass.

## D. Allocator / pool architecture

Three dynamic-memory systems catalogued: dlmalloc-style heap (`0xdd2b00`–`0xf52b00`), image-resource manager (`0x039c4000`+), resource lease (group `0x22`, `0x180f700`). **None reaches the candidate** — all base above `0x640000` and grow away. Other pools UNKNOWN. `X100T_M14_ALLOCATOR_AND_POOL_CONTRACTS.md`.

## E. Overlay / loadable-module lifetimes

Three overlay banks in the arena `0x1980000`–`0x1f40000`; none overlaps the candidate. Guard routines `0x8a0700`/`0x8a0724` re-confirmed as overlay MPU guards. Updater/RAW occupancy UNKNOWN. `X100T_M14_OVERLAY_AND_LOADABLE_MODULE_LIFETIMES.md`.

## F. NAND DMA findings

`nand_read_transfer` `0x9b30c0`; controller `0xfff52000`, aperture `0xfff52400`, DMA state table `0xc9fe58`, channels 0–1, callback `0x9af4d8`, destination alignment 32, ≤31 pages/call. **Destination is caller-supplied** → the candidate is a POSSIBLE (bounded) DMA destination, none observed. `X100T_M14_NAND_DMA.md`.

## G. SD / JPEG DMA findings

SD (SDHCI) and imaging descriptor formats not traced statically; both UNKNOWN PHYSICAL MASTER for the candidate. The developed plane uses the uncached alias `0x46a0e7c0`/`0x6a0e7c0`. `X100T_M14_SD_JPEG_DMA.md`.

## H. ARM / cache / MPU findings

Cortex-R4F identity supported by the firmware's own `c15,c5,0` whole-cache op (not only the registry label). Stock provides the full maintenance set (ICIALLU, whole-D, DCCMVAC/ICIMVAU, DSB/ISB) but it is **never exercised against a cache** — the emulator models none, so emulator execution cannot verify physical coherency. `X100T_M14_ARM_CACHE_MPU_CONTRACT.md`.

## I. Persistent-store classes

Six classes mapped by semantics (`X100T_M14_PERSISTENT_STORAGE_MAP.md`), structure only — no identity/calibration values read. The per-unit parameter store is labelled OPAQUE FACTORY/PERSISTENT RECORD — POSSIBLE CALIBRATION. Destructive service ops (`0x28`/`0x31`/`0x61`) excluded.

## J. Boot-header finding and confidence

Bytes differ at `+0x200` (`0x04010001`→`0x04040001`): **VERIFIED IN ORIGINAL X100T FIRMWARE** (reproduced, hash-checked). The "DRAM-controller parameter" label is **downgraded** to "associated with DRAM init in the X70 ROM interpretation; X100T semantics unverified" (claims D/E/F UNKNOWN, no X100T ROM). Regression test asserts bytes/structure only. `X100T_M14_BOOT_HEADER_EVIDENCE.md`.

## K. FF80 / service side effects

`0x24` memory-word handler validates alignment and range and is session-gated; it is a validated word R/W, not jump-to-RAM. Destructive classes excluded. The service exit is unreviewed for X100T, so **no workflow is classified read-only**. No command bytes or procedure produced. `X100T_M14_FF80_SIDE_EFFECT_AUDIT.md`.

## L. Temporal memory map

14 intervals merged (`reports/m14_memory_timeline.json`, `X100T_M14_TEMPORAL_MEMORY_OWNERSHIP.md`), each with CPU/DMA/overlay/MPU/cache/emulator-coverage.

## M. Candidate-region reassessment

`0x4d0000`–`0x640000`: **NO CONFLICT IN ANALYZED MAIN-FIRMWARE PATHS** — explicitly **not SAFE**. Falsifiers that remain open: runtime-derived pointers, caller-supplied NAND buffers, unmodeled DMA masters, service/updater/RAW modes, the ROM-era (invisible without an X100T ROM). `0x7c0000`–`0x840000` stays **REJECTED** (fonts).

## N. Exact mod memory composition

`.text` 66,480 (executable + folded constants), `.ARM.exidx` 16, `.data` 12, `.bss` 203,520; image 270,048 with padding. Only ~66.5 KB ever needs to be executable. Four conceptual layouts, none with physical addresses, none implemented. `X100T_M14_MOD_MEMORY_REQUIREMENTS.md`.

## O. Host-crash differential

Minimal pair preserved (`ra0` survives, `sa0` segfaults, identical guest state). The crash correlates with host state reset by a restore, not guest-visible, accumulated by boot; no single cause claimed, native stack BLOCKED. Checkpoint validation not weakened (`restore()` refuses on digest mismatch). `X100T_M14_HOST_CRASH_DIFFERENTIAL.md`.

## P. New tests and negative controls

6 new host controls (`tests/test_m14_controls.py`): interval overlap, oversized-copy, constant resolver, endianness, allocator reachability, checkpoint rejection — each fails for the expected reason. Plus `--self-test` harnesses in the two scanners.

## Q. Offline questions closed

Startup-init overlap, constructed-pointer, allocator reachability, overlay occupancy, NAND descriptor path, header byte-difference, destructive-service separation, exact mod composition. `X100T_M14_PHASE0_EXIT_MATRIX.md`.

## R. Offline questions still answerable

Runtime-derived candidate pointers (dataflow), SD/imaging DMA descriptors, complete allocator inventory, updater transaction trace + offline failure injection, per-transfer cache maintenance, precise BSS-clear loop locations.

## S. Questions requiring physical evidence

Exact X100T boot-ROM behavior, board DRAM init (`+0x200` meaning), physical DMA masters, physical cache under code injection, verified X100T service entry/exit, verified X100T recovery.

## T. Updated hardware readiness matrix

14 rows, verdict **PHYSICAL TESTING NOT READY**: boot ROM and nonpersistent load BLOCKED, the rest UNKNOWN for hardware, emulator confidence partial with an open host crash. No row PASS. `X100T_M14_HARDWARE_READINESS_MATRIX.md`.

## U. Workspace integrity

`HEAD `<private rev>`, status/submodules unchanged, 0 files changed outside `.git` (uncapped scan). 18 reports, 3 scripts, several JSON/CSV, 1 host test added; no mod source changed (only tier registration). Records in `records/m14-end`. No commit/push/fetch; `git --no-optional-locks` used.

## V. Recommended Milestone 15

Continue the **OFFLINE WORK REMAINS** items; hardware stays untouched until the prerequisites in `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` are met and separately authorized. No operational hardware procedure is written.

## W. Final physical-readiness verdict

**PHYSICAL TESTING NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.** Milestone 14 produced falsifiable knowledge and closed several offline questions, but moved no physical-safety row toward PASS, which is an acceptable and expected result.

## S′. Test counts

Final suite **1,330 passed, 0 failed, 0 skipped** (`reports/pytest-m14-final.log`): 1,324 baseline + 6 host controls. No feature code changed.

*Credits: Jake Teton-Landis (FujiMod original development, EXR II boot/recovery research); Taylor Chapman (contributed implementations); Christopher Rudmin and MariMul (upstream imaging research); Bryce Joles (X100T project research, testing, validation and development).*
