# X100T M86 — RAW CONVERSION with effects (B-28)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. Emulator and host only. Tools: `reports/m86_tools/conv_runs.py`, `conv_pixels.py`;
`tests/test_m86_raw_conversion.py`. Evidence: `reports/m86-prov/conversion/` (summary.json, pixels.json,
m68-reference.json) and the runs `m59-experimental/m60/qual80/m86-cv-*`.

## 1. What failed, and where

M85 recorded B-28 as "RAW CONVERSION with effects does not finish on the approved runner". M86 compared the two
runners, the builds and the configurations on the same card: the M68 scene RAF `m52-c-raw-l32` (ETERNA, 4896 × 3264),
converted AS SHOT to JPEG L 3:2.

| Runner | Emulator | Firmware | Result |
|---|---|---|---|
| approved (`still_effects` + `scan_run`) | approved fork, bd5b709e… | stock | stops at the conversion preview: `complete_jpeg` refuses "JPEG marker prefix is invalid" |
| experimental, build 10 | pkg10, 48d96423… | stock (stage A) and mod (default plan) | converts; JPEG written |
| experimental, build 11 | pkg11, 6692a8b0… | stock and mod | converts; JPEG written |

**The earliest divergence is in the emulator's JPEG decode model, before any mod code runs.** To show the RAF's
embedded preview, the camera reads it from file offset 148 into a buffer at +128, writes its own SOI and clears the
file's SOI. The decoder input therefore starts SOI + 20 zero bytes. The approved fork's `codec_stream` strips at most
16 leading bytes (`source.len().min(18)` window), so the marker check sees zeros and refuses. Upstream commit
b8b196406 ("Let RAW conversion's preview decode and copy scale run", 2026-11-08) strips the 20 bytes. Build 11's source
contains it, and build 10 carries the same model.

* **Failure category:** emulator model gap in the approved emulator, not firmware and not the mod. Stock firmware
  fails identically on the approved runner, so this is not a runner timeout and not a RAW CONVERSION defect.
* **Host proof:** `tests/test_m86_raw_conversion.py` (8 tests) builds the decoder input from two real RAFs
  (`m52-c-raw-l32`, `m81-raf-l32`), shows the approved strip leaves 4 zero bytes before the marker and fails the ported
  `complete_jpeg`, the upstream strip yields FFD8, and both emulator sources still contain the respective code.
* The approved emulator is not changed (§0: preserve every approved build). RAW CONVERSION is qualified on the
  experimental builds 10 and 11.

## 2. Task owners and stacks

The conversion runs on two tasks created from the same entry, 0x982104 (identified by stack fill bytes, as in M85):

| Task | Priority | Stack | Role | Stock high water | Mod, every effect | Free (mod) |
|---|---:|---:|---|---:|---:|---:|
| 27 | 9 | 3,072 B | development + the mod's still pass | 496 B | 792 B | 2,280 B |
| 29 | 6 | 3,072 B | store after OK | 452 B | 452 B | 2,620 B |

The mod's pass adds 296 B to task 27 with every effect on, and nothing with effects off (496 B). Other tasks above stock
in the same runs (3, 33, 36, 39, 43, 48, 71, 72, 73) move by at most 56 B. Stock moves by as much between build 10 and
build 11 (task 71: 224 vs 280 B, task 73: 1,480 vs 1,552 B), so those are run-to-run scheduling, not mod use. The
lowest margin of any task remains task 110 (344 B, stock-identical; X100T_M86_TASK_STACK.md).

## 3. Effects in RAW CONVERSION

Each effect was set alone (`FXSETS.BIN` on the card), the RAF converted on build 10 with the default plan, and the
JPEG decoded and compared with the OFF conversion (`pixels.json`).

| Effect | Changed pixels | Mean abs | Class | Reason |
|---|---:|---:|---|---|
| GRAIN EFFECT (STRONG LARGE) | 76.7 % | 2.31 | applied | |
| GRAIN EFFECT (WEAK SMALL / WEAK LARGE / STRONG SMALL) | 53.7 / 51.5 / 76.6 % | 0.75 / 0.72 / 2.34 | applied | |
| COLOR CHROME EFFECT (STRONG) | 24.7 % | 2.22 | applied | |
| COLOR CHROME FX BLUE (STRONG) | 40.1 % | 2.29 | applied | |
| LIGHT LEAKS | 36.5 % | 23.2 | applied | |
| EXPIRED FILM | 99.99 % | 9.27 | applied | |
| FILM BORDERS | 19.0 % | 15.1 | applied | |
| NEGATIVE | 100 % | 105.1 | applied | |
| MONOCHROMATIC COLOR (ACROS) | 85.1 % | 5.30 | applied | vs ACROS OFF |
| Every effect | 100 % | 90.9 | applied | |
| HALATION | 0 | 0 | blocked by resources | needs the working-memory lease; none is free during conversion (lease status 1, one skip) |
| CLARITY | 0 | 0 | blocked by resources | same lease (status 1, one skip) |
| VIGNETTE | 0 | 0 | blocked by resources | same lease (status 1) |
| SMOOTH SKIN | 0 | 0 | intentionally skipped | status 6 `pass_converting`: skipped by design |
| DATE STAMP | 0 | 0 | intentionally skipped | a conversion is not a capture |

