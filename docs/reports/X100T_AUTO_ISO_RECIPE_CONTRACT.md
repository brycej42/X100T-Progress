# X100T Auto ISO recipe contract

*FujiMod by Jake, whose schema this follows. X100T research by Bryce Joles.*

2026-11-10. Emulator only. Stock facts: `X100T_AUTO_ISO_NATIVE_TRACE.md`. Manual ISO: `X100T_ISO_RECIPE_CONTRACT.md`.

## Syntax

| Key | Meaning | Values accepted here |
|---|---|---|
| `iso: -1`, `-2`, `-3` | Select AUTO1, AUTO2, AUTO3 | Applied, no longer `partial` |
| `auto_iso1`, `auto_iso2`, `auto_iso3` | Object with any of `base`, `maximum`, `min_shutter_denominator` | Each field optional |
| `base` | DEFAULT SENSITIVITY | 200, 250, 320, 400, 500, 640, 800, 1000, 1250, 1600, 2000, 2500, 3200, 4000, 5000, 6400 |
| `maximum` | MAX. SENSITIVITY | 400, 800, 1600, 3200, 6400 |
| `min_shutter_denominator` | MIN. SHUTTER SPEED, as 1/n | 4, 8, 15, 30, 40, 60, 80, 100, 125 |

Refused, so the file is refused: `base` 100 (in the table, not in the menu); `min_shutter_denominator` 160 to 500 (likewise); any value the schema allows that the menu does not offer; unknown or repeated fields; non-integers; a non-object preset. 100 is valid in Jake's schema and refused here, as X70-only ISO values are.

A preset object in `overrides.exr2` replaces the whole object, not field by field. Jake merges recursively; this is stricter, and documented.

## Mapping

Field input from the tables above, then code by `0x8a1600(0x1d7 | 0x1e4 | 0x1f1, input, 3, 1)`. The key comes from stock's tables at `0xabc644`, `0xabc05c` and `0xabcba0`, indexed by `override(mode) × 3 + preset`. AUTO rows: ISO table rows 28 to 30.

## Order and validation

Recall, after stock's copy:

1. Film, written raw.
2. Preset fields: each must exist in its code table, pass `0x8a1b9c(mode, table, input)`, and not be disabled by `0x10857a0(table, row)`. Written raw, then flushed.
3. Stock's apply step.
4. ISO, manual or AUTO row, through `0x91530c`, then the apply step. `0x915294(mode)` must return the requested row.
5. The rest of the recipe, as before.

Presets come before ISO, so selecting an AUTO row applies the recipe's values.

## Lifetime

Presets are **per slot**, because stock copies them with the slot. A recipe's preset values replace the slot's at recall. Recalling a slot whose recipe does not set presets brings back that slot's own presets (`a-cold-recall`). Cancel restores them through stock (`a-cancel`), and they survive power off (`a-cold`). Choosing a manual ISO afterwards keeps the presets (`a-manual`).

## Results against stock

| Case | Result |
|---|---|
| AUTO1, AUTO2, AUTO3 selected | State, panel, pixels equal (AUTO3: shot blocked on both sides at `0xfff30004`) |
| AUTO1 with base 800, maximum 3200, 1/30, against the same edit in stock's ISO AUTO CONTROL page | Codes and live words equal; panel 0; shot blocked on both |
| AUTO1 with DR400 | Equal; 0 pixels |
| AUTO2 maximum only, manual ISO kept | Only that field changes |

Not established: which ISO Auto chooses for a real scene, since metering is not emulated.
