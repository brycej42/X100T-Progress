# X100T M50: native recipe management

*Recipe files and SETTINGS.JSN follow Jake's FujiMod card layout. The native library, saving, favorites, the host library and the exchange format are ours. X100T research and development by Bryce Joles.*

2026-12-01. Evidence level: full emulated boots of firmware 1.11 under the approved emulator, on disposable card images. No camera, no physical SD card. The emulator uses X-E2 sensor data, so no X100T colour accuracy is claimed.

## What works natively (emulator)

SHOOTING MENU 6 lists, in order:

1. FILM EFFECTS (unchanged)
2. RECIPES (M49; listed only once a recipe has loaded)
3. **SAVE CURRENT SETTINGS**
4. **FAVORITE RECIPES**

| Capability | State |
|---|---|
| Save the live settings as a new recipe | **Works.** Stock's confirmation: "SAVE AS A NEW RECIPE OK?", with a note naming the file to be created |
| Favorites C1–C7: assign, replace, remove | **Works.** Stock's confirmation; the list shows each slot's recipe |
| Naming | Default names only: `RECnnnnn` (see Naming) |
| Edit, duplicate, delete, rename, import, export | Not implemented on the camera; the host tools do them, and the card is the exchange |

![Native recipe management](reports/m50-prov/management-sheet.png)

## SAVE CURRENT SETTINGS

**What is saved.** The *live* settings, not the last recipe. The film, every stock key the recipe format holds, and the eight effects are read back through the inverse of the parser's own tables, so the file reads back to the same inputs:

- film: a picker name, or a loaded card film's file name;
- DR, WB, Kelvin, red and blue shift, highlight, shadow, color, sharpness, NR;
- ISO, only when it is a manual value;
- grain roughness and size; halation strength, color and size; Color Chrome; FX Blue; clarity.

A value with no recipe form (an AUTO ISO, a film without a picker name) is left out and counted. Applying the recipe then leaves that setting as it is. Run m50-save-every wrote (`reports/m50-prov/REC00001.JSN.txt`):

```json
{"v": 1, "name": "REC00001", "film_simulation": "Eterna", "dynamic_range": "DR100", "white_balance": "Auto",
 "white_balance_red": 0, "white_balance_blue": 0, "highlight": 0, "shadow": 0, "color": 0, "sharpness": 0,
 "high_iso_nr": 0, "iso": 200, "grain_roughness": "Strong", "grain_size": "Large", "halation_strength": "Ultra",
 "halation_color": "Neutral", "color_chrome_effect": "Strong", "color_chrome_fx_blue": "Strong",
 "halation_size": "Large", "clarity": -2}
```

On the card the file has one key per line, as the host editor writes. The host editor (`Recipe.from_json`) accepts it.

**File name.** `RECnnnnn.JSN`, one above the highest RECnnnnn number anywhere in the folder at its last listing, listed or not. Before writing, the save opens that name for reading and stops if it opens. **An existing file is never replaced** (collision card: REC00001 kept byte for byte, REC00002 created).

**Write route.** This is the settings file's proven route, run from the settings tick only when the store is idle, so it never overlaps another card request:

1. probe the name;
2. make `FUJIMOD` and `FUJIMOD\RECIPES` (an existing folder is not a failure);
3. create the file (open mode 1), write it, close it;
4. read it back and compare every byte;
5. parse it with the slot-recipe parser.

**Only then** does it join the library, in file-name order, at once. The rows below it move down, and favorite marks and slot labels follow.

**Defined outcomes** (counters in `x100t_fx_actions`, STATE + 0x27c0):

| Case | Note shown | Result | Run |
|---|---|---|---|
| Normal | AS RECnnnnn.JSN | one file; the library refreshed at once; it survives restart | m50-save-every, -every-b |
| CANCEL or BACK | — | nothing written | m50-save-cancel |
| No card | NO CARD | refused (status −21); no RECIPES row | m50-save-nocard |
| Full card | AS REC00001.JSN | the write fails (status 3); nothing listed | m50-save-fullcard |
| 32 recipes listed | LIBRARY FULL: 32 RECIPES | refused (status −20); 32 rows kept | m50-save-full |
| Write-protected card | — | stock's own menu does not open with this card (run m50-save-locked), so it is not a save case | m50-save-locked |
| Power cut at 0, 0.3 M, 1 M instructions into the save | — | no file; restart lists nothing new; other files intact | m50-cut*, -b |
| Power cut at 3 M, 10 M | — | the whole file; restart lists it | m50-cut3000000, m50-cut10000000 |

