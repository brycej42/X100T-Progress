# X100T milestone 20 final report

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles.*

2026-11-12. Independent memory-effect census and closed-world provenance audit: **static host analysis only.** **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** No installable/bootable artifact; no commit/push/fetch; Jake's private upstream repository checkout untouched; no OS debugger/crash settings changed.

Evidence labels used below: **[REPRODUCED]** independently reproduced; **[MECHANICAL]** mechanically verified by tool; **[INFERRED]**; **[REPORTED]** user/project-reported; **[UNKNOWN]**; **[BLOCKED]**.

## A. M19 artifact audit FIRST (Gate A)
**[MECHANICAL]** Firmware `8c84b29e…60f3dd3d` verified fail-closed. Baseline suite **1,369 passed, 0 failed, 0 skipped**. **[REPRODUCED]** M19 totals recomputed from `reports/m19-prov/*`: 288,356 = 80,781 NO_OVERLAP + 3 MAY_OVERLAP + 207,572 UNKNOWN; reasons sum to 207,572. The M17 +1,688 = 1,263 PC-relative + 425 non-mem-operand (kept distinct from the +1,388 post-index repair). MAY_OVERLAP addresses are in no allow-list (grep-clean across all analyzers).

## B. Primary goal — independent census over precision
**[MECHANICAL]** Built an encoding-level memory-effect oracle (`arm_memory_oracle.py`) that classifies from ARM encoding fields, NOT Capstone's operand array (asserted by test). Covers all A32 memory classes + a Thumb subset; 19 synthetic regression tests.

## C. ISA surface (Gate B)
**[MECHANICAL/INFERRED]** A32 OBSERVED across all executable regions (word-aligned entries); Thumb NOT OBSERVED (no ISA marker; the one "thumb" string is "thumbnail"). 2,880 BLX-imm interworking markers recorded, not used to claim a Thumb region. Candidate `[0x4d0000,0x640000)` is in the gap between regions, not executable.

## D. Differential census (Gate E) — the headline
**[MECHANICAL]** Per-word over all 3,474,915 executable words, accounting complete:
- **BOTH_MEMORY_AGREE = 288,356 — M19's population reproduced EXACTLY** (`m19_recompute_vs_reported = 0`).
- **WIDTH_DISAGREEMENT = 0; M19_ONLY = 0** (M20 is a strict superset).
- **M20_ONLY = 357,570** candidate-relevant memory instructions M19's census NEVER enumerated — block transfers (POP/PUSH/LDM/STM = 127,424), coprocessor (~47k), LDRD/STRD (27k), signed, register-offset, plus ~104k Capstone-undecoded data-as-code words.

This is a census-completeness hole LARGER than M19's post-indexed gap. The M19 denominator is relabeled "M19 canonical enumerated population under M19 census rules"; the independent M20 candidate population is **645,926**. Neither is the "true population."

## E. Effective-address over the reconciled census (Gate G) — the decisive result
**[MECHANICAL]** Running the sound CFG interval interpreter over the oracle's effects: over **605,099** analyzed candidate-relevant effects — **DEFINITE_OVERLAP 0; MAY_OVERLAP 3 (identical 0x9B2560/0xBC860C/0x10AA438); NO_OVERLAP 86,070; UNKNOWN 519,026.** Adding every memory class M19 omitted still finds **zero definite candidate overlap** and the **same three** MAY_OVERLAP. Record-level conservation (`population_reconciliation.json` v2): 645,926 = 605,099 analyzed + 40,827 Capstone-undecodable unanalyzed; and 605,099 = 288,356 (M19 MEM8) + 316,743 (new-class + data-as-code). The 40,827 are carried UNKNOWN/unanalyzed (OFFLINE-REMAINING), never NO_OVERLAP. All four populations reconcile with conservation equations (regression-locked).

## F. MAY_OVERLAP (Gate H)
**[REPRODUCED]** All three reconstructed from bytes; the independent oracle and Capstone agree on every decode. Each is MAY_OVERLAP because its abstract base is a wide loaded/joined interval spanning the candidate. No generic, reusable, adversarially-validated rule clears any; all PRESERVED, no allow-list.

## G. Witness checker v2 + monotonicity (Gates I/J)
**[MECHANICAL]** v2 reconstructs each witness from bytes + independent decode and recomputes overlap: M20 2,000/2,000 accepted, M19 500/500 accepted, every corruption mutator rejected. Monotonic soundness enforced: UNKNOWN/MAY/DEFINITE → NO_OVERLAP transitions asserted impossible.

## H. Writer provenance (Gate K)
**[INFERRED]** Taxonomy with the invariant "no writer found ≠ immutable." OPEN_UNKNOWN_WRITER 291,531; OPEN_BUDGET 227,495; DMA+interrupt OPEN by construction. No mutable object reaches CLOSED_WORLD; only read-only firmware is IMMUTABLE_FIRMWARE_PROVEN. The ~86% loaded-pointer residual is sound uncertainty, not a bug to solve — M20 makes no promise to eliminate it.

## I. Interprocedural / caps / DMA (Gates L/M/N)
**[INFERRED/UNKNOWN]** Return summaries never imply "no memory side effect"; unresolved calls havoc. Caps inventoried; BUDGET_EXHAUSTED grew to 227,495 (block transfers in capped functions) — reported, not optimized away. DMA/interrupt/physical-alias boundary re-asserted PHYSICAL-BLOCKED; no emulator result proves physical DMA exclusion.

## J. Regression (Gate P)
**[MECHANICAL]** Full suite after adding M20 tests: **1,406 passed, 0 failed, 0 skipped** (1,369 + 37 M20 controls; tiers replay 850, host 372, static 128, boots 56). Film/effect/mod source byte-identical (only tier registration). Checkpoint digest-rejection unchanged.

## K. Unknown accounting (Gate O)
**[MECHANICAL]** 2,258 undecodable + 51,439 unknown-semantics carried as UNKNOWN; 100% of bytes accounted (no silent omission, test-verified).

## L. Exit matrix & stop conditions (Gates Q/R)
No row PASS (safety case). No stop condition triggered: 0 definite overlap, census reconciled, hash verified, suite green. Full matrix in `X100T_M20_EXIT_MATRIX.md`.

## Primary success condition — met
M20 produced a substantially independent, record-level-justified memory-effect census and made every discrepancy explicit (M19 reproduced exactly; +357,570 new-class accesses enumerated and analyzed; same 3 MAY_OVERLAP; 0 definite overlap). NO_OVERLAP fell (86,070 of 605,099 = 14.2% vs M19's 28.0%) and UNKNOWN grew — **acceptable and correct**: sound uncertainty over optimistic precision. A revised denominator (645,926) is reported, not hidden.

## Final verdict
**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** M20 independently rebuilt the census, exactly reproduced M19's population, exposed and analyzed a 357,570-access completeness gap M19's Capstone-operand method had hidden, preserved the three MAY_OVERLAP, found zero definite candidate overlap in the enumerated/analyzed population, and validated every witness independently — without adding physical evidence, so no physical-safety row advanced. The expected and correct result.

*Credits: Jake Teton-Landis (FujiMod original development, EXR II boot/recovery research); Taylor Chapman (contributed implementations); Christopher Rudmin and MariMul (upstream imaging research); Bryce Joles (X100T project research, testing, validation and development).*
