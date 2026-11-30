# X100T_M19_FUNCTION_BUDGETS — X100T milestone 19

*X100T research and development by Bryce Joles.*

2026-11-12. **HOST STATIC ANALYSIS. No camera.**

Function budget: M19 replaces the raw 1500-instruction cap concept with a documented deterministic budget (decoded-instruction count as the primary resource, 1500 default). Functions exceeding it return a conservative UNKNOWN for all their accesses with BUDGET_EXHAUSTED set - no NO_OVERLAP is emitted from a partially-analyzed function. Wall-clock is NOT used as a semantic cutoff. Larger-budget tiers were not swept this milestone (the dominant UNKNOWN cause is loaded pointers, not budget: BUDGET_EXHAUSTED is ~26k of ~208k UNKNOWN). Raising the budget is OFFLINE-REMAINING.
