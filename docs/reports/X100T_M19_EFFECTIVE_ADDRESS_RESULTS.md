# X100T milestone 19: effective-address results

*X100T research and development by Bryce Joles.*

2026-11-12. The M19 run over the corrected population. Script `reports/m19_tools/m19_effective_address.py`; data `reports/m19-prov/effective_access_summary.json`. **NO_OVERLAP under the M19 abstract machine and stated assumptions (incl. INFERRED-immutable firmware). No camera.** Candidate `[0x4d0000, 0x640000)`.

## Funnel (M19 population 288,356, exact counts)

| Class | Count | numerator/denominator |
|---|---|---|
| **NO_OVERLAP** | **80,781** | 80,781 / 288,356 = **28.014%** |
| **MAY_OVERLAP** | **3** | 3 / 288,356 = 0.00104% |
| **definite OVERLAP** | **0** | 0 / 288,356 = 0% |
| UNKNOWN | 207,572 | 207,572 / 288,356 = 71.985% |

(80,781 + 3 + 207,572 = 288,356 ✓.)

## UNKNOWN reasons (M19 population)

| Reason | Count | % of UNKNOWN |
|---|---|---|
| LOADED_POINTER_TOP | 168,183 | 81.02% |
| BUDGET_EXHAUSTED (fn > 1,500 insns) | 26,423 | 12.73% |
| REGISTER_INDEX_TOP | 12,966 | 6.25% |

## M18 → M19 (different populations — stated, not presented as an improvement)

| Metric | M18 (286,968) | M19 (288,356) |
|---|---|---|
| Population | 286,968 | **288,356** (+1,388 post-indexed accesses, previously missed) |
| NO_OVERLAP | 80,577 | 80,781 |
| MAY_OVERLAP | 3 | 3 (all preserved) |
| definite OVERLAP | 0 | **0** |
| UNKNOWN | 206,388 | 207,572 |

The population **grew** because M19 fixed the post-indexed soundness gap. The added 1,388 accesses are mostly UNKNOWN (so UNKNOWN rose) and — crucially — **none reaches the candidate** (0 definite OVERLAP preserved, no new MAY_OVERLAP). This is a **sound correction**: the prior "no definite overlap" conclusion now holds over a provably more complete population. The raw NO_OVERLAP delta (+204) is **not** presented as a precision improvement; it is an artifact of the larger, corrected population.

## Scope

0 definite OVERLAP over **288,356 non-PC-base memory accesses** (now including post-indexed) in CFG-analyzed functions, arguments/indirect/mutable loads = TOP, immutable-firmware INFERRED. Not "the firmware never accesses the candidate": 207,572 UNKNOWN + 3 MAY_OVERLAP remain unexcluded.
