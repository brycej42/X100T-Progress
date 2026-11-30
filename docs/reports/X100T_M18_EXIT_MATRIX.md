# X100T milestone 18: offline exit matrix

*X100T research and development by Bryce Joles.*

2026-11-12. Each major question in exactly one class. **No camera.**

## OFFLINE-CLOSED (scoped)

| Question | Evidence |
|---|---|
| M17's "lower resolved count than M16" claim | **Corrected** — different metrics; M17 PROVEN_NO_OVERLAP (79,648) > M16 RESOLVED_BASE (68,065) (`X100T_M18_BASELINE_AND_POPULATION_RECONCILIATION.md`) |
| The M16/M17 population delta (1,688) | **Proven**: PC-relative literal loads miscounted in M17's capped-function path |
| Can NO_OVERLAP be independently witnessed? | **Yes** — 500/500 witnesses validated by a checker that re-computes overlap and re-reads bytes |
| Any DEFINITE candidate overlap? | **None** (0); 3 POSSIBLE_OVERLAP (over-wide artifacts, incl. 0x9B2560) |
| Do immutable-firmware pointer tables add sound precision? | **Yes** — +929 NO_OVERLAP |

## OFFLINE-REMAINING

| Question | Next analysis |
|---|---|
| Resolve LOADED_POINTER_TOP (167,393 = 81% of UNKNOWN) | points-to with per-object write-set summaries for mutable globals |
| Capped large functions (26,029) | raise function-size cap / block-level summaries |
| Register-indexed (12,966) | loop-induction/stride bounds |
| Parameterized call summaries, SCC fixpoints, indirect target sets | the deferred interprocedural features |
| Allocator inventory closure; DMA descriptor decode | as before |

## PHYSICAL-BLOCKED

Boot ROM / DRAM semantics; physical alias identity of `A` vs `A|0x40000000`; hardware DMA sets / unmodeled masters; physical cache under code injection; service entry/exit; recovery / updater interruption outcome; host-crash component attribution.

The dominant UNKNOWN (loaded pointers) is OFFLINE-REMAINING with a concrete next step, not parked as PHYSICAL-BLOCKED.
