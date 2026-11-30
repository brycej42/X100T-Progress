# X100T ISO recipe contract

*FujiMod by Jake, whose schema and recipe design this follows. X100T research and development by Bryce Joles.*

2026-11-06. Emulator only. Stock facts are in `X100T_ISO_NATIVE_TRACE.md`, and results in `X100T_ISO_EMULATOR_VALIDATION.md`.

## Syntax

`iso` is an integer in Jake's schema, from −3 to 51200. Files that do not use it are unaffected.

| Value | Meaning here | Result |
|---|---|---|
| 100 | L(100) | Applied |
| 200, 250, 320, 400, 500, 640, 800, 1000, 1250, 1600, 2000, 2500, 3200, 4000, 5000, 6400 | Stock's standard values | Applied |
| 12800, 25600, 51200 | H(12800), H(25600), H(51200) | Applied |
| −1, −2, −3 | AUTO1 to AUTO3 | Applied since 2026-11-10: `X100T_AUTO_ISO_RECIPE_CONTRACT.md` |
| Anything else, including 64, 80, 125, 160, 10000, 0 and −4 | No such menu value on this body | File refused, never rounded |
| A string, a fraction, `200.0`, null, an array, an object | Wrong type | File refused |
| Repeated `iso` | | File refused |

64, 80, 160 and 10000 are valid on X70 and refused here, as `white_balance` values 12 to 14 are. `overrides.exr2` can replace an unsupported value with a supported one.

## Mapping

Number to input: the 20-entry table in `mod/x100t_fx_recipes.c`, checked against the firmware table and stock's menu by `tests/test_iso_recipe.py`. Input to table row: stock's map `0x8a1600(0x1ce, input, 3, 0)`. Row to profile code and key: stock's own `0x91530c`.

## Validation at recall

In order, with the record mode stock has now:

1. The row exists: `0x8b5304(0x1ce, input, 3, 0)`.
2. Stock's availability table allows it: `0x8a1b9c(mode, 0x1d5, row)`.
3. Stock's menu does not disable it: `0x10857a0(0x1ce, row) != 2`.

## Application order

Everything runs inside recall, after stock's profile copy has filled the slot's values.

| Step | Action | Stock routine |
|---|---|---|
| 1 | Restore any white balance shift from the last preview | Raw write |
| 2 | Write film, then flush | `0x8a9bb8`, `0x8a2c7c` |
| 3 | Bring live state up to the slot | `0x107de90` |
| 4 | Validate ISO, then save it | `0x91530c` |
| 5 | Carry ISO to the live word, so dynamic range sees it | `0x107de90` |
| 6 | Confirm: `0xca2788` must equal the input | Read |
| 7 | Validate every remaining key, with ISO live | `0x8a1b9c`, `0x10857a0` |
| 8 | Write accepted keys, then flush | `0x8a9bb8`, `0x8a2c7c` |
| 9 | Stock's own apply step follows the copy | `0x107de90` |

Why these calls and not `ui_apply_setting` `0x10810bc`: the recipe is part of a recall, and stock's recall is profile write plus apply step. `0x91530c` is the same save the menu uses. `0x10810bc` adds reconcile `0x38` and `0x90eb78` for a single live change, and calling it inside a recall would nest it inside stock's own menu handling. That nesting was not tried.

## Dynamic range

Rule measured from stock's menu routine at each ISO:

| ISO | DR100 | DR200 | DR400 |
|---|---|---|---|
| L(100), 200, 250, 320 | Yes | Disabled | Disabled |
| 400, 500, 640 | Yes | Yes | Disabled |
| 800 to 1600 | Yes | Yes | Yes |

The rule comes from stock at run time. No threshold is written in this code.

A recipe's `dynamic_range` that stock's menu disables at the recipe's ISO is **refused for that key**, as a person could not choose it in the menu. The slot's stored DR stays, and stock resolves the effective value. A recipe with `iso` and no `dynamic_range` keeps the slot's stored DR, and stock steps the effective value down, as it does for a manual ISO change. Stored DR is not overwritten in either case, and an invalid DR is never forced.

## Status

| Status | Meaning | Observable |
|---|---|---|
| Complete | Every key present applied, nothing pending | `complete` 1 |
| Partial application | Stock refused a key now, such as DR at low ISO. The rest applied | `complete` 0, `accepted` below `requested`, `RECIPE_UNAVAILABLE` counted |
| Partial recipe | The file holds keys this body does not apply: `exposure_compensation_thirds`, or `stock_choices` with entries. Auto ISO applies since 2026-11-10 | `partial` 1, `complete` 0 |
| Refused | The file is invalid | Slot behaves as stock, `RECIPE_REFUSED` counted |
| Stock fallback | No recipe, or a refused or unreadable file | Stock's slot values, ISO included |

Manual ISO alone is complete. Status is held in RAM at STATE `+0x2000`. No on-screen message exists: a refused key is visible only as the stock value.

## Recall and lifetime

| Situation | Behavior |
|---|---|
| Moving through slots | Each move copies that slot's ISO, then its recipe. Nothing carries over: ISO is in stock's slot copy |
| Cancel | Stock restores it |
| Commit | ISO stays in current settings and survives power off. The slot's stored ISO does not change |
| Slot has one ISO, recipe another | The recipe wins at recall |
| ISO changed in the menu after recall | Stock's value stands until the next recall |
| Recipe file removed or corrupt, or no card | Stock's slot ISO applies at recall. Committed settings stay as they are |
| Card restored | Read at the next boot. There is no reload while running |
| EDIT/SAVE after recall | Stock saves current settings, so the recipe's ISO enters the stock slot |

## Failure and rollback

**Superseded 2026-11-10:** recall is now all or nothing. A refused DR, ISO, preset or white balance rolls every written value back to the stock slot. See `X100T_RECIPE_TRANSACTION_AUDIT.md`. Until then, ISO applied and DR refused left ISO applied.

| Failure | Behavior |
|---|---|
| Invalid ISO | File refused at load |
| ISO not offered in this mode | Key refused at recall and counted. Slot ISO stays, and DR is judged against it |
| Stock's save does not reach the live word | Key counted as failed, so the recipe is incomplete. The profile keeps the written value, with no automatic rollback. Never observed: **this branch has not been exercised** |
| Incompatible DR | Key refused, see above |
| Missing or corrupt recipe, or no card | Stock fallback |
| Consecutive recalls | Each starts again from stock's slot copy |

## Limits

- Modes other than P are unverified.
- Recipes do not mirror ISO into `0x1d4`, movie.
- Each ISO recall runs stock's apply step twice more than stock does. Camera cost and side effects are Unknown.
