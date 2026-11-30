# X100T milestone 17: abstract domain

*X100T research and development by Bryce Joles.*

2026-11-11. The sound 32-bit value domain behind the effective-address analysis. Code `reports/m17_tools/interval_domain.py`; controls `tests/test_m17_controls.py`. **VERIFIED BY HOST SYNTHETIC CONTROL (analyzer behavior, not X100T hardware). No camera.**

## Lattice

`exact(v)` · `ival(lo,hi)` (modular; `lo>hi` **wraps** = `[lo,2^32)+[0,hi]`) · `TOP` (unknown) · `BOTTOM` (infeasible). `BOTTOM` and `TOP` are distinct: BOTTOM = proven-unreachable path, TOP = feasible but unbounded.

## Transfer functions (32-bit modular)

`add`/`sub`/`neg` with wrap (`0xfffffff0 + 0x40 = 0x30`, verified); `and_` with a constant mask bounds an unknown to `[0, mask]`; `lsl` (shifts out of 32 bits → TOP); `orr`/`movt` for exact operands; everything else → TOP. **No silent clamping**: a result too wide to bound soundly becomes TOP.

## Joins and termination

`join` = conservative hull (widens to TOP if either operand wraps); `widen` = jump to TOP when the interval grows, guaranteeing fixpoint termination. A disagreement between two incoming paths is never resolved by picking one or averaging.

## Candidate overlap by full byte footprint

`overlap(v, width)` tests the whole footprint `[base, base+width-1]` for every base in `v` against `[0x4d0000, 0x640000)`: `OVERLAP` (every base hits), `NO_OVERLAP` (none), `MAY_OVERLAP` (some), `UNKNOWN` (TOP), `IMPOSSIBLE` (BOTTOM). **UNKNOWN is never NO_OVERLAP.** A wide interval containing the candidate is `MAY_OVERLAP`, not cleared by a missing midpoint.

## Soundness boundary

The domain is sound for the modelled operations. It is **imprecise** by design: loop-widened or loaded-pointer bases become TOP or wide intervals, yielding UNKNOWN/MAY_OVERLAP rather than a false NO_OVERLAP. The analysis favors false unknowns over false safety.
