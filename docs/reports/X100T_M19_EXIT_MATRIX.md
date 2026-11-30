# X100T milestone 19: exit matrix

*X100T research and development by Bryce Joles.*

2026-11-12. The 20 M19 exit gates and their disposition. **No camera.**

| # | Gate | Status |
|---|---|---|
| 1 | M18 baseline reproduced (firmware hash fail-closed) | **CLOSED** — `8c84b29e…` verified |
| 2 | M18 record-level reconciliation of the 1,688 delta | **CLOSED** — 1,263 PC-relative + 425 non-mem-operand (`X100T_M19_M17_M18_RECONCILIATION.md`) |
| 3 | Post-indexed soundness gap found/fixed | **CLOSED** — +1,388 accesses; population 288,356; test `test_post_indexed_access_is_now_analyzed` |
| 4 | Sound abstract memory model | **CLOSED (bounded)** — two-class + write-set lens (`X100T_M19_ABSTRACT_MEMORY_MODEL.md`) |
| 5 | Per-object write-set analysis | **CLOSED (design) / OFFLINE-REMAINING (full-program fixpoint)** |
| 6 | Interprocedural summaries to SCC fixpoint | **OFFLINE-REMAINING** — exact-return applied; parameterized/SCC deferred |
| 7 | Function-cap lifting principled | **CLOSED** — budget audited (`X100T_M19_FUNCTION_BUDGETS.md`); 26,423 still BUDGET_EXHAUSTED |
| 8 | Immutable-firmware audit (11 conditions) | **CLOSED** — 6/8/10 INFERRED/UNKNOWN, kept with DMA caveat |
| 9 | ARCHITECTURAL vs CANDIDATE_RELEVANT populations distinguished | **CLOSED** |
| 10 | Independent proof checker rejects corrupt witnesses | **CLOSED** — 500/500 accepted, corrupt rejected |
| 11 | Adversarial + metamorphic controls | **CLOSED** — 6 M19 + inherited |
| 12 | All 3 M18 MAY_OVERLAP preserved, no allow-list | **CLOSED** — 0x9B2560, 0xBC860C, 0x10AA438 all retained |
| 13 | Prefer UNKNOWN over false NO_OVERLAP | **CLOSED** — mutable loads = TOP |
| 14 | No optimization for NO_OVERLAP count | **CLOSED** — +204 is a population artifact, not claimed as precision |
| 15 | 0 DEFINITE_OVERLAP → no hardware escalation | **CLOSED** — escalation not triggered |
| 16 | ~18 reports | **CLOSED** — 19 reports |
| 17 | Full regression suite green | **CLOSED** — see `TEST_RESULTS.md` |
| 18 | m19-start/m19-end records | **CLOSED** |
| 19 | Jake's checkout untouched; 0 files outside .git | **CLOSED** |
| 20 | Verdict NO-GO retained | **CLOSED** |

## Outstanding (not gate failures — scope boundaries)

**OFFLINE-REMAINING:** full-program mutable-global write-set fixpoint (81% of UNKNOWN), capped functions, parameterized summaries/SCCs, indexed bounds, allocator closure.
**PHYSICAL-BLOCKED:** boot ROM, physical alias identity, hardware DMA/cache, service/recovery, host-crash attribution.
