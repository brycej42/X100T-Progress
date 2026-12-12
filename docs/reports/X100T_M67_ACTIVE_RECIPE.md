# X100T M67 — active recipe and UNSELECT RECIPE

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track B. Approved emulator (build7 media, `x100t_dev.launch` with code_buffer_commit, `--native`) only; no camera.
Tool: `reports/m67_tools/recipe_runs.py` (runs `reports/custom-run/m67-r-*`; check `reports/m67-prov/checks/recipe-runs.json`).

## 1. State model

The **active recipe** is the library file whose settings the live settings were last taken from through RECIPES. It
is a file name (8.3, e.g. `C_ACROS.JSN`), held only in memory.

| Event | Active recipe |
|---|---|
| RECIPES: a recipe applied successfully | set to that file |
| UNSELECT RECIPE on the active recipe, confirmed | cleared |
| DELETE RECIPE of the active file | cleared |
| A card (re)load of the library (`forget()`) | cleared: a name on one card is never associated with a file on another card |
| C1–C7 recalled (SELECT CUSTOM SETTING, FAVORITE RECIPES) | cleared: the live settings now come from a slot |
| Cold boot | cleared (memory only) |
| A live setting changed by hand | **kept**: COMPARE WITH CURRENT shows the change |
| UPDATE RECIPE, DUPLICATE RECIPE | unchanged |

**Persistence.** The state is session-only by design. The brief allows session-local identity when that is all the
architecture supports safely. Persisting it would need a settings-format change and a card-identity contract, and the
brief forbids silently tying a recipe to a file on another card. Neither exists, so FXSETS.BIN format 3 is unchanged.

**AUTO-UPDATE** stays deferred. An active recipe does not make automatic file replacement safe: UPDATE RECIPE keeps its
explicit confirmation, and statuses −47, −48 and −49 remain NOT EXERCISED.

## 2. UNSELECT RECIPE

UNSELECT RECIPE is a native row in CREATIVE EFFECTS, listed with a library right after CREATIVE EFFECTS (row 43;
setting 0x40a). It opens the recipe list. The confirmation shows:

* on the active recipe: "UNSELECT RECIPE OK?" with the file name. OK clears the active recipe, and nothing else changes;
* on another recipe: the active file's name ("SELECTED: …"); OK is refused with status −51 (MAN_NOT_CURRENT);
* with nothing active: "NO RECIPE IS SELECTED"; OK is refused with −51.

The live settings, C1–C7 and the card are never touched by UNSELECT.

## 3. Runs

| Run | Keys | Result |
|---|---|---|
| m67-r-apply | RECIPES > Acros Grain | active `C_ACROS.JSN`; grain STRONG LARGE |
| m67-r-unselect | apply, UNSELECT on Acros Grain, OK | active none; done 1, refused 0; grain still STRONG LARGE |
| m67-r-unselect-cancel | apply, UNSELECT, CANCEL | active `C_ACROS.JSN`; done 0 |
| m67-r-unselect-other | apply, UNSELECT on Bright Provia, OK | refused 1, status −51; active `C_ACROS.JSN` |
| m67-r-unselect-none | UNSELECT on Acros Grain, nothing applied | refused 1, status −51; active none |
| m67-r-delete | apply, DELETE RECIPE on Acros Grain | active none |
| m67-r-recall | apply, C1 recalled | active none |

Readings come from x100t_fx_select at 0x5f1800 (UNSELECT block words 40 done, 41 refused, 43 status, 47 planned,
48–51 the active file name) after each run.

## 4. Check

`python reports/m67_tools/recipe_runs.py check reports/m67-prov/checks/recipe-runs.json`: **12 of 12 pass** (these 7 and
the 5 COMPARE runs, X100T_M67_RECIPE_COMPARISON.md). Source tests: `tests/test_m67_active_recipe.py` (6).

One fact noted: UNSELECT canceled leaves the block's planned flag at 1 (m67-r-unselect-cancel). It is harmless, because
every UNSELECT confirmation recomputes it from the chosen row before OK is accepted.

## 5. Not exercised

* Card replacement while the camera is on: the emulated card cannot be swapped mid-run. `forget()` runs on every
  library load; the clearing is a source fact and is covered by a host test.
* Physical camera: NO CAMERA EXECUTION.
