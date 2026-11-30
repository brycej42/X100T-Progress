# X100T milestone 20: effective-address results (Gate G)

*X100T research and development by Bryce Joles.*

2026-11-12. Candidate-overlap analysis over the RECONCILED census. **NO SAFE REGION VERIFIED. No camera.** Tool: `reports/m20_tools/m20_effective_address.py` (M19 sound CFG interpreter + interval domain, driven by the independent oracle's memory effects). Data: `reports/m20-prov/effective_address_m20.json`. Candidate `[0x4d0000,0x640000)`.

## Result over the expanded population

| Class | Count | % |
|---|---|---|
| **DEFINITE_OVERLAP** | **0** | 0% |
| **MAY_OVERLAP** | **3** | 0.0005% |
| NO_OVERLAP | 86,070 | 14.22% |
| UNKNOWN | 519,026 | 85.77% |
| **Analyzed total** | **605,099** | |

UNKNOWN reasons: BASE_TOP 291,531 (loaded/register base = TOP), BUDGET_EXHAUSTED 227,495 (capped functions).

## The decisive finding

Extending the candidate-overlap analysis from M19's 288,356 accesses to the independently-enumerated 605,099 memory effects — **adding all the block-transfer, coprocessor, dual, signed and register-offset classes M19's census omitted** — still finds **ZERO definite candidate overlap**, and **exactly the same three MAY_OVERLAP** (0x9B2560, 0xBC860C, 0x10AA438, identical PC/interval/footprint). The prior "no definite overlap" conclusion SURVIVES the larger, more complete census. No new MAY_OVERLAP appeared.

## Scope limit (stated, not hidden)

Gate G analyzed **605,099 of the 645,926** oracle-identified candidate-relevant effects. The 40,827 difference are words Capstone cannot decode: the analyzer reuses the M19/Capstone function-split to get an instruction stream, which drops Capstone-undecodable words. Those 40,827 are **UNANALYZED → conservatively UNKNOWN**, never NO_OVERLAP. They are a residual census item (OFFLINE-REMAINING), not a hidden definite overlap.

## Wording discipline

0 DEFINITE_OVERLAP is reported as **"NO CONFLICT IN ANALYZED PATHS — not SAFE."** It is NOT "zero possible overlap" (3 MAY_OVERLAP + 519,026 UNKNOWN + 40,827 unanalyzed remain), NOT "candidate unused," NOT "safe RAM." A lower NO_OVERLAP fraction than M19 (14.22% vs 28.0%) is expected and acceptable: the denominator grew with classes whose bases are overwhelmingly TOP.
