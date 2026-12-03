# X100T physical test readiness

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05.

**Decision: NOT READY. Physical testing is not safe to declare while the items below are UNKNOWN.** This document approves nothing and describes no camera procedure.

| Requirement | Status | Basis |
|---|---|---|
| Original update identified by hash | PASS | SHA-256 `8c84b29e…` |
| Stock boot understood through first stage | UNKNOWN | ROM state unmeasured |
| Safe memory region | FAIL | NO SAFE REGION VERIFIED. `0x7c0000`–`0x840000` is rejected: Traditional Chinese overwrites it. `0x4d0000`–`0x600000` stayed unwritten in 13 languages, which is not proof |
| MPU permissions known | UNKNOWN | Loader table decoded; no abort from REC through shots and playback under the emulator's MPU model; nothing measured on a camera |
| Boot ROM SD path shown on X100T | UNKNOWN | X70 evidence only |
| Recovery path shown on X100T | UNKNOWN | Catalog data only |
| Service exit known | UNKNOWN | No X100T entry |
| Settings survive failed start | UNKNOWN | No evidence |
| Cache behavior for image passes | UNKNOWN | Stock cleans the whole cache before the encoder (emulated order); nothing measured. See `X100T_CACHE_STRATEGY.md` |
| Effect working memory | UNKNOWN | Stock lease works under emulation; slot use is Inferred from sessions, and group `0x22`'s purpose is unknown |
| Noise-reduction pixels | UNKNOWN | Emulator does not model them |
| Settings file on a real card | UNKNOWN | Under emulation: two-file storage survives ten power-cut points, damage, full and missing cards. Write-protected card unknown. The emulator has no real write ordering; nothing measured on a card |
| Unmodeled devices | FAIL | Charge bank, face result and graphics control 2 are unmeasured models |
| Face detector timing | UNKNOWN | Stock ordering needs the result after a commit; emulated stock loses shots below about 100 ms |
| Symbols verified | FAIL | 385 candidate symbols unconfirmed |
| Host crash on English media explained | FAIL | Reproducible, cause unknown |

2026-11-06: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED.** New since the table above, all emulated or host: card parsers audited, recipes call stock's setters and an extra stock apply step during recall, and a directory request runs at startup. The extra apply step and directory request are new behavior a camera has never run. Image size of the effects code is about 261 KB in `0x5a0000`, which remains experimental scratch placement.

2026-11-06: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED.** New since the table above, all emulated or host: card parsers audited, recipes call stock's setters and an extra stock apply step during recall, and a directory request runs at startup. Both of those are behavior no camera has run. The effects code is about 261 KB at `0x5a0000`, which remains experimental scratch placement.

2026-11-06, manual ISO: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.** New camera-untested behavior: raw profile writes with stock's flush during recall, and stock's apply step one or two extra times per recall. An emulator-only freeze from calling `0x10857a0` in the tick shows that routine is unsafe outside stock's own paths, and its failure mode is not understood. The recall still calls it.

2026-11-10, milestone 08: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.** New camera-untested behavior: recall writes and may roll back up to 48 settings, with an extra stock apply step. A successful emulator run, checksum or update acknowledgement is not boot safety; the reported X30 non-boot is the reminder.

2026-11-10, milestone 09: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.** New this milestone: emulator checkpoints and fault simulation, both host-side; parser validation for two recipe keys. Nothing here changes what a camera would run except 1,440 bytes of parser code. Checkpoint determinism is the emulator's, not the camera's.

2026-11-10, milestone 10: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.** New this milestone: card film discovery (1,376 more bytes), a load gate, static MPU, cache and register-writer analysis, and a boot feasibility matrix (`X100T_BOOT_RECOVERY_FEASIBILITY.md`). No X100T nonpersistent execution path is established; any future plan starts with read-only evidence of the X100T ROM and a separate safety review.

2026-11-11, milestone 11: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.** Nothing this milestone bears on physical safety: the crash was an emulator host defect, and SD error recovery cannot be observed in the model.

Update this only from new evidence. An emulator pass never turns a hardware row to PASS.

