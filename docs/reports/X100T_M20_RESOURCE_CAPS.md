# X100T milestone 20: resource caps (Gate M)

*X100T research and development by Bryce Joles.*

2026-11-12. Every analysis cap, inventoried, with its effect. **No camera.**

## Cap inventory

| Cap | Value | Effect when hit |
|---|---|---|
| max instructions/function (MAX_FN) | 1,500 | whole function → every memory access UNKNOWN (BUDGET_EXHAUSTED) |
| fixpoint iterations | 60 × block count | loop bounded; remaining state stays at last widened value (sound over-approx) |
| widening threshold | after 2 visits to a block | joins become widenings → wider intervals (less precise, never unsafe) |
| witness emission | 2,000 (M20) / 500 (M19) | sample cap; non-emitted NO_OVERLAP still counted |
| summary pass | one pass, exact-return only | non-exact → TOP |

## Capped-function impact GREW in M20 (a finding)

M19 BUDGET_EXHAUSTED = 26,423 (only the 8 single-transfer mnemonics in capped functions). M20 BUDGET_EXHAUSTED = **227,495**, because the census now includes block transfers (PUSH/POP/LDM/STM are extremely common in large functions) and coprocessor/dual/signed forms. The function cap therefore hides far more memory effects than M19 revealed. **A capped access is conservatively UNKNOWN — never NO_OVERLAP from a missing path.**

## Bounded cap-increase experiment

Baseline recorded (MAX_FN = 1,500). A principled increase is OFFLINE-REMAINING: raising the cap would reclassify some BUDGET_EXHAUSTED → BASE_TOP (still UNKNOWN unless a base resolves), at higher runtime/memory. The milestone forbids optimizing for NO_OVERLAP count, so the cap is left at the sound baseline and the 227,495 is reported honestly rather than papered over.

## Soundness guarantee

No capped or iteration-limited path yields NO_OVERLAP. Every cap resolves to UNKNOWN or a wider (safer-to-flag) interval. This is verified by construction (capped functions emit UNKNOWN directly) and by the monotonicity controls.
