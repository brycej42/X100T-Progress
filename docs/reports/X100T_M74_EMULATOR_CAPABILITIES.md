# X100T M74 — emulator capability audit

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Track F. Experimental build 4 (`_native.pyd` `376033b0…3058`, source `m59-experimental/src`) with the M63 runner (`experimental/m63_loader/run.py`). **This milestone made no emulator change.** The approved native module (`bd5b709e…`) was not modified. Every capability below was exercised in M74, or read in the experimental source, as cited.

## Capabilities used in M74

| Capability | Status | Evidence |
|---|---|---|
| Single full press (`SHOT`), one JPEG / RAF | Verified | `m74-d-a-single`, `m74-d-g-single`: pixel-identical stock and plan-f (neutral settings) |
| Genuine continuous shooting: one held full press in DRIVE → CONTINUOUS LOW / HIGH | Verified | `m74-d-{a,g}-{cl,ch}`: 16–17 frames from one 200 M-instruction press; LOW / HIGH confirmed on the DRIVE screen |
| FILM SIMULATION BKT: one press, three developments | Verified **with declared face results** | `m74-f-*`: three frames, FilmMode and sequence tag per frame |
| Face detector results | Declared, not measured on X100T | `--face-results empty` → `Board.open_camera(face_result_profile='empty')`; model `crates/emulator-exr2-isp-face/src/face_detector.rs`, latency 223,200 ticks (18.6 ms), measured on X-E2S (card 67), not on X100T |
| Power cycle in one process (`S:power_switch:OFF` ×24, `PO`) | Verified, with two runner corrections | `board.power_on` reopens with fresh RAM and **keeps only NAND and the card** (`crates/emulator-camera/src/open.rs`, `power_on`) |
| Stock settings written at power-off | Verified | the stock HIGHLIGHT anchor (0xca2d34) survives the cycle in stage A and stage G |
| Focus motor and sensor focus latch | Verified (read only) | `DEV:i2c-motor-bridge`; `crates/emulator-parts-sensor/src/sensor.rs` latches the focus at exposure (X100T_M74_RAW_INTEGRITY.md) |
| Manual focus (`S:focus_mode_selector:M`) | Verified | RAFs from plan-c, plan-d and stock are byte-identical |

## Runner corrections (harness defects, not emulator changes)

Pre-change copy: `reports/m74-prov/pre-change/run.py.m73`. The 9 loader tests pass after each change.

1. **Scene after power-on.** `power_on` rebuilds the capture sensor's external input as the catalog's 1×1 stand-in. A photograph after `PO` therefore saw a flat field (`m74-p-g-hl+1.5-flat`: JPEG mean 241, standard deviation 3.4). The runner now applies the run's `--sensor-scene` again after `PO` and records it as `sensor_scene_reapplied`.
2. **Physical controls after power-on.** The reopened session starts from the catalog's control positions. Dials, rings and selectors keep their positions on a real camera.
   * `m74-p2-a-hl+1-undialed`, a stock run with no mod, came out brighter after the cycle: image mean 127 against 95 uncycled.
   * The runner now re-asserts every position an `S:` step set, except the power switch, after the boot. It records them as `positions_reasserted`.
   * After the correction, each cycled photograph equals its uncycled twin pixel for pixel.
3. **Face results option.** `--face-results empty` (default off; earlier runs unchanged) passes the emulator's declared result profile and is recorded in `report.json`.

Inputs were not mutated. The firmware image, plans and installer are unchanged.

## Gaps found

| Gap | Effect | Handling |
|---|---|---|
| No face results by default | FILM SIMULATION BKT never completes, in stock and the mod alike (`m74-d-{a,g}-fbkt`, 9.9 G ticks, 0 frames) | Declared empty results, labeled as such; X100T latency unmeasured |
| Lens still moving at a single full press in AF-S | Guest timing changes the RAW (X100T_M74_RAW_INTEGRITY.md) | Manual focus for every pixel comparison |
| Power-on resets external inputs and control positions | Harness artifacts after `PO` | Runner corrections 1 and 2 |
| `DEV:` kinds for sensor capture DMA and ISP stages | Return no values (only `i2c-motor-bridge` and `exr2-isp-still-processor` answer) | Not needed for M74 conclusions |
| Card space and burst depth | Bursts stopped at 16–17 frames; the stopping cause was not traced | Reported, not claimed as a camera limit |
| Inputs within a page faster than the UI | Presses 4 M instructions apart outran the custom-setting pages (`m74-c-c2`) | Settled presses (`slow()` in `reports/m74_tools/runs.py`) |

## Not changed

No Rust source, native module, catalog, overlay or device model was changed. Experimental spill stays disabled. `--card-budget 327680` and the storage checks are untouched.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
