# X100T film display, named recipes and Film Editor contracts

*FujiMod, film recipes, recipes and the Film Editor by Jake. Recipe fields, film storage work and branches by Taylor Chapman (heytchap). X100T research, testing and development by Bryce Joles.*

2026-11-06. Evidence level: stock firmware under emulation, with the mod as emulated ARM and native key input. Nothing here has run on a camera. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY.**

## Film display

| Surface | Before | Cause | Fix |
|---|---|---|---|
| SELECT and EDIT/SAVE lists | Clipped name | Record word 1 is a one-glyph symbol; added films had full names there | Word 1 is the official icon |
| Shooting FILM row, slot page | Long name | Word 0 is the same kind of value | Word 0 is the icon, drawn by two new hooks |
| Info screen FILM tile | Blank for all nine added films | A hard-coded chain of stock films | An added film uses the chain's first block with its own icon |
| Q, picker | Correct | | Unchanged |

The tile was not specific to Classic Negative or Fn. All nine added films were blank.

| Check, all 20 films, seven surfaces | Result |
|---|---|
| Distinct on each surface | 20 of 20 |
| Stock films against the sweep before the fix | 11 of 11 equal on the five surfaces in both sweeps |
| Final build against the sweep after the fix | 20 of 20 equal on every surface |
| Classic Negative: Fn preview, commit, cold boot | Icon, film 15, effects and JPEG correct |

Official names stay in the picker, unabbreviated. No abbreviation was needed: lists use icons.

Hooks: `0x19ec264` (row value), `0x19eac58`, `0x19eae0c`, `0x19eb17c` (slot page items) and two per status chain. Chains are found from stock's words at install. The X70 value end does not apply to the slot page: its right edge was measured at overlay 580.

## Displaying saved effects

Prepared, not drawn. `x100t_fx_file.sets[slot]` and `fx_recipe_for(slot)` hold what a screen needs. Stock's slot page rows are writable settings, so an effect row there would need a read-only row type first. No stock control changed.

## Comparison with existing work

| Source | Result |
|---|---|
| `recipes` on main, a private branch, `-int`, `-q-recipe-name` | JSON files, slot assignments and native pages. Reused the layout and names. UI not ported: it needs `lib/menu` |
| `lib/settings` schema | Reused field names. Strict parser not ported; `jsmn` reused |
| `film-editor`, `film-sims/editor-design.md` | Reused the file IDs, groups and validation rules |
| `lib/film-storage` | Reused schema and checks. Listing, `base` and overlays not ported |
| a private branch | Listing-failure handling is relevant once listing exists |
| a private branch | X70-style icons for films lacking art. Not needed: official icons are used |

## Contracts

| Contract | Status on X100T | Evidence |
|---|---|---|
| Recipe structure | **Met.** 116-byte `struct film_recipe`, same as Jake's | Adapter uses it for all added films |
| Engine reads recipes per shot | **Proven** | Swapping matrix rows in RAM moved the next JPEG; restoring gave 0 differing values |
| Card file format | **Met in part.** Jake's keys, complete values only | ETERNA's numbers in `200.JSN` equal ETERNA, 0 differing values |
| Film IDs | **Met.** `200`–`203` are values 24–27; stock's availability check needs contiguous values | Saved in C3, recalled after cold boot |
| `base` copy sources | **Open.** X100T stock tables are not extracted | Refused files must carry every group |
| File listing | **Open.** Fixed names `200.JSN`–`203.JSN`; `x70_directory_first` not located | Jake's longer names do not load |
| Picker publication | **Met.** Rows appear only for a valid file | Card without files keeps 20 rows |
| Missing file | **Met.** Saved value processes as PROVIA | 0 differing values against PROVIA; its icon is blank |
| Custom icons | **Met.** Numbered canister per slot | Distinct across slots |
| Recipe references | **Met.** `film_simulation` accepts `201.JSN` | Equal to direct selection |
| Halation in recipes | **Open upstream.** `halation_strength`, `halation_color` are not in Taylor's schema, so Jake's strict parser would refuse such a file | |
| Live preview, canvas UI | **Blocked**, below | |
| Writing files on camera | **Open.** Two-file save exists for effects only | |

## Named recipes

`FUJIMOD/SETTINGS.JSN` assigns `c1`–`c7`; `FUJIMOD/RECIPES/*.JSN` hold the recipes. Recall applies the film and six effects.

| Check | Result |
|---|---|
| Recipe against the same film and effects set directly | 0 differing values |
| Cold boot | 0 |
| SELECT cancel | 0 against no recall |
| Unknown film, broken JSON, missing file | Refused; stock slot, 0 against its reference |
| Recipe naming a card film | 0 against direct |
| Recipe naming a card film that did not load | Refused; stock slot |

Limits: read only. Only film and effects apply. Other keys, such as `color`, are counted in `skipped` and not applied, so a recipe using them is not fully honored. A slot with a recipe takes the recipe over its saved effects. Assignment happens on a computer; there is no camera UI.

## Why the on-camera editor is blocked

`film-editor` needs `menu/canvas`, `menu/canvas-host`, `menu/picker`, `menu-text`, `menu-dialog` and `session-ui`: about 1,500 lines in the canvas stack alone, plus 21 overlay and picker hooks tied to X70 objects, then the editor's 1,553 lines. X100T's draw structures differ, as the item layout showed.

Code space is the second limit: 244,384 bytes used of a 327,680-byte scratch area, which is not a safe location. A framework port needs its own milestone, and a verified code region should come first.

## Safety research

Two census gaps closed: RAW+JPEG and a shot on a full card, each to auto power-off. No writes in `0x4d0000`–`0x600000` or `0x7c0000`–`0x840000`. 38 and 6 MMIO values fell inside those ranges, and were not classified. This does not select a range.

## Limitations

| Item | Status |
|---|---|
| Card film icon when its file is missing | Blank; the image is PROVIA |
| Card film name | 27 characters; one description line of 30 |
| Card film tone | `gain_source` is 0: PROVIA's gain table |
| Host crash | Mixed English sessions still crash. A reference needed a cold boot in the middle |
| Real hardware | Nothing measured |

## Editor dependency study, 2026-11-06

Read only, from `film-editor/mod.json` (private source) and its sources. No port was started.

| Item | Finding |
|---|---|
| Editor source | 1,583 lines: `film_editor.c` 1,342, `film_edit.c` 211 |
| Declared libraries | `cardio`, `session-ui`, `menu-shooting`, `menu/canvas`, `menu/canvas-host`, `menu/picker`, `menu-text`, `menu-dialog`, `settings`, `resources/catalog`, `film-storage` |
| Largest dependency | `lib/menu`, 3,872 lines of C at its top level |
| Ready here | `struct film_recipe` ABI, `base`, group overrides, schema limits |
| Not available here | Canvas and host surfaces, picker, dialog, text entry, save path for card films, directory listing in the loader |
| Blocking order | Executable placement, then a verified menu canvas, then card writes |

Inferred: the editor is a menu-framework port, not a film port. It stays out of scope until a code region is verified.
