# X100T M75: RAF embedded preview metadata correction

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Continuation task 1. Experimental build 4, emulator only. **Status: corrected and verified in emulation.**
- 105 encoded images over 15 runs: every image's Exif claim equals its encoded size.
- The reproducer is kept.

## 1. The defect

**Build:** plan-size2 (interrupted M75 build). **Run:** `m75-c-raw-1`, L 65:24 with FINE+RAW.

| Image | Encoded (SOF) | Exif claim |
|---|---|---|
| Main JPEG | 4896×1808 | 4896×1808 |
| RAF embedded JPEG | 1920×1280 | **1920×712** |

**Cause:** the Exif hook (`capture_build_metadata_blocks`, call site 0x116803c) rewrote every Exif block from the global ratio. The crop routine had correctly refused the preview:
- refusal size 0x5000780 = 1920×1280;
- reason 0x111 = packet mode 1, decimated.

The stock twin `m75-c-raw-0` is consistent.

## 2. A second, subtler failure (plan-size3)

**Attempted fix:** the first fix recorded a per-image decision (input size → output size) at crop time and consumed it at Exif time.

**Why it failed:** stock builds an image's Exif block before its encoder inputs, so each Exif read the previous image's decision:
- `m75-m-L6524-play`: 3 crops but 2 Exif rewrites, so the first frame claimed 4896×3264;
- single shots: 0 rewrites.

**Result:** 17 inconsistent images over 12 runs (`reports/m75-prov/meta-size3.jsonl`). This attempt is kept as evidence.

## 3. The rule now (plan-size5)

The crop and the Exif rewrite share **one predicate**, `eligible(width, height)` in `mod/x100t_shape.c`.

**Eligible:** an image whose own stock size is a stock primary frame at 3:2:
- 4896×3264 (L);
- 3456×2304 (M);
- 2496×1664 (S).

**Every other image keeps its stock canvas and its stock Exif:**
- the RAF embedded 1920×1280 preview (refused with reason 4);
- the 160×120 Exif thumbnail and the 320×240 FPXR preview (letterboxed, as stock does for 16:9 and 1:1);
- anything when no ratio is selected.

**Why this cannot go stale:**
- No state passes between the two hooks, so no flag can leak between images or captures.
- Only ExifImageWidth/Height (0xa002/0xa003) of an eligible block change. No MakerNote field is touched.
- The RAW payload is not cropped and the CFA is byte-identical (see `X100T_M75_RAW_JPEG_GEOMETRY.md`).

**Report words** (`x100t_shape_report`, 8 words, probe address from `plan.json`): crops, refusals, the last refusal's size and reason, Exif rewrites, and mismatches. A mismatch is an eligible image refused after its Exif stated the crop; the count must stay 0 and does in every run.

## 4. Verification (runs `m75-p-*`, plan-size5, fixed MF scene)

| Coverage | Run | Result |
|---|---|---|
| Stock 3:2 + RAW | m75-p-raw-L32 | JPEG 4896×3264, RAF preview 1920×1280, ratio 0, no crop |
| 65:24 / 4:3 / 5:4 + RAW (L) | m75-p-raw-L6524, -L43, -L54 | JPEG cropped and Exif equal; preview 1920×1280 / 1920×1280; CFA = stock |
| M 5:4, S 65:24, S 4:3 + RAW | m75-p-raw-M54, -S6524, -S43 | as above |
| Plain M 5:4, S 4:3 | m75-p-M54, m75-p-S43 | 2880×2304, 2224×1664, Exif equal |
| Repeated capture + playback | m75-p-L6524-play | 6 JPEGs, all 4896×1808 / equal |
| Switching | m75-p-switch | L 65:24 → L 16:9 → L 1:1: 4896×1808, 4896×2760, 3264×3264; ratio word returns to 0 |
| Cold boot | m75-p-persist | power cycle, then 2 more frames at 4896×1808 |
| Film BKT | m75-p-fbkt | 3/3 frames 4896×1808, Exif equal (`--face-results empty`, experimental fixture) |
| Effects | m75-p-fx | borders, stamp and grain at 4896×1808 |

**Tools:**
- `reports/m75_tools/image_geometry.py` decodes each file: the main JPEG with its IFD1 thumbnail and FPXR preview; the RAF embedded JPEG; the RAF metadata (sensor size 0x100) and CFA payload.
- `reports/m75_tools/summarize.py` and `evidence.py` collect the records.

**Tests:** `tests/test_m75_shape_and_aspect.py`. It rebuilds the 1920×712 defect in memory, decodes it, and checks the recorded reproducer, the plan-size3 lag and the corrected runs.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