2026-11-11, milestone 12: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.** Icon, lifecycle and table work are emulator results; they do not verify an X100T executable region, DMA ownership, cache or MPU behavior, a nonpersistent execution path or a recovery procedure. The X30 nonbooting incident still shows that emulator success and valid checksums are not enough.

2026-11-11, milestone 13: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.** The formal hardware safety case (`X100T_M13_HARDWARE_SAFETY_CASE.md`) returns PHYSICAL TESTING NOT READY across all 14 rows: the boot ROM and nonpersistent execution are BLOCKED (no X100T ROM capture, no proven ingress), and DMA ownership, MPU/cache state, interruption behavior and recovery are UNKNOWN for hardware. F07/F08/F09 could leave the camera unrecoverable without hardware repair. A future phased plan with hard evidence gates is in `X100T_M13_FUTURE_VALIDATION_PLAN.md`; none of its steps is authorized now.

2026-11-11, milestone 14: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.** The rebuilt 14-row readiness matrix (`X100T_M14_HARDWARE_READINESS_MATRIX.md`) sharpened the evidence on executable-memory ownership, DMA descriptors, the cache contract and service guards but moved **no** row to PASS: the boot ROM and nonpersistent load stay BLOCKED, the rest UNKNOWN for hardware, and the host crash is open. The Phase 0 exit matrix separates offline-closed questions from those needing new physical evidence (`X100T_M14_PHASE0_EXIT_MATRIX.md`).

2026-11-11, milestone 15: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION.** The rebuilt readiness matrix (`X100T_M15_UPDATED_SAFETY_MATRIX.md`) added real X100T evidence (SD controller, uncached-alias DMA coherency, updater write primitives, a stronger effective-address negative) but moved no physical row to PASS: boot ROM and nonpersistent load BLOCKED, host crash FAIL/open, the rest UNKNOWN. Updater interruption testing is BLOCKED (unfaithful emulator). Exit matrix: `X100T_M15_PHASE0_EXIT_MATRIX.md`.

2026-11-11, milestone 16: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** The rebuilt 14-row matrix (`X100T_M16_HARDWARE_SAFETY_CASE.md`) moved no row to PASS: boot ROM and nonpersistent load BLOCKED, host crash FAIL/open, the rest UNKNOWN. M16 decomposed the unresolved effective-address surface, triaged allocators, verified the MPU attribute split (physical alias still UNKNOWN), located DMA masters and reconstructed the updater erase/program path — all offline, adding no physical evidence. Exit matrix: `X100T_M16_EXIT_MATRIX.md`.

2026-11-11, milestone 17: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** The 14-row matrix (`X100T_M17_HARDWARE_SAFETY_CASE.md`) moved no row to PASS: a sound NO_OVERLAP proof for 79,648 accesses and 0 definite candidate overlaps are static results, not physical evidence; boot ROM/nonpersistent BLOCKED, host crash FAIL/open, rest UNKNOWN. Exit matrix: `X100T_M17_EXIT_MATRIX.md`.

2026-11-12, milestone 18: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** The 14-row matrix (`X100T_M18_UPDATED_HARDWARE_SAFETY_CASE.md`) moved no row to PASS: +929 witnessed NO_OVERLAP accesses and 0 definite candidate overlaps are static results, not physical evidence; boot ROM/nonpersistent BLOCKED, host crash FAIL/open, rest UNKNOWN. Exit matrix: `X100T_M18_EXIT_MATRIX.md`.

2026-11-12, milestone 19: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** The safety matrix (`X100T_M19_UPDATED_HARDWARE_SAFETY_CASE.md`) moved no row to PASS: fixing the post-indexed soundness gap (+1,388 accesses, population 288,356) and finding 0 definite candidate overlap are static results, not physical evidence; DMA/boot ROM/physical alias BLOCKED, host crash open, rest UNKNOWN. Exit matrix: `X100T_M19_EXIT_MATRIX.md`.

2026-11-12, milestone 20: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** The safety matrix (`X100T_M20_UPDATED_HARDWARE_SAFETY_CASE.md`) moved no row to PASS: the independent census, the 645,926 revised candidate population, and 0 definite overlap over the analyzed 605,099 are static results, not physical evidence; DMA/boot ROM/physical alias/interrupt writers BLOCKED or OPEN, host crash open, rest UNKNOWN. Exit matrix: `X100T_M20_EXIT_MATRIX.md`.

