# X100T milestone 19: baseline and population

*X100T research and development by Bryce Joles.*

2026-11-12. **HOST STATIC ANALYSIS. No camera.**

## Baseline (Gate 1)

| Check | Result |
|---|---|
| Firmware SHA-256 | `8c84b29e…f3dd3d` verified (fail-closed) |
| M18 suite | **1,363 passed, 0 failed, 0 skipped** reproduced |
| Film/effect/mod source | identical to `records/m18-end` |
| Jake's checkout | `HEAD `<private rev>`, unchanged (read-only) |

## Two populations (per C1)

- **ARCHITECTURAL_MEMORY_ACCESS**: every decoded instruction architecturally reading/writing memory (includes PC-relative literal loads and LDM/STM elements).
- **CANDIDATE_RELEVANT_ACCESS**: the subset needing candidate-overlap analysis = **288,356** non-PC-base memory accesses (M19 corrected, see below). Excluding PC-relative loads from this set does **not** exclude them from the architectural set — they are literal-pool reads, not candidate-RAM accesses.

## Soundness correction: M17/M18 missed post-indexed accesses (VERIFIED BY HOST STATIC ANALYSIS)

M17/M18 identified a memory access by `operands[-1].type == MEM`. For a **post-indexed** form (`ldr r0,[r1],#4`) Capstone puts the MEM operand **first** and the post-index last, so `operands[-1]` is not MEM. **M17/M18 therefore MISSED all post-indexed memory accesses with a non-PC base — 1,388 of them — never classifying them at all.** The true non-PC memory population is **288,356 = 286,968 (M17/M18) + 1,388 (post-indexed, missed)**.

**Impact:** M18's "0 definite candidate overlap over 286,968 accesses" was **incomplete** — 1,388 post-indexed accesses were unanalyzed. M19 fixes `eff()` to find the MEM operand at any position and classifies all 288,356. The population grows; the added accesses are mostly UNKNOWN, so **UNKNOWN increases** — a **sound correction**, not a pejorative regression. (`X100T_M19_M17_M18_RECONCILIATION.md`.)
