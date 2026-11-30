# X100T recipe transaction qualification

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-10. Emulator only. **No claim of power-loss atomicity.** Builds with a fault define are never camera builds. Design: `X100T_RECIPE_TRANSACTION_AUDIT.md`.

## Method

`mod/x100t_fx_recipes.c` has seven fault points, `FAIL_AT(1)` to `FAIL_AT(7)`. A build with `FX_FAIL_STAGE=n` jumps to the rollback at point n; a build without the define compiles them to nothing. The normal image is 268,640 bytes either way: they leave no trace in it.

| Stage | Point in `fx_recipe_apply_stock` | Written before it |
|---|---|---|
| 1 | After the film write | Film, film set |
| 2 | After the Auto ISO preset writes, before the flush | + presets |
| 3 | After the first flush | + flushed |
| 4 | After stock's apply step | + live state follows |
| 5 | After ISO is saved, applied and confirmed | + ISO |
| 6 | After the first remaining key is written | + one of DR, WB, shifts, tone |
| 7 | After every key is written, before the last flush | Everything |

Each stage is a fresh boot of its own build (`reports/fail_batch.py f9b`) recalling C1 with one full recipe: Velvia, AUTO1 with base 800, maximum 1600 and 1/30 s, DR100, Daylight with R+3 B−2, Color +1, Highlight +1. Stage 0 builds with the define and no matching point: the control. Compared by `reports/fail_compare.py f9b` against `r9-plain1`, the same slot recalled from a card with no recipes, on the final build.

## Results, `reports/custom-run/fail-f9b.json`

| Stage | Result | Readback, profile, live, presets | JPEG against plain slot | Menu reopened |
|---|---|---|---|---|
| 0 | Complete: accepted key mask `0x177` equals the requested mask, preset mask `0x7` | Differ, as expected | 31,491,274 values differ | Yes |
| 1 to 7 | Rolled back, 0 accepted | Equal | 0 | Yes |

Stage 0 shows the recipe applies naturally, so each later rollback comes from its fault point.

## First attempt

Set `f9`, with an Auto ISO maximum of 3200: stages 1 to 7 matched as above, but stage 0's shot stopped at the unmodeled register `0xfff30004` (PC `0x938064`) because the scene drove AUTO to ISO ≥ 2500. That set is kept in `reports/custom-run/fail-f9.json`; its control proves nothing and it is not counted.

## Write and flush

Stages 2 and 7 put the fault between a profile write and its flush. In both the rollback rewrites the saved values, flushes and runs stock's apply step, and the result equals the plain slot. This is fault simulation inside one running board. A power cut between write and flush is a different event: nothing here models what NAND would hold, and no claim is made.

## Limits

- Rollback memory holds 48 settings (`SAVED_MAX`). One recall writes at most 21: film 2, presets 9, ISO 1, remaining keys 9. A larger recipe vocabulary must recheck this.
- One recipe, one slot, P mode, one scene.
- The comparison covers stock's readback of recipe keys, the ISO profile, live words, presets and the JPEG. Settings outside those were not compared.
