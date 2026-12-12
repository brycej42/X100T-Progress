# X100T M78 — VIGNETTE (Track F, §28-§29; a private upstream change)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only. **Development integration:** the engine is in the mod and settable through the settings file. It has **no menu row** (§44), and the default menu is unchanged.

## 1. Result

**EMULATOR PARTIAL.**

* WEAK, MEDIUM and STRONG darken the corners monotonically: 0.30, 0.60 and 0.86 EV on mid gray.
* No visible banding.
* OFF is byte-identical to the M77 plan.
* An out-of-range value is refused and develops as OFF.

## 2. Source (§45)

The engine is Taylor Chapman's `lib/tone-effects` with the VIGNETTE port and ring dither of tomasrotger's draft a private upstream change (head `4a9cc2f66fc6`):

* commits `8b62b04f`, `d109d8af` and `4a9cc2f6`;
* base `<private rev>`.

It is copied **unchanged** to `adapted/upstream-m78/tone-effects` (`SHA256SUMS` there):

| File | sha256 |
|---|---|
| `tone_fx.c` | `31eab7a2…` (git blob `b80b7618`) |
| `tone_run.S` | `e051684d…` |
| `include/x70_tone_fx.h` | `0d8fdf09…` |

* **Permission:** local use, owner-authorized repository access. the private upstream repository carries no license, so redistribution is not established.
* **Not ours:** this is a direct copy of upstream engine code. Only the integration is ours.

## 3. Integration (ours)

* **Setting:** grade 0-3 (OFF, WEAK, MEDIUM, STRONG).
  * Stored as value 22 of the current set in `FXSETS`, past `FX_EFFECT_COUNT` 22. Earlier builds leave it unread.
  * Loaded into `x100t_fx_values[22]` (`mod/x100t_fx_settings.c`). A value ≥ 4 loads as 0.
  * It is global: recipes and C1-C7 do not carry it, as upstream keeps it global in section "tone-effects". FX_LIMITS is unchanged at 22 entries.
* **Pass:** `vignette()` in `mod/x100t_still_effects.c`.
  * About 11.5 KB of tables come from the pass lease (`fx_memory_take`), followed by `x70_tone_prepare`, `x70_tone_rows` and a rewind.
  * Order: chrome → vignette → grain.
  * Report words `x100t_fx_vignette[4]`: status (0 applied, 1 off, 2 no lease, 3 layout refused, 4 tables refused), grade, window, passes.
* **Build:** `src/x100t_dev/still_effects.py` compiles `tone_fx.c` at -Os (`UPSTREAM_SIZE`) and `tone_run.S`.
* **Code:** `plan-vig` 311,444 B (+3,504 B on `plan-name2`). The final `plan-m78` is 311,572 B, leaving 16,108 B of the 327,680 B budget. Spill stays disabled, and there is no new full-resolution buffer.

## 4. Measurements (`reports/m78_tools/vignette_measure.py`, record `m59-experimental/m78/vignette-measure.json`)

**Method:**

* 32 radial bands are averaged.
* Falloff is in linear light (sRGB decode): center minus corner, in EV, relative to the same scene with VIGNETTE OFF.
* Banding is the largest residual step after a quadratic fit in r², reported relative to OFF.

**Scenes:** `m78-gray128` (`b383fa96…`) and `m78-gray192` (`1bcf24f8…`), in `reports/m78-prov/scenes/`.

| Run | Grade | Frame | Corner falloff vs OFF | Nominal (a private upstream change) | Banding vs OFF (codes) | JPEG bytes |
|---|---|---|---|---|---|---|
| m78-v2-off-128 | OFF | 4896×3264 | — | — | — | 1,067,065 |
| m78-v2-weak-128 | WEAK | 4896×3264 | 0.300 EV | 0.333 | 0.012 | 2,872,730 |
| m78-v2-medium-128 | MEDIUM | 4896×3264 | 0.596 EV | 0.667 | 0.036 | 2,880,634 |
| m78-v2-strong-128 | STRONG | 4896×3264 | 0.864 EV | 1.0 | 0.094 | 2,867,822 |
| m78-v2-strong-192 | STRONG | 4896×3264 | 0.901 EV | 1.0 | −0.001 | 2,656,572 |
| m78-v2-strong-6524 | STRONG, L 65:24 | 4896×1808 | 0.872 EV | 1.0 | 0.027 | 1,592,225 |

**Checks:**

* `m78-v-off` and `m78-v-base` (`plan-name2`) are byte-identical (603,210 B).
* `m78-v-bad` (value 7) equals OFF.
* On the final plan, `m78-v3-off-128` and `m78-v3-strong-128` are byte-identical to the `plan-vig` runs (`aaf8a5e8…`, `fd5fdaa1…`).

**The shortfall (about 10% under nominal)** is consistent with two things:

* the corner sample window (the outer radial band, not the extreme corner pixel);
* the stock tone curve between the pass and the JPEG, which is not a pure sRGB gamma.

The falloff is measured after development, while a private upstream change's nominal values are at the pass. This was not separated further.

**Invalid scene:** the earlier `m70-flat` runs (`m78-v-*`) develop to luma ~6, which is too dark to measure. They are kept only for the byte-equality checks.

## 5. Risks and limits

* **JPEG size:** ring dither raises flat-scene JPEG size about 2.7× (1.07 MB → 2.87 MB on mid gray). The encoder accepted every frame. On ULTRAFINE L this pushes toward the 12.29 MB stock Wi-Fi transfer limit (a private upstream change; X100T_M78_PHOTOGRAPHIC_COMPATIBILITY.md).
* **Not exercised:** RAW CONVERSION with VIGNETTE, FILM SIMULATION BKT, and the burst still path.
* **No menu row:** there is no native walkthrough because no option is exposed (§44). Exposing it needs a SHOOTING MENU row and a walkthrough of all four options.
* Host tests: `tests/test_m78_vignette.py`, 8 tests at 4896×3264.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
