# X100T M70 — handoff: photographic controls, noise reduction, film accuracy and sensor-side validation

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Emulator and host only. No camera, no real network, no commits, no upstream or contributor contact.

## Completed native features

**None new in M70.** No mod source changed; the image is still `e9a1f9b4…2dcc9`, 306,168 bytes. M70 established
the evidence that the deferred features need, and kept every existing feature intact. The final regression is equal to M69.

| Feature | Status | Reason / evidence |
|---|---|---|
| Stock HIGHLIGHT / SHADOW TONE −2..+2 | **characterized, traced** | every value measured on sensor-side scenes; first representation is the still gain table FFF44108–130, all ten word sets recorded |
| Extended tone ±0.5, ±1.5 | not implemented | FujiMod's half-step definition is not documented in any source read; stock steps are uneven, so no step can be derived |
| Stock NOISE REDUCTION −2..+2 | **characterized, traced** | stock writes FFF44010/14 (−2 = 0, +2 = 1.69×) and clears FFF44300 bit 16 at +2; the emulator renders no NR pixels |
| LUMA NR OFF / COLOR NR LOW / SPECKLE NR ONLY / NR OFF | not implemented | contract maps onto X100T registers, but there is no pixel validation and the X100T word writer is not located |
| SMOOTH SKIN | deferred | no documented definition, no permitted source |
| GRAIN TEXTURE | deferred | no defined values; Taylor's engine is not changed |
| Film simulations (12) | **revalidated** | held-out scenes; stock pixel-identical with the mod loaded; REALA tone equals PROVIA; ACROS neutral; no table changed |
| Shutter model | **observed directly** | linear RAF means: wraps at 1/30 and 1/1000; valid range 1/60–1/500 |
| Memory | unchanged | 306,168 / 327,680; headroom 21,512 |

## Baseline (verified)

* `records/m69-end` verifies 2,980 of 2,980 from its own archive, with 0 drift: 2,509 objects, max nlink 1, none writable, no symlinks.
* Emulator `bd5b709e…`, firmware `8c84b29e…` (53,086,984 bytes), correction `1df1d8e8…`.
* The M69 regression facts were re-read from its logs (`reports/m70-prov/baseline.txt`).

## Reports

| Report | Track | Result |
|---|---|---|
| X100T_M70_SENSOR_SCENE_VALIDATION.md | — | path verified and deterministic; tone valid, color relative only, no spatial filtering, shutter 1/60–1/500 |
| X100T_M70_PHOTOGRAPHIC_TEST_SUITE.md | — | 6 original scenes (categories A–K plus a flat field), 73 runs, measurement methods |
| X100T_M70_EXTENDED_TONE.md | A | stock characterized, gain table traced; half steps not implemented |
| X100T_M70_NOISE_REDUCTION.md | B | stock pixels identical in the emulator; register contract mapped; no mode |
| X100T_M70_SMOOTH_SKIN.md | C | deferred |
| X100T_M70_GRAIN_TEXTURE.md | C | deferred |
| X100T_M70_FILM_ACCURACY.md | D | M52 claims hold on held-out scenes; no table change |
| X100T_M70_MEMORY_ACCOUNTING.md | E | unchanged |
| X100T_M70_SHUTTER_MODEL.md | F | long-end wrap found; M69's Δ estimate not supported by linear data |

## New tools and code

* `experimental/m63_loader/run.py`: `DUMP:lo:hi` (read-only guest bytes to a file).
* `reports/m70_tools/`:
  * measurement and runs: scenes, runs, measure, isp_words, shutter, trace, armdis;
  * close-out: inventory (+ updates), integration_ledger, copy_experimental, post_regression, write_end_record (snapshot).

## Failed attempts (kept)

* The full-DRAM dump diff (inconclusive: menu and heap churn).
* ISO 3200 NR runs at 1/125 (overexposed).
* 1/500 HIGHLIGHT runs (no highlight signal).
* The first PEEK parser.
* `dis.py` (shadowed the stdlib module).

All are recorded in TEST_RESULTS.md.

## Inventory and ledger

* **Inventory:** 65 entries, counts unchanged (14 / 8 / 3 / 15 / 25). Five entries gained M70 limitations: FILM SIMULATION, TONE CURVE, Extended tone, NOISE REDUCTION modes, GRAIN TEXTURE. The 13 candidates are unchanged.
* **Ledger:** 78 records; INV-01, INV-17, INV-18, INV-20 and INV-57 updated.

## Final regression

* 3,380 passed, 0 failed, 0 skipped, 797.79 s, run alone. 0 input mutations of 29,068.
* 79 handled faults, identical to M69 per test.
* Jake's checkout status identical to `records/m69-end`; adapted engines unchanged.

## Historical limitation (carried)

Seals m19-end to m68-end were hash-only. 952 entries drifted; 389 were recovered and verified; **563 remain unrecovered
and are not verified** (X100T_M69_HISTORICAL_INTEGRITY.md).

## Recommendation B (preserved)

Continue in the emulators; no camera. The experimental emulator stays opt-in; the approved emulator remains the
regression basis.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
