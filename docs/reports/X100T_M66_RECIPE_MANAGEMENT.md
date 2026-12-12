# X100T M66: recipe management (UNSELECT, COMPARE WITH CURRENT, AUTO-UPDATE)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Track C. The implemented part, SETTING CONTROL, is in `X100T_M66_RECIPE_SETTING_CONTROL.md`.

## 1. Status

| Feature (FujiMod manual) | M66 status | Reason |
|---|---|---|
| SETTING CONTROL | **implemented**, approved-emulator verified | `X100T_M66_RECIPE_SETTING_CONTROL.md` |
| UNSELECT ("clears the current recipe selection") | **not implemented** | This build has no current-recipe selection to clear (§2) |
| COMPARE WITH CURRENT / SAVE ALL (FAVORITES) | **not implemented** | Needs a native difference view over 20 effect and 11 stock values per favorite. No page of that kind exists yet, and no placeholder was added |
| AUTO-UPDATE CURRENT | **deferred** (the brief allows it); not silently enabled | Needs the current-recipe selection that UNSELECT clears |

## 2. Why UNSELECT has nothing to act on

- **RECIPES apply** (`fx_library_apply`, `x100t_fx_recipes.c`): copies a recipe's values into the live settings once. No reference to the recipe is kept.
- **The current set's `recipe[16]` field:** reserved (`struct fx_set`). Nothing writes it for the current set.
- **The references that do exist:** C1–C7 name recipe files (`x100t_fx_recipes[k]`, SETTINGS.JSN) for recall. Those are favorites, not a current selection.

FujiMod's CURRENT tab presupposes a selected recipe that later changes can update automatically. Introducing that state is the AUTO-UPDATE design: which changes count, when a write happens and what failure does. It is left as one unit for a later milestone, so UNSELECT is not added as a row with no effect.

## 3. What would be needed

- A current-recipe reference in settings format 3. The current set's reserved `recipe[16]` is available.
- A rule for when it clears: manual changes, C1–C7 recall, RESET.
- UNSELECT as an action row clearing it.
- AUTO-UPDATE: UPDATE RECIPE's verified backup-and-replace (M64) triggered on change, with a debounce and an explicit opt-in.
- COMPARE: a page listing only the values that differ between a favorite and the live settings, then SAVE ALL through UPDATE RECIPE.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
