# X100T milestone 21: regression (Gate 10)

*X100T research and development by Bryce Joles.*

2026-11-12. **No camera.** Film/effect/mod source byte-identical (only tier registration changed).

M21 adds `tests/test_m21_effect_census.py` (8: end-to-end enumeration, undecodable-havoc soundness, one-to-many expansion, overlap soundness, 0-definite preservation, blind-spot closure) and `tests/test_m21_tracker.py` (6: two snapshots, 71 rows, allowed statuses, no VERIFIED_OFFLINE-from-X70, distribution BLOCKED_PHYSICAL, reported-not-fabricated).

Final full-suite terminal result and tier counts are in `TEST_RESULTS.md`, taken from the runner output (not derived). If any existing test had failed it would be investigated, not removed; no film/effect/mod behavior was changed to pass.
