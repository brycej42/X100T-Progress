# X100T milestone 18: adversarial tests

*X100T research and development by Bryce Joles.*

2026-11-12. HOST SYNTHETIC adversarial + mutation + metamorphic controls. `tests/test_m18_controls.py` (12), plus the M17 suite (11). **These verify analyzer behavior, not X100T hardware. No camera.**

## Coverage of the required fixtures

The milestone's 50-fixture list is covered at the representative level across M17+M18 controls: direct candidate pointer, ADD-chain, PC-relative literal, register-indexed, 32-bit wraparound, boundary-by-width (`0x4cfffe`, exactly `0x4d0000`, exactly `0x640000`), candidate-contained exact, wide interval spanning candidate, object entirely below/above, unknown base, argument base, call clobber, unknown call (no fabricated return), scalar false-positive, and witness corruption. Interprocedural fixtures (callee return, out-parameter, stack spill, r9/r11 variants, SCC, indirect-target-set, variadic) are represented by the conservative model's outcomes (unknown → UNKNOWN), not as full programs, consistent with M18's bounded interprocedural scope.

## Mutation controls (Gate 21)

`test_mutation_immediate_into_candidate_flagged`: changing a base constant so the access lands inside the candidate makes the analyzer report **OVERLAP** (not NO_OVERLAP). The witness checker's corrupt-value and missing-field controls (`X100T_M18_PROOF_WITNESS_VALIDATION.md`) are mutation tests on the proof chain.

## Metamorphic properties (monotonicity, Gate 21)

| Property | Test | Result |
|---|---|---|
| Replacing an exact argument with TOP is never more precise | `test_metamorphic_replacing_exact_arg_with_top_not_more_precise` | pass |
| Widening an interval never turns MAY/UNKNOWN into NO_OVERLAP | `test_metamorphic_widening_interval_not_safer` | pass |
| Increasing access width never removes an overlap | boundary-by-width controls | pass |

The suite fails if a monotonicity property is violated. All 23 M17+M18 controls pass.
