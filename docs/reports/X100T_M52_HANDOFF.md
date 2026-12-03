# X100T M52 handoff: film simulation accuracy and X100T calibration (2026-12-01)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- **M51 record:** `records/m51-end`, all 1,298 files verified. Identity `1bada138…ab3de4`. Every older record is preserved.
- **Regression alone** (`reports/m52-prov/baseline/`):
  - 2,653 passed, 0 failed, 0 skipped;
  - 0 input mutations of 4,033;
  - 79 handled Unicorn reports at the M51 sites, 0 fatal beyond them;
  - 0 correction activations.
- **Integrity:** firmware, emulator `bd5b709e…`, correction `1df1d8e8…`, both FujiMod trees and Jake's checkout all OK. Taylor's 27 files unchanged.
- **Jake's checkout:** `main` at `<private rev>`. The 20 modified tracked files and 0 untracked files are identical to the sealed status.

## Results

| # | Area | State | Evidence |
|---|---|---|---|
| 1 | Reference method | Film accuracy is measured only on the camera-side scene, before film processing; the bounded chart stays for effects. The M45 scene already holds gray steps, a ramp, saturated, low-saturation, skin, sky and foliage patches, deep shadow and highlights | `X100T_M52_PHOTOGRAPHIC_COMPARISONS.md` |
| 2 | Film inventory | 11 stock, 9 added in the picker, Neutral editor-only, 16 card slots; origin, tables, stages, provenance, limits and accuracy classes per film | `reports/m52-prov/film-inventory.json`, `X100T_M52_FILM_SIMULATION_ACCURACY.md` |
| 3 | Stock reference set | All 20 native films captured with identical settings and measured (neutral axis, saturation, hue, shadow, midtone, highlight, clipping, separation) | `m52.json` |
| 4 | Defect found | The four X100VI ports carried X100VI's toe and sensor correction. REALA ACE, built on X100VI's PROVIA curve, rendered step 1 at L* 4.86 against PROVIA's 1.08; ETERNA's blacks sat at L* 5.78 | same |
| 5 | Correction | ETERNA, Bleach Bypass, Nostalgic Neg. and REALA ACE carried **relative to PROVIA** (tone, matrix, chroma; `film_transfer.py`). Blacks now at L* 0.3–1.9 | same |
| 6 | Method evidence | Held out: the same transfer reproduces X100T's own ASTIA, Velvia, PRO Neg. Std, PRO Neg. Hi and Classic Chrome at mean ΔE76 2.31, against 7.58 direct (model). In the emulator, X100VI Velvia and Classic Chrome as card films land at 3.37 and 3.10 (direct 7.79 and 8.98) | `X100T_M52_CALIBRATION.md`, `transfer-method.json` |
| 7 | X100T calibration | Not available. No X100T photographs or sensor data, and the emulator uses X-E2 data. Shared EXR II stages and body-specific values documented. Nothing labeled X100T-calibrated | `X100T_M52_CALIBRATION.md` |
| 8 | Stock and unchanged films | 11 stock and 5 unchanged added films pixel-identical to M51 | `m52.json` |
| 9 | Compatibility | Card bases eterna and classic-neg identical to their films; malformed and unknown-base card films refused; recipe, manual and favorite C1 identical; effects active; ACROS stays monochrome with every effect; RAW+JPEG L 3:2 and S 1:1; nine sizes; restart | same, 58/58 checks |
| 10 | Native UI | Stock picker with names, captions and icons; current-value icon | `reports/custom-run/m52-u-picker/` |
| 11 | Memory and cost | Adapter 5,420 and mod image 299,428 bytes, unchanged; pass cost within 0.5 %; spill off | same |
| 12 | Upstream | No new X100T film or calibration commits. Upstream's X70 mapping uses the same shared-film principle (Christopher Rudmin); not copied | `X100T_M52_CALIBRATION.md` |

