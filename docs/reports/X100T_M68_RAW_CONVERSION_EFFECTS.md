# X100T M68 — each mod effect in RAW CONVERSION, with the corrected harness and a spatial scene

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track A of M68. Experimental emulator only (build 4, `experimental/m63_loader/run.py`, mod replayed from
`reports/m67-prov/plan-final`, byte-identical to M68's default build, X100T_M68_MEMORY_ACCOUNTING.md); no camera.
Tools: `reports/m68_tools/conv_runs.py` (steps, check), `scene_measure.py`, `shot_vs_conv.py`. Runs:
`m59-experimental/m60/qual68c/`. Checks: `reports/m68-prov/checks/conv-runs.json`, `scene.json`,
`shot-vs-conv.json`.

## What changed since M67

* **Completion.** OK (STORE) is pressed after the pass is seen to finish (`WAITW` on RUNS), and the card is read once
  the JPEG is on it (`UNTILJPG`), before stock AUTO POWER OFF (X100T_M68_RAW_CONVERSION_COMPLETION.md).
* **A scene with color and detail.** Experimental build 4 feeds EXR II sensors a 1 × 1 scene
  (`emulator-boot/src/exr2.rs`), so `--picture` never reaches an X100T still: the runner's red, split and film-scene
  pictures all gave the same flat field (mean 233.3/235.1/234.1, std 4.6; `qual68e/m68-e-pic-*`). The scene was not
  changed inside the engine. Instead, the RAF of the approved emulator's run `reports/custom-run/m52-c-raw-l32`
  (test_chart.film_scene at 0.67 entering at that emulator's sensor: gray steps, ramp, 18 patches, gratings, discs)
  was placed unmodified on the card as `DSCF0001.RAF`, with its JPEG, and converted. That RAF was shot on **ETERNA**
  (its `run.json` readback, film 14), so AS SHOT develops ETERNA (code 0x10e, developed film 14).
* **A pick error found and corrected.** The scene's FILM SIMULATION picker opens on ETERNA's row, not PROVIA's. The
  first ACROS and MONOCHROMATIC COLOR scene runs counted rows from PROVIA and landed on film 12 (code 7), where
  MONOCHROMATIC COLOR has nothing to tone. They are kept as `m68-r-acros-pick1` and `m68-r-mono-pick1`. The rerun counts
  from the opening row (`conv_runs.scene_pick`) and commits ACROS (code 0x114, film 20).

## Checks of every conversion

36 runs (own shot `m68-c-*` 13, shot comparisons `m68-s-*` 8, scene `m68-r-*` 15): no error; RUNS reached its next
value; the converted JPEG written and stable; one conversion marked, one pass, none skipped (x100t_fx_raw words 22/23);
4896 × 3264; no save after a supply off. The source RAF's CFA data (header offsets 100/104) is byte-identical in all 14
own-shot runs (`dcbdc46e…`): the camera never rewrites a RAF.

## Effect by effect

Own shot = the camera's FINE+RAW PROVIA of the emulator's flat field, converted to ETERNA (MONOCHROMATIC COLOR:
ACROS). Scene = the film_scene RAF converted AS SHOT (ETERNA) or to ACROS. Δ against the plain conversion.

| effect | own shot: written / Δ | shot vs conversion | scene: Δ | outcome |
|---|---|---|---|---|
| GRAIN EFFECT (STRONG LARGE) | yes; mean \|Δ\| 1.25, 19 % changed | — | 39.5 % changed; luma std +2.0 to +4.4 on every patch, patch L* within 0.06 | **applied** |
| LIGHT LEAKS (2) | yes; mean \|Δ\| 0.19, 3 % changed | — | not run | **applied** |
| LIGHT LEAKS EXPIRED | **yes** (727,627 B); mean \|Δ\| 6.9, all pixels | — | not run | **applied** (M67 "not written" withdrawn) |
| FILM BORDERS | yes; mean \|Δ\| 35.5 | equal inside the frame; the edge print differs by the frame number (1 shot, 2 conversion) and its sprocket layout | not run | **applied** |
| DATE STAMP | yes; pixel-equal to plain | — | — | **not applied, as designed** (no capture date in a conversion) |
| NEGATIVE | **yes** (630,189 B) | max \|Δ\| 2, mean 0.0008: applied **once** | every pixel; tone order inverted (neutral 20 → RGB 179/132/90, neutral 80 → 70/49/30), orange mask, red → green-cyan, blue → yellow-orange | **applied** (M67 "not written" withdrawn) |
| MONOCHROMATIC COLOR WC +5 MG −3 (ACROS) | **yes** (737,345 B) | max \|Δ\| 6 on 0.02 % of pixels, mean 0.005 | against plain ACROS: 84 % changed; neutrals C* 0 → 3.9–6.7, hue ≈ 20° (warm, toward magenta), ACROS itself neutral (C* ≤ 0.01) | **applied** (M67 "not written" withdrawn) |
| combined | **yes** (2,896,927 B); HALATION and CLARITY skipped (lease skips 2) | — | — | **partial**: every effect but HALATION and CLARITY |
| COLOR CHROME EFFECT | yes; flat field: 0 pairs | equal | WEAK 15.8 %, STRONG 17.0 % changed; 5,212,814 chrome pairs. STRONG: red L* −9.8, magenta −9.4, green −7.6, foliage −6.6, blue −5.0; neutrals, steps and yellow unchanged | **applied** (deepens saturated colors; neutrals untouched) |
| COLOR CHROME FX BLUE | yes; flat field: 0 pairs | equal | WEAK 8.7 %, STRONG 8.9 % changed; ~3.69 M pairs. STRONG: magenta L* −16.0, green −13.3, cyan −11.1, sky −9.1, blue −5.0; red, orange, yellow, skin, foliage unchanged; neutrals ≤ 0.37 L* | **applied** (blue-side hues only) |
| HALATION (WEAK, STRONG, ULTRA) | yes; pixel-equal to plain | — | 0 pixels changed at every strength | **blocked in a conversion**: lease status 1, skips 1 (X100T_M68_CONVERSION_MEMORY.md) |
| CLARITY (+5, +3, −5) | yes; pixel-equal to plain | the shot applies it (mean \|Δ\| 0.49); the conversion does not | 0 pixels changed | **blocked in a conversion**: same lease |
| OFF | equal to plain | equal | control | — |

The scene's ACROS reference differs from the AS SHOT ETERNA conversion on 96 % of pixels, as a different film does.

## AS SHOT and live settings

AS SHOT selects the film recorded in the RAF (a card film through its slot, X100T_M68_CARD_FILM_FALLBACK.md). The mod's
effects come from the **live settings at conversion time**, not from the shot. FujiMod's X70 manual lists per-conversion
GRAIN EFFECT, CLARITY and MONOCHROME WC/MG rows. The X100T has no per-conversion effect rows, and this difference is
documented, not hidden.

## Not established

* HALATION and CLARITY in a conversion: blocked, no bypass (X100T_M68_CONVERSION_MEMORY.md).
* The scene is a RAF from the approved emulator, not a camera RAF; its colors measure the mod's math on realistic
  data, not a camera's rendering.
* NO CAMERA EXECUTION.
