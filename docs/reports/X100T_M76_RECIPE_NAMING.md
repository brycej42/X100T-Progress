# X100T M76: RENAME RECIPE

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only, native keys only.

**Status: RENAME RECIPE is in the default build and validated.** A library recipe's display name can be edited on the camera and written back to its own file. The write uses UPDATE RECIPE's transaction, so the original is preserved until the new file verifies.

Naming at SAVE CURRENT SETTINGS is **not implemented**; see below.

## Where it is

RENAME RECIPE is the last row of SHOOTING MENU 6, after COMPARE WITH CURRENT. It is listed while the library holds a recipe.

| Row | What it does |
|---|---|
| RECIPE | the library's rows, with the same labels as RECIPES, including a favorite's `C1`…`C7` |
| NAME | the name being edited |
| CHARACTER | as on the text-entry page (X100T_M76_NATIVE_KEYBOARD.md) |
| DELETE | as on the text-entry page |
| SET | SET NAME |

## Rules

| Case | Behavior |
|---|---|
| Name of A–Z, 0–9, `-`, `.`, space, up to 24 characters | opened; the edit starts from it |
| Any other character (lower case included), or longer than 24 | not opened: NAME stays empty and nothing is written. The name is never truncated or rewritten. |
| File without a name | opened empty; SET inserts `"name"` as the object's first member |
| Empty name, or one that starts or ends with a space | SET refused |
| SET with no recipe chosen | refused |
| Equal names | allowed, as DUPLICATE allows them (M53) |
| BACK without SET | nothing written; entering again starts a new edit with no recipe chosen |

**Feedback.** A refused recipe shows only an empty NAME row. A refusal message was not added: it would sit where a name goes. The reason is reported in `x100t_fx_text` word 20.

## Transaction

SET queues an UPDATE RECIPE of that row (`fx_rename_request`, `mod/x100t_fx_recipes.c`). The new text is the original's bytes with only the name string's content replaced (`rename_serialize`). Every other byte is kept: values, keys this body does not apply, spacing. Everything after that is UPDATE's code, unchanged (M64):

1. UPDATE.BAK is written and read back.
2. The file is replaced, read back, compared byte for byte and parsed.
3. On any failure the original bytes are rewritten.
4. Only a verified file changes the library row and the C1–C7 recipes that name it.
5. UPDATE.BAK is deleted.

The recovery statuses −47, −48 and −49 remain NOT EXERCISED, as for UPDATE: no run injected a card fault.

The page's state block, `x100t_fx_text`, is in X100T_M76_NATIVE_KEYBOARD.md.

## Validation

Builds and evidence:
- Plan: plan-rename, the M76 default build without plan-final's Q label change.
- Card: `reports/m76-prov/cards/rename.json`:

| File | Name |
|---|---|
| A_STREET | `STREET 400`, C1's recipe |
| B_MIXED | `Half Tone` |
| C_NONAME | none |
| D_LONG | 26 letters |

- Runs: `m76-r-*` (group `rename`). The first batch was interrupted; its partial runs are kept as `m76-r0-*`.
- State: `x100t_fx_text` peeks (`reports/m76_tools/text_peeks.py`).
- Card diff: `reports/m76-prov/rename-card-diff.json`, every saved card file against the original.

| Run | Keys | Result | Card |
|---|---|---|---|
| street | A_STREET; three LAST CHARACTER; 8, 0, 0; SET | renamed, status 0 | only `"name": "STREET 400"` → `"STREET 800"` changed |
| | the RECIPE list, then FAVORITE RECIPES | `STREET 800  C1`; C1 label `STREET 800` | |
| mixed | B_MIXED; SET | not opened (−63); SET refused, empty (−61) | unchanged |
| long | D_LONG; SET | not opened (−63); SET refused (−61) | unchanged |
| noname | C_NONAME; N, 1; SET | renamed | `{` → `{"name": "N1", `; the rest unchanged |
| cancel | A_STREET; X; BACK out | nothing written | unchanged |
| | enter again; A; SET | no recipe chosen: refused (−60) | |
| edge | A_STREET; SPACE; SET | trailing space refused (−62) | |
| | ALL CHARACTERS; A; SET | renamed to `A` | only the name changed |
| max | C_NONAME; 25 × W; SET | 24 accepted, the 25th refused; renamed | the 24-character name inserted; the list shows it whole |

No UPDATE.BAK remains on any card. SETTINGS.JSN and every recipe not renamed are byte-identical. Contact sheet: `reports/m76-prov/rename-sheet.png`.

The rename was repeated on the final build (plan-final, `m76-f-r-street`; X100T_M76_HANDOFF.md).

## Naming at SAVE CURRENT SETTINGS

**Not implemented.** SAVE CURRENT SETTINGS writes `RECnnnnn.JSN` with the name `RECnnnnn` in one confirmation step (M50).

The supported flow today is SAVE CURRENT SETTINGS, then RENAME RECIPE on the new row. Each of those steps is validated.

Folding the page into SAVE would need two things:
- a second caller binding: SET saves a new file instead of renaming one;
- a way to reach the page from SAVE's confirmation.

The engine supports the first already. The second would have to be added; it was not attempted in M76.

## Limits

- Physical behavior is not verified (B-01).
- Card faults during a rename are not exercised.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
