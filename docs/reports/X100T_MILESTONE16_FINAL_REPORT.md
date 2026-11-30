# X100T milestone 16 final report

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles.*

2026-11-11. Adversarial offline closure: static and emulator only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.** No installable DAT, SD image, payload or FF80 procedure; no commit/push/fetch; upstream untouched; no OS debugger/crash settings changed.

## A. Baseline and hashes

Firmware `8c84b29e…f3dd3d` verified (fail-closed scanners). Baseline **1,334 passed**. Python 3.14.8, capstone 5.0.7. Film/effect source identical to the M15 end record. `HEAD `<private rev>`. Records `records/m16-start`. (`X100T_M16_BASELINE.md`.)

## B. Test results

Final **1,340 passed, 0 failed, 0 skipped** (+6 host controls). Tiers: replay 850, host 306, static 128, boots 56 (stock firmware, not modified film code). (`X100T_M16_TEST_REPORT.md`.)

## C. Effective-address coverage: previous vs new

| | M15 | M16 |
|---|---|---|
| Total accesses | 286,968 | 286,968 (reproduced) |
| Resolved | 89,492 | 68,065 (stricter) |
| Unresolved | 197,476 | 218,903, **categorized by 10 reasons** |
| Candidate hits | 0 | 0 |

Unresolved reasons: register-arithmetic 105,173; register-indexed 33,849; argument 30,417; loaded-pointer 19,241; other 18,540; call-result 6,047; stack 1,961; call-clobbered 1,959; loaded-via-indexed 1,611; entry 105. (`X100T_M16_EFFECTIVE_ADDRESS_ANALYSIS.md`, `X100T_M16_ADDRESS_COVERAGE.md`.)

## D. Candidate hits

**Zero** resolved or bounded-indexed access reaches `0x4d0000`–`0x640000`.

## E. False-negative boundary

"0 hits" is over the resolved set **only**. The 218,903 unresolved bases could reach the candidate undetected; the analyzer records each as "unresolved: <reason>", never as outside. Intraprocedural, no points-to, one-instruction index bound. (`X100T_M16_FALSE_NEGATIVE_BOUNDARIES.md`.)

## F. Interprocedural / indirect findings

Candidate pointers passed as call arguments: 0 (M15). Argument/call-result bases (36,464) stay UNRESOLVED without interprocedural summaries; indirect-call/pointer-table resolution is OFFLINE-REMAINING.

## G. Allocator clusters

2,270 sites → 102 clusters: 75 NOT_ALLOCATOR (counters), 27 POSSIBLE_ALLOCATOR, 0 KNOWN_POOL matched. The largest cluster (2,031 sites) has unresolvable globals. (`X100T_M16_ALLOCATOR_CLOSURE.md`.)

## H. Allocator classes still unknown

The 27 possible-allocator clusters (no bounded pool → candidate reachability UNKNOWN) and the 2,031 unresolved-global sites. Inventory **NOT CLOSED**.

## I. SD address transformation

`orr r7,#0x40000000` at `0x94cc24` — **VERIFIED** software transform.

## J. Evidence for/against actual uncached alias

MPU attribute split VERIFIED (region 0 cacheable, region 1 non-cacheable); **physical alias identity UNKNOWN/BLOCKED** (SoC decode, no X100T evidence). "Uncached alias" is a well-supported INFERENCE, not a physical fact. (`X100T_M16_SD_DMA_ALIAS_MODEL.md`.)

## K. MPU region evidence

Loader regions 0–4 decoded (X100T BINARY VERIFIED); region 0 `0x303` cacheable XN-clear, region 1 `0x30c` non-cacheable.

## L. DMA-visible address evidence

NAND/SD destinations trace to caller-supplied buffers; the controller-visible (bus) address meaning is UNKNOWN.

## M. CPU alias / coherency concerns

