# X100T M80 — VIGNETTE qualification (Track F)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Approved emulator, approved runner, `--native`, current sources, chart scene.

* Runs: `reports/m80_tools/vignette_runs.py native`.
* Measurement: `reports/m80_tools/vignette_measure.py`, M79's unchanged functions; output `reports/m80-prov/vignette/measure.json`.

Each case is a STRONG run against its OFF twin, set through native keys.

**Classification: VERIFIED (emulator)** for the cases below. Camera not exercised (B-01).

## 1. Results

| Case | Runs | Pass report (grade, window) | Saved size | Outer-ring falloff (EV) | Band residual (EV) | JPEG bytes OFF → STRONG |
|---|---|---|---|---|---|---|
| ULTRAFINE | `m80-v-ultra-{off,strong}` | 3, 4896×3264 | 4896×3264 | 0.749 | 0.010 | 5,804,895 → 6,293,470 |
| ULTRAFINE + RAW | `m80-v-ultraraw-{off,strong}` | 3, 4896×3264 | 4896×3264 | 0.749 (JPEG); RAF stock | 0.010 | 5,804,895 → 6,293,470; RAF 33,398,784 / 33,408,000 |
| L 17:6 | `m80-v-l176-*` | 3, 4896×1728 | 4896×1728 | 0.690 | 0.033 | 3,283,282 → 3,428,206 |
| L 2.35:1 | `m80-v-l235-*` | 3, 4896×2080 | 4896×2080 | 0.690 | 0.029 | 3,762,179 → 3,966,779 |
| L 7:6 | `m80-v-l76-*` | 3, 3808×3264 | 3808×3264 | 0.793 | 0.009 | 3,814,328 → 4,196,996 |
| M 3:2 | `m80-v-m32-*` | 3, 4896×3264 | 3456×2304 | 0.749 | 0.010 | 2,649,497 → 2,832,985 |
| M 65:24 | `m80-v-m6524-*` | 3, 4896×1813 | 3456×1280 | 0.691 | 0.030 | 1,787,084 → 1,838,030 |
| S 3:2 | `m80-v-s32-*` | 3, 4896×3264 | 2496×1664 | 0.747 | 0.012 | 1,442,258 → 1,513,847 |
| S 65:24 | `m80-v-s6524-*` | 3, 4896×1804 | 2496×920 | 0.689 | 0.027 | 976,427 → 993,248 |

**Checks across the rows:**

* Every OFF run reports status 1, grade 0 and 0 passes, so the pass was skipped. Every STRONG run reports status 0, grade 3 and 1 pass.
* **ULTRAFINE**: the same 0.749 EV as M79's FINE STRONG.
* The largest file is 6,293,470 B, under a private upstream change's 12.29 MB.
* **Aspects** follow M79's geometry: crops wider than 3:2 measure 0.69 EV, as M79's L 65:24, and the taller 7:6 measures 0.79 EV.
* **M and S sizes:** the pass runs on the full-width engine plane before stock scales it. Its window is therefore 4896 wide, not the saved width.
  * For 65:24 the pass height is 1813 (M) and 1804 (S), not the L crop's 1808: stock's per-size crop on the full plane.
  * The falloff of the saved image equals the L figure for the same aspect.
* Corner and spread values are absent: the chart's black border leaves the corners too dark to measure, as in M79. The outer ring is used.

## 2. Not verified in M80

| Workflow | Status | Reason |
|---|---|---|
| RAW CONVERSION with VIGNETTE | UNEXERCISED | the approved runner cannot open RAW CONVERSION (M62, reproduced in M80); the experimental runner can (X100T_M80_NATIVE_PLAYBACK.md) but was not run with VIGNETTE |
| FILM SIMULATION BKT with VIGNETTE | UNEXERCISED | not run |
| Combinations beyond M79's every-effect run | unchanged from M79 | — |
| Recipe duplicate, update, rename, compare with a VIGNETTE recipe | UNEXERCISED | M79 verified recall and save only |
| Natural-scene set | UNEXERCISED | chart only |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
