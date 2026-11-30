# X100T milestone 17: register-arithmetic & indexed effective addresses

*X100T research and development by Bryce Joles.*

2026-11-11. The CFG abstract interpreter applied to the firmware — the M16 register-arithmetic (105,173) and register-indexed (33,849) classes are the bulk of what it re-examines. Code `reports/m17_tools/m17_effective_address.py`; domain `interval_domain.py`; data `reports/m17-prov/effective_access_summary.json`. **VERIFIED BY STATIC ANALYZER (sound domain). No camera.** Candidate `[0x4d0000, 0x640000)`.

## Result over 27,336 functions

| Class | Records | Meaning |
|---|---|---|
| **NO_OVERLAP** | **79,648** | soundly proven the footprint cannot reach the candidate |
| UNKNOWN | 181,290 | base unbounded (loaded pointer, argument, call result, wide join) |
| UNKNOWN (function too large to bound in time) | 27,717 | capped at `MAX_FN_INSNS` → sound UNKNOWN |
| **MAY_OVERLAP** | **1** | could not be ruled out (over-wide loop-pointer interval) |
| OVERLAP (definite) | **0** | — |

Numerator/denominator: NO_OVERLAP 79,648 / 288,656 classified records = **27.59%** proven safe; 0 / 288,656 = **0%** definite candidate overlap; 1 / 288,656 may overlap.

## The single MAY_OVERLAP (investigated)

`0x9b2560: ldrb ip, [r1, #1]!` — a pre-indexed byte load inside a byte-scan loop (`cmp r4, ip; bne`). The abstract base interval for r1 widened to `[0x2, 0xB47E99]`, which nominally spans the candidate, so the sound analysis **correctly refused to clear it** (a wide interval covering the candidate is MAY_OVERLAP, not NO_OVERLAP). Manual inspection shows r1 is a buffer-scan pointer, not a literal candidate address; this is an **imprecision artifact**, not evidence of a genuine targeted candidate access. It is reported as MAY_OVERLAP, never as a hit and never as safe. This is exactly the sound behavior the milestone requires (do not treat a wide interval as no-overlap).

## What improved over M16, and what did not

- **More precise**: 79,648 records now carry a **sound NO_OVERLAP proof** (M16 only reported "0 hits among resolved", without a per-access safety proof). The analysis also uses the full byte footprint and 32-bit wrap arithmetic.
- **Not smaller**: the UNKNOWN surface is still large (209,007), because register-arithmetic bases that depend on loaded pointers or arguments correctly become UNKNOWN rather than an optimistic interval. A lower resolved count than M16's 68,065-resolved is acceptable and more correct (the milestone's stated success criterion).

## Classification vocabulary used

EXACT / BOUNDED_NO_OVERLAP (→ NO_OVERLAP), BOUNDED_MAY_OVERLAP (→ MAY_OVERLAP), definite OVERLAP, UNKNOWN, IMPOSSIBLE (BOTTOM). Only EXACT/BOUNDED_NO_OVERLAP contribute to a "no conflict" statement; UNKNOWN never counts as safe.
