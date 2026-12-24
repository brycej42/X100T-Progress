# X100T M87 — VIGNETTE in RAW CONVERSION; what still does not fit

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. **VIGNETTE now applies in RAW CONVERSION** and is in the proposed default (`X100T_RAW_VIGNETTE=0` leaves it out). CLARITY and HALATION still cannot.
Tested on experimental build 12, whose JPEG decoder has the upstream correction; the approved emulator cannot open the RAF preview (B-28).

## 1. Effects in a conversion

| Effect | In a conversion | Reason |
|---|---|---|
| Film, GRAIN, COLOR CHROME, FX BLUE, light leaks, expired film, FILM BORDERS, NEGATIVE, MONOCHROMATIC COLOR | Yes (M66–M68) | Work row by row |
| **VIGNETTE** | **Yes, new** | Its 11,528 bytes of tables already sit in the image |
| CLARITY | No | Needs 377,088 bytes at once |
| HALATION | No | Needs 503,168 bytes at once |
| SMOOTH SKIN | No | Needs 95,264 bytes; left out by design since M82 |
| DATE STAMP | No | The photo already has its own date |

During a photo stock lends the mod 2,466,592 bytes. **During a conversion it lends nothing**, and no buffer is known to be free for the whole job. The mod therefore skips
these effects rather than guess at an address or lower their quality.

## 2. VIGNETTE measured

One RAF converted twice, with and without the effect. Brightness kept, from the center ring to the corner ring:

| | Center | Half way | Corner |
|---|---:|---:|---:|
| WEAK | 0.993 | 0.954 | 0.908 |
| MEDIUM | 0.985 | 0.907 | 0.824 |
| STRONG | 0.976 | 0.860 | 0.746 |
| STRONG with COLOR CHROME | 0.976 | 0.860 | 0.746 |
| STRONG on ACROS | 0.976 | 0.860 | 0.748 |

The three grades are in order, darken steadily outward, and act the same on a color film, on COLOR CHROME and on black and white. With NEGATIVE the vignette is inverted with the
picture, as in a photo.

## 3. What stayed the same

* VIGNETTE OFF: the converted file equals M86's, pixel for pixel. So does COLOR CHROME alone.
* M86's image with VIGNETTE STRONG equals OFF, which shows the effect really was missing there.
* A photo taken right after a conversion equals one taken without it, pixel for pixel.

M68's COLOR CHROME reference, the ten-record RAF format, and stock's rule for the aspect ratio of a converted file are untouched.

| # | Question | Class |
|---|---|---|
| 55 | RAF preview corrected in the approved emulator? | HOST-ONLY (a corrected copy passes; the approved emulator is unchanged) |
| 56 | RAW CONVERSION on a corrected reference? | DEVELOPMENT-ONLY (experimental build 12) |
| 57 | VIGNETTE, CLARITY, HALATION added? | DEVELOPMENT-ONLY (VIGNETTE works; CLARITY and HALATION do not) |
| 58 | Effects still unavailable? | BLOCKED (CLARITY, HALATION and SMOOTH SKIN: no working memory; DATE STAMP: by design) |
| 59 | COLOR CHROME preserved? | DEVELOPMENT-ONLY (identical to M86, which equals M68) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