Storage DMA coherency relies on the non-cacheable alias (INFERRED). Mixed-attribute CPU re-read not established. **Instruction-cache safety for executing mod code in the candidate is a separate, unsolved problem** (never exercised against a cache).

## N. Imaging / other DMA masters

Imaging `0xfff53000`, USB `0xfff54/55000` located; descriptors not decoded → UNKNOWN. Display/sensor not located. (`X100T_M16_DMA_MASTER_MATRIX.md`.)

## O. Updater transaction graph

Header/version/checksum/decompress/erase/program located (VERIFIED); verify/metadata/commit/restart UNKNOWN. Erase `0x94c958`, program `0x94cb28` (block-offset ABI). (`X100T_M16_UPDATER_TRANSACTION.md`.)

## P. Commit / verify / metadata findings

Bank selection, journal, rollback, commit words, verification all **UNKNOWN**; A/B neither assumed present nor absent.

## Q. Static interruption-risk graph

Before erase PROVEN CONSISTENT; after erase / mid-program PROVEN INCOMPLETE; after program UNKNOWN (commit untraced). Worst case possibly unrecoverable; no "recoverable" verdict written. (`X100T_M16_UPDATER_FAILURE_GRAPH.md`.)

## R. Boot / ROM boundary

OFFLINE-CLOSED from the loader onward; everything pre-loader PHYSICAL/ROM-BLOCKED; `+0x200` byte difference reproduced, no semantics. (`X100T_M16_BOOT_EVIDENCE_BOUNDARY.md`.)

## S. Host crash differential

Correlates with RESET-ON-RESTORE native state; per-component attribution **BLOCKED** (no single-component native reset/stack). Checkpoint digest rejection enforced and re-tested. (`X100T_M16_HOST_CRASH_DIFFERENTIAL.md`.)

## T. Candidate interval-by-interval verdict

Three subintervals, all **NO CONFLICT IN ANALYZED PATHS** — not SAFE. Uniform evidence; large UNKNOWN surround. (`X100T_M16_CANDIDATE_ADVERSARIAL_REVIEW.md`.)

## U/V/W. Exit matrix

OFFLINE-CLOSED (6), OFFLINE-REMAINING (6: register-arithmetic/indexed resolution, interprocedural summaries, allocator-global resolution, DMA descriptor decode, updater commit stages, BSS/overlay traces), PHYSICAL-BLOCKED (6: boot ROM, physical alias, hardware DMA/masters, physical cache, service/recovery, host-crash attribution). (`X100T_M16_EXIT_MATRIX.md`.)

## X. Updated hardware safety matrix

No row PASS; boot ROM/nonpersistent BLOCKED, host crash FAIL, the rest UNKNOWN. **GO/NO-GO: NO-GO.** (`X100T_M16_HARDWARE_SAFETY_CASE.md`.)

## Y. Workspace integrity

`HEAD `<private rev>`, status/submodules unchanged, 0 files outside `.git` (uncapped). 16 reports, 3 scripts, JSON/JSONL data, 1 test added; no mod source changed (only tier registration). Records `records/m16-end`.

## Z. Recommended next milestone (17)

Attack the OFFLINE-REMAINING effective-address classes (interval/loop analysis for register-arithmetic and register-indexed; interprocedural summaries for arguments/returns), which together are ~89% of the unresolved surface; then allocator-global resolution and DMA descriptor decode. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

## Final verdict

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION.** M16 decomposed the dominant unknown (the 218,903 unresolved bases) by reason, triaged the allocator sites, verified the SD controller and MPU attribute split, located the DMA masters, reconstructed the updater erase/program path, and kept the candidate at NO CONFLICT IN ANALYZED PATHS — while adding no physical evidence, so no physical-safety row advanced. The expected and correct result.

*Credits: Jake Teton-Landis (FujiMod original development, EXR II boot/recovery research); Taylor Chapman (contributed implementations); Christopher Rudmin and MariMul (upstream imaging research); Bryce Joles (X100T project research, testing, validation and development).*
