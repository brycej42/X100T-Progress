# Photographic effects: whose algorithm is which

The FILM EFFECTS pages combine three kinds of work. This page keeps them apart. Measurements come from the emulated
camera at M47 (`docs/reports/X100T_M47_IMAGE_QUALITY.md`). **None of this is a claim of equivalence with Fujifilm's or
FujiMod's output**, and nothing has run on a physical camera.

| Layer | Owner | In this repository |
|---|---|---|
| **Feature definitions:** names, options and their order (STRENGTH OFF/WEAK/MEDIUM/STRONG/ULTRA, SIZE REALISTIC/MEDIUM/LARGE, CLARITY +5…−5) | FujiMod's manual (fujimod.com/docs/manual), read 2026-11-29 | followed; no FujiMod code is used |
| **Effect engines:** grain, Color Chrome / FX Blue, halation (its highlight mask, surround logic, spreads, WARM and NEUTRAL colors, and the WEAK–STRONG gains) | Taylor Chapman | **not included**; built unchanged (DEPENDENCIES.md) |
| **Our RED halation color:** a CineStill-inspired color set, added as a patch to Taylor's halation engine (`docs/reports/X100T_RED_HALATION.md`) | Bryce Joles | the patched engine is **not included**, because it contains Taylor's engine |
| **Our extensions and integration:** halation SIZE, halation ULTRA, CLARITY, the processing order, memory use, menus, storage, recipes | Bryce Joles | `mod/x100t_still_effects.c`, `mod/x100t_clarity.c`, `mod/x100t_fx_settings.*`, `mod/x100t_fx_recipes.c`, `src/x100t_dev/fx_menu.py` |

The manual names ULTRA and SIZE but does not define them, and it gives CLARITY's intent but not its method. **Our
ULTRA, SIZE, CLARITY and RED are therefore original approximations, not FujiMod's algorithms.** We have not seen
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

It costs about 1.04 billion emulated instructions per shot, and 377,088 bytes taken from the same lease.

## Processing order (ours)

The order is clarity → Color Chrome (with FX Blue) → grain → halation, at stock's begin seam, before the JPEG encoder.
Clarity runs first, so grain is never sharpened and the halation glow is not treated as structure. This is our
choice, not a statement about Fujifilm's or FujiMod's order. With every effect on, every stage ran, the lease peak
stayed at 503,168 bytes, and the pass took 1.66 billion emulated instructions.

## Evidence images

| Image | Shows |
|---|---|
| `images/m47-halation-size-ultra.png` | REALISTIC, MEDIUM, LARGE and ULTRA on the reference chart |
| `images/m47-halation-colors-large.png` | WARM, NEUTRAL and RED at LARGE |
| `images/m47-clarity-gratings.png`, `images/m47-clarity-steps-ramp.png` | clarity on gratings, gray steps and a ramp |
| `images/m47-halation-page-lists.png`, `images/m47-clarity-row-list.png` | the native lists, in the manual's order |
| `images/m47-pages-after-cold-boot.png` | the values shown after a cold boot |
| `images/m47-shooting-menu-reset.png`, `images/m47-reset-menu.png` | stock's SHOOTING MENU RESET, with the effects kept |

The emulated still model uses X-E2 sensor data, so these images show what the effects change, not X100T color
accuracy.
