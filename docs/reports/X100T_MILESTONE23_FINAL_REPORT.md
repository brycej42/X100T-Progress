# X100T milestone 23 final report

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles.*

2026-11-12. Independent re-decode, deepened memory safety, tracker integration, feature roadmap: **static host analysis only.** **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** No installable/bootable artifact; no commit/push/fetch of the code repo; Jake's private upstream repository checkout untouched.

Evidence labels: **[REPRODUCED]** / **[MECHANICAL]** / **[FETCHED]** / **[INFERRED]** / **[UNKNOWN]** / **[BLOCKED]**.

## A. Reproduced baseline
**[MECHANICAL]** Firmware `8c84b29e…60f3dd3d`, 53,086,984 bytes VERIFIED fail-closed; Jake's checkout HEAD `<private rev>`, 0 untracked; M22 baseline **1,433 passed** reproduced. Final count after +M23 tests in `TEST_RESULTS.md` (from runner).

## B. Effect census — independent re-decode & completeness
**[MECHANICAL]** A second decoder (comprehensive Capstone memory detector) cross-checked every word against the oracle: **CAPSTONE_MEM_ONLY = 0** — the oracle misses no candidate-relevant memory form. BOTH_MEMORY 598,682 + ORACLE_ONLY 6,417 = 605,099 (reconciles). A real finding (38 PC-base VFP VLDM/VSTM) was investigated and resolved as correctly-excluded PC-based data-as-code. VFP double-word stride verified (8-byte elements stride by 8; conservation holds). 246,047 Capstone-undecodable words: 203,899 Thumb-decodable — **not** evidence of Thumb code (A32 surface; data forms valid Thumb). Witness sample expanded to 5,000; 3 MAY_OVERLAP preserved; 0 definite. (`X100T_M23_EFFECT_CENSUS.md`.)

## C. Memory safety — the headline new result
**[MECHANICAL]** Of 94 candidate-range literal occurrences, **0 are loaded as pointers** into the candidate: 93 are not word-aligned (cannot be a `ldr [pc,#imm]` pointer) and the 1 aligned one is targeted by no PC-relative load. This mechanically upgrades the M14 "masks/sizes, not pointers" claim. Write-sets of mutable globals stay bounded (TOP when unproven); DMA descriptors are runtime (candidate reachability UNKNOWN/PHYSICAL-BLOCKED); cache coherency PHYSICAL-BLOCKED; allocator OPEN. (`X100T_M23_MEMORY_SAFETY.md`.)

## D. FujiMod tracker
**[FETCHED]** The M22 live fetch (fujimod.com 2026-11-12, X100T 1.11: 6/15 static, 4/18 emulator, Camera "Needs an owner", FujiMod/SD "Not yet", 115 total) is retained. Legacy-71 vs current-115 feature diff computed: 28 legacy / 56 current features, 26 shared, 2 legacy-only (af, af-scene-capture), 30 upstream-new — **both snapshots preserved, no record deleted/merged**. (`X100T_M23_EFFECT_CENSUS.md` refs `tracker_diff.json`.)

## E. Feature status & roadmap
**[INFERRED]** 56 features classified: 3 EMULATOR_ONLY (film-sims, card-films, recipes — mapped to existing passing emulator-tier tests), 53 NOT_IMPLEMENTED, 0 VERIFIED_OFFLINE. Roadmap by tractability: 10 trivially-emulator-only, 26 partially-offline, 15 hardware-blocked, 5 other. **No feature implemented in M23**; no code pushed into Jake's firmware. (`X100T_FEATURE_ROADMAP.md`, `X100T_M23_FEATURE_VALIDATION.md`.)

## F. Regression & tests
**[MECHANICAL]** +7 M23 tests (cross-check completeness=0-miss, 605,099 reconciliation, VFP stride, candidate-literal non-pointer, tracker-diff preservation, Thumb categorization). Existing emulator behavior unchanged. Final count in `TEST_RESULTS.md`.

## G. Hardware safety matrix
**[BLOCKED]** No physical row PASS. Two ANALYSIS questions moved to OFFLINE-CLOSED (decoder completeness; literals-not-pointers); no PHYSICAL row changed. (`X100T_HARDWARE_SAFETY_CASE.md`.)

## H. Addresses / data flows
DMA NAND 0xFFF52000 / SD 0xFFF44000+0xFFF48000 / Imaging 0xFFF53000 / USB 0xFFF54000+0xFFF55000; cache clean+invalidate 0x42634; updater erase 0x94c958 / program 0x94cb28; MAY_OVERLAP 0x9B2560/0xBC860C/0x10AA438; candidate-range literals 94 (0 pointers).

## I. Unresolved offline (explicit)
Boot ROM, hardware DMA targets, cache coherency, physical DRAM/alias, updater commit/rollback, interrupt/external writers — **cannot be answered offline**; PHYSICAL-REQUIRED (`X100T_M23_EXIT_MATRIX.md`).

## J. Test infrastructure / negative controls
Cross-check catches any missed memory form (0 here); conservation catches width/stride errors (caught the VFP-double bug in M22); effect-witness corruption battery rejects mutations; monotonicity enforced. A previously-skipped assumption now corrected: PC-base VFP transfers are classified like PC-literal loads (excluded), and `ldr pc,[rN]` loads are NOT excluded (base is rN).

## K. Credits
Jake Teton-Landis; Taylor Chapman; Christopher Rudmin; MariMul; Bryce Joles.

## Final verdict
**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** M23 closed two analysis questions offline (decoder completeness; candidate literals are not pointers) and confirmed the census is complete, but added no hardware evidence; physical readiness is unchanged.
