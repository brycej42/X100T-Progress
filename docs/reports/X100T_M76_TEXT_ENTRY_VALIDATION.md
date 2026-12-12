# X100T M76: text-entry validation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only, native keys only.

**Status: every engine action works as specified on the development-only TEXT ENTRY page.** This covers insert, both deletes, SET, the empty refusal, the length refusal, cancel and the list cursor. Only native key presses drove the engine. The state was read from `x100t_fx_text` after each phase (`reports/m76_tools/text_peeks.py`), and the screens were read from emulated scanout.

## Builds and runs

| Plan | Text shown as | Runs |
|---|---|---|
| plan-text-value | the NAME row's right-aligned value | `m76-tv-*` (first attempt, kept) |
| plan-text | the NAME row's label | `m76-t-*` |

Both are `X100T_FX_DEFINES=X100T_TEXT_ENTRY_DIAGNOSTIC` builds. The run group is `text` in `reports/m76_tools/runs.py`; the runs are in `m59-experimental/m60/qual76`.

The engine state of every `m76-t-*` run equals its `m76-tv-*` counterpart at every peek; only the drawing differs.

**Defect in plan-text and plan-text-value.** Their settings table carried a development-only `#elif` branch that gave 0x410–0x41f one row and left classifications 0x420–0x45f zero. That branch was removed before the source was archived: `reports/m76-prov/pre-change/x100t_fx_settings.c.plan-text` is the corrected table, not the one these plans were built from. Those IDs are free settings no row uses, so the runs are unaffected. Later builds share one table: RENAME RECIPE uses the same IDs.

## Results (plan-text)

The prefill is `X100T`.

| Run | Keys | State after | Screen |
|---|---|---|---|
| edit-set | open | edit `X100T`, set `X100T` | NAME row `X100T` |
| | CHARACTER A | `X100TA` (inserts 1) | `X100TA` |
| | CHARACTER C (list opened on A, two down) | `X100TAC`, last key 2 | `X100TAC` |
| | DELETE LAST CHARACTER | `X100TA` (deletes 1) | `X100TA` |
| | SET TEXT | set `X100TA` (commits 1) | `X100TA` |
| | leave, open again | edit `X100TA` (entries 2) | `X100TA` |
| cancel | F, F, then BACK out without SET; open again | edit back to `X100T`; set unchanged | `X100T` |
| limits | ALL CHARACTERS, SET | edit empty; SET refused (refused 1); set `X100T` kept | empty NAME row |
| | open again, 12 × A | 16 characters reached on the 11th; the 12th refused (refused 2) | `X100TAAAAAAAAAAA` fits |
| | SET | set is the 16-character text | |
| chars | ALL, then SPACE (list scrolled to its end, key 38), SPACE, `.` (key 37) | `  .` | leading spaces show as an indent |
| text-row | open NAME's own list | its one entry is the text | `X100T` in the list |

Contact sheets in `reports/m76-prov/`:
- `text-edit-set-sheet.png`: the first attempt, value layout;
- `text-limits-sheet.png`: value overflow;
- `text-label-sheet.png`: the label layout.

## What this does not show

- The RENAME RECIPE caller is validated separately (X100T_M76_RECIPE_NAMING.md).
- Physical behavior is not verified (B-01).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
