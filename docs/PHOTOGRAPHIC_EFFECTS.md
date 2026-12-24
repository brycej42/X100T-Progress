# Photographic effects: whose algorithm is which

The FILM EFFECTS and CREATIVE EFFECTS pages combine three kinds of work. This page keeps them apart. Measurements
come from the emulated camera at M47–M87 (`docs/reports/X100T_M47_IMAGE_QUALITY.md` and the later reports named
below). **None of this is a claim of equivalence with Fujifilm's or
FujiMod's output**, and nothing has run on a physical camera.

| Layer | Owner | In this repository |
|---|---|---|
| **Feature definitions:** names, options and their order (STRENGTH OFF/WEAK/MEDIUM/STRONG/ULTRA, SIZE REALISTIC/MEDIUM/LARGE, CLARITY +5…−5), the recipe keys, and the documented behavior of LIGHT LEAKS, FILM BORDERS and DATE STAMP (what they do, styles, proportions, edge-print wording) | FujiMod's manual (fujimod.com/docs/manual) and its mod READMEs, read 2026-11-29 to 2026-12-03 | followed; no FujiMod code, tables, fonts or art are used |
| **Effect engines:** grain, Color Chrome / FX Blue, halation (its highlight mask, surround logic, spreads, WARM and NEUTRAL colors, and the WEAK–STRONG gains) | Taylor Chapman | **not included**; built unchanged (DEPENDENCIES.md) |
| **Our RED halation color:** a CineStill-inspired color set, added as a patch to Taylor's halation engine (`docs/reports/X100T_RED_HALATION.md`) | Bryce Joles | the patched engine is **not included**, because it contains Taylor's engine |
| **Our extensions and integration:** halation SIZE, halation ULTRA, CLARITY, the processing order, memory use, menus, storage, recipes | Bryce Joles | `mod/x100t_still_effects.c`, `mod/x100t_clarity.c`, `mod/x100t_fx_settings.*`, `mod/x100t_fx_recipes.c`, `src/x100t_dev/fx_menu.py` |
| **Our implementations of FujiMod's documented effects:** LIGHT LEAKS (with EXPIRED), FILM BORDERS, NEGATIVE, DATE STAMP, including every choice FujiMod's text leaves open | Bryce Joles | `mod/x100t_light_leaks.c`, `mod/x100t_film_borders.c`, `mod/x100t_negative.c`, `mod/x100t_date_stamp.c` |
| **Our original half-step tone:** HIGHLIGHT and SHADOW TONE at ±0.5 and ±1.5, defined from stock's own tone grid and blend rule | Bryce Joles | `mod/x100t_tone.c` |
| **Taylor Chapman's tone-effects library:** MONOCHROMATIC COLOR's toning stage (adapted) and VIGNETTE (tomasrotger's port, development only) | Taylor Chapman, tomasrotger | **not included**; our integration is in `mod/x100t_still_effects.c` |

The manual names ULTRA and SIZE but does not define them, and it gives CLARITY's intent but not its method. **Our
ULTRA, SIZE, CLARITY and RED are therefore original approximations, not FujiMod's algorithms.** LIGHT LEAKS, FILM
BORDERS and DATE STAMP are defined in FujiMod's documentation; ours were written from that text alone, so they follow
its description, not its code, and are not expected to match its pixels. We have not seen
FujiMod's implementation of them, and our values should not be expected to match its output. RED is not a film match:
its values were chosen by eye and by measurement on synthetic lights.

## Halation SIZE (ours, on Taylor's engine)

**Taylor's engine** pools luma above a threshold of 244 into 16 px cells (a 306 × 204 grid at 4896 px). It weights
the excess by the darkest area within 8 cells, then spreads it three ways with running-sum box passes: core radius 1
cell, halo 5, red halo 7 (9 for RED). It adds the result in linear light.

**Our SIZE** scales only the halo and red-halo radii. The core, threshold, surround test and gains are unchanged.

| SIZE | Factor | Halo / red (RED) radius, cells | Measured reach (STRONG, radius where added luma < 5) |
|---|---|---|---|
| REALISTIC | 1, the engine's own | 5 / 7 (9) | 245 px |
| MEDIUM | 7/5 | 7 / 10 (13) | 333 px |
| LARGE | 9/5 | 9 / 13 (16) | 426 px |

SIZE spreads the light rather than brightening it. From REALISTIC to LARGE, the near field falls (+156 → +140 at
10 px) and the far field rises (+7 → +37 at 240 px). REALISTIC is bit-identical to the engine's own output (0 differing
pixels against M45). Memory is unchanged (503,168 bytes). Cost rises with the lit area: 265.5 M emulated instructions
at REALISTIC, 326.5 M at LARGE.

## Halation ULTRA (ours, on Taylor's engine)

ULTRA is STRONG's gain × 25/16: WARM 400, NEUTRAL 200, RED 475. The engine's bound is 1024. This continues the
engine's own progression of about 1.6× per step (WARM 96 → 160 → 256). At REALISTIC it adds about 14–28% over STRONG,
at the same reach. No pixel clips newly for WARM or RED, including ULTRA LARGE.

