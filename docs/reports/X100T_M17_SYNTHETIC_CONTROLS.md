# X100T milestone 17: synthetic adversarial controls

*X100T research and development by Bryce Joles.*

2026-11-11. HOST SYNTHETIC fixtures, cross-checked by an independent reference decoder. `tests/test_m17_controls.py` (11 tests), decoder `reports/m17_tools/m17_fixture_oracle.py`. **These verify analyzer behavior, not X100T hardware. No camera.**

## Independent decoder oracle

A reference ARM decoder implemented directly from ARMv7 encoding fields (movw/movt/add/sub/mov/and/lsl immediate, load/store immediate and register-offset, cmp) — **not** derived from Capstone's tables. `test_oracle_agrees_with_capstone_on_fixtures` requires both to agree on each fixture encoding; disagreement fails the fixture closed.

## Controls and what each proves

| Control | Proves |
|---|---|
| boundary overlap full width | half-open `[start, end)` + full byte footprint (width 1/4 at all 6 boundary offsets) |
| 32-bit wrap arithmetic | `0xfffffff0+0x40=0x30`; borrow; low arithmetic reaching candidate |
| and-mask bounds unknown | `AND TOP,#0xff → [0,0xff]` → NO_OVERLAP |
| **unknown is never safe** | `TOP` and `TOP+8` → UNKNOWN, never NO_OVERLAP |
| bottom is impossible not unknown | `BOTTOM → IMPOSSIBLE`, distinct from TOP |
| join is conservative | safe ∪ hit → MAY_OVERLAP (not safe) |
| widen terminates to top | growing interval → TOP (termination) |
| oracle agrees with capstone | decoder cross-check |
| candidate hidden in arithmetic | `0x4cff00 + disp 0x200 = 0x4d0100` → OVERLAP (not missed) |
| scalar constant false positive | in-candidate constant used only in `cmp` → not a pointer (no record) |
| unknown base stays unknown | pointer loaded from memory → UNKNOWN base |

All 11 pass. Each is a **sensitivity** test (the analyzer catches the hostile pattern), not merely a no-exception run.

## Coverage of the milestone's required fixtures

Candidate-hidden-in-arithmetic, register-indexed, wraparound, branch-merge (conservative join), unknown-base, scalar false-positive, boundary-crossing-by-width, PC-relative/constructed pointer, impossible-path (BOTTOM), and unknown-not-safe are covered. Multi-hop global, indirect-call-target-set and allocator-wrapper fixtures are represented at the domain level (loaded pointer / call result → UNKNOWN) rather than as full interprocedural programs, consistent with the intraprocedural scope.