The three lease-bound effects skip because `fx_memory_acquire` finds no free block of at least the minimum outside the
conversion's own buffers. The mod does not borrow conversion scratch to run them (§3 of the M86 prompt), so they stay
off until a free region is proven.

Every effect plus SMOOTH SKIN is pixel-identical to every effect alone. No effect is metadata-only. The framing build
(F-off, F-every) is pixel-identical to the default, and build 11 (G-b11-off, G-b11-every) to build 10. Stock build 11
(A-b11) is pixel-identical to stock build 10.

## 4. Grain in conversion

Grain layer = luma(grain) − luma(OFF), on the conversion:

| Setting | Std | Lag-1 rows / columns |
|---|---:|---:|
| STRONG LARGE | 3.22 | 0.585 / 0.589 |
| STRONG SMALL | 3.25 | 0.40 / 0.39 |
| WEAK LARGE | 1.10 | 0.48 |
| WEAK SMALL | 1.13 | 0.31 / 0.29 |
| ACROS STRONG LARGE | 3.23 | |
| ACROS STRONG SMALL | 3.26 | 0.40 / 0.39 |

Strength sets the amplitude and size sets the correlation, in color and in ACROS.

## 5. M68 reference behavior

Every M86 conversion that has an M68 counterpart (OFF, COLOR CHROME STRONG, FX BLUE STRONG, NEGATIVE, grain, ACROS,
MONOCHROMATIC COLOR) is **pixel-identical** to M68's (`m68-reference.json`, all `pixels_equal: true`). The files differ
only in metadata written at conversion time. RAF files on the card are read only; the stock RAF format is unchanged.

## 6. Films in conversion

FILM SIMULATION chosen in the conversion menu, one run per film (`m86-cv-film-NN`), Exif FilmMode read back:

| Row | Film | Tag in the new JPEG | Converted |
|---:|---|---|---|
| 0 | PROVIA | 0x0000 | yes |
| 1 | Velvia | 0x0200 | yes |
| 2 | ASTIA | 0x0120 | yes |
| 3 | CLASSIC CHROME | 0x0600 | yes |
| 4 | PRO Neg. Hi | 0x0501 | yes |
| 5 | PRO Neg. Std | 0x0500 | yes |
| 6 | MONOCHROME | mono 0x300 | yes |
| 7 | MONOCHROME+Ye | mono 0x302 | yes |
| 8 | MONOCHROME+R | mono 0x301 | yes |
| 9 | MONOCHROME+G | mono 0x303 | yes |
| 10 | SEPIA | mono 0x310 | yes |
| 11 | ETERNA | 0xf100 | yes |
| 12 | CLASSIC Neg. | 0xf101 | yes |
| 13 | ETERNA BLEACH BYPASS | 0xf102 | yes |
| 14 | NOSTALGIC Neg. | 0xf103 | yes |
| 15 | REALA ACE | 0xf104 | yes |
| 16 | ACROS | 0xf106 | yes |
| 17 | ACROS+Ye | 0xf107 | yes |
| 18 | ACROS+R | 0xf108 | yes |
| 19 | ACROS+G | 0xf109 | yes |

**All 20 films convert, and all 20 pictures differ from one another.** Stock marks its black-and-white films in the saturation tag
(0x1003), shown as "mono"; the others use FilmMode (0x1401).

## 7. The new default image

The runs above used M85's default image. Three were repeated on M86's proposed default and build 12:

| Conversion | Pixels that differ from the same run on M85's image |
|---|---:|
| No effects | 0 |
| Every effect | 0 |
| CLASSIC Neg. | 0 |

`reports/m86-prov/conversion/new-default.json`.

## 8. Answers

| # | Question | Class |
|---|---|---|
| 12 | Is B-28 resolved? | DEVELOPMENT-ONLY (builds 10 to 12; cause found, conversion qualified on builds 10, 11 and 12) |
| 13 | Why did the runner fail? | VERIFIED (host test; approved emulator strips 16 of 20 preview prefix bytes) |
| 15 | Which tasks run RAW CONVERSION? | DEVELOPMENT-ONLY (builds 10 to 12; tasks 27 and 29, entry 0x982104) |
| 16 | Which effects work in conversion? | DEVELOPMENT-ONLY (builds 10 to 12) |
| 17 | Which effects are unavailable? | DEVELOPMENT-ONLY (builds 10 to 12; HALATION, CLARITY, VIGNETTE, SMOOTH SKIN, DATE STAMP, each with its reason) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