2026-11-12, milestone 21: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** The matrix (`X100T_M21_PHYSICAL_READINESS_MATRIX.md`) moved no row to PASS: the end-to-end census (645,926 sites, 40,827 blind spot closed, 0 definite overlap) and the FujiMod tracker DB are offline results, not physical evidence; DMA/boot-ROM/cache/physical-alias BLOCKED, interrupt/external writers OPEN, updater/allocator UNKNOWN. Exit matrix: `X100T_M21_EXIT_MATRIX.md`.

2026-11-12, milestone 22: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** The matrix (`X100T_M22_HARDWARE_SAFETY_CASE.md`) moved no row to PASS; an effect-level-evidence column was added. The effect-level audit (0 definite overlap over 4,966,142 effects, full conservation) and the fetched FujiMod tracker (X100T all "Not yet"/"Needs an owner") are offline results, not physical evidence. DMA/boot-ROM/cache/physical-alias BLOCKED; updater/allocator UNKNOWN. Exit/prereqs: `X100T_M22_NEXT_MILESTONE.md`.

2026-11-12, milestone 23: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** The matrix (`X100T_HARDWARE_SAFETY_CASE.md`) moved two ANALYSIS rows to OFFLINE-CLOSED (decoder completeness = 0 missed forms; candidate-range literals = 0 pointers) but no PHYSICAL row to PASS. Boot ROM / DMA / cache / physical-alias remain PHYSICAL-REQUIRED; updater/allocator UNKNOWN. Phase-0 exit matrix: `X100T_M23_EXIT_MATRIX.md`.

2026-11-12, milestone 24: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** M24 added a traced data-flow proof (candidate constants form no pointer; ORACLE_ONLY is data-as-code) and shrank no UNKNOWN unsoundly; no PHYSICAL row changed. DMA/cache/boot-ROM/alias remain PHYSICAL-REQUIRED. Exit matrix: `X100T_M24_EXIT_MATRIX.md`.

2026-11-16, milestone 25: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** No physical row changed. New context: upstream fujimod executes uploaded code by stock-heap allocation (exr2_query_heap, code alias 0x40000000, located cache-maintenance routines) and places boot-patch resident space in the network heap at 0x1E000000 — an alternative to a fixed free region, recorded for M26 study, not adopted, and never camera-verified for the X100T upstream (Camera "Needs an owner").

2026-11-16, milestone 26: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

- No physical row changed.
- M26 made earlier evidence weaker, not stronger: 5,233 NO_OVERLAP claims withdrawn, and 1,028 new ones held pending an independent witness.
- Upstream's heap-execution and resident-space mechanism stays unadopted and was not studied further this milestone.

2026-11-18, milestone 27: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

- Another owner's physical X100T sessions (a private upstream change: service mode, ROM/RAM/NAND capture, SD green-lamp and stock-from-SD) are external observations.
- They authorize nothing here and verify no RAM region, payload or recovery path for this project. No physical row changed.

2026-11-18, milestone 28: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

The stated candidate's top 256 KiB is stock-used (language bank), so any future placement discussion starts from [0x4D0000, 0x600000), which is still unproven.

2026-11-19, milestone 29: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

The candidate is [0x4D0000, 0x600000), unproven. Dial calibration and detent sense are OFFLINE-REQUIRED; they are not done.

2026-11-19, milestone 30: **Decision unchanged: NOT READY. NO SAFE REGION VERIFIED. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-19, milestone 31

Not ready. The blockers are unchanged in kind: 11 run-time flash destinations, 15 UNKNOWN register writes, unexercised movie/eject/language/Wi-Fi paths, 44 UNKNOWN values plus 1 UNSAFE_ESCAPE, 1,028 held sites, interrupts, the allocator and the cache. Register semantics need device evidence (OFFLINE-REQUIRED).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-19, milestone 32

Not ready. New in M32:

- the candidate's lower edge is the end of a run-time NAND load (F16), with zero margin;
- the DMA maps reach the candidate;
- F03 is UNKNOWN.

