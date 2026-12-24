# X100T M79 — native VIGNETTE (Track B)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Emulator only (approved emulator, approved runner, `--native`). **Classification: verified in the emulator; camera not exercised (B-01).**

## 1. Result

VIGNETTE is now a native effect setting with four grades: **OFF, WEAK, MEDIUM, STRONG**. It is the last row of **CREATIVE EFFECTS** and stock draws the row and its list in stock's font.

Every grade is chosen through native keys. The chosen grade:

* reaches the still pass;
* is saved with the settings file;
* is carried by C1-C7 and by recipes;
* survives a cold boot;
* returns to OFF on FILM EFFECTS RESET.

The engine is the M78 copy of Taylor Chapman's lib/tone-effects with a private upstream change's VIGNETTE (`adapted/upstream-m78/tone-effects`). It is unchanged: its SHA256SUMS verify in the post-regression check.

The dither is included. `tone_fx.c` and `tone_run.S` equal the private upstream repository `ddfb2252` (the dithered version) byte for byte, apart from line endings.

## 2. What changed (M78 → M79)

| Area | M78 | M79 |
|---|---|---|
| Value | global byte `FX_VIGNETTE_VALUE 22u`, loaded apart from the effect loop | effect value `FX_VIGNETTE` (22) in `enum fx_setting`; `FX_EFFECT_COUNT` 23; limit 4 in `FX_LIMITS` |
| Storage | settings file value 22 of the current set | the same byte. An M78 file's grade loads unchanged, and every set (C1-C7) now carries one. `values_count` is written as 23 |
| Menu | none | `fx_menu.VIGNETTE_ROW = (22, 'VIGNETTE', ('OFF', 'WEAK', 'MEDIUM', 'STRONG'))`, the last row of CREATIVE EFFECTS, setting `0x412` (the first spare slot; `0x45d` in the diagnostic-capacity build) |
| Recipes | not carried | FujiMod's key `tone_effects` (details below); `struct fx_recipe` 52 → 54 B (`still_effects.RECIPE_BYTES = 54`); COMPARE WITH CURRENT item 21 "VIGNETTE" |
| Still pass | chrome → vignette → grain | unchanged order. The pass reads `values[FX_VIGNETTE]` |

**The `tone_effects` recipe key:**

* `""` is OFF.
* `"vignette weak"`, `"vignette medium"` and `"vignette strong"` set the matching grade. These are the texts upstream's `tone_text.c` writes when VIGNETTE is the only tone effect.
* Any other text (for example `"vignette weak, rolloff strong"`) names a tone effect this body cannot apply. That key is skipped, the recipe loads and is marked partial (`RECIPE_SKIPPED_KEYS`).
* A non-string value, or a string longer than 96 characters, refuses the recipe.
* The serializer always writes `tone_effects`.

**Why CREATIVE EFFECTS:** FILM EFFECTS is pinned at seven rows (`tests/test_m48_*`). Upstream lists VIGNETTE on its FILM EFFECTS page, but the X100T page has no eighth row.

**Persistence:** upstream keeps VIGNETTE global, outside custom settings. M79 follows this body's model instead: every effect is a per-set value, so C1-C7 carry it. This differs from upstream.

## 3. Native verification (approved runner)

