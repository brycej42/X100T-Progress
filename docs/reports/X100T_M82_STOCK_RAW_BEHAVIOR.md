# X100T M82 — Stock RAW CONVERSION behavior and B-25

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. Classification: **VERIFIED (emulator)**, stock firmware 1.11 with no mod (stage A, experimental build 4). No camera.

## Documentation

- FUJIFILM FAQ 000004643 ("About RAW CONVERSION in the Playback Menu", updated 2024-05-15; generic across models):
  the converted image's aspect and size are fixed (3:2 or 4:3, L size). It does not mention 16:9 or 1:1 originals.
- X100T manual, RAW CONVERSION: REFLECT SHOOTING COND., PUSH/PULL PROCESSING, DYNAMIC RANGE, FILM SIMULATION, WHITE
  BALANCE, WB SHIFT, COLOR, SHARPNESS, HIGHLIGHT TONE, SHADOW TONE, NOISE REDUCTION, COLOR SPACE. There is no IMAGE SIZE
  or aspect item.

## Shots (FINE+RAW, stock 1.11, native IMAGE SIZE picker)

Tools: `reports/m82_tools/stock_raw.py` (jobs), `reports/m82_tools/stock_raw_measure.py` →
`reports/m82-prov/stock-raw/measure.json`. Every RAF is 33,236,480 B, camera id X100T, preview 1920×1280, RAFData
header 00005301, sensor [4936, 3296, 4944].

| Shot | JPEG frame = Exif | RAFData d4 code | RAFData crop pair | Q develop | REFLECT develop | Current size changed first |
|---|---|---|---|---|---|---|
| L 3:2 | 4896×3264 | 1 | 4896×3264 | 4896×3264 | 4896×3264 | L 16:9 set: 4896×3264 |
| L 16:9 | 4896×2760 | 2 | 4896×2754 | 4896×3264 | 4896×3264 | S 1:1 set: 4896×3264 |
| L 1:1 | 3264×3264 | 3 | 3264×3264 | 4896×3264 | 4896×3264 | M 16:9 set: 4896×3264 |
| M 3:2 | 3456×2304 | 1 | 4896×3264 | 4896×3264 | 4896×3264 | — |
| M 16:9 | 3456×1944 | 2 | 4896×2754 | 4896×3264 | 4896×3264 | — |
| M 1:1 | 2304×2304 | 3 | 3264×3264 | 4896×3264 | 4896×3264 | — |
| S 3:2 | 2496×1664 | 1 | 4896×3264 | 4896×3264 | 4896×3264 | — |

- Every developed JPEG is 4896×3264 with Exif 4896×3264 and identical pixels (SHA-256 of decoded RGB 687dd7d4…) for
  all seven originals, by Q, by REFLECT SHOOTING COND. and after changing the current IMAGE SIZE.
- The RAF on the card is byte-identical after every conversion.
- The RAF records the original crop (16:9: 4896×2754; 1:1: 3264×3264). Stock ignores it and develops the full 3:2
  sensor frame at L.
- The current shooting aspect never affects the output.
- **Not shot: S 16:9 and S 1:1.** The job list (`stock_raw.py` SHOTS) stops at S 3:2, so these two stock sizes are
  UNEXERCISED. L and M at both ratios, and S 3:2, all develop to L 3:2, so no different result is expected, but none
  is claimed. (Doc-only edit after the final regression, X100T_M82_REGRESSION.md.)

## Classification of B-25

**A: native compatibility.** Stock develops 16:9 and 1:1 originals to L 3:2, ignoring the recorded crop. The mod's
added ratios developing 4896×3264 (M81) is stock's own behavior, not an emulator defect (C). Crop-preserving
development stays an optional enhancement (B), not a correctness requirement. B-25 is closed as a defect and
reopened as enhancement E-25 (optional crop preservation, deferred).

## Unsuccessful attempts kept

- `m59-experimental/m82/src-failed-1.out`, `m60/qual80/m82-src-failed-1`: a 3,000-tick wait reached stock AUTO POWER OFF.
- `m59-experimental/m82/sr-failed-1`: M and S shots taken at L, because M80's modded IMAGE SIZE row counts were used
  on stock. Reshot with stock indices.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
