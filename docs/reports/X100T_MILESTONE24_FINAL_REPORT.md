# X100T milestone 24 final report

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles.*

2026-11-12. ORACLE_ONLY audit, candidate-constant data-flow proof, bounded points-to/DMA, feature validation: **static host analysis only.** **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** No installable/bootable artifact; no commit/push/fetch of the code repo; Jake's private upstream repository checkout untouched.

Evidence labels: **[MECHANICAL]** / **[INFERRED]** / **[UNKNOWN]** / **[BLOCKED]**.

## Gate 0 — baseline
**[MECHANICAL]** Firmware `8c84b29e…60f3dd3d` / 53,086,984 B VERIFIED; no stray background jobs; Jake's checkout HEAD `<private rev>`, 0 untracked; M23 1,440 reproduced.

## Gate 1 — ORACLE_ONLY audit (6,417)
**[MECHANICAL]** 92.0% carry non-AL condition codes (data-as-code); the oracle reads coprocessor/block bytes (STC/LDC/LDM/STM) where Capstone reads register transfers (mcrr/mrrc/vmov). All counted, 0 definite. (`X100T_M24_ORACLE_ONLY_AUDIT.md`.)

## Gate 2 — candidate-constant data-flow proof (headline)
**[MECHANICAL]** 0 of 94 candidate-range literals are loaded by any PC-relative load. The stronger path — movw/movt CONSTRUCTION — found 4 sites building candidate-range values; each was traced and is a **non-pointer use** (2× `cmp` constant, 1× stored-as-data then overwritten, 1× `ands` mask). No candidate pointer is formed. Beyond M23's alignment argument, this is a traced data-flow proof. (`X100T_M24_CANDIDATE_DATAFLOW.md`.)

## Gate 3 — instruction coverage & effect projection
**[MECHANICAL]** Split stable: 645,926 sites / 4,966,142 effects / 0 definite / 3 MAY_OVERLAP / 88,544 NO_OVERLAP / 4,877,595 UNKNOWN; conservation holds. 246,047 Capstone-undecodable words categorized (M23); Thumb-decodability is not evidence of code.

## Gate 4 — EMULATOR_ONLY feature validation
**[MECHANICAL]** film-sims, card-films, recipes each verified by existing passing emulator-tier tests (black-box). Status stays EMULATOR_ONLY; 0 VERIFIED_OFFLINE; no firmware change. (`X100T_M24_FEATURE_VALIDATION.md`.)

## Gate 5 — bounded points-to / DMA
**[INFERRED/BLOCKED]** Immutable-firmware loads resolved (counted); mutable-global and DMA pointers stay UNKNOWN/PHYSICAL-BLOCKED; descriptor contents are runtime. **No UNKNOWN shrunk unsoundly.** (`X100T_M24_POINTS_TO_DMA.md`.)

## Gate 6 — robustness
**[MECHANICAL]** +6 M24 tests: ORACLE_ONLY-is-data, literals-no-pointer, no-unsound-shrink, metamorphic boundary flagging, negative (constructed candidate base used as store = OVERLAP), effect-split stable.

## Gate 7 — safety case
No physical row PASS; two analysis questions reinforced OFFLINE-CLOSED (ORACLE_ONLY data-as-code; literals form no pointer). (`X100T_HARDWARE_SAFETY_CASE.md`, `X100T_M24_EXIT_MATRIX.md`.)

## Addresses / data flows
movw/movt candidate constructions 0x91fe34/0x10ac030/0x10bb480/0x1184d8c (all non-pointer); DMA NAND 0xFFF52000 / SD 0xFFF44000+0xFFF48000 / Imaging 0xFFF53000 / USB 0xFFF54000+0xFFF55000; updater erase 0x94c958 / program 0x94cb28; MAY_OVERLAP 0x9B2560/0xBC860C/0x10AA438.

## Unresolved offline
Boot ROM, hardware DMA targets/descriptors, cache coherency (ISB/DSB unmodeled), physical DRAM/alias, updater commit/rollback — PHYSICAL-REQUIRED.

## Credits
Jake Teton-Landis; Taylor Chapman; Christopher Rudmin; MariMul; Bryce Joles.

## Final verdict
**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** M24 added a traced data-flow proof that the candidate-range constants form no pointer and confirmed the ORACLE_ONLY set is data-as-code, tightening precision — but added no hardware evidence; physical readiness is unchanged.