| Check | Run(s) | Evidence | Result |
|---|---|---|---|
| Menu row and list | `m79-v-ui` | screenshots; peek: live value 22 = 3, file `values_count` 0x17 | VIGNETTE OFF listed last; OFF/WEAK/MEDIUM/STRONG listed; STRONG shown after choosing |
| Each grade reaches the pass | `m79-v-chart-{off,weak,medium,strong}` | pass report: status 0, grade = chosen, window 4896×3264, 1 pass (OFF: status 1, skipped) | verified |
| OFF equivalence | `m79-v-chart-off` vs `m50-exif-*`, `m49-exif-*` (stock-pipeline chart, no effect) | `cmp`: 6 bytes differ, all Exif date/time | pixel-identical to the pre-VIGNETTE output |
| Attenuation and gradient | `m79-v-{flat128,flat200,low40,gradient}-{weak,medium,strong}` against their `-off` twins | `reports/m79-prov/vignette/measure.json` | table below |
| Symmetry | same | four 64×64 corners | spread ≤ 0.002 EV on flat planes |
| Banding | same | largest step between 64 radial bands minus its 5-band mean | ≤ 0.008 EV on flat planes |
| Color | same | mean Cb/Cr change in two corners | 0.0 / 0.0 on gray planes |
| Odd sizes / aspects | `m79-v-l6524-*` (4896×1808), `m79-v-l43-*` (4352×3264), `m79-v-l54-*` (4080×3264) | pass window equals the saved image size; outer-ring falloff 0.69 / 0.76 / 0.76 EV at STRONG | verified |
| With every other effect | `m79-v-every-{off,strong}`: GRAIN STRONG LARGE, HALATION STRONG WARM MEDIUM, COLOR CHROME and FX BLUE STRONG, CLARITY +3, set by keys | pass report and JPEG | applied, in the order Chrome → VIGNETTE → GRAIN; outer-ring falloff 1.20 EV. Grain added after the vignette changes the base, so this is not an isolated VIGNETTE figure |
| NORMAL / FINE / FINE+RAW | `m79-v-{normal,fine,fineraw}-{off,strong}` | same 0.749 EV outer ring at STRONG in all three | verified |
| ULTRAFINE | — | — | **unexercised** in M79 |
| JPEG+RAW | `m79-v-fineraw-*` | JPEG graded, RAF stock | verified (JPEG) |
| Reset | `m79-v-reset` (STRONG, then FILM EFFECTS RESET) | live 0, file 0 | verified |
| C1 save and recall | `m79-v-c1` (MEDIUM → save C1 → OFF → select C1); `m79-v-c1-off` (the reverse) | live 2 / 0; set 0 of the file 2 / 0 | verified |
| Recipe recall | `m79-v-recipe` (card recipe A_VIG `"vignette medium"`) | live 2; pass grade 2 | verified |
| Recipe save | `m79-v-recipe-save` (WEAK, SAVE RECIPE) | the card's `REC00001.JSN` carries `"tone_effects": "vignette weak"` | verified |
| Cold boot | `m79-v-keep` (MEDIUM, card saved) → `m79-v-keep-b` (boot from that card) | live 2 after boot; pass grade 2 | verified |
| Skipped tone text | host test (`tests/test_m79_vignette_native.py`) | loaded, VIGNETTE OFF, partial 1 | host-only |

**Measured falloff.** Values are log2 of the linear ratio of the graded frame to its OFF twin. The JPEG luma is decoded through sRGB; the center is the middle 128×128 pixels. "Outer ring" is r ≥ 0.9 of the half-diagonal.

| Plane | Grade | Center EV | Corner EV (mean of 4) | Outer-ring EV | M78 reference (corner, engine plane) |
|---|---|---|---|---|---|
| flat 128 | WEAK | 0.000 | −0.318 | −0.286 | −0.30 |
| flat 128 | MEDIUM | 0.000 | −0.633 | −0.578 | −0.60 |
| flat 128 | STRONG | 0.000 | −0.936 | −0.859 | −0.86 |
| flat 200 | STRONG | 0.000 | −0.973 | −0.890 | — |
| low 40 | STRONG | 0.000 | −0.753 | −0.696 | — |
| gradient | STRONG | 0.000 | −0.823 … −0.976 (scene) | −0.843 | — |

The ordering is strictly monotone in every scene. The JPEG figures differ from M78's engine-plane references because the JPEG's tone mapping sits between plane and file. On the flat 128 plane they differ by +0.02, +0.03 and +0.08 EV. Low and bright planes bracket the reference.

## 4. Tests

* Added: `tests/test_m79_vignette_native.py` (15 tests). Covers the four `tone_effects` texts, five skipped texts, five refused values, and the menu row and slot.
* Corrected (each marked **M79 correction** with its reason):
  * `test_m78_vignette.py`: `test_mod_integration_is_global_and_menu_free` becomes `test_mod_integration_is_a_native_effect_value`, which asserts the new design;
  * `test_m57_settings.py`: limits gain 4; the "unknown later value" moves from 22 to 23; `0x412` is `FX_VIGNETTE`;
  * `test_m47_effects.py`, `test_m48_settings.py`, `test_m55_leaks.py`, `test_m56_borders.py`, `test_m58_negative.py`, `test_m64_mono_color.py`, `test_m64_recipe_update.py`, `test_m65_native_menu.py`, `test_m66_setting_control.py`: the 23rd limit and value, the `0x412` slot, and VIGNETTE's row after SETTING CONTROL;
  * `test_m38_gates.py`: an `M79_RECIPE_HUNKS` list that reverses exactly the seven M79 hunks of `x100t_fx_recipes.c` before the M77 chain.
* No assertion was weakened. Each correction asserts the same property against the new layout.

## 5. Walkthrough status

Every option (OFF, WEAK, MEDIUM, STRONG) was selected, applied and checked through native input in the emulator (§3).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
