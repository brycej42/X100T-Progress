# X100T milestone 15 final report

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles.*

2026-11-11. Adversarial offline continuation: static and emulator only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.** No installable DAT, SD boot image, FF80 procedure or hardware payload; no commit/push/fetch; upstream checkout untouched.

## Baseline reproduced

Firmware SHA-256 `8c84b29e…f3dd3d` verified before every analysis (scanners fail closed on mismatch). Baseline suite **1,330 passed, 0 failed, 0 skipped** (`reports/pytest-m15-baseline.log`). Tools: Python 3.14.8, capstone 5.0.7. Sources identical to the M14 end record. `HEAD `<private rev>`, status/submodules unchanged; `origin/main` moved (not interpreted). Records `records/m15-start`.

## Source / provenance integrity

Reference checkout unchanged; 0 files outside `.git` (uncapped scan). Development sources: 6 M15 reports' scripts/data + 1 test added; no mod source changed (only tier registration).

## Runtime-pointer findings

A conservative interprocedural-aware effective-address analyzer (value lattice over movw/movt, PC-relative `adr`, **literal-pool loads**, add/sub chains, copies, and call arguments) resolved **89,492** memory-access bases: **0 reach the candidate** `0x4d0000`–`0x640000`, and **0** candidate pointers are passed as call arguments. **197,476** accesses have an unresolved (register-indexed/loaded) base — the explicit residual false-negative surface. A control proves the M14 literal-only scan would miss a pc-literal pointer that this analysis catches. (`X100T_M15_EFFECTIVE_ADDRESS_PROVENANCE.md`.)

## Effective-address candidate hits

**Zero** resolved hits. Dynamic sentinel watches across modeled states showed no candidate write ("NO HIT IN EXECUTED EMULATOR PATHS", not SAFE).

## Allocator closure result

**NOT CLOSED.** The three characterized families (heap, resource manager, lease) all base above the candidate and miss it, but a bottom-up signature scan found **2,291** allocator-like global-mutation sites, unclassified. Checked-arithmetic controls (incl. pool-end overflow → UNKNOWN) pass. (`X100T_M15_ALLOCATOR_CLOSURE.md`.)

## SD DMA findings

X100T SD host controller located **in the X100T binary** at `0xfff44000`/`0xfff48000` (not imported from X70). `storage_read_blocks` `0x94cbcc` takes a **caller-supplied** destination and sets the **uncached-alias bit `0x40000000`**. Candidate: POSSIBLE destination (caller-supplied), none observed. (`X100T_M15_SD_DMA.md`.)

## Imaging DMA findings

Controllers located (`0xfff53000`; USB `0xfff54/55000`); descriptor semantics **not decoded** → UNKNOWN PHYSICAL MASTER for the candidate. (`X100T_M15_IMAGING_DMA.md`.)

## Cache / coherency findings

Storage DMA achieves coherency through the **non-cacheable alias** (bit `0x40000000`), so per-transfer clean/invalidate is NOT REQUIRED for storage buffers — a verified memory attribute, not a bug. Executing **mod code** in the candidate would still need the full D-clean/I-invalidate/barrier sequence, which the cacheless emulator **cannot verify**. (`X100T_M15_CACHE_DMA_COHERENCY.md`.)

## Updater transaction graph

Persistent-write primitives located: erase `0x94c958`, write `0x94cb28`, nand write/erase `0x9bc4a0`/`0x9bc690`. Validation/decompress/erase/program stages located; verify/metadata/commit **not traced**. A/B banks, journal, staging, rollback all **UNKNOWN**. (`X100T_M15_UPDATER_TRANSACTION.md`.)

## Updater storage writes

The updater is **confirmed** to write only firmware image storage; other classes UNKNOWN. Per-unit store stays **OPAQUE — POSSIBLE CALIBRATION** (no contents read). Destructive service ops (`0x28`/`0x31`/`0x61`) recorded separately. (`X100T_M15_UPDATER_STORAGE_MAP.md`.)

## Emulator updater failure behavior

**BLOCKED.** The emulator cannot faithfully model the updater (sd-boot `accepted:false`, storage not redirected). No injection performed; failure consequences reasoned statically, with worst-case possible unrecoverability between erase and commit (F07/F08/F09). (`X100T_M15_UPDATER_FAILURE_MATRIX.md`.)

## Boot evidence boundaries

Everything from the loader's first instruction onward is knowable from X100T main firmware; everything before (reset, boot-source, DRAM, ROM load, recovery) is **BLOCKED** on the missing X100T boot ROM. The `+0x200` header label stays downgraded; the X70 column is never used for X100T. (`X100T_M15_BOOT_EVIDENCE_BOUNDARY.md`.)

## Candidate adversarial verdict

**NO CONFLICT IN ANALYZED MAIN-FIRMWARE PATHS** — not SAFE. Strengthened negatives on resolved CPU addresses, known allocators and overlays; UNKNOWN on unresolved bases, SD/NAND/imaging DMA, unmodeled masters, cache-execution safety and unmodeled modes; BLOCKED on the boot ROM. No CONFLICT, no SAFE. (`X100T_M15_CANDIDATE_ADVERSARIAL_REVIEW.md`.)

## Host-crash differential

Host-state inventoried; the crash correlates with **RESET-ON-RESTORE** native state (translated-code cache, TLB, native allocations, timer history), present uninterrupted and discarded by a restore, with identical guest state. Correlation, not root cause; native stack BLOCKED. Checkpoint digest rejection intact and tested. (`X100T_M15_HOST_CRASH_DIFFERENTIAL.md`.)

## Feature / JPEG regression

No film/effect source changed. Full suite **1,334 passed, 0 failed, 0 skipped** (`reports/pytest-m15-final.log`): tiers replay 850, host 300, static 128, boots 56. The 56 boot tests run stock firmware and do **not** execute modified film code. Prior byte-/pixel-identical JPEG qualification (`X100T_M12_DEFAULT_ENABLEMENT.md`) is unaffected — no instrumentation touched the mod image.

## New tests and negative controls

4 host M15 controls (`tests/test_m15_controls.py`): effective-address provenance self-test, allocator-closure self-test, a per-transfer cache-sequence checker (missing clean/invalidate, wrong range, one-line-early, wrong barrier order, wrapper-supplied, range overflow), and a range-overflow non-wrap check. Plus `--self-test` harnesses (9 provenance + 4 allocator controls). Every analyzer verifies the firmware hash and fails closed.

## Open offline questions

Register-indexed/loaded-pointer reachability (197,476 residual), allocator inventory closure (2,291 sites), SD/imaging DMA descriptor decode, updater verify/commit stages and A/B/journal.

## Physical-only questions

X100T boot ROM / DRAM semantics, hardware-capable DMA sets, physical cache under code injection, verified service entry/exit, verified recovery / updater interruption, unmodeled bus masters.

## Updated readiness matrix

No row PASS; boot ROM and nonpersistent load BLOCKED, host crash FAIL (open), the rest UNKNOWN. (`X100T_M15_UPDATED_SAFETY_MATRIX.md`.)

## Phase 0 exit decision

Offline-closed items (resolved-address reachability, known allocators, overlays, SD controller, DMA coherency mechanism, updater write primitives, header recheck, host-state inventory) separated from offline-remaining and physical-only (`X100T_M15_PHASE0_EXIT_MATRIX.md`).

## Recommended next milestone (16)

Continue the offline-remaining items (dataflow for register-indexed bases; allocator closure; SD/imaging descriptor decode; updater commit-stage trace), or continue emulator/UI feature work; hardware stays untouched until the M14 prerequisites are met and separately authorized. No physical step authorized.

## Final safety verdict

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.** Milestone 15 produced falsifiable knowledge and new X100T evidence (SD controller, uncached-alias coherency, updater primitives, effective-address negative) but added no physical evidence, so no physical-safety row advanced to PASS — the expected and correct result.

*Credits: Jake Teton-Landis (FujiMod original development, EXR II boot/recovery research); Taylor Chapman (contributed implementations); Christopher Rudmin and MariMul (upstream imaging research); Bryce Joles (X100T project research, testing, validation and development).*
