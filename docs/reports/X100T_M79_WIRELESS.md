# X100T M79 — wireless (Track E)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Emulator only. No real wireless connection was made:

* every network peer is the emulator's virtual network;
* every address and name is synthetic;
* the only host socket is a loopback bridge.

Attaching a peer is not counted as a connection.

## 1. Result

| Control | Upstream | M79 outcome | Classification |
|---|---|---|---|
| A: smartphone join (a private upstream change, on main as `db4dcc22c`) | in builds 5-9 | not exercised in M79; M78 found that stock never hosts an access point. Upstream main has no X100T smartphone test | **unexercised** |
| B: virtual PC (a private upstream change, on main as `fcc9b2175` … `bb6c73380`) | in build 9 | exercised only inside Control C | development-only |
| C: PC AUTO SAVE (a private upstream change, on main as `dd65c6ea9`, `8ff0437b4`, `7ffc906e7`) | in build 9 | **a photo was retrieved**: upstream's own test `the_x100t_sends_a_photo_to_the_registered_pc` passes | **development-only** (upstream harness, stock firmware, candidate build 9 tree; not our runner, not with the mod) |

## 2. Control C in detail

Source: `reports/m79-prov/wireless/control-c.txt`.

**What ran:**

* the test file `crates/mcp-camera/src/camera/pc_auto_save.rs` (SHA-256 `8b072f28…02e2`), unmodified, on FujiMod main `406f443d`;
* command `cargo test --release -p fujimod-mcp-camera --lib pc_auto_save`;
* firmware library: this workspace (`x100t-111`, verified).

**What the test does:**

1. Boots the X100T 1.11 with a card holding one JPEG.
2. RESET WIRELESS SETTINGS, so DSCNAME is initialized.
3. PC AUTO SAVE SETTING → MANUAL SETUP: joins the synthetic access point "Phone" and finds the virtual PC "FUJIMOD".
4. Registers the PC, and asserts a `REGISTER` request arrived.
5. Starts PC AUTO SAVE from PLAYBACK MENU 3.
6. Imports through the PC's bridge to the camera's PTP port.
7. Asserts the received photo equals the card file byte for byte.

**Result:** 3 passed (X100T, and X70 twice), 0 failed, 0 skipped, 98.10 s. The test returns early with "skipped: the library holds no openable x100t-111" when the firmware is missing; no such line was printed.

**Why B-20 did not stop it:** the test presses keys throughout and imports within the AUTO POWER OFF window. M78's run idled 102 s after the scan's OK and met stock AUTO POWER OFF (`X100T_M79_B20_POWER_STATE.md`).

## 3. Not done

* PC AUTO SAVE in our experimental runner on build 9, with AUTO POWER OFF set to OFF first, and with mod outputs (largest mod JPEG 10.8 MB < 12.29 MB, M78).
* The smartphone workflow (association, DHCP, ARP, TCP, session, enumeration, retrieval, disconnect) on any build.

Both are ranked for M80.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
