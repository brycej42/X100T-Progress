# X100T M56: native FILM BORDERS

*FILM BORDERS, its styles, proportions, wording and recipe keys are FujiMod's (Jake Teton-Landis and contributors; read from the upstream README and generated recipe schema, read only). The X100T engine (`mod/x100t_film_borders.c`), its 5×7 font and the integration are original, by Bryce Joles; no FujiMod code, font, tables or art were used.*

2026-12-02. Evidence level: full emulated boots (native keys); the engine on the host with sanitizers at full plane size. No camera. Machine-readable: `reports/m56-prov/m56.json` (41/41); host tests `tests/test_m56_borders.py`. Sheets: `reports/m56-prov/sheet-borders.png`, `sheet-combined.png`.

## Settings (FujiMod)

| Row | Choices | Default | Value | Setting | Recipe key and values |
|---|---|---|---|---|---|
| BORDERS | OFF, ON | OFF | 11 | `0x3fb` | `film_borders`: off, on |
| STYLE | 35MM NEGATIVE, 35MM SLIDE, INSTANT, THIN BLACK, 35-TO-120 | 35MM NEGATIVE | 12 | `0x3fc` | `film_borders_style`: negative, slide, instant, thin, conversion |

FujiMod's separate **NEGATIVE** row (a C-41 inversion of the whole picture) is **not implemented**.

## How it draws

**Where:**
- In the still pass, after LIGHT LEAKS: clarity → Color Chrome and grain → halation → leaks → **borders** → encode. The frame receives no grain, halation, clarity or leak.
- The plane is the full 4896×3264 at every size. The frame is drawn inside the centered window the encoder keeps (request `+0xa0`/`+0xa4`; the same `saved_window` the leaks use), so the encoder's own crop and resize carry it.

**What it changes:**
- It overlays the picture's edges and scales nothing: JPEG dimensions are unchanged and no second buffer is used.
- Only border pixels are written. Rectangles start and end on even pixels, so no chroma pair is shared with the picture, and padding is never touched.
- With BORDERS OFF nothing runs. RAW+JPEG's second encode is skipped, as for every pass, and the RAF is untouched.

**Geometry (FujiMod's proportions of the window):**
- **35MM NEGATIVE:**
  - an orange-brown rebate top and bottom of 8.5 % of the height; sides a fifth of that;
  - rounded perforations 36 % of the band tall and 52 % wide on an 88 % pitch, centered;
  - orange printing 28 % of the band in its 58–86 % zone: `> 12` at the top and `FILM NAME > 12A` at the bottom, repeated.
- **35MM SLIDE:** the same with a black rebate and white printing.
- **INSTANT:** white, 4 % of the shorter side at the top and sides, 3.5 times that at the bottom.
- **THIN BLACK:** 1.2 % of the shorter side.
- **35-TO-120:**
  - the short side taken as 35 mm;
  - black rounded holes 2.8 × 1.98 mm on a 4.75 mm pitch, 2 mm in from the edges, over the picture;
  - pale cream print blended at 125/256 between edge and holes;
  - the sides untouched.

**Film names (FujiMod's rule):** base names (ACROS for every ACROS, MONOCHROME for every filter, PRO NEG. for both PRO Neg.).

**Our choices where FujiMod is silent or differs:**
- `FUJIFILM X100T` without a known film (card films included);
- near-black holes;
- square-dot 5×7 print instead of anti-aliased glyphs;
- the frame number counts framed shots since power-on (1–36) and is **not saved** across power-off.

## Measured (final JPEGs, L 3:2; host plane exact)

| Style | Top | Bottom | Left | Right | Documented |
|---|---:|---:|---:|---:|---|
| 35MM NEGATIVE | 277 | 276 | 57 | 55 | 277, 277, 55, 55 |
| 35MM SLIDE | 277 | 276 | 57 | 55 | same |
| INSTANT | 130 | 454 | 131 | 129 | 130, 455, 130, 130 |
| THIN BLACK | 39 | 38 | 41 | 39 | 39 each |
| 35-TO-120 | — | — | 0 | 0 | sides untouched |

- **Measurement:** JPEG blocks move edges by up to 2 px. On the plane, the host tests confirm every proportion exactly, left = right, and nothing outside the window, at 3:2, 16:9 and 1:1.
- **Sizes:** all nine sizes frame in their own window (L 16:9 4896×2760, S 1:1 1664×1664, and the rest at their stock dimensions), and every style was run at L 16:9 and S 1:1.
- **Orientation:** the emulator has no orientation input. Frames follow the landscape plane; rotation metadata is not pixel rotation and was not exercised.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