**Inventory:** 65 entries, classes unchanged: 8 EMULATOR VERIFIED, 7 EMULATOR PARTIAL, 3 HOST ONLY, 15 BLOCKED, 32 NOT IMPLEMENTED. The FILM SIMULATION and card film notes were updated; FILM SIMULATION stays EMULATOR PARTIAL. Photographic accuracy is kept separately in the film inventory.

**Regression:** 2,720 passed, 0 failed, 0 skipped (`reports/m52-prov/final/`); 0 input mutations of 4,161; 79 handled Unicorn reports at the baseline sites (no unexpected or fatal faults beyond them); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).

## What changed

- `src/x100t_dev/film_transfer.py` (new): the PROVIA-relative transfer.
- `src/x100t_dev/film_processing_mod.py`: `recipes_source(relative=True)` and `build(..., relative=True)`. `relative=False` reproduces the M51 adapter byte for byte (`f53c8791…`, recorded as `reports/film-processing/build-m51-reproduction`). The default build is `bb9dffbc…`.
- `tests/test_m52_films.py` (new), registered in `tests/conftest.py`.
- `reports/m52_tools/`: `runs.py`, `measure.py`, `check.py`, `transfer_method.py`, `film_inventory.py`, `sheet.py`, `inventory.py`, `write_end_record.py`.
- **Not changed:** every `mod/` source, the menus, the card format, Taylor's engines and every stock film.

### Regression corrections

- `tests/test_m12_records.py::test_default_adapter_is_the_qualified_sixteen_film_build`: the qualified sixteen-film digest `f53c8791…` is still pinned, on the M51 reproduction built by `relative=False`. The default build's new digest is pinned beside it.
- `tests/test_clang_abi_harness.py`, `eterna` fixture: reads the profile the build used (`recipes_source`) instead of the generated X100VI row. The same ABI checks run against the same build.
- Pre-change copies are in `reports/m52-prov/pre-change/`. Neither file was in an earlier record. `conftest.py`'s pre-change copy hashes to its sealed M51 value (`m51-record-check.txt`).

## Corrections and incidents

131. **Neutral (19) is editor-only:** a card film base, not a picker entry. The first "before" stage tried to pick it and failed. It was removed from the native set; the run is kept in `reports/custom-run/m52-b-neutral.log`.
132. **A `\n` was expanded inside a generated line** of `runs.py` (a syntax error); fixed before any run of those stages.
133. **The session restart killed two runs** (restart and picker); their empty directories are kept in `reports/m52-prov/attempts/`. Both were rerun.
134. **`BACK` is not a body key:** the first picker run failed after its frames were recorded. Kept in attempts and rerun with `custom_run.BACK`.
135. **Restart through the shot-then-save path came back as ASTIA**, for ETERNA and for the stock Velvia control alike: a property of that harness save path, not of the film change. The established save path (no shot, halted, as M43–M48) keeps both films. Not investigated further.
136. **The first size and preview checks compared crops with the full frame.** 1:1 and 16:9 frames are crops, and the RAF preview is always 3:2. The checker now compares the visible patches only, and previews against the L 3:2 frame.

## Not done

- No X100T or X100VI photograph compared; no X100T calibration data; X-E2 sensor data.
- Lost stages: extra-color selectors, channel curves, REALA selective color, ACROS grain structure.
- Sepia tint not emulated.
- Other ISO, DR400 and in-camera RAW conversion not measured for films.
- Unchanged blockers: Grain TEXTURE, smooth skin, extended NR, extended tone, native recipe EXIF, native naming and editing, F14, uncached bit, burst, movie, Wi-Fi, the spill region.

## Next: M53 (not started)

1. A native recipe view and edit page (28 KB headroom).
2. Film measurements at other ISO and DR settings, and RAW conversion with added films.
3. The shot-then-save restart path: why the film setting reads back as ASTIA.
4. The capture JPEG destination's allocator (recipe EXIF).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
