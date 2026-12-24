# X100T M83 — Film calibration (Track J)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17. Classification: **DEFERRED (stage map only)**. No film row was changed. All 20 films are kept as
shipped. The X-E2S Cr/Cb correction (a private upstream change) is **not applied**, either to every body or to the X100T.

## 1. Stage map (where a film's color is set)

| Stage | Where | What it holds | Source of the X100T numbers |
|---|---|---|---|
| Stock films (PROVIA … CLASSIC CHROME and the B&W set) | stock firmware tables | color matrix, 2×2 chroma matrix, tone curve | stock X100T 1.11, unchanged |
| Added films (ETERNA, BLEACH BYPASS, NOSTALGIC NEG., REALA ACE and the card films) | `film_processing_mod.recipes_source()` → mod film rows | `matrix` (q10), `chroma` (2×2, q10, builder order), tone `segments` and `points` | M52 relative-to-PROVIA transfer (`src/x100t_dev/film_transfer.py`): film × inverse(X100VI PROVIA) × X100T PROVIA |
| Card films | card JSON → the same rows | same fields | the recipe's own numbers, checked by M50's parser |
| Still engine | stock pipeline after the film rows | white balance, gradation, sharpness, NR | stock (B-02: spatial filtering not modeled) |

## 2. Upstream a private upstream change (Chris Rudmin, 1a7dee77)

* Applies one measured chroma correction (Cr 0.88, Cb 0.84) to every X-Trans II and EXR II body, keyed by sensor and
  processor. The measurement is an emulator live recipe on another body.
* **Not applied here**, for three reasons:
  * Existing film calibration tables are never replaced automatically (an M83 rule).
  * The X100T's added rows are already relative to the X100T's own PROVIA, so a second body-level chroma scale would
    apply the sensor difference twice.
  * Neither the upstream number nor ours has a camera reference for the X100T; the emulator's sensor colors are not
    colorimetric (B-06).
* M78's comparison with itsties' a private upstream change rows still holds: same family, numbers differ by up to 130/1024 in the matrix.
  There is no winner without a camera capture (X100T_M78_FILM_CALIBRATION.md).

## 3. Path

A camera capture of one scene with PROVIA and each film is still the calibration path. That is physical work:
NO-GO in M83.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
