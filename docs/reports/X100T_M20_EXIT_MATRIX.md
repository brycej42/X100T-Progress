# X100T milestone 20: exit matrix

*X100T research and development by Bryce Joles.* 2026-11-12. Each question ends as OFFLINE-CLOSED, OFFLINE-REMAINING, or PHYSICAL-BLOCKED. No PASS for physical readiness. **No camera.**

| # | Question / gate | Disposition |
|---|---|---|
| A | M19 artifact audit; firmware hash; baseline suite; totals from records | **OFFLINE-CLOSED** — hash verified, 1,369 passed, M19 totals reproduced exactly |
| B | Actual ISA surface from firmware bytes | **OFFLINE-CLOSED** — A32 OBSERVED, Thumb NOT OBSERVED, interworking markers recorded |
| C | Independent (non-Capstone-operand) memory-effect decoder | **OFFLINE-CLOSED** — oracle + 19 synthetic tests; independence asserted by test |
| D | Instruction vs effect populations, one representation | **OFFLINE-CLOSED** — documented; denominators named |
| E | Differential census, complete accounting | **OFFLINE-CLOSED** — 3,474,915 words categorized; M19 288,356 reproduced; +357,570 M20_ONLY |
| F | PC-relative literal classification | **OFFLINE-CLOSED** — 26,357 literal-pool reads excluded with reasons |
| G | Abstract interp over reconciled census | **OFFLINE-CLOSED (0 definite)** / **OFFLINE-REMAINING** for 40,827 Capstone-undecodable unanalyzed |
| H | Three MAY_OVERLAP independent review | **OFFLINE-CLOSED** — all preserved, independently decoded, no allow-list |
| I | Witness checker v2 + corruption battery | **OFFLINE-CLOSED** — 2,000/2,000 + 500/500; every corruption rejected; full-sample scale-up OFFLINE-REMAINING |
| J | Monotonic soundness | **OFFLINE-CLOSED** — forbidden transitions asserted never to occur |
| K | Writer-provenance taxonomy | **OFFLINE-CLOSED (taxonomy)** / mutable-object closure **OFFLINE-REMAINING** / DMA+interrupt **PHYSICAL-BLOCKED** |
| L | Interprocedural audit | **OFFLINE-CLOSED (audit)** / parameterized summaries + SCCs **OFFLINE-REMAINING** |
| M | Resource caps | **OFFLINE-CLOSED (inventory)** / cap reduction **OFFLINE-REMAINING** (227,495 BUDGET_EXHAUSTED) |
| N | DMA/interrupt closed-world boundary | **PHYSICAL-BLOCKED** |
| O | Unknown-instruction accounting | **OFFLINE-CLOSED (accounting)** — 2,258 undecodable + 51,439 unknown-semantics carried as UNKNOWN |
| P | Regression | **OFFLINE-CLOSED** — see TEST_RESULTS |
| Q | Safety case | **PHYSICAL-BLOCKED** — no row PASS |
| R | Stop conditions | none triggered (0 definite overlap; census reconciled; hash ok; suite green) |

## OFFLINE-REMAINING summary
40,827 Capstone-undecodable candidate-relevant words (Gate G blind spot); full-program mutable-global write-set closure (85% of UNKNOWN); 227,495 capped-function accesses; parameterized summaries/SCCs; full-witness scale-up; allocator/DMA descriptor decode.

## PHYSICAL-BLOCKED summary
Boot ROM, physical DRAM decode/aliasing, complete DMA-master ownership, interrupt/external writers, cache execution safety, updater recovery, service entry/exit, physical recovery, host-crash attribution.