A truncated file, which these cut points did not produce, is refused at load as any truncated recipe is (M49).

## FAVORITE RECIPES (C1–C7)

**Semantics, unchanged since M24.** A favorite is a *reference*: SETTINGS.JSN `"recipes": {"cN": "FILE.JSN"}`, which a C1–C7 recall applies. Stock's custom slots are never written; stock's SELECT and EDIT/SAVE CUSTOM SETTING are unchanged.

**Controls.** FAVORITE RECIPES lists C1–C7, each with its recipe or NONE. OK on a slot opens stock's confirmation about **the recipe last applied from RECIPES**:

- an empty slot: "ASSIGN TO Cn OK?";
- an occupied slot: "REPLACE Cn OK?";
- the slot's own recipe: "REMOVE FROM Cn OK?".

The note names the recipe. With no recipe applied, the dialog says APPLY A RECIPE FIRST and nothing changes.

**Write.** SETTINGS.JSN is read and only its `recipes` member's value is rewritten (added when absent; the file created when absent). Every other byte, including the `films` section, is kept. It is written, read back and compared. Only then do the slot's recipe in RAM, the library's favorite marks and the slot labels change.

| Run | Shows | Result |
|---|---|---|
| m50-fav-assign (+ -b) | Bright Provia to an empty C1 | SETTINGS.JSN `c1` added, `c2`, `c5` and `films` kept; C1 recall applies it, before and after a cold boot |
| m50-fav-replace | Acros Grain over C2 | `c2` = C_ACROS.JSN; C2 recall gives film 20 and its grain |
| m50-fav-remove | C2's own recipe applied, then C2 | `c2` removed; slot recipe cleared |
| m50-fav-cancel | CANCEL | SETTINGS.JSN byte-identical |
| m50-fav-norecipe | no recipe applied | refused (−30); nothing written |
| m50-fav-all (+ -b) | all seven slots | c1–c7 written; C7 recall applies, after a cold boot too |

**Missing card or file.** A slot naming a recipe that is not on the card keeps the M24 behavior: the slot recalls as stock. The M38 icon fix and hidden-film rows are untouched; all their tests pass.

**Limit.** A rewrite replaces SETTINGS.JSN in place: there is no rename on this route. A power cut mid-write could damage it, and the camera would then start as with no SETTINGS.JSN. Not exercised by a cut in M50.

## Naming and editing

**Naming.** Stock's text-entry screen was not investigated in M50; saving, favorites and card films came first. New recipes take default names (`RECnnnnn`) and keep them; names given on the host are kept untouched in storage. No custom keyboard was built.

**Editing.** Deferred. It needs a native page that shows a stored recipe's fields without touching the live settings. No unfinished row is exposed.

## Photographic results (`reports/m50-prov/m50.json`, 57/57 checks)

- **Saved, then re-applied after a full reset and a cold boot:** chart pixel-identical to the shot taken when it was saved (Eterna, every effect).
- **The same as RAW+JPEG:** JPEG pixels and RAF CFA data identical to the same settings chosen by hand (m49-manual-every-raw).
- **Saved and re-applied:** a hidden film (Velvia, film 3), a card film (24), a stock film and every effect.
- **Favorite recall:** the recipe's values and film exactly.
- **Film identity** is measured on the camera-side scene (`X100T_M50_CARD_FILM_CORRECTNESS.md`). The chart shows the still-pass effects only.

## Memory

| Item | Size | Where |
|---|---|---|
| Mod image | 298,052 (M49) → **322,436 bytes**: 4,096-byte shared text buffer, file names, code | candidate region `0x5a0000`; **~5 KB below STATE** |
| Actions table | 128 words (512 bytes) | STATE + 0x27c0 |
| Reserved texts | save note, favorites question and note, seven slot labels | relocated text table |
| Menu data | two rows (the SAVE node with 1 child, the FAVORITES node with 7), their records | menu data |

- No image-processing memory was added; the 503,168-byte lease is unchanged.
- Card I/O reuses the 4,096-byte read buffer.
- The image is near its STATE boundary: further features need space found first. Upstream reports a BSS spill range; it is not verified here.
- NO SAFE REGION VERIFIED.