## CLARITY (ours, original)

There is no local CLARITY engine. Ours works on luma only:

1. **Fine:** the mean luma of each 16 × 16 cell, in Q8.
2. **Coarse:** the fine grid, smoothed by two separable box passes of radius 4 cells (about 64 px).
3. **Per pixel:** Y += amount × 0.12 × m(Y) × (fine − coarse). Both grids are interpolated bilinearly between cell centers,
   and m(Y) = 4Y(255 − Y)/255² (1 at mid gray, 0 at black and white). Cb and Cr are not changed.

It acts on structure of roughly 16–100 px:
- Gratings of 2–32 px are unchanged (amplitude ratio 1.000–1.001).
- 64 px gratings change by ×1.315 at +5 and ×0.693 at −5.
- Hard white/black edges are unchanged.
- Halos stay within 3–5 luma.
- Chroma does not change.
- At 0 it returns before touching the plane (bit-identical).

It takes 377,088 bytes from the same lease. At M47 it cost about 1.04 billion emulated instructions per shot. M48
restructured the same arithmetic to about 0.54 billion, and every JPEG and RAF stayed byte-identical
(`docs/reports/X100T_M48_PERFORMANCE.md`).

## LIGHT LEAKS and EXPIRED (ours, from FujiMod's description)

Each shot gets its own plan from the pass seed: about one shot in six has no leak; SUBTLE draws one or two leaks,
STRONG one to three. A leak is a soft glow entering at an edge or corner of the window the encoder keeps, falling off
as smoothstep(1 − d²), colored from a hot core to a cooler fringe (WARM, RED or RAINBOW), and screened over the picture
in YCbCr: Y += L(255 − Y)/255, with chroma moved toward the light by the same amount. White stays white and the light
never darkens. EXPIRED gives every shot a slight random cast (at most 8 codes of Cb and Cr), lifts blacks by 3–14
codes, and sets contrast to 232–252/256 and saturation to 80–94 %, through three 256-entry maps applied before the
light.

**Our choices where FujiMod's text is silent:** monochrome films get the light without its color; the plan's
probabilities; the falloff and color ramps. OFF reads and writes nothing; the RAF is untouched. Native output equals
the M54 test control pixel for pixel at the same seed (`docs/reports/X100T_M55_NATIVE_LIGHT_LEAKS.md`).

## FILM BORDERS (ours, from FujiMod's proportions)

FujiMod documents five styles with their proportions and edge printing: 35MM NEGATIVE, 35MM SLIDE, INSTANT,
THIN BLACK and 35-TO-120. Ours draws them over the picture's own pixels, inside the window the encoder keeps, so every
image size carries the frame and the JPEG keeps its dimensions. Only border pixels are written.

**Our choices:** the edge print uses our own 5 × 7 dot font, the perforations are near black, and the frame number
counts framed shots since power-on on a 36-frame roll. Without a known film, the edge reads FUJIFILM X100T. FujiMod's
NEGATIVE row (a C-41 inversion) is not implemented. Geometry: `docs/reports/X100T_M56_FILM_BORDERS.md`.

## DATE STAMP (ours, from FujiMod's rows)

