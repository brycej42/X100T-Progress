# X100T grain performance

*FujiMod by Jake. X100T research and development by Bryce Joles.*

2026-11-05. `reports/grain_bench.py`, `reports/grain/benchmark.json`, `reports/grain/measurements.json`.

**Host numbers only. They say nothing about the X100T's processor.** No ARM version has been run, even under emulation.

## Host reference model

Full plane, 4896 × 3264, Python and NumPy, best of three.

| Setting | Seconds | Megapixels/s | Peak extra memory |
|---|---|---|---|
| Weak / Small | 1.18 | 13.6 | 57 MiB |
| Weak / Large | 1.94 | 8.2 | 57 MiB |
| Strong / Small | 1.17 | 13.6 | 57 MiB |
| Strong / Large | 1.81 | 8.9 | 57 MiB |

Peak includes a full 31 MiB copy of the plane, which an in-place embedded design would avoid.

## JPEG effects

Stock encoder under emulation, one PROVIA frame of the smooth synthetic test scene.

| Setting | File size | Against no grain | Residual std | Lag 1 | Lag 2 |
|---|---|---|---|---|---|
| None | 952,180 | 1.0× | 0 | | |
| Off | 952,180 | Byte-identical | 0 | | |
| Weak / Small | 4,310,397 | 4.5× | 1.08 | 0.55 | 0.13 |
| Weak / Large | 3,389,945 | 3.6× | 1.06 | 0.78 | 0.55 |
| Strong / Small | 5,489,745 | 5.8× | 2.00 | 0.62 | 0.15 |
| Strong / Large | 4,142,249 | 4.4× | 1.98 | 0.85 | 0.60 |

The size growth will be smaller on detailed photos, but stock's JPEG size targeting and buffers still need checking. Residual std is lower than the flat-gray model because the scene is dark and the hypothesis weight is low there.

Emulated latency is not reported: grain ran on the host while the emulator was stopped.

## Targets (proposed, not yet tested)

| Target | Value |
|---|---|
| Added shot latency | Under 1 s full resolution |
| Extra RAM | Line band only, under 256 KiB |
| Bursts and bracketing | No dropped frames |

## Next

Write the integer kernel in C, run it as emulated ARM on sample lines, and count instructions per pixel. An instruction count would still not be a hardware timing.

## X70 camera reference

Taylor Chapman's different engine measured 0.40–0.45 s per frame on two cores on a real X70, memory-bound at about 155 MB/s. That is a real result for that engine on that camera, and says nothing direct about this engine or X100T. See `X100T_GRAIN_RESEARCH.md`.

## Feasibility

**Unknown for X100T.** This engine's 7-tap separable filter is likely too costly for an embedded core, which is a judgment, not a measurement. The X70 result shows a table-based design can run on that family.
