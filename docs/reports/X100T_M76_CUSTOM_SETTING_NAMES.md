# X100T M76: C1–C7 custom setting names

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Static calculation, no implementation.

**Status: deferred.** Names for the seven custom settings do not fit the current settings file without giving up its last reserved space or redefining a reserved field. No byte of either was used.

## Where names could be stored

FXSETS.BIN is format 3: 512 bytes (`mod/x100t_fx_settings.h`, `struct fx_settings_file`).

| Space | Bytes | Current meaning | Fit for seven names |
|---|---|---|---|
| `reserved[52]` (file) | 52 | free; M75 took 4 of the earlier 56 for `aspect` | 7 × 7 = 49 bytes: at most 6 characters each plus a terminator |
| `sets[k].recipe[16]` (per set) | 7 × 16 = 112 | reserved for an 8.3 recipe file name under FUJIMOD/RECIPES, as in SETTINGS.JSN | 15 characters each, but only by redefining a field already reserved for a recipe link |
| new format 4 | — | — | 7 × 25 = 175 bytes for 24-character names (RENAME RECIPE's limit) |

**Six characters** would also take the file's last reserved bytes. Every later global word (as `quality`, `policies` and `aspect` were) would then need format 4 anyway.

**Fifteen characters in `recipe[16]`** would break the reservation M57 recorded for linking a set to its recipe.

## Display

The names would also need a display. Stock's SELECT CUSTOM SETTING and EDIT/SAVE CUSTOM SETTING lists label C1–C7 with stock texts, so names would need reserved texts and per-slot labels. That work is unmeasured; FAVORITE RECIPES' slot labels (M50) are the model.

## Recommendation

| Need | Approach |
|---|---|
| Storage | Format 4, with a name per set, migrating format 3 the way format 3 migrated format 2 (M57) |
| Entry | The M76 text-entry page, already validated with a caller-owned context |

Neither is started; the 52 reserved bytes remain reserved.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
