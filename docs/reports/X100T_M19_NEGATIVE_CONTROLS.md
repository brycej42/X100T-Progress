# X100T milestone 19: negative and sensitivity controls

*X100T research and development by Bryce Joles.*

2026-11-12. HOST SYNTHETIC controls. `tests/test_m19_controls.py` (6) + inherited M17/M18 suites. **These verify analyzer behavior, not X100T hardware. No camera.**

## Key M19 controls

| Control | Proves |
|---|---|
| `test_post_indexed_access_is_now_analyzed` | a post-indexed store into the candidate is now **classified OVERLAP**, not skipped (the M17/M18 gap is fixed) |
| `test_post_indexed_unknown_base_is_unknown_not_skipped` | post-indexed with unknown base → UNKNOWN (classified), not None (skipped) |
| `test_mutable_load_is_top_not_safe` | a pointer loaded from a mutable/unknown base is TOP → UNKNOWN, never NO_OVERLAP |
| `test_metamorphic_no_writer_is_not_immutable` | "no observed writer" is not treated as safe-constant (E2) |
| `test_boundary_full_width_preserved` | half-open boundary + full byte footprint intact |

## M18 MAY_OVERLAP disposition (Gate 12)

All three (`0x9B2560`, `0xBC860C`, `0x10AA438`) remain MAY_OVERLAP under the generic M19 analysis — none was cleared and none became DEFINITE_OVERLAP. No address-specific suppression or allow-list exists (`grep` for these addresses finds them only in reports, not in analyzer logic). The byte-scan loop at `0x9B2560` still bounds to a wide interval spanning the candidate; the two join-artifact sites still produce wide hulls.

## Monotonicity (inherited)

The M17/M18 metamorphic properties (weakening never more precise; widening never safer; unknown writer never yields a stronger proof) remain enforced by the shared domain and the inherited controls.
