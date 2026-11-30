# X100T milestone 31: ABI and control flow (Gate 5)

*X100T research and development by Bryce Joles. Checkers: M27 STRICT witness checker, M28 callee-save auditor (this project).*

2026-11-19. **No camera. 0 promotions.**

| Quantity | M30 | M31 |
|---|---|---|
| Held sites | 1,028 UNKNOWN | **1,028 UNKNOWN** |
| AAPCS_CONFIRMED (never promoted) | 301 | 301 |
| Callees never exercised | 23 | 23 |
| Supervisor call `svc #0` | `bx r0` call-through, not modeled | unchanged |

## Negative tests

| Test | Result |
|---|---|
| `test_indirect_call_into_a_clobbering_callee_is_caught` (M30) | STRICT and the auditor refuse; AAPCS alone accepts |
| `test_tail_call_into_a_clobbering_function_fails_the_audit` (M31) | a `b` to a function that writes r4 and returns is refused by `callee_save.Auditor` ("writes r4"). A tail call cannot hide a clobber. |

## Why nothing is promoted

A held site is promoted only by an independent strict proof that covers every callee. The failure reasons are static:

- 40 indirect calls with no target set;
- 10 `svc` call-throughs;
- 1 register-bounded switch.

None of these has a closed target set. Trace evidence (M29: 14.7 M comparisons, 0 violations) shows behavior only on the paths that were run. It is not a proof.
