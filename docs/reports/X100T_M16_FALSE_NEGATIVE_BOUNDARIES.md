# X100T milestone 16: false-negative boundaries

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Where the effective-address analyzer can **miss** a real candidate access. Controls in `reports/m16_effective_address_dataflow.py --self-test` and `tests/test_m16_controls.py`. **No camera.**

## What the analyzer catches (sensitivity, from controls)

| Control | Caught? | Proves |
|---|---|---|
| Direct in-range pointer (`movw`/`movt` + store) | **Yes** | resolved-candidate detection + boundary (address exactly at `0x4d0000`) |
| Register-indexed, base in range + bounded index | **Yes** | indexed interval analysis flags partial-range overlap |
| Loaded pointer from memory, used as base | categorized **UNRESOLVED:loaded-pointer-from-memory** | not missed-as-outside |
| Function-argument base | categorized **UNRESOLVED:arg** | not missed-as-outside |
| In-range constant used only as a `cmp` scalar | **not** flagged | false-positive guard (a scalar is not a pointer) |

The analyzer emits one record per memory access, so an unresolved base is always **visible as unresolved**, never silently dropped or assumed outside.

## Where it is blind (the false-negative surface)

A real candidate access is **missed** (counted only as "unresolved", not as a hit) when the base is:

| Blind spot | Count (unresolved) | Why |
|---|---|---|
| register-arithmetic (unresolved operands) | 105,173 | the lattice does not track arbitrary register arithmetic to an interval |
| register-indexed (no base/index bound) | 33,849 | no loop-induction / stride / points-to |
| function-argument | 30,417 | no interprocedural argument value-set |
| loaded-pointer-from-memory | 19,241 | no points-to / alias analysis |
| call-result / call-clobbered / stack / other | 28,607 | no return value-sets, no stack-frame reconstruction |

**If a real pointer into the candidate is produced by any of these, the analyzer records it as "unresolved: <reason>", not as a hit.** So "0 candidate hits" means **0 among resolved/bounded bases only** — it is not a proof of absence over the 218,903 unresolved bases.

## Explicit boundary statement

- The analysis is **intraprocedural** with a function reset at `push`; no interprocedural summaries, no SSA join widening, no points-to, and only a one-instruction index bound (nearest `cmp`/`and`). These are the documented limits.
- Depth: pointer chains deeper than one load → UNRESOLVED (no two-level global→struct→pointer resolution).
- Task/interrupt roots are not separately rooted; they fall in the same regions and their arg-passed context is `UNRESOLVED:arg`.
- 7.1% of code words are data (not decoded); any address built there is not analyzed.

## Consequence for the candidate

The candidate's "NO CONFLICT IN ANALYZED PATHS" is bounded by this surface: it holds for resolved CPU effective addresses, and the 218,903 unresolved bases remain **UNKNOWN** — they could in principle reach the candidate, and the analyzer would not have caught it. This is why the candidate is **not** SAFE and the verdict stays "NO CONFLICT IN ANALYZED PATHS", explicitly qualified by this false-negative boundary.
