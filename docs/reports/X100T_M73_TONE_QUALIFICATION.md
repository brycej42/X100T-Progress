# X100T M73 — half-step tone qualification beyond DR100 and ISO 200

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Track A. Experimental build 4, stage G with the plan-d image (M72 final; plan-f, the M73 image, is byte-identical in capture). Scene `m70-tone`. **Status: half-step tone verified against its definition at every tested DR, ISO and built-in film; three harness defects found and corrected.**

## Method

Each run sets the tone through SHOOTING MENU 2's native pickers (or Q, X100T_M73_Q_FN_INTEGRATION.md, or a recipe), then shoots once with a bus watch over the still engine. `reports/m73_tools/measure.py` compares the programmed gain table with the independent half-step definition (M72, `reports/m72_tools/half_step.py`) for every variant 0–3 of both key blocks, and reads the maker note (tag 0x1403, development DR). Tone report words (`x100t_fx_tone`) give lookups seen, mixed and refused. Runs: `reports/m73_tools/runs.py`; measurements: `reports/m73-prov/measure/`.

## Compatibility matrix

| Axis | Values | Runs | Gain table = definition | Notes |
|---|---|---|---|---|
| Dynamic range | DR100 (M72), AUTO, 200%, 400% | 30 (`m73-q-dr*`) | 30 / 30 | DR200 at ISO 400 → variant 2; DR400 at ISO 800 (stock forces the minimum ISO) → variant 3; AUTO at ISO 200 → variant 1 |
| ISO | 200 (M72), 400, 800, 1600, 3200 | 16 (`m73-q-iso*`) | 16 / 16 | 1/500 s f/8 at ISO 400; f/16 from 800; maker note ISO matches |
| Films | all 20 built-in: PROVIA, Velvia, CLASSIC CHROME, ACROS (M72); ASTIA, PRO Neg. Hi, PRO Neg. Std, ETERNA, CLASSIC Neg., BLEACH BYPASS, NOSTALGIC NEG., REALA ACE, ACROS Ye / R / G, MONOCHROME, Ye / R / G, SEPIA (M73) | 48 + 15 (`m73-q-f-*`, `m73-q-fm-*`) | 63 / 63 | ASTIA and both PRO Neg. use key block 100–199 (as Velvia); monochrome HIGHLIGHT in `m73-q-fm-*`, SHADOW in `m73-q-f-mono*` |
| Values | HL +1, +1.5, +2, −0.5, −1, −1.5; SH −1, −1.5, −2; HL +1.5 with SH −1.5 | across the above | — | every half value lies on the definition; integers equal stock |
| Stock identity | stage A at DR200, DR400, DR AUTO | 3 | 3 / 3 | stock's table equals the definition's integer at the same variant |
| Card films | — | 0 | — | **not tested** in M73 |
| RAW+JPEG | HL +1 / +1.5, SH −1 / −1.5, both, stock | 7 | 7 / 7 | CFA identical in all seven (X100T_M73_TONE_RAW_CONVERSION.md) |
| Q with dial | 11 runs | 11 | 11 / 11 | X100T_M73_Q_FN_INTEGRATION.md |
| Recipes | Half Tone (+1.5 / −0.5), Whole Tone, Old Recipe (1.0 / −1), Quarter Tone (1.25, refused) | 4 + 2 | 4 / 4 measured | below; the failed-navigation and wrapped runs are not counted |
| Burst (CL) | HL +1.5, plan-f | 15 frames | all frames = single shot | X100T_M73_MULTIFRAME_CAPTURE.md |
| plan-f vs plan-d | HL +1.5, SH −1.5, HL −0.5, both | 4 pairs | JPEGs byte-identical | the recipe cursor changes no capture |

Refused lookups: 0 in every half-step run (tone report word 5). Variants 1, 2 and 3 are exercised; 0, 4 and 5 are not (X100T_M73_TONE_TABLE_VARIANTS.md).

## Recipes and persistence

| Run | Path | Result |
|---|---|---|
| `m73-s-recipe-hl+1.5-sh-0.5` | apply Half Tone | stock +1 / −1, half 4 / 2; gain = +1.5 / −0.5 |
| `m73-s-recipe-old-hl+1-sh-1` | apply Old Recipe (`1.0`, `-1`) | integers, half 0 / 0; gain = +1 / −1: an older-style recipe keeps its rendering |
| `m73-s2-recipe-from1.5-hl+1` | +1.5 in the menu, then Whole Tone | half cleared to 0; gain = +1 |
| `m73-s2-recipe-from-0.5-hl+1.5-sh-0.5` | −0.5, then Half Tone | half 4 / 2; gain = +1.5 / −0.5 |
| Quarter Tone (1.25) | on the card | refused by the parser and not listed (the cursor runs show three rows) |
| C1–C7, cold boot, Q | | X100T_M73_Q_FN_INTEGRATION.md |
| Recipe comparison | M72 host tests: half steps compare as HIGHLIGHT / SHADOW | unchanged |

## Harness defects found and corrected (failed attempts kept)

1. **`m73-s-recipe-from1.5-hl+1`:** after a SHOOTING MENU 2 change the menu reopens there, so `recipe()`'s five tab steps reached SET-UP 1 and OK set TIME DIFFERENCE to LOCAL. No recipe was applied. Rerun as `m73-s2-*` with four tab steps.
2. **`m73-q-f-mono*`, `m73-q-f-sepia*` (15 runs):** COLOR is dimmed and skipped for monochrome films, so the HIGHLIGHT row count reached SHADOW TONE (screenshot s42 of `m73-q-f-mono-hl+1.5`). Kept and measured as SHADOW +1 / +1.5 / +2 (`measure.py --hl-row-was-shadow`, 15 / 15 match). HIGHLIGHT rerun as `m73-q-fm-*`.
3. **`m73-s-recipe-bad-hl0`:** with Quarter Tone refused the list has three rows, so three steps down wrapped to Half Tone. It is a valid Half Tone run; the refusal is shown by the list.
4. **`m73-q-dr200-a-hl+1`, `m73-q-dr400-hl+1.5`** returned rc 1 in the batch because the pilot runs of the same name already existed; the pilot results are the measured ones.

No mod defect was found in M73's tone checks.

## Not covered

Card films, the variant-0 column, AUTO DR at higher ISOs, ISO 6400 / extended ISO, and shutter speeds outside 1/125–1/500 s.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
