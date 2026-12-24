# X100T M81 — native RESIZE of the added aspects (B-21)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Approved emulator and runner (`x100t_dev.launch … still_effects --native`), every action by native keys, playback hooks on (`X100T_PLAYBACK=1`). No camera.

**Classification: VERIFIED in the emulator (B-21 resolved).** The hooks stay opt-in (X100T_M81_PLAYBACK_ACTIVATION.md).

## 1. Cause of B-21

RESIZE builds its request at `0x1d2586c`, runs the resize engine (`0x1d25a38` → `0x1cfb42c`, completion `0x1cf57dc`), then the encode job `0x1d25698`, which calls the encoder setup `0x1d0bbec` at `0x1d25760`. The setup calls `0x1cb6ad0`, which looks the output size up with `0x1cb66fc(width, height, mode)` in the JPEG encoder size table at `0x1cbbe20`:

* rows of 12 bytes (width u16, height u16, mode u32, index byte at +8);
* 29 rows, then a (0, 0, 4, 0) terminator; ten unreachable rows follow it;
* 1664×1664 appears twice (index 13, then 39); the first match wins.

An unknown size returns 0, and `0x1cb6b2c` then halts in `b .` (a deliberate stop). That is B-21's stall: the trace run `m81-rs-l6524` reaches `0x1d25760` with 3456×1280 and never returns to `0x1d25764`; the 3:2 run continues through `0x1d257f0`. The index selects per-size quality words built at init by `0x1cb67d0` (RAM tables `0x18cd644`, `0x18ccfd4`, `0x18cc940`); it does not select dimensions. Capture reaches the encoder through `0x11696cc` / `0x1169d78` with stock sizes and is unaffected.

## 2. The change

* **`x100t_playback_encode_index`** (`mod/x100t_playback.c`), hooked at the two in-function BLs `0x1cb6b08` (stock word `ebfffefb`) and `0x1cb6c60` (`ebfffea5`), each verified before the write. It calls stock first. Only when stock returns 0 and the mode is 1 does it answer an **exactly listed** added size with the index of its stock frame (L, M or S of the same edge), or a 640-class output with the index of 768×512. Every other size, and every other mode, keeps stock's answer, including 0 (the halt), so malformed sizes are not admitted.
* **Exact recognition.** `playback_added[18]` lists the 18 added sizes (L, M, S × 65:24, 4:3, 5:4, 17:6, 2.35:1, 7:6). M80's generic shared-edge acceptance is replaced: `playback_base` answers only these. The RESIZE targets come from the table (`playback_target`): M and S give the added size of the same ratio exactly; 640 scales the ratio's L size to 768 or 512 with 16×8 rounding.
* **Correction of M80's test.** `tests/test_m80_playback.py` param `(2496, 928)` → `(2496, 920)`, marked *M81 correction*: an S capture writes 2496×920; 928 is listed nowhere and would halt the encoder.
* Host tests: `tests/test_m81_playback.py` (7 functions; the encoder table unchanged with 29 rows, every added size's index, the 640 outputs, six near-miss sizes answered 0, stock rows first-match, the hook words) and `tests/host/playback_host.c` (`erow`, `encode`). 35 passed with M80's tests.

## 3. Results (`reports/m81-prov/resize/measure-all.json`)

| Source | Target | Output (file and Exif agree) |
|---|---|---|
| L 3:2 | M / S / 640 | 3456×2304 / 2496×1664 / 768×512 |
| L 65:24 | M / S / 640 | 3456×1280 / 2496×920 / 768×280 |
| L 4:3, 5:4, 17:6, 2.35:1, 7:6 | M | 3072×2304, 2880×2304, 3456×1216, 3456×1472, 2688×2304 |
| M 65:24 | S / 640 | 2496×920 / 768×280 |

* Every output's best alignment against the source scaled to it is (0, 0): no shift, no crop.
* Coarse PSNR (both images at width 432): M targets 34.3–37.2 dB (stock 3:2 37.23); S 24.0–30.0 (stock 26.65); 640 18.3–20.7 (stock 20.67). The added outputs match stock's fidelity class.
* The encoder setup returned in every run. Screens: `reports/m81-prov/resize/m6524-list.png`, `m6524-done.png`.

Plan with the hooks: `reports/m81-prov/plan-m81` (code 314,604 B, 12 hooks, 136 rows).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
