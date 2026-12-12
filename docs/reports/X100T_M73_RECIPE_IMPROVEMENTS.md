# X100T M73 — recipe improvement: RECIPES opens on the active recipe

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Track D. Emulator only. **Status: implemented and verified in the experimental emulator (plan-f).**

## Choice

The documented FujiMod recipe operations were reviewed first (the private upstream repository `recipes/README.md` (private source), read only, nothing copied). Their status on the X100T:

| FujiMod operation (X70) | X100T state | Why not chosen in M73 |
|---|---|---|
| NEW RECIPE, RENAME | blocked: native recipe naming (stock keyboard) | keyboard-dependent |
| SAVE CURRENT SETTINGS, UPDATE, DELETE, PIN (favorites C1–C7) | done (M50, M64, M53, M50) | — |
| REVERT | OK on the active recipe already reloads its saved values | nothing to add |
| "Save Changes To <name>?" on switching | would write a file as a side effect of loading another | close to automatic overwrite; AUTO-UPDATE stays deferred |
| `*` edited marker after the loaded recipe's name | COMPARE WITH CURRENT (M67) has the comparison | it serializes the live settings through the card's text buffers; running it on every list draw is not established as safe |
| **Opening RECIPES selects the loaded recipe** | **not implemented before M73** | **chosen**: read only, no file or setting written |

FujiMod's README states: "Opening RECIPES selects the loaded recipe." On the X100T before M73 the list always opened on its first row (`x100t_translate_entry`: "the RECIPES list opens on its first row").

## Implementation (plan-f)

* `mod/x100t_fx_recipes.c`: `x100t_fx_action_value(setting)` (120 bytes). For RECIPES (0x3e8) it returns the library position of the active recipe (M67's session-local active file). With no active recipe, or its file no longer listed, it returns 0. Every other recipe action row returns 0, as before.
* `mod/x100t_still_entry.S`, `x100t_translate_entry`: the action-row branch (slot 0xfe) calls it instead of returning 0. Stock's setting-to-key translation places a list's cursor.
* Nothing is applied or written by opening the list. OK still applies the row under the cursor (`x100t_fx_commit`, M49). BACK still leaves everything unchanged.
* Files, favorites and the settings format are unchanged. No protection mechanism was added, so no overwrite or delete path needs one.

## Failed attempt kept (plan-e)

plan-e answered the setting **read** (`x100t_read_entry`) instead. It installed (code sha256 `efb9d8da…`), but the list still opened on row 0. With Old Recipe active, OK applied Half Tone (`m73-r-active2-ok`, `m73-r-active1-ok`, and the plan-d control `m73-r-plan-d-active2-ok`; screenshot `reports/m73-prov/recipe/plan-e-failed-opens-on-row0.png`). The read does not place the cursor. Its pre-change copy is `reports/m73-prov/pre-change/x100t_still_entry.S.plan-e-failed`.

## Emulator validation (plan-f, experimental build 4, card `reports/m73-prov/cards/tone.json`)

Library: Half Tone (A_TONE, HL +1.5 / SH −0.5), Whole Tone (B_INT), Old Recipe (C_OLD, HL 1.0 / SH −1), and Quarter Tone (D_BAD, HL 1.25: refused, not listed). Active file read at `x100t_fx_select` words 48–51 before and after; plan-f code sha256 `d47511d1…`.

| Run | Before | Action | Active after | Result |
|---|---|---|---|---|
| `m73-r-f-none-ok` | none | open RECIPES, OK | A_TONE | first row, as before M73; half values 4 / 2 (HL +1.5, SH −0.5) loaded |
| `m73-r-f-active2-show` | C_OLD | open RECIPES | C_OLD | cursor on Old Recipe (`reports/m73-prov/recipe/plan-f-opens-on-old-recipe.png`) |
| `m73-r-f-active2-ok` | C_OLD | open, OK | C_OLD | the active recipe reapplied |
| `m73-r-f-active1-ok` | B_INT | open, OK | B_INT | cursor on Whole Tone |
| `m73-r-f-active2-down-ok` | C_OLD | open, UP, OK | B_INT | the cursor started on row 2 |
| `m73-r-f-active2-back` | C_OLD | open, BACK | C_OLD | nothing changed |

The SHOOTING MENU row shows no value, as before (`x100t_fx_page_value` still returns 0 for RECIPES).

## Tests

* `tests/test_m73_tone_keys_and_recipe_cursor.py`: the value is the active position and nothing else (no writer in its body); the translation calls it only for action rows; the read entry is unchanged.
* `tests/test_m49_library.py` correction (2026-12-08, "M73 correction"): `x100t_translate_entry` now asks `x100t_fx_action_value`; the read, write and apply entries keep `moveq r0, #0`.

## Memory

Image 308,284 bytes (plan-d 308,156): +128 bytes, headroom 19,396 bytes (X100T_M73_MEMORY_ACCOUNTING.md). No state block was added.

## Limits

* Session only, as the active recipe is (M67): after a cold boot, a card load or any C1–C7 recall, RECIPES opens on its first row.
* Only SHOOTING MENU's RECIPES list was exercised; no Q or Fn path to it was run.
* Physical behavior is not verified.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
