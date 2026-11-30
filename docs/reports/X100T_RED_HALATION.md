# X100T RED halation

*Halation by Taylor Chapman (heytchap). X100T research and development by Bryce Joles.*

2026-11-05. Evidence level: emulated ARM on the stock X100T pipeline, with synthetic scenes. **RED is CineStill-inspired, not a film match.** No matched film reference exists here, and the values are chosen by eye and measurement on synthetic lights.

## What changed

Taylor's highlight mask, surround logic and spreads are untouched. `adapted/x100t/halation/` is Taylor's `<private rev>` with this patch; `adapted/taylor/halation/` stays as exported.

| Parameter | WARM | NEUTRAL | RED |
|---|---|---|---|
| Inner color (linear R, G, B) | 256, 108, 26 | none | 256, 40, 10 |
| Outer color | 256, 26, 0 | none | 256, 8, 0 |
| Core weight | 150 | 150 | 90 |
| Red weight | 150 | 150 | 200 |
| Outer radius, cells | 7 | 7 | 9 |
| Gain: Weak, Medium, Strong | 96, 160, 256 | 48, 80, 128 | 112, 192, 304 |

Controls: STRENGTH OFF, WEAK, MEDIUM, STRONG, and COLOR WARM, RED, NEUTRAL. All nine active combinations exist in the engine. WARM and NEUTRAL results are unchanged; Strong Warm keeps SHA-256 `4e6b26a6…`.

On ACROS, MONOCHROME and SEPIA, WARM falls back to NEUTRAL, because black-and-white film has no dye layers to scatter color. RED is kept as an intentional creative override and does tint the file. NEUTRAL stays black and white. An earlier build forced NEUTRAL always; see `X100T_NATIVE_SETTINGS.md` for current results.

## ARM against the reference

The oracle is Taylor's NumPy model with the two new colors. It uses ARM's tables, after `check_tables` passes.

| Case | Bytes differing from oracle |
|---|---|
| RED Weak, Medium, Strong on lamps | **0, 0, 0** |
| Eight scenes, RED Medium | **0 on all eight** |
| Grain then RED | **0** |

Instructions: 175–197 M on lamps, 119 M with no light found, 357 M on the night scene, which has the most lit area. RED costs about the same as WARM. Leases: 503,168 bytes, every one released.

## Scene measurements

Host oracle at Medium, `reports/halation/scenes-host.json`. RGB change is measured below the light.

| Scene | Measure | WARM | RED | NEUTRAL |
|---|---|---|---|---|
| Small point lights | RGB at 80 px | +20, +7, −1 | +26, +5, 0 | +4, +4, +4 |
| Small point lights | Changed area | 4.6% | 6.1% | 2.7% |
| Headlights | RGB at 80 px | +91, +32, 0 | +126, +26, 0 | +27, +27, +27 |
| Headlights | RGB at 280 px | 0 | +12, +3, 0 | 0 |
| Clipped window | Changed area | 11.3% | 15.4% | 10.4% |
| Neon | Changed area | 19.6% | 24.5% | 18.3% |
| Skin near a light | RGB at 80 px | +82, +28, 0 | +112, +23, −1 | +24, +24, +24 |
| White wall and bright surfaces | Changed area | 0 | 0 | 0 |
| Dark, no light | Changed area | 0 | 0 | 0 |
| Night, 40 lights | Changed area | 31% | 43% | 23% |

- **RED against WARM:** R to G is about 5:1 at 80 px on the small lights, against about 3:1 for WARM, and it reaches further.
- **Selectivity:** white walls and unclipped highlights stay exactly unchanged, because the mask is Taylor's.
- **Skin:** the skin patch itself, away from the light, is unchanged in all three. A skin area inside the glow would take the same red light, by design.
- **Watch:** spill is the widest of the three, and busy night scenes change 43% of the frame. It is a look to review on real photographs.

## Films and effects

All through emulated ARM, with lamps and a lease. Each ran with no failure, one lease and one release.

| With | Result |
|---|---|
| ETERNA, CLASSIC Neg., ASTIA | Red halo, film adapter loaded (the run folder named `velvia` is value 1, ASTIA) |
| ACROS, MONOCHROME | These runs used the earlier forced rule; ACROS is retested in `X100T_NATIVE_SETTINGS.md` |
| Grain | Composes exactly |
| Color Chrome, FX Blue and grain | 695 M instructions, runs once |
| RAW+JPEG | One run, one repeat |
| Bracket | One lease per frame |

Other film values were not run with RED.

## Limits

- Synthetic scenes only; no real night photographs.
- No menu or saved setting.
- Taylor's values were tuned on X70 frames, and RED's on these scenes. Nothing is calibrated for X100T.
