# X100T milestone 17: allocator count reconciliation

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Reconcile the M15 (2,291) vs M16 (2,270) allocator-like site counts. Data `reports/m17-prov/allocator_site_reconciliation.json`. **VERIFIED BY STATIC ANALYZER (host). No camera.**

## Finding: the delta is detection-heuristic noise, not semantic reclassification

Re-implementing the detection signatures and re-running on the X100T binary:

| Signature | Window | Sites |
|---|---|---|
| M15-style (`ldr[g] … add/sub … str[g]`) | 7 instructions ahead | 2,147 |
| M16-style (same) | 8 instructions ahead | 2,270 |

**A single-instruction change in the look-ahead window moves 123 sites** (all additions in the wider window; the 7-window set is a strict subset of the 8-window set). The originally reported M15 count (2,291) used slightly different detection code again.

## Correction (recorded, not hidden)

The reported **21-site M15→M16 delta is within the detection heuristic's noise** — a window change alone shifts the count by 123. It does **not** represent 21 specific sites that were semantically reclassified. Any earlier wording implying 21 meaningful reclassifications is **superseded** by this measurement.

## What is actually meaningful

The raw allocator-like site count is not a stable semantic quantity. The meaningful allocator result is the **cluster triage** (`X100T_M16_ALLOCATOR_CLOSURE.md`): sites grouped by mutated global, split into counter/index clusters (not pointer producers) vs pointer-returning clusters. That triage is reproducible and is the basis for the closure argument, not the raw count.
