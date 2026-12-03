# X100T M48: clarity performance

*Clarity is an original approximation written for this project. Grain and halation are Taylor Chapman's engines, used locally and unchanged. X100T research and development by Bryce Joles.*

2026-11-30. Evidence level: host (x86-64, ASan and UBSan) and full emulated boots of firmware 1.11 under the approved emulator. No camera.

## Result

The clarity pass costs about half of what it cost in M47. Every output byte is unchanged.

| Run (chart, 4896 × 3264, pitch 9888) | M47 pass | M48 pass | M47 ticks | M48 ticks | Output vs M47 |
|---|---|---|---|---|---|
| clarity 0 | 0.5 M | 0.5 M | 21,818 | 21,817 | JPEG identical |
| clarity +2 | 1,038 M | 538 M | 34,146,951 | 17,852,503 | JPEG identical |
| clarity +5 | 1,038 M | 538 M | 34,145,597 | 17,852,237 | JPEG identical |
| clarity −3 | 1,038 M | 541 M | 34,135,042 | 17,867,114 | JPEG identical |
| clarity −5 | 1,038 M | 539 M | 34,139,166 | 17,862,707 | JPEG identical |
| every effect (grain STRONG LARGE, halation ULTRA WARM MEDIUM, Color Chrome STRONG, FX Blue STRONG, clarity +3) | 1,660 M | 1,163 M | 54,511,422 | 38,238,501 | JPEG identical |
| RAW+JPEG, L 3:2, clarity +3 | 1,038 M | 540 M | 34,149,268 | 17,850,421 | JPEG and RAF identical |
| RAW+JPEG, S 1:1, clarity +3 | 1,040 M | 541 M | 34,140,607 | 17,855,039 | JPEG and RAF identical |

"Pass" is the board's instruction count from the still pass's start to its end, all cores, so it measures elapsed emulated work rather than the routine alone. Source: `reports/m48-prov/compare-clarity.json`, written by `reports/m48_tools/compare.py` from runs `m48-*` and `m47-*` in `reports/custom-run`.

- **Clarity alone:** −48 % (1,038 M → about 540 M).
- **Every effect together:** −30 % (1,660 M → 1,163 M). The saving is the clarity saving. Grain, halation and Color Chrome are unchanged.
- **RAW+JPEG:** the whole RAF is byte-identical, so CFA samples, its embedded preview and its metadata are all unchanged. The JPEG is unchanged too.
- **Camera-side scene** (`--film-scene 0.67`): no M47 run exists. OFF against +5 differs only in luma (11,546,803 of 15,980,544 pixels, at most 66 levels). Chroma's largest difference is 0. The pass costs 590 M because a natural scene has fewer zero-structure spans to skip. The arithmetic for any plane is covered by the host comparison.

## What changed

`mod/x100t_clarity.c` keeps M47's arithmetic: the same cells, box passes, Q formats and shifts. Three loops were restructured.

1. **Cell means.** Each cell's eight pixel pairs per row are summed in a register, then added to the cell's sum once. M47 updated the cell sum per pair. ARM listing: 10 → 5 instructions per pair.
2. **Per-pixel adjustment.** Between two cell centers, the interpolation numerator `band[i0]·(16 − wx) + band[i1]·wx` is linear in `wx`. It now steps by `band[i1] − band[i0]` per pixel and is shifted exactly as before. M47 recomputed both products and the cell indices per pixel. ARM listing: 61 → 27 instructions per pair.
3. **Zero spans.** A span whose two band ends are both 0 has a numerator of 0 throughout, which changes no pixel, so it is skipped.

`amount × CLARITY_GAIN` is computed once. The products stay below 2³¹, as in M47.

Instruction counts per pair come from clang `--target=armv7r -O2` listings of the M47 and M48 sources. M47's whole-pass estimate was stage 3 ≈ 487 M, stage 1 ≈ 80 M, band rows ≈ 17 M, boxes ≈ 4 M.

## Proof of identical output

- **Host:** `tests/test_m48_clarity_host.py` (44 tests). `tests/host/clarity_m47_reference.c` is byte-identical to the sealed M47 source; the test checks SHA-256 `1b86c812…5299117`. Both versions are compiled side by side with ASan and UBSan. Every output byte is compared on:
  - the chart plane for every amount from −5 to +5;
  - structured random planes for −5, −2, +1 and +5 at 4896×3264, 1000×700, 34×17, 18×18, 2×2, 6×40, 16×16 and 30×3, with padding bytes that must survive.
- **Emulator:** the eight runs in the table, byte for byte.

## Shared processing

No other stage was changed:

- Grain and halation are Taylor Chapman's engines. The authorization covers local use only, not modification for this purpose.
- Color Chrome's pass is already small.

No new allocation was made. Clarity's working set is unchanged: 377,088 bytes inside the 503,168-byte peak lease.

## Limits

- Emulated cost is not camera time. The X100T's real cycle cost is unmeasured.
- The lease and the candidate region are as in M47: unverified for hardware.