FujiMod documents the rows STAMP, STYLE (ORANGE LED, WHITE, YELLOW), FORMAT ('YY MM DD, DD MM 'YY, MM DD 'YY, TIME)
and CORNER (bottom right or left). Ours draws its own seven-segment digits, procedurally, inside the picture area
(which excludes any border), from stock's clock word (`0xd6ce34`, the date stock writes to EXIF) when the picture is
developed. ORANGE LED adds a faint glow, at about 2.7 times the cost of a plain stamp.

**Our choices:** digits 4 % of the window's shorter side tall and 5 % in from the edges; the colors; a clock outside
2000–2099 draws nothing rather than a made-up date (`docs/reports/X100T_M57_DATE_STAMP.md`).

## NEGATIVE (ours, from FujiMod's definition)

FujiMod defines NEGATIVE as its own OFF/ON control that records an unconverted color negative on an orange base, for
inverting in Negative Lab Pro or a similar tool, with RAW unchanged and a positive live view. **Our model is original:**
density linear in log exposure with one contrast gamma of 0.60 for the three layers, scanned as the orange mask
(236, 170, 118) attenuated by that density. A standard inversion with the film's own levels returns the positive.
Borders are negated with the picture, so the 35MM NEGATIVE rebate becomes the clear base. Perforations are drawn
afterwards as empty film, near white. The stamp is not negated (`docs/reports/X100T_M58_NEGATIVE.md`).

## Half-step HIGHLIGHT and SHADOW TONE (ours, original)

Stock's −2..+2 settings each select an entry of a 236-entry gain grid. The half steps blend the two neighboring
entries with stock's own blend rule; whole steps stay byte-identical to stock. FujiMod's half-step definition is not
known, and this is not presented as it. No stock metadata field records a half step, so RAW CONVERSION develops the
whole step its metadata records (`docs/reports/X100T_M72_HALF_STEP_TONE.md`).

## MONOCHROMATIC COLOR and VIGNETTE (Taylor Chapman's library)

MONOCHROMATIC COLOR tones monochrome films with WARM-COOL and MAGENTA-GREEN (−9..+9). Its toning stage is adapted
from Taylor Chapman's tone-effects library and is held back ([HELD_BACK.md](HELD_BACK.md)); the menu, availability
rule, settings and recipes are ours. VIGNETTE is that library's engine with tomasrotger's port, built unchanged for
development at M78 and became a native CREATIVE EFFECTS row at M79. WEAK, MEDIUM and STRONG darkened mid gray at the
corners by 0.30, 0.60 and 0.86 EV (`docs/reports/X100T_M78_VIGNETTE.md`, `X100T_M79_NATIVE_VIGNETTE.md`). Neither
engine is included here.

## SMOOTH SKIN (Christopher Rudmin's engine)

SMOOTH SKIN is Christopher Rudmin's engine, built unchanged and offered as a native setting since M82; it is not
included here. On procedural portrait fixtures it smooths, but it is not skin-selective, and it has not been checked
on real portraits (`docs/reports/X100T_M83_SMOOTH_SKIN_PORTRAITS.md`).

## Processing order (ours)

The order is clarity → Color Chrome (with FX Blue) → grain → halation → LIGHT LEAKS → FILM BORDERS → NEGATIVE →
perforations → DATE STAMP, at stock's begin seam, before the JPEG encoder. Clarity runs first, so grain is never sharpened and the halation glow is
not treated as structure. The frame and the stamp come last, so they receive no grain, glow or leak. This is our
choice, not a statement about Fujifilm's or FujiMod's order. With every effect on (including leaks, a 35-TO-120 frame
and a TIME stamp), every stage ran and the pass took about 1.8 billion emulated instructions (M57).

## Film simulations carried from the X100VI (ours)

ETERNA, Bleach Bypass, Nostalgic Neg. and REALA ACE come from X100VI data. Since M52 they are carried relative to
PROVIA, which removes the X100VI's own toe and sensor correction. The same transfer, applied to the five films both
bodies share, reproduces X100T's own versions at mean ΔE76 2.3 against 7.6 for a direct copy (model), and 3.1–3.4
against 7.8–9.0 in the emulator. They remain approximations: no X100T or X100VI photograph was compared
(`docs/reports/X100T_M52_FILM_SIMULATION_ACCURACY.md`).

## Evidence images

| Image | Shows |
|---|---|
| `images/m47-halation-size-ultra.png` | REALISTIC, MEDIUM, LARGE and ULTRA on the reference chart |
| `images/m47-halation-colors-large.png` | WARM, NEUTRAL and RED at LARGE |
| `images/m47-clarity-gratings.png`, `images/m47-clarity-steps-ramp.png` | clarity on gratings, gray steps and a ramp |
| `images/m47-halation-page-lists.png`, `images/m47-clarity-row-list.png` | the native lists, in the manual's order |
| `images/m47-pages-after-cold-boot.png` | the values shown after a cold boot |
| `images/m47-shooting-menu-reset.png`, `images/m47-reset-menu.png` | stock's SHOOTING MENU RESET, with the effects kept |
| `images/m48-reset.png` | FILM EFFECTS RESET |
| `images/m52-films.png` | every native film on the camera-side scene, effects off |
| `images/m55-light-leaks.png`, `images/m55-light-leaks-menu.png` | LIGHT LEAKS on the chart and the scene; its native page |
| `images/m57-film-borders.png` | every border with a stamp, at several sizes and aspects |
| `images/m57-date-stamp.png`, `images/m57-date-stamp-menu.png` | the stamp's styles, formats and corners; its native page |
| `images/m57-combined-effects.png` | every effect together, and a recipe applied after a cold boot |
| `images/m58-negative.png`, `images/m58-negative-ultrafine-menus.png` | NEGATIVE with films and effects; the NEGATIVE and ULTRAFINE menus |
| `images/m72-half-step-tone-list.png`, `images/m73-half-step-tone-q-menu.png` | half-step tone in the stock list and in Q |
| `images/m76-image-size-aspects.png`, `images/m76-shooting-menu-6.png` | the added aspect ratios in IMAGE SIZE; SHOOTING MENU 6 |
| `images/m80-playback-added-sizes.png` | playback of every added size, with its quality icons and RAW CONVERSION |
| `images/m86-bracket-film-identity.png` | FILM SIMULATION BKT borders before and after each frame kept its own film |
| `images/m87-film-roll-and-custom-names.png` | FILM ROLL's choice of C1–C7 by name, and the CUSTOM SETTING NAMES page |

The emulated still model uses X-E2 sensor data, so these images show what the effects change, not X100T color
accuracy.
