# X100T milestone 18 final report

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles.*

2026-11-12. Interprocedural + points-to refinement: static and emulator only. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** No installable/bootable artifact; no commit/push/fetch; upstream untouched; no OS debugger/crash settings changed.

## A. Baseline reproduction

Firmware `8c84b29e…f3dd3d` verified (fail-closed). M17 suite **1,351 passed** reproduced. (`X100T_M18_BASELINE_AND_POPULATION_RECONCILIATION.md`.)

## B. Firmware integrity

Dev sources identical to `records/m17-end`; film/effect/mod source unchanged. `HEAD `<private rev>`, status/submodules unchanged, 0 files outside `.git` (uncapped). Records `records/m18-start`/`m18-end`.

## C. M16/M17/M18 population reconciliation

- **M17's "lower resolved count than M16" was WRONG** (79,648 > 68,065) — corrected: different metrics (M16_RESOLVED_BASE vs M17_PROVEN_NO_OVERLAP). This supersedes the M17 wording.
- **The M16→M17 +1,688 delta is proven**: M17's capped-function path counted 1,688 PC-relative literal loads (not RAM accesses). M18's canonical population is **286,968** (consistent across all functions).

## D. Corrected metric definitions

M18 reports the canonical 286,968 non-PC-base memory accesses. M16 category percentages (77.40%, 86.19%) are of M16's unresolved population and are **not** reused; M18 recomputes its own UNKNOWN distribution.

## E. Decoder and ISA coverage

ARM state; the resident-module region is largely data (top "mnemonic" `andeq` = 559,462 zero/padding words). LDM/STM multi-access forms are not individually modeled → UNKNOWN (sound, not skipped). (`X100T_M18_ARCHITECTURAL_SEMANTICS_AUDIT.md`.)

## F. ABI evidence

M18 does **not** refine on AAPCS; `bl` havocs caller-saved; r4–r11 preservation not assumed (r9/r11 platform-sensitive). Conservative. (`X100T_M18_ABI_EVIDENCE.md`.)

## G. Abstract memory/store

Two-class store: immutable-firmware loads = actual image word; everything else (mutable RAM, stack content, MMIO, unknown) = TOP. Not a full memory-SSA. (`X100T_M18_ABSTRACT_MEMORY_MODEL.md`.)

## H. Stack and frame

Stack-slot address vs stored pointer distinguished; content not modelled → TOP; escapes conservative. (`X100T_M18_STACK_AND_FRAME_ANALYSIS.md`.)

## I-J. Call summaries and context

One-pass exact-return summaries (5,720 functions), applied callsite-wise to set r0 when the return is a proven constant; parameterized/k-call-string summaries deferred. (`X100T_M18_INTERPROCEDURAL_SUMMARIES.md`.)

## K-L. Recursion / indirect calls

Recursive summaries → TOP; indirect calls havoc caller-saved, result TOP; no target set resolved. (`X100T_M18_INDIRECT_CALLS_AND_SCCS.md`.)

## M-N. Points-to / loaded pointers

Immutable-firmware points-to implemented (+929 NO_OVERLAP). Mutable-global points-to is OFFLINE-REMAINING and the dominant residual. (`X100T_M18_POINTS_TO_ANALYSIS.md`.)

## O. Fresh UNKNOWN distribution (M18 population)

LOADED_POINTER_TOP 167,393 (81.11% of 206,388 UNKNOWN); SEMANTICS_UNSUPPORTED/fn-too-large 26,029 (12.61%); REGISTER_INDEX_TOP 12,966 (6.28%).

## P. Effective-address funnel

**NO_OVERLAP 80,577 / 286,968 = 28.079%; MAY_OVERLAP 3 / 286,968; definite OVERLAP 0; UNKNOWN 206,388 / 286,968 = 71.920%.** (+929 NO_OVERLAP over M17 at equal CFG precision.) (`X100T_M18_EFFECTIVE_ADDRESS_RESULTS.md`.)

## Q. 0x9B2560 status

**Still MAY_OVERLAP** (Gate 17), not cleared — no allow-list. Two additional over-wide-interval MAY_OVERLAP surfaced (`0xbc860c`, `0x10aa438`), both sound join artifacts, reported not suppressed. (`X100T_M18_9B2560_REVIEW.md`.)

## R. Candidate interval result

**NO CONFLICT IN ANALYZED PATHS — not SAFE.** 0 DEFINITE_OVERLAP (no escalation); 3 POSSIBLE_OVERLAP (artifacts); 80,577 witnessed NO_OVERLAP; 206,388 UNKNOWN.

## S. Allocator inventory status

Semantic clusters; known pools miss the candidate; inventory NOT CLOSED; no raw-count progress claimed. (`X100T_M18_ALLOCATOR_CLOSURE.md`.)

## T. DMA status

Controllers re-validated; CPU/alias/descriptor/bus/physical separated; SD bit-30 = ALIAS_TRANSFORMED_POINTER (physical identity UNKNOWN). (`X100T_M18_DMA_DESCRIPTOR_FOLLOWUP.md`.)

## U. Updater status

No new evidence; erase `0x94c958` / program `0x94cb28` unchanged; verify/commit/A-B UNKNOWN; not executed.

## V. Host-crash status

Preserved minimal pair; component attribution BLOCKED; checkpoint digest rejection enforced + tested.

## W. Adversarial controls

12 M18 + 11 M17 host controls (witness checker accept/reject, interprocedural soundness, mutation, metamorphic monotonicity) all pass. Independent checker: 500/500 witnesses accepted, corrupt rejected. (`X100T_M18_ADVERSARIAL_TESTS.md`, `X100T_M18_PROOF_WITNESS_VALIDATION.md`.)

## X. Regression results

**1,363 passed, 0 failed, 0 skipped** (+12 M18 controls). Tiers: replay 850, host 329, static 128, boots 56 (stock firmware, not modified film code). Film/effect source unchanged; prior JPEG qualification not rerun (not claimed).

## Y. Workspace/repository integrity

Jake's checkout unchanged; 0 files outside `.git`. New: 17 reports, an `m18_tools/` package, `m18-prov/` data, 1 test; no mod/film source changed (only tier registration).

## Z. Updated physical safety case

No row PASS; GO/NO-GO: NO-GO. (`X100T_M18_UPDATED_HARDWARE_SAFETY_CASE.md`.)

## AA. Exit matrix

OFFLINE-CLOSED (reconciliation, witnesses, immutable-firmware precision, 0 definite overlap); OFFLINE-REMAINING (mutable-global points-to = 81% of UNKNOWN, capped functions, indexed bounds, parameterized summaries/SCCs, allocator, DMA); PHYSICAL-BLOCKED (boot ROM, physical alias, hardware DMA/cache, service/recovery, host-crash attribution). (`X100T_M18_EXIT_MATRIX.md`.)

## AB. Ranked M19 recommendation

**PATH 1 — interprocedural closure continuation.** The dominant offline-solvable cause is LOADED_POINTER_TOP (167,393 = 81% of UNKNOWN): build per-object write-set points-to for mutable globals (and raise the function cap), which is the largest proven offline lever. PATH 2 (DMA/bus mapping) and PATH 3 (updater) remain secondary; PATH 4 (host crash) stays blocked; PATH 6 (physical) is not authorized. Hardware stays untouched until `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

## Final verdict

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** M18 increased interprocedural rigor — corrected the M17 statistics, fixed the population, added immutable-firmware points-to (+929 witnessed NO_OVERLAP), preserved 0x9B2560, found 0 definite candidate overlaps, and validated every witness independently — without adding physical evidence, so no physical-safety row advanced. The expected and correct result.

*Credits: Jake Teton-Landis (FujiMod original development, EXR II boot/recovery research); Taylor Chapman (contributed implementations); Christopher Rudmin and MariMul (upstream imaging research); Bryce Joles (X100T project research, testing, validation and development).*
