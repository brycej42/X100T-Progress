# X100T milestone 21: effect-level census (Gate 3/4)

*X100T research and development by Bryce Joles.*

2026-11-12. One instruction → zero or more memory effects, each candidate-classified. **NO SAFE REGION VERIFIED. No camera.** Data: `reports/m21-prov/effect_census.json`. Candidate `[0x4d0000,0x640000)`.

## Result over the full oracle population

| | Instruction sites | Memory effects (expanded) |
|---|---|---|
| Total | **645,926** | **4,966,142** |
| DEFINITE_OVERLAP | **0** | 0 |
| MAY_OVERLAP | **3** (0x9B2560/0xBC860C/0x10AA438) | 3 |
| NO_OVERLAP | 86,059 | (per-effect counted) |
| UNKNOWN | 559,864 | (per-effect counted) |

## One-to-many accounting (Gate 3)

Block transfers expand to one child effect per register, each with a deterministic offset (base, base+4, …), a parent instruction_id, transfer width, and base-writeback modeled separately from the memory effects. Unknown/unpredictable register lists are handled conservatively. The site denominator (645,926) and the effect denominator (4,966,142) are reported separately and never interchanged.

## Overlap rule (Gate 4)

Full byte footprint `[effective_address, effective_address + width − 1]` per effect, 32-bit modular. Boundary and wrap behavior is covered by the M20/M21 controls (byte below lower bound, crossing the lower bound, ending at upper−1, starting at the half-open upper bound, wrap through 0xffffffff).

## The decisive statement

Over the **complete** independently-enumerated population (645,926 sites / 4,966,142 effects) — including the 40,827 formerly-unanalyzed Capstone-undecodable words — there are **zero definite candidate overlaps** and exactly the **same three MAY_OVERLAP**. This is **NO CONFLICT IN ANALYZED PATHS — not SAFE**: 559,864 UNKNOWN sites + 3 MAY_OVERLAP remain unexcluded. Zero definite overlap is NOT zero possible overlap, NOT candidate-unused, NOT safe RAM.
