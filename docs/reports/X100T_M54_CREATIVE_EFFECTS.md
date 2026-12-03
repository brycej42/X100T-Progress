# X100T M54: creative effects

*FujiMod defines LIGHT LEAKS, FILM BORDERS and DATE STAMP (Jake Teton-Landis and contributors; definitions read from upstream READMEs, read only). The X100T implementation is original, by Bryce Joles; no FujiMod code, tables or assets were used.*

2026-12-02. Evidence level: full emulated boots, and the engine compiled on the host with sanitizers. No camera. Machine-readable: `reports/m54-prov/m54.json`; host tests `tests/test_m54_leaks.py`.

## Definitions (FujiMod, upstream `origin/main`, read only; `light-leaks` README last changed `<private rev>`)

| Feature | Settings (FujiMod) | Defaults | Stage | M54 |
|---|---|---|---|---|
| LIGHT LEAKS (EXPIRED is part of it, not separate) | LEAKS OFF, SUBTLE, STRONG; COLOR WARM, RED, RAINBOW; EXPIRED OFF, ON | OFF, WARM, OFF | after halation, before borders and date stamp; RAF unchanged | **engine implemented, emulator-verified through a test control; no native menu yet** |
| FILM BORDERS | BORDERS OFF, ON; STYLE 35MM NEGATIVE, 35MM SLIDE, INSTANT, THIN BLACK, 35-TO-120; NEGATIVE OFF, ON (own row) | OFF, 35MM NEGATIVE, OFF | after leaks | not started |
| DATE STAMP | STAMP OFF, ON; STYLE ORANGE LED, WHITE, YELLOW; FORMAT 'YY MM DD, DD MM 'YY, MM DD 'YY, TIME; CORNER BOTTOM RIGHT, BOTTOM LEFT | OFF, ORANGE LED, 'YY MM DD, BOTTOM RIGHT | last | not started |

**FujiMod recipe file keys:** `light_leaks`, `light_leaks_color`, `light_leaks_expired`, `date_stamp*`.

## LIGHT LEAKS engine (`mod/x100t_light_leaks.c`, original)

**Behavior, from FujiMod's description:**
- **Plan per shot:** from the pass seed. About one shot in six has no leak; SUBTLE draws 1–2 leaks, STRONG 1–3.
- **Each leak:** enters at an edge or corner of the window the encoder keeps. Its glow is `smoothstep(1 − d²)` times its strength (SUBTLE peak 90–140, STRONG 150–240 of 255), colored core to fringe:
  - WARM: yellow, orange, red;
  - RED: orange-red to crimson;
  - RAINBOW: magenta, violet, sometimes cyan.
- **Screened in YCbCr:** `Y += L(255 − Y)/255`, with chroma moved toward the light's by the same amount. A coordinate-hash dither avoids banding.
- **EXPIRED:** one random cast per shot (at most ±8 Cb and Cr), blacks lifted 3–14 codes, contrast 232–252/256, saturation 80–94 %, through three 256-entry maps applied before the light.
- **Monochrome films** (5, 7–10, 20–23) get the light and EXPIRED's tone without color. This is **our choice**: a black-and-white emulsion records brightness only, and FujiMod's text does not say. Card films based on monochrome are not detected.

**Where it runs:**
- In the still pass after halation, on the developed plane.
- The plane is always 4896×3264; the encoder keeps a centered window with the output's aspect. The request's output width and height are `+0xa0`/`+0xa4`, established by run `m54-p-*`. Leaks are placed at that window's edges.
- RAW+JPEG's second encode is skipped, as for every pass. The RAF is untouched.

**State:** static tables of 6,912 bytes (glow tables 3 × 512 words, maps 768 bytes). No plane copy is made and no lease is taken.

**Control:** in M54 the setting is a word in the pass's state (`x100t_fx` word 120), written by the test key `LEAKS<n>`. **It is not a camera setting yet.**

## Why there is no native control yet

LIGHT LEAKS needs three new persisted values, which cross the existing eight-effect interface:
- the live values table at STATE `+0x500` (8 words, the next block right after);
- the entry assembly's setting-ID ranges;
- the FILM EFFECTS pages;
- the recipe parser and serializer (FujiMod's keys);
- the C1–C7 profile copies;
- FILM EFFECTS RESET.

Settings `0x3e8`–`0x3eb` are taken by the M49–M53 action rows. The settings file has room (16 values per set).

**Planned integration (next milestone):**
- three new value indices (8–10) with setting IDs above the page range;
- the live values table moved to a larger STATE block;
- one LIGHT LEAKS page on FILM EFFECTS (LEAKS, COLOR, EXPIRED), as GRAIN and HALATION are, so SHOOTING 6 keeps its six rows;
- included in FILM EFFECTS RESET;
- old recipes and files read the new values as OFF, WARM and OFF.

**Not exposed until then.**

## Processing order (still pass)

clarity → Color Chrome / FX Blue and grain (order per setting) → halation → **light leaks** (with EXPIRED) → [borders] → [date stamp] → encode. Borders and stamps would come after the leaks, so they receive no grain, halation, clarity or leak.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
