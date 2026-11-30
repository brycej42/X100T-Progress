# X100T milestone 18: effective-address results

*X100T research and development by Bryce Joles.*

2026-11-12. The interprocedural + points-to run. Script `reports/m18_tools/m18_effective_address.py`; data `reports/m18-prov/effective_access_summary.json`. Candidate `[0x4d0000, 0x640000)`. **HOST STATIC ANALYSIS, NO_OVERLAP under the M18 abstract machine and stated assumptions. No camera.**

## Funnel (absolute numbers, canonical population 286,968)

| Class | Count | numerator/denominator |
|---|---|---|
| **NO_OVERLAP** | **80,577** | 80,577 / 286,968 = **28.079%** |
| **MAY_OVERLAP** | **3** | 3 / 286,968 = 0.00105% |
| **definite OVERLAP** | **0** | 0 / 286,968 = 0% |
| UNKNOWN | 206,388 | 206,388 / 286,968 = 71.920% |

(80,577 + 3 + 206,388 = 286,968 ✓.)

## Comparison to M17 (same CFG precision, apples-to-apples)

| Metric | M17 | M18 |
|---|---|---|
| Population | 288,656 (incl. 1,688 spurious PC loads) | **286,968** (corrected) |
| NO_OVERLAP | 79,648 | **80,577** (+929) |
| MAY_OVERLAP | 1 | 3 |
| definite OVERLAP | 0 | 0 |

The +929 NO_OVERLAP come from the M18 additions (immutable-firmware pointer resolution + exact-return call summaries), using the **same** CFG fixpoint and sound domain. The 2 extra MAY_OVERLAP are new over-wide intervals the immutable-firmware resolution surfaced (sound, investigated — ). This is a modest, honest precision gain; most bases remain UNKNOWN.

## UNKNOWN reason distribution (M18 population, exact counts)

| Primary reason | Count | % of UNKNOWN (206,388) |
|---|---|---|
| LOADED_POINTER_TOP (pointer loaded from mutable/unknown memory) | 167,393 | 81.11% |
| SEMANTICS_UNSUPPORTED (function > 1,500 insns, capped) | 26,029 | 12.61% |
| REGISTER_INDEX_TOP (unbounded index) | 12,966 | 6.28% |

**Loaded pointers dominate** (81% of UNKNOWN) — the clear M19 target (points-to for mutable globals / larger function cap). These are recomputed against the M18 population, **not** reused from M16.

## Scope of the zero-definite-overlap statement

0 definite OVERLAP among **286,968 canonical memory accesses in 27,336 CFG-analyzed functions**, with arguments/indirect results = TOP and the immutable-firmware assumption. It is **not** "the firmware never accesses the candidate": 206,388 UNKNOWN + 3 MAY_OVERLAP remain unexcluded.
