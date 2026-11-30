# X100T milestone 19 final report

*FujiMod and the EXR II boot/recovery research by Jake Teton-Landis. Contributed implementations by Taylor Chapman. Imaging research by Christopher Rudmin and MariMul. X100T research, testing, validation and development by Bryce Joles.*

2026-11-12. Sound mutable-memory points-to, per-object write-set closure, interprocedural memory summaries, function-cap lifting: **static host analysis only**. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** No installable/bootable artifact; no commit/push/fetch; Jake's checkout untouched; no OS debugger/crash settings changed.

## A. M18 audit FIRST (Gate 2 — mandatory)

Record-level reconciliation of the M16→M17 +1,688 delta: **1,263 PC-relative literal loads + 425 non-mem-operand forms = 1,688** (`X100T_M19_M17_M18_RECONCILIATION.md`, `reports/m19-prov/m17_1688_reconciliation.json`). This replaces M18's imprecise "all 1,688 are PC-relative literal loads."

## B. Soundness gap found and fixed (headline)

M17 and M18 **missed every post-indexed memory access** (`ldr r0,[r1],#4` — the MEM operand is first, not last, so the old `operands[-1]` check skipped it). M19 finds the MEM operand at any position: **+1,388 accesses**, true non-PC population **288,356**. A host control (`test_post_indexed_access_is_now_analyzed`) proves a post-indexed store into the candidate is now classified OVERLAP, not skipped. **None of the 1,388 reaches the candidate** → the prior "0 definite overlap" conclusion now holds over a provably more complete population.

## C. Effective-address funnel (population 288,356)

**NO_OVERLAP 80,781 (28.014%); MAY_OVERLAP 3; definite OVERLAP 0; UNKNOWN 207,572 (71.985%).** (`X100T_M19_EFFECTIVE_ADDRESS_RESULTS.md`.) The +204 NO_OVERLAP over M18 is an artifact of the larger corrected population, **not** claimed as precision. UNKNOWN reasons: LOADED_POINTER_TOP 168,183 (81.02%), BUDGET_EXHAUSTED 26,423 (12.73%), REGISTER_INDEX_TOP 12,966 (6.25%).

## D. Abstract memory model + write-set

Two-class store (immutable-firmware load = image word; everything else = TOP) extended with a per-object write-set lens: an object is safe-constant only if **every** writer is enumerated. Because interrupts, indirect stores and **DMA** can write RAM invisibly to code analysis, mutable objects stay TOP. "NO WRITER FOUND ≠ IMMUTABLE" (`X100T_M19_WRITE_SET_ANALYSIS.md`, `X100T_M19_DMA_AND_EXTERNAL_WRITERS.md`).

## E. Why the dominant UNKNOWN stays UNKNOWN (honest)

LOADED_POINTER_TOP (168,183 = 81% of UNKNOWN) is pointers loaded from mutable RAM. A full-program write-set fixpoint is **OFFLINE-REMAINING** and would **not** fully resolve it, because DMA/external writers keep those objects sound-UNKNOWN. This milestone does not pretend otherwise. The milestone's own rule governs: **prefer UNKNOWN over a false NO_OVERLAP; a lower UNKNOWN count is not an acceptance criterion.**

## F. Interprocedural / SCC / budgets

Exact-return call summaries applied callsite-wise (from M18); parameterized/k-call-string summaries and SCC fixpoints remain **OFFLINE-REMAINING** (`X100T_M19_INTERPROCEDURAL_SUMMARIES.md`, `X100T_M19_CALLGRAPH_AND_SCC.md`). Function budget audited and principled; 26,423 accesses remain in >1,500-insn functions (`X100T_M19_FUNCTION_BUDGETS.md`).

## G. MAY_OVERLAP preserved (Gate 12)

All three preserved under the generic analysis — **0x9B2560** (byte-scan loop, unbounded base), **0xBC860C** and **0x10AA438** (over-wide join hulls). None cleared, none became DEFINITE_OVERLAP. **No address-specific suppression, no allow-list** (`X100T_M19_NEGATIVE_CONTROLS.md`).

## H. Escalation (Gate 15)

**0 DEFINITE_OVERLAP** over 288,356 accesses → escalation not triggered, no hardware action, no candidate promotion halted-because-found. (A found DEFINITE_OVERLAP would have been recorded prominently and stopped promotion offline — it did not occur.)

## I. Independent proof checker + controls

500/500 NO_OVERLAP witnesses accepted by the independent checker; corrupt witnesses rejected. 6 M19 host controls + inherited M17/M18 adversarial/metamorphic suites (`X100T_M19_PROOF_WITNESSES.md`, `X100T_M19_NEGATIVE_CONTROLS.md`).

## J. Immutable-firmware re-audit (11 conditions)

Re-audited; conditions 6/8/10 INFERRED/UNKNOWN; the optimization is kept with an explicit DMA caveat (an immutable *region* can still be shadowed by a writable alias the model does not resolve) (`X100T_M19_IMMUTABLE_FIRMWARE_AUDIT.md`).

## K. Regression results

**1,369 passed, 0 failed, 0 skipped** (+6 M19 controls over M18's 1,363). Tiers: replay 850, host 335, static 128, boots 56 (stock firmware). Film/effect source unchanged; prior JPEG qualification not rerun (not claimed).

## L. Workspace / repository integrity

Jake's checkout unchanged; 0 files outside `.git`. New: M19 reports, `m19_tools/` analyzer, `m19-prov/` data, 1 test file; no mod/film source changed (only tier registration). Records `records/m19-start` / `records/m19-end`.

## M. Exit matrix

20/20 gates dispositioned (`X100T_M19_EXIT_MATRIX.md`). OFFLINE-CLOSED: reconciliation, soundness-gap fix, witnesses, immutable audit, 0 definite overlap, MAY_OVERLAP preservation. OFFLINE-REMAINING: full-program write-set fixpoint (81% of UNKNOWN), capped functions, parameterized summaries/SCCs, allocator. PHYSICAL-BLOCKED: boot ROM, physical alias, hardware DMA/cache, service/recovery, host-crash attribution.

## N. Ranked M20 recommendation

**PATH 1 — bounded mutable-global write-set fixpoint**, accepting it caps out where DMA/external writers dominate (it cannot pass 81%→0). PATH 2 — function-budget lifting for the 26,423 capped accesses. PATH 3 — parameterized interprocedural summaries. Physical paths stay unauthorized until `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

## Final verdict

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.** M19 corrected the M18 reconciliation at record level, fixed a real soundness gap (post-indexed accesses, +1,388, population 288,356), preserved all 3 MAY_OVERLAP with no allow-list, found 0 definite candidate overlap, validated every witness independently, and stated honestly that the dominant UNKNOWN cannot be driven to zero offline — all without adding physical evidence, so no physical-safety row advanced. The expected and correct result.

*Credits: Jake Teton-Landis (FujiMod original development, EXR II boot/recovery research); Taylor Chapman (contributed implementations); Christopher Rudmin and MariMul (upstream imaging research); Bryce Joles (X100T project research, testing, validation and development).*
