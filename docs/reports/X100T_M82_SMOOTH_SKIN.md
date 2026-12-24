# X100T M82 — SMOOTH SKIN EFFECT as a native setting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Classification: **VERIFIED (emulator, approved emulator, native keys)** for the menu, persistence, reset,
recipes, C1, COMPARE and the RAW CONVERSION refusal. Portraits: **PARTIAL** (synthetic skin-tone plane and chart; no
real portrait input). Engine: a private upstream change (d41ebb72, Christopher Rudmin), upstream's bytes unchanged
(`adapted/upstream-m81/smooth-skin`, hashes checked by `tests/test_m81_dev_switches.py`).

## Size: 5,744 B vs "+1,400 B"

Tool: `reports/m82_tools/skin_size.py` → `reports/m82-prov/skin/size.json`.

| Part | Bytes |
|---|---|
| Engine text (`smooth_skin.c`) | 3,504 |
| Engine rodata | 392 |
| Row kernel (`smooth_skin_row.S`) | 1,296 |
| Still-pass glue (`x100t_still_effects.c`) | 516 |
| Alignment | 36 |
| **Image delta (M81 default 314,604 → skin build 320,348)** | **5,744** |

The "+1,400 B" figure is M81's change of the *default* image over M80 (313,204 → 314,604): the inactive playback, RAF
and shape code. It is not SMOOTH SKIN. The M82 native setting adds 64 B more (menu slot, recipe key, compare item):
the final default image is **320,412 B, with 7,268 B headroom** against capacity 327,680. Menu data grows by 712 B to
206,776 B, inside its established region.

## Integration (no new record)

- **Value 23** (`FX_SMOOTH_SKIN`, limit 3: OFF, WEAK, STRONG) in format 3's existing value slots. FXSETS.BIN keeps
  8 sets × 52 B and FX_FILE_VALUES 32; values_count becomes 24. Policies stay at 24–31.
- **Setting 0x413**, the next spare slot after VIGNETTE (0x412). It is 0x45C in the capacity build. The C slot table
  and `fx_menu.setting_of` agree.
- **CREATIVE EFFECTS row "SMOOTH SKIN EFFECT"**, after VIGNETTE. No earlier row moves. The page shows six rows, so it
  is alone on the second screen (run m82-k-ui).
- **Recipe key `smooth_skin`**: off, weak, strong, FujiMod's schema (a private upstream change `recipe-file.schema.json`). It occupies
  the recipe struct byte that was padding, so the struct stays 54 B.
- **COMPARE item "SMOOTH SKIN"** (COMPARE_ITEMS 22).
- **Not in any SETTING CONTROL group**: it is per set, like VIGNETTE.
- **Pass**: `skin_level()` reads `x100t_fx_values[FX_SMOOTH_SKIN]`. `-DX100T_SMOOTH_SKIN_LEVEL` remains a
  development override. One core. The 95,240 B scratch comes from the pass lease and is given back. No new buffer and no
  allocation in 0x004D0000–0x00600000.
- **RAW CONVERSION**: the pass sets status 6 and returns before any lease, and the lease condition excludes SMOOTH SKIN
  while converting. No memory contract exists for development, so it is never applied there.

## Native runs (`reports/m82_tools/skin_runs.py`, measured by `skin_measure.py` → `reports/m82-prov/skin/runs.json`)

| Run | Drive | Live / stored value 23 | Engine report (status, level, region, count) | Result |
|---|---|---|---|---|
| m82-k-ui | page, list, each level chosen | 2 / 2 | — | screens: row and OFF/WEAK/STRONG |
| m82-k-chart-off | OFF | 0 / 0 | 1, 0 (not requested) | pass 244.0 M instructions |
| m82-k-chart-weak | WEAK | 1 / 1 | 0, 1, applied, 1 | pass 664.5 M; mean luma change 0.319 |
| m82-k-chart-strong | STRONG | 2 / 2 | 0, 2, applied, 1 | pass 664.5 M; 0.518 |
| m82-k-every-strong | every effect + STRONG | 2 / 2 | applied | pass 1,541.5 M (1,120.5 M without) |
| m82-k-fine-strong / -fineraw-strong | FINE, FINE+RAW | 2 / 2 | applied | identical to chart-strong |
| m82-k-l6524-strong | L 65:24 | 2 / 2 | applied (4896×1808 region) | 4896×1808 |
| m82-k-reset | STRONG, then FILM EFFECTS RESET | 0 / 0 | 1 | cleared |
| m82-k-c1 | WEAK saved to C1, OFF, C1 selected | 1 / 1 | applied | C1 carries it |
| m82-k-c1-off | OFF saved to C1, STRONG, C1 selected | 0 / 0 | 1 | C1 carries OFF |
| m82-k-recipe | recipe `smooth_skin: strong` applied | 2 / 2 | applied | recipe sets it |
| m82-k-recipe-save | WEAK, SAVE RECIPE | 1 / 1 | applied | REC00001.JSN holds `"smooth_skin": "weak"` |
| m82-k-keep → keep-b | STRONG, power off, cold boot | 2 / 2 after boot | applied | persists |
| m82-k-compare-same | recipe applied, COMPARE | 2 | — | 0 different |
| m82-k-compare-skin | recipe (STRONG) applied, WEAK, COMPARE | 1 | — | "1 DIFFERENT / SMOOTH SKIN" (screen drive-33) |
| m82-cc-skin-strong | STRONG, RAW CONVERSION | — | 6, 2 | no lease; pixels identical to the plain conversion |

C2–C7 use the same per-set code path as C1 (value 23 is one more byte of each set); only C1 was driven.

## Photographic validation

- M81's skin-tone host plane (`reports/m81-prov/skin/plane-skin.bin`: skin fields with texture at three amplitudes,
  a hard edge, line pairs, a gradient) was run with each level chosen natively (m82-k-plane-off/-weak/-strong).
- The JPEGs are **pixel-identical** to M81's development-build runs m81-skin-off/-weak/-strong. M81's measurements
  therefore apply unchanged: texture SD reduced on skin fields; edges (step 123.1) and line pairs (170) kept; the
  engine matches upstream's model (X100T_M81_SMOOTH_SKIN.md).
- No real portrait photograph has been run: the emulator's sensor input is the chart or a host plane. Portrait quality
  stays PARTIAL.

## Scratch, stack and time

- Scratch: 95,240 B from the pass lease, unchanged from M81 and returned after the pass.
- Static stack bound of the SMOOTH SKIN stage: 732 B, including `x70_smooth_skin_apply`'s 352 B frame. The still pass
  bound stays 1,568 B, set by DATE STAMP (X100T_M82_STACK_MEASUREMENTS.md).
- Time: +420.5 M emulated instructions per L 3:2 pass (244.0 M → 664.5 M), single core.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
