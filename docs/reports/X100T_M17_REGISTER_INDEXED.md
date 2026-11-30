# X100T milestone 17: register-indexed addressing

*X100T research and development by Bryce Joles.*

2026-11-11. How the analyzer handles `[base, index{,shift}]`. Shares the run in `X100T_M17_REGISTER_ARITHMETIC.md`. **No camera.**

## Handling

The effective value is `base + (index << shift)` (plus any displacement), then the candidate test expands by the access width. Supported: `[rBase, rIndex]`, `[rBase, rIndex, LSL #n]`, pre/post displacement, byte/halfword/word/doubleword widths via the `interval_domain.lsl`/`add` transfer functions. A bounded index (e.g. after `and r,#0xff` → `[0,0xff]`) yields a bounded address interval; an unbounded index keeps the result UNKNOWN or MAY_OVERLAP.

## Outcome

Register-indexed accesses contribute to the same NO_OVERLAP / UNKNOWN / MAY_OVERLAP tallies. Where the base is exact and the index is masked small, the access is proven NO_OVERLAP (contributes to the 79,648). Where the index is loop-derived and only loosely bounded, the access is MAY_OVERLAP or UNKNOWN — including the single flagged `0x9b2560` byte-scan load. **An exact base with an unknown index is never called resolved** (controls: `tests/test_m17_controls.py::test_unknown_is_never_safe`).

## Controls

`test_boundary_overlap_full_width` (width footprint), `test_and_mask_bounds_unknown` (masked index bounded), `test_unknown_is_never_safe`, plus the indexed-load fixtures via the independent decoder oracle.
