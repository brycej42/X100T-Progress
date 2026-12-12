# X100T M72 — multi-frame capture: first divergence (the private upstream repository issue a private upstream change, bounded)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Priority G. Emulator only. Stock X100T 1.11 (stage A), no mod.

## Question

In M59, CL continuous drive in the **approved** emulator saved no file. A held full press produced no capture, no refusal and no fault (`m59-b-burst-cl2`, `m59-b-burst-cl3`; X100T_M59_BLOCKER_RESOLUTION.md). a private upstream change reports multi-frame capture as incomplete upstream. M72 asks where a continuous capture first departs from a single capture.

## Runs (experimental build 4, `reports/m72_tools/runs.py` group `multi`)

| Run | Drive | Input | Result |
|---|---|---|---|
| `m72-m-single` | single (continuous word 0xca2710 = 0) | `SHOT` (full press 4 M instructions) | 1 JPEG; 1,897 bus transactions |
| `m72-m-cl` | DRIVE → CONTINUOUS (CL) (word = 1) | `P:shutter_button:full:800` (full press held 800 M instructions), then `UNTILJPG` | **70 JPEGs**; 83,503 bus transactions |

* Both runs use scene `m70-tone`, 1/500 s, f/8, ISO 200 and the M70 camera clock.
* The DRIVE path is M59's `m59-b-drive-menu`: DRIVE, one row down, OK.
* Each bus watch covers the still engine (FFF44000–FFF46100) and the live-view bank (FFF19000–FFF1A000), from just before the press. Neither run omitted any transaction.

## Findings

1. **Continuous capture completes in experimental build 4.**
   * 70 distinct JPEGs: each hash differs, and each is 1,376,569 bytes, the single shot's size.
   * EXIF DateTime runs from 09:00:07 to 09:00:32 of the run clock, about 2.8 frames per second, matching the X100T's CL rate of about 3 frames per second. EXIF 1/500 s f/8 ISO 200.
   * The still engine was programmed 70 times (writes to FFF44000), a median of 4,378,125 ticks apart.
2. **First divergence** (`reports/m72_tools/first_divergence.py`, `reports/m72-prov/multiframe/divergence.json`):
   * The two ordered streams are identical for the first **633** transactions: the live-view bank, programmed by pc 0x97e034.
   * At transaction 634, the single shot begins the still engine: FFF44000 ← 0x01000001, pc 0x97e034.
   * At the same point, CL first reprograms the live-view bank (FFF19000 ← 0x01111128, pc 0x97e034). Its first still-engine write follows later, at tick 104,948,901.
   * So the first difference is the continuous path's extra live-view reprogramming before each frame. Neither path refuses, and every still-engine programming is complete.
3. **The M59 blocker is specific to the approved emulator.** The approved emulator is not modified and was not re-run in M72. Its missing CL file is still unexplained. The divergence point to look for there is the live-view reprogramming before the first still programming. That is a starting point, not a cause.

## Limits

* These frames are a genuine held press in stock CL, not repeated single presses.
* The scene is static and the sensor model is deterministic. Decoded pixels of frames 1, 2, 36 and 70 and of the single shot are identical (maximum difference 0); the files differ only in metadata.
* Motion, AF and buffer limits are not exercised.
* The X100T's 3 frames/s figure is the published CL rate, not measured on this body. The emulator's rate is derived from the run's EXIF clock.
* No mod feature uses multi-frame capture, and none is added.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
