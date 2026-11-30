# X100T milestone 17 final report

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles.*

2026-11-11. Sound offline effective-address closure: static and emulator only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** No installable DAT, SD image, payload or FF80 procedure; no commit/push/fetch; upstream untouched; no OS debugger/crash settings changed.

## A. Baseline reproduction

Firmware `8c84b29e…f3dd3d` verified (fail-closed scanners). Baseline **1,340 passed** — M16 final reproduced. Python 3.14.8, capstone 5.0.7. (`X100T_M17_BASELINE.md`.)

## B. Firmware and workspace integrity

Dev sources identical to `records/m16-end`; film/effect source unchanged. `HEAD `<private rev>`, status/submodules unchanged, 0 files outside `.git` (uncapped). Records `records/m17-start`/`m17-end`.

## C. M15/M16 statistical reconciliation

M16 moved 21,427 accesses resolved→unresolved (M15 89,492 resolved → M16 68,065); not a regression — stricter categorization. M16 category arithmetic corrected: register-arithmetic + indexed + argument = 105,173+33,849+30,417 = **169,439 = 77.40%** of 218,903 unresolved (not "≈89%"); adding loaded-pointer (19,241) = 188,680 = **86.19%**. The allocator 21-site delta is **detection-heuristic noise** (a window change moves 123 sites; `X100T_M17_ALLOCATOR_RECONCILIATION.md`).

## D. Analysis corpus definitions

Half-open candidate `[0x4d0000, 0x640000)` (size 1,507,328 B), encoded as `start_inclusive`/`end_exclusive`. 288,656 access records classified by this analyzer's CFG replay — **not** directly comparable to M16's 286,968 (different decode/CFG model). (`X100T_M17_METRIC_DEFINITIONS.md`.)

## E. Reachability model

Zero-hit scope = ARM-decoded memory accesses in 27,336 CFG-analyzed functions with argument/indirect context = TOP; **not** "all firmware accesses". (`X100T_M17_REACHABILITY_MODEL.md`.)

## F. Abstract domain and soundness boundary

Sound 32-bit domain: exact / modular interval (wrapping) / known-via-mask / TOP / BOTTOM; wrap arithmetic; conservative join; widening termination; candidate overlap over full byte footprint. Imprecise by design (favors UNKNOWN over false safety). (`X100T_M17_ABSTRACT_DOMAIN.md`.)

## G. Register-arithmetic results

Over 27,336 functions: **NO_OVERLAP 79,648** (sound per-access safety proof), UNKNOWN 181,290, UNKNOWN-capped 27,717, **MAY_OVERLAP 1**, **definite OVERLAP 0**. 79,648 / 288,656 = 27.59% proven safe; 0% definite overlap. (`X100T_M17_REGISTER_ARITHMETIC.md`.)

## H. Register-indexed results

Handled as `base + (index<<shift)` with width expansion; bounded-index accesses contribute to NO_OVERLAP, unbounded to UNKNOWN/MAY_OVERLAP (incl. the one flagged `0x9b2560`). (`X100T_M17_REGISTER_INDEXED.md`.)

## I. Interprocedural argument/return

Arguments and call results are TOP (soundly UNKNOWN); callsite-context summaries designed but not run at firmware scale (OFFLINE-REMAINING). (`X100T_M17_INTERPROCEDURAL_PROVENANCE.md`.)

## J. Stack and global pointers

Stack-slot *address* vs stored *pointer value* distinguished; loaded pointers → TOP (no points-to). (`X100T_M17_STACK_GLOBAL_POINTERS.md`.)

## K. Loaded-pointer multi-hop

Dominant UNKNOWN contributor; multi-hop global→struct→pointer chains need a points-to pass (OFFLINE-REMAINING).

## L. Candidate overlap results

**0 definite OVERLAP; 1 MAY_OVERLAP** (`0x9b2560` `ldrb [r1,#1]!`, a byte-scan loop whose pointer base widened to `[0x2, 0xB47E99]` spanning the candidate — a sound imprecision artifact, investigated, not a real targeted access, and correctly not cleared). **79,648 proven NO_OVERLAP.** (`X100T_M17_CANDIDATE_ADVERSARIAL_REVIEW.md`.)

## M. Allocator count reconciliation

Heuristic noise; the meaningful quantity is the cluster triage, not the raw count.

## N. Allocator cluster status

Known pools miss the candidate; the UNRESOLVED_GLOBAL_BUCKET is not one family; counter exclusions re-examined (kept as POOL_CURSOR/UNKNOWN unless provably confined). NOT CLOSED. (`X100T_M17_ALLOCATOR_CLOSURE.md`.)

## O. DMA descriptor/address provenance

Controllers re-validated (NAND/SD/imaging/USB); CPU/alias/descriptor/bus/physical kept distinct. (`X100T_M17_DMA_ADDRESS_PROVENANCE.md`.)

## P. SD software-address transform

`|0x40000000` = software transform VERIFIED + MPU attribute split VERIFIED; **physical alias identity UNKNOWN/BLOCKED**. Never a "physical uncached alias" as fact.

## Q. Updater transaction status

Erase `0x94c958` / program `0x94cb28` VERIFIED; verify/commit/metadata/A-B UNKNOWN; recoverability UNKNOWN. Terminology corrected (no "PROVEN CONSISTENT"/"therefore unrecoverable"). (`X100T_M17_UPDATER_TRANSACTION_GRAPH.md`.)

## R. Host crash status

Correlates with reset-on-restore native state; per-component attribution BLOCKED (no native single-component reset/stack). Checkpoint digest rejection enforced and tested. Kept bounded.

## S. Synthetic adversarial controls

11 HOST SYNTHETIC controls cross-checked by an independent reference decoder; all pass as sensitivity tests. (`X100T_M17_SYNTHETIC_CONTROLS.md`.)

## T. Regression suite

**1,351 passed, 0 failed, 0 skipped** (+11 controls). Tiers: replay 850, host 317, static 128, boots 56 (stock firmware). (`X100T_M17_TEST_RESULTS.md`.)

## U. Film/effect feature integrity

No mod/film/effect source changed (hashes identical to M16 end). Sixteen-film, recipes, C1–C7, icons, ISO/DR/WB/tone, grain/Halation/Color Chrome, effects persistence, fallback, rollback, JPEG behavior preserved.

## V. OFFLINE-CLOSED

Sound per-access NO_OVERLAP proof; 0 definite overlap; allocator-count-is-noise; DMA controllers located; SD alias is software-not-physical. (`X100T_M17_EXIT_MATRIX.md`.)

## W. OFFLINE-REMAINING

Resolve the 209,007 UNKNOWN bases (interprocedural summaries, points-to, loop bounds, higher function cap); close the allocator inventory; decode DMA descriptors; trace updater commit stages.

## X. PHYSICAL-BLOCKED

Boot ROM / DRAM; physical alias identity; hardware DMA sets; physical cache; service/recovery; host-crash component attribution.

## Y. Updated 14-row safety matrix

No row PASS; boot ROM/nonpersistent BLOCKED, host crash FAIL, rest UNKNOWN. (`X100T_M17_HARDWARE_SAFETY_CASE.md`.)

## Z. Recommended next milestone (18)

Build the interprocedural callsite-summary pass and a bounded points-to for loaded pointers to attack the 209,007 UNKNOWN bases (86% of which are register-arithmetic/indexed/argument/loaded), raising the sound NO_OVERLAP fraction; then close the allocator inventory and decode DMA descriptors. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

## AA. Final GO/NO-GO

**NO-GO.** NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. M17 made the uncertainty **more precise** — a sound NO_OVERLAP proof for 79,648 accesses, 0 definite candidate overlaps, 1 honestly-flagged may-overlap, corrected statistics, and a reconciled allocator count — without adding physical evidence, so no physical-safety row advanced. The expected and correct result.

*Credits: Jake Teton-Landis (FujiMod original development, EXR II boot/recovery research); Taylor Chapman (contributed implementations); Christopher Rudmin and MariMul (upstream imaging research); Bryce Joles (X100T project research, testing, validation and development).*
