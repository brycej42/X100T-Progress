# X100T M83 — Partial recipes (Track C, B-26)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17. **B-26: RESOLVED in emulation** (native, default build, image 320,700 B). RENAME of a partial recipe is
host-tested only (no native route in this milestone).

## 1. Where M82 rejected the recipe

M82's library (`parse_library`, `mod/x100t_fx_recipes.c`) refused the whole file at the **library stage**: a recipe
with any key this body does not apply (`partial`) was counted (`LIB_PARTIAL`) and left out of RECIPES. The parser had
already accepted it.

B_ROLL on M79's card ("Rolloff", Velvia, `"tone_effects": "vignette weak, rolloff strong"`) was invisible. Two
stages contributed:

- **Parse.** M79's `tone_effects` handling matched the whole string against the VIGNETTE texts. A list
  ("vignette weak, rolloff strong") matched nothing, so VIGNETTE was not taken from it and the key was marked partial.
- **Library.** The partial flag removed the row.

The rejection was therefore not a parse failure: a partial recipe and an invalid recipe were handled alike at the
library. M83 keeps them distinct.

## 2. Semantics (M83)

| Case | Meaning | Result |
|---|---|---|
| Key absent | schema default (effects: OFF) | applies; not partial |
| Explicit `off` / `0` | same value as the default, given | applies; not partial |
| Supported value | the value | applies |
| Unsupported key or list item (e.g. `rolloff strong`) | a feature this body does not have | **listed and applied for everything this body has**; counted in `LIB_PARTIAL` and `RECIPE_SKIPPED_KEYS` |
| Invalid value (wrong type, unknown enum, out of range, malformed list: empty item, VIGNETTE twice) | an error | recipe refused (`LIB_REFUSED`), as before |

- `tone_effects` is FujiMod's comma list (`recipe-file.schema.json`). `tone_list` splits it.
  - The VIGNETTE item applies.
  - Any other item makes the recipe partial.
  - An empty string means every tone effect is off.
- VIGNETTE and SMOOTH SKIN are independent fields.

**Write paths** keep the distinction:

- **SAVE CURRENT SETTINGS** serializes the live settings, which this body always expresses whole: its text must parse
  whole (`save_verified`).
- **UPDATE RECIPE** also writes the live settings, so the updated file holds what this body expresses. Unsupported
  items in the old file are not carried over (`update_replaced`).
- **DUPLICATE RECIPE** copies the listed file's text as it is, unsupported items included
  (`save_finished == duplicate_saved`).
- **RENAME RECIPE** changes only the name and keeps the other keys (`rename_active`).

a private upstream change (Chris Rudmin) was read as a reference only; nothing was imported from it.

## 3. Native matrix (`reports/m83_tools/recipe_runs.py`, M79's card, native keys)

Library words are `x100t_fx_library` (LISTED, LOADED, REFUSED, PARTIAL, …, APPLIED, LAST). The VIGNETTE word is set
when a shot is taken.

| Run | Action | Observed |
|---|---|---|
| m83-b26-list | RECIPES | both rows, "Vignette Provia" and "Rolloff" (M79/M82: A alone); LISTED 2, LOADED 2, PARTIAL 1 |
| m83-b26-apply | apply B, shoot | Velvia; VIGNETTE word 1 (WEAK); APPLIED 1, LAST 2 |
| m83-b26-dup | DUPLICATE on B | REC00001.JSN written, 112 B, **byte-identical to B_ROLL.JSN** (SHA-256 c17a1739…), "rolloff strong" kept; LOADED 3 |
| m83-b26-dup-cold | the duplicated card, cold boot | three rows: Vignette Provia, Rolloff, Rolloff; LISTED 3, LOADED 3, PARTIAL 2 |
| m83-b26-compare | A applied, COMPARE WITH CURRENT on B | "2 DIFFERENT / FILM, VIGNETTE" (screen drive-21) |
| m83-b26-fav | B to FAVORITE C2, VIGNETTE OFF, select C2, shoot | VIGNETTE word 1 (WEAK again) |
| m83-b26-update | B applied, VIGNETTE STRONG, UPDATE on B | B_ROLL.JSN rewritten as the full live recipe (849 B, `"tone_effects": "vignette strong"`): the documented UPDATE rule |

A first native batch ran on an intermediate image (320,636 B, before the save checks were narrowed). It is kept in
`m59-experimental/m83/attempts/b26-intermediate-320636` with a README. Its DUPLICATE and COMPARE results match the
frozen build's.

## 4. Host tests

- `tests/test_m83_partial_recipes.py`: lists, malformed lists, absent/OFF/zero/default, VIGNETTE with SMOOTH SKIN,
  invalid values.
- `tests/test_m38_gates.py`: the M83 recipe hunks.
- `tests/test_m79_vignette_native.py`: one historical expectation corrected, with an M83 correction annotation
  ("vignette weak, rolloff strong" now applies VIGNETTE WEAK and stays partial).
- With test_m50_recipes, these 4 files pass 112 tests.

## 5. Not exercised natively

- **RENAME RECIPE** on a partial recipe: host only (`rename_active` path); there is no native route in this matrix.
- **Custom slots (C1–C7):** favorite C2 holding the partial recipe was assigned, selected through the stock SELECT
  CUSTOM SETTING and shot (m83-b26-fav). The other slots, and a cold boot with a partial favorite assigned, were not
  run.
- **SAVE CURRENT** is unchanged in behavior for live settings; the full regression covers it.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
