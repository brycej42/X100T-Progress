# X100T milestone 20: mutation and monotonicity (Gate J)

*X100T research and development by Bryce Joles.*

2026-11-12. Weakening knowledge must never yield a stronger (safer) result. **No camera.** Host controls: `tests/test_m20_controls.py`.

## Monotonic soundness properties (all enforced by test)

| Weakening | Required behavior |
|---|---|
| EXACT → INTERVAL (spanning candidate) → TOP | NO_OVERLAP → not-safe → UNKNOWN; never stays NO_OVERLAP |
| any → TOP | → UNKNOWN, never NO_OVERLAP |
| width → larger/unknown width | a footprint that now reaches the candidate must lose NO_OVERLAP |
| known writer set → added unknown writer | object stays TOP → UNKNOWN, never promoted |
| known index → TOP index | → UNKNOWN |

## Forbidden transitions (asserted never to occur)

UNKNOWN → NO_OVERLAP · MAY_OVERLAP → NO_OVERLAP · DEFINITE_OVERLAP → NO_OVERLAP. A weaker input may stay equal or become less precise; it may never become more safety-affirming.

## Block-footprint monotonicity

An LDM of N registers has an N×4 footprint; widening N (or losing the register count) only grows the footprint, which can only turn NO_OVERLAP into OVERLAP/UNKNOWN, never the reverse. Verified for `ldmia r0,{r0-r7}` (32-byte footprint) just below the candidate.

## Inherited

The M17/M18/M19 metamorphic suites (weakening never more precise; widening never safer; unknown writer never a stronger proof) remain enforced by the shared `interval_domain`.