Movie and WLAN remain NOT-EXERCISED. Register semantics need device evidence (OFFLINE-REQUIRED).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-19, milestone 33

Not ready; the blockers are unchanged (see the M32 section). The M33 work is emulator and host only.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-19, milestone 34

Not ready. Movie, Wi-Fi, and the Fn and custom pickers remain NOT-EXERCISED. Open: 10 UNKNOWN flash sites, 15 UNKNOWN register writes, 44 UNKNOWN values plus 1 UNSAFE_ESCAPE, 1,028 held sites.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-19, milestone 35

Not ready. Wi-Fi, movie, and the Fn and custom pickers remain NOT-EXERCISED.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-19, milestone 36

Not ready. Wi-Fi and movie remain NOT-EXERCISED. Dial calibration is OFFLINE-REQUIRED.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-21, milestone 37

Not ready. Wi-Fi and movie remain NOT-EXERCISED. New blockers for any hardware plan: the slot-list icon defect and an unexplained emulator crash at power-off with the mod loaded. No flash site is proven bounded.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-21, milestone 38

Not ready. Two new emulator blockers stand in the way of any hardware plan: the unexplained power-off model refusal and the deterministic power-off access violation. Movie and Wi-Fi remain NOT-EXERCISED.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-22, milestone 39

Not ready. The power-off refusal was an emulator-selection error, not a firmware or mod problem. The native crash remains unexplained. Movie and Wi-Fi remain NOT-EXERCISED. Host-only features (the recipe library) are not camera-ready.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 40

Not ready, for this project. Upstream reports SD boot v1 and v2 and a NAND stage-1 install on a real X100T (a private upstream change), with uninstall not yet proven on hardware. That is their evidence, not ours.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 41

Not ready. M41 was static analysis and documentation; no camera, USB, SD or NAND action. Upstream hardware results remain their evidence, not ours.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 42

Not ready. The crash fixed in M42 was in the host emulator, so it says nothing about camera safety. No camera, USB, SD or NAND action.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 43

Not ready. Native grain is emulator-native only. No camera, USB, SD or NAND action.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 44

Not ready. All M44 effects are emulator-native only. No camera, USB, SD or NAND action.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-28, milestone 45

Not ready. No camera, USB, SD or NAND action. The clock-based grain seed assumes a camera clock that varies per boot; that is not hardware-verified.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-29, milestone 46

Not ready. No camera, USB, SD or NAND action. The menu architecture changes stock code and data words in emulated RAM only; nothing is hardware-verified.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-30, milestone 47

Not ready. No camera, USB, SD or NAND action. New effects and their memory use are emulator-only; clarity's emulated cost (about 1.04 billion instructions per shot) says nothing about camera time.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-30, milestone 48

Not ready. No camera, USB, SD or NAND action. Clarity's emulated cost (about 0.54 billion instructions) says nothing about camera time. The reset's menu hooks are emulator-verified only.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-11-30, milestone 49

Not ready. No camera, USB, SD or NAND action. The native recipe library and the Exif observations are emulator-only. No physical card was read or written.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-01, milestone 50

Not ready. No camera, USB, SD or NAND action. Recipe saving and favorites write only to disposable emulator card images. Their power-cut results say nothing about physical SD cards.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-01, milestone 51

Not ready. No camera, USB, SD or NAND action. The layout checks are linker and emulator facts; no region is verified on hardware.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-01, milestone 52

Not ready. No camera, USB, SD or NAND action. Film results are emulator evidence with X-E2 sensor data and say nothing about an X100T's color.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-01, milestone 53

Not ready. No camera, USB, SD or NAND action. Duplicate and delete ran only on disposable emulator card images and say nothing about physical SD cards.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-02, milestone 54

Not ready. No camera, USB, SD or NAND action. LIGHT LEAKS was verified only under emulation and on the host.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-02, milestone 55

Not ready. No camera, USB, SD or NAND action. LIGHT LEAKS was verified only under emulation.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**

## Update 2026-12-02, milestone 56

Not ready. No camera, USB, SD or NAND action. FILM BORDERS was verified only under emulation and on the host.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
