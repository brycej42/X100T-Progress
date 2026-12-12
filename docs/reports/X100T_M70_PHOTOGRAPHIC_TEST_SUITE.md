# X100T M70 — deterministic sensor-side photographic test suite

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Experimental emulator only. Every scene is original, generated from fixed arithmetic and fixed seeds; no
third-party image is used.

## 1. Scene library (`reports/m70_tools/scenes.py`, output `reports/m70-prov/scenes/`)

720 × 480, 24-bit sRGB BMP. Regenerating reproduces every hash (checked twice; adding `m70-flat` left the first five
unchanged).

| Scene | Categories | Content | SHA-256 |
|---|---|---|---|
| m70-tone | A B C G | full ramp, shadow ramp 0–64, highlight ramp 191–255, 21-step wedge, 18 patches | `395d7025…2ccc` |
| m70-detail | D E F | hard and gray edges, gratings at 2/3/4/6/8/16 px, low-contrast checks ±2/4/8/16 | `918696c7…be27` |
| m70-noise | J | luma noise σ 0/4/8/16, chroma noise σ 0/4/8/16, speckles 0/0.2/1/4 % (seed 70) | `19bded3f…80f6` |
| m70-skin | H | three skin tones, neutral, foliage, sky, shared texture σ 6 (seed 71), edge band | `3305a317…e69c` |
| m70-nature | I K | sky gradient, foliage texture (seed 72), skin disc, gray card, white bar | `397463d5…275f` |
| m70-flat | shutter | uniform sRGB 40 | `d69e95ad…ca22` |

`scenes.json` records the hashes, categories and region layouts.

## 2. Runs (`reports/m70_tools/runs.py`)

Common setup:
* Stage A (stock X100T 1.11), or stage G (the M67 plan, image `e9a1f9b4…2dcc9`).
* Clock 2026-10-25T09:00, manual exposure, ISO 200, PROVIA, AWB as booted.
* One setting changes per run, through native menus (SHOOTING MENU 2 rows 3/4/5). Each run reads its fields back with PEEK.

| Group | Dir | Runs | Purpose |
|---|---|---|---|
| tone | qual70a | 15 | HL −2..+2, SH ±1/±2 at 1/125; repeat; composed scene |
| tone500 | qual70c | 7 | HL −2..+2, SH ±2 at 1/500 |
| nr | qual70b | 11 | NR −2..+2 on m70-noise; ±2/0 on m70-detail; ISO 3200 |
| film | qual70f | 25 | 12 films × 2 held-out scenes, stage G, 1/500; stock PROVIA control |
| isp, isp2 | qual70i, qual70j | 6 + 5 | still-engine register words after the shot (`DEV:` fingerprints) |
| shutter | qual70s | 6 | FINE+RAW on m70-flat, 1/30–1/1000 |
| trace | qual70x | 3 | full-DRAM dumps around HL/SH/NR changes |

All 73 runs returned 0. Large files (RAFs and 512 MiB dumps) are listed with SHA-256 in
`reports/m70-prov/experimental/left-off-large.sha256`.

## 3. Measurement methods (`measure.py`, `isp_words.py`, `shutter.py`, `trace.py`)

* **Regions.** Scene regions scaled by 6.8 with 15 % insets. Means, standard deviations, clipping (any channel ≥ 254) and crush (≤ 1).
* **Patches.** L\*a\*b\* via sRGB/D65.
* **Tone curves.** 64- and 32-bin ramp curves and the 21 steps.
* **Noise.** Rec.709 luma std, Cb/Cr std, and speckles (luma beyond max(4 MAD-σ, 12) from the cell median).
* **Detail.** Grating Michelson contrast, low-contrast luma std, and 10–90 % edge width with overshoot.
* **Still-engine words.** Register file of `exr2-isp-still-processor` (r[0] = FFF30000).
* **Shutter.** Central 50 % mean of the RAF CFA samples (16-bit LE).

## 4. Golden-image policy

No expected output was regenerated. No existing comparison was weakened. Nothing in the approved regression depends on
these runs.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
