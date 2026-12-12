# X100T M76: 17:6, 2.35:1 and 7:6

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only.

**Status: 17:6, 2.35:1 and 7:6 are native IMAGE SIZE choices for L, M and S, in the shooting menu and in Q.** Each produces a centered crop of the stock 3:2 frame through M75's encoder-input path. The Exif states the encoded size, the footer states it, and the choice survives a power cycle.

## Implementation

The M75 path was already ratio-generic. M76 changed only the ratio table and the key arithmetic:
- `mod/x100t_shape.h`: `SHAPE_RATIO_COUNT` is 6.
- `mod/x100t_shape.c` ratio table: `{17, 6}`, `{47, 20}` (2.35:1 exactly), `{7, 6}`.
- `src/x100t_dev/fx_menu.py` `SIZE_RATIOS`.

**Keys.** Added keys are 13 + size × 6 + ratio − 1, so 13–30. Key 12 stays unused, as in M75. Keys are not stored: the setting holds stock's 3:2 key and FXSETS.BIN holds the ratio. The ratio values are appended (4 17:6, 5 2.35:1, 6 7:6), so a file saved by M75 with 1–3 keeps its meaning.

**Lists.** Each size lists 3:2, 16:9, 1:1, then 65:24, 4:3, 5:4, 17:6, 2.35:1, 7:6, for 27 choices in all.

**Q labels.** Q shows `L17:6`, `L2.35` and `L7:6`. The tile holds six characters, and `L2.35:1` lost its last two in plan-rename's `m76-a-q-cycle`. The shooting menu shows `L 2.35:1`.

**Size cost.** 32 bytes of code (plan-asp 303,044 against plan-q4 303,012).

## Sizes

These are the computed `x100t_shape_bounds` crops: widths aligned to 16, heights to 8. Every one was recorded as computed (`reports/m76-prov/asp-summary.jsonl`).

| Choice | JPEG | Ratio | Choice | JPEG | Choice | JPEG |
|---|---|---|---|---|---|---|
| L 17:6 | 4896×1728 | 2.833 | M 17:6 | 3456×1216 | S 17:6 | 2496×880 |
| L 2.35:1 | 4896×2080 | 2.354 | M 2.35:1 | 3456×1472 | S 2.35:1 | 2496×1064 |
| L 7:6 | 3808×3264 | 1.167 | M 7:6 | 2688×2304 | S 7:6 | 1936×1664 |

17:6 and 2.35:1 crop rows; 7:6 crops columns.

M75's choices were shot again on the same build, because their keys moved. All kept their M75 sizes:

| Size | 65:24 | 5:4 |
|---|---|---|
| L | 4896×1808 | 4080×3264 |
| M | 3456×1280 | 2880×2304 |
| S | 2496×920 | 2080×1664 |

## Validation (plan-rename, native keys)

Runs are `m76-a-*` (group `asp`).

| Run | Result |
|---|---|
| each of the 9 added choices, chosen in the shooting menu and shot | ratio word as chosen; JPEG as above; Exif consistent; mismatches 0 |
| M75's 65:24 and 5:4 for L, M, S | as above; mismatches 0 |
| list walk (27 detents) | every label and footer (e.g. `L 2.35:1`, 4896×2080 (10M)) (`reports/m76-prov/asp-list-sheet.png`) |
| q-S235: Q, dial −2 from L 3:2 | S 2.35:1: 2496×1064 |
| persist-S235: shooting menu, power cycle | ratio 5 before and after; both shots 2496×1064 |
| play-L176: shot, playback | 4896×1728 shot and played back; mismatches 0 |
| q-cycle: Q, 27 detents | every choice in menu order and back to L 3:2; 2.35 clipped (fixed in plan-final) |

**On plan-final** (the M76 default build; runs `m76-f-*`):

| Run | Result |
|---|---|
| f-q-cycle | all 27 labels fit, including `L2.35`, `M2.35` and `S2.35` (`reports/m76-prov/final-q-cycle-tiles.png`) |
| f-q-show-M235 | opening Q with M 2.35:1 active shows `M2.35` and keeps it; shot 3456×1472 (`final-q-show-tiles.png`) |
| f-q-S235 | the dial reaches S 2.35:1; shot 2496×1064 |

## Crop position

Each JPEG was located in its size's stock 3:2 reference, shot on plan-final under the same conditions (`m76-ref-*3x2`). The locator is M75's: an exhaustive search ±4 pixels around the centered position (`reports/m76_tools/crops.py`, output `reports/m76-prov/crops.json`).

| Choice | Found at (top, left) | Centered | Mean / max difference |
|---|---|---|---|
| L 17:6 | 768, 0 | 768, 0 | 0 / 0 (identical) |
| L 2.35:1 | 592, 0 | 592, 0 | 0 / 0 (identical) |
| L 7:6 | 0, 544 | 0, 544 | 0.000 / 7 |
| M 17:6 | 544, 0 | 544, 0 | 0 / 0 (identical) |
| M 2.35:1 | 416, 0 | 416, 0 | 0 / 0 (identical) |
| M 7:6 | 0, 384 | 0, 384 | 0.000 / 5 |
| S 17:6 | 392, 0 | 392, 0 | 0 / 0 (identical) |
| S 2.35:1 | 300, 0 | 300, 0 | 0.482 / 10 |
| S 7:6 | 0, 280 | 0, 280 | 0.398 / 9 |

Every crop is exactly centered.

**Identical windows.** The row crops whose top is a multiple of the 8-row MCU are identical.

**Differing windows:**
- S 2.35:1's top (300) is not a multiple of 8, so its blocks fall differently and requantization differs, as for M75's S 65:24 (0.48 / 10).
- The column crops differ by a few levels even at 16-aligned offsets, as M75's 4:3 and 5:4 did.

M75's 65:24 and 5:4 reproduce M75's figures exactly (for example L 5:4: 0.319 / 9).

**The stock 3:2 path is unchanged.** The M76 references are pixel-identical to M75's (`m75-r-a-*3x2`) at all three sizes. Their files differ only outside the image data.

**Frame estimate.** The remaining-frames figure for each added choice is its size's 3:2 figure (B-16), as for M75's choices.

**Framing.** Live view still shows the full 3:2 view (X100T_M75_FRAMING_GUIDELINES.md).

Physical behavior is not verified (B-01).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
