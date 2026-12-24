# X100T M81 — PC AUTO SAVE with genuine emulated photographs

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15/16. Build 10's tree (`m59-experimental/m81/src10`), `cargo test --release -p fujimod-mcp-camera`. Synthetic network values; the virtual PC's bridge listens on 127.0.0.1 at a free port. No real wireless connection, no external network.

**Classification: VERIFIED in the emulator** (registration, transfer, byte identity, already-saved skip). Desktop RAW development is not part of this and stays unverified.

## 1. Upstream's test, unchanged

`the_x100t_sends_a_photo_to_the_registered_pc` (synthetic marker JPEG): **1 passed in 31.7 s**, no "skipped" line (`m81/pc-test-1.log`).

## 2. M81 test with genuine files

`the_x100t_saves_captured_photos_m81`, appended to `pc_auto_save.rs` in src10 (local only; build 10's Python package does not include this crate, so pkg10 is unchanged). It copies a card directory to a fresh test card, registers the PC through native keys exactly as upstream's test, starts PC AUTO SAVE and imports everything offered, comparing each received file byte for byte with the card's copy. `X100T_M81_SAVED=1` runs the PC as already holding every photo.

Card (`m59-experimental/m81/pc-card`, hashes in `pc-card-sources.sha256`), all made by the emulated X100T with the mod:

| File | Origin |
|---|---|
| DSCF0001.JPG | L 3:2 (`m81-rsf-m-l32`) |
| DSCF0002.JPG | L 65:24 (`m81-rsf-m-l6524`) |
| DSCF0003.JPG | ULTRAFINE with VIGNETTE STRONG (`m80-v-ultra-strong`) |
| DSCF0004.JPG | ETERNA (added film, `cf-eterna`) |
| DSCF0005.JPG + .RAF | FINE+RAW 3:2 (`m80-raf-l32`), RAF 33,398,784 B |

Results (`m81/pc-test-2.log`):

* **New:** PTP/IP session with "X100T"; batch offered 6, total 6, saved 6; all six received, **each byte-identical** to the card (the RAF included); the camera closed the connection. Pass.
* **Already saved:** offered 6, total 0, saved 0, nothing transferred; the camera closed the connection. Pass.

The first attempt failed at camera open with "Invalid 8.3 name": the hash list was inside the card directory. It was moved out and both runs repeated.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
