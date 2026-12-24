# X100T M85 — FILM ROLL design, corrected (host only)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **HOST-ONLY.** Nothing is built into the mod or run in an emulator. The rules below are pinned by a host
reference model, `reports/m85_tools/film_roll_model.py`, and its 27 tests in `tests/test_m85_film_roll_model.py` (all
pass). A native implementation must reproduce them.

## 1. Correction of M84's count

M84 (X100T_M84_FILM_ROLL_DESIGN.md section 2) counted **one frame per written JPEG**, so a FILM SIMULATION BKT press used
three frames. That is wrong for a roll: a roll counts exposures, and an exposure is **one completed original acquisition
from the sensor**. The basis is M84's measurement (X100T_M84_CUSTOM_SETTINGS_BKT.md): FILM SIM, ISO and WB BKT write
three JPEGs from one image-input acquisition (15 transactions at 0xfff10000), while AE and DR BKT make three (45).

| Workflow | Frames | Why |
|---|---:|---|
| single: JPEG, RAW, RAW+JPEG | 1 | one acquisition, however many files it writes |
| FILM SIM / ISO / WB BKT | 1 | one acquisition, three developments |
| AE BKT, DR BKT | 3 | three acquisitions |
| CONTINUOUS | n | one per acquisition that completes |
| RAW CONVERSION, CROP, RESIZE | 0 | a new file from an existing one; no acquisition |

## 2. Rules

* **Commit point:** an exposure counts when its acquisition completes **and** at least one file from it is fully written.
* **Failed writes, full card:** an acquisition whose every file fails does not count; the roll stays where it was. A
  partly written series (AE BKT with the card full after frame 1) counts only the acquisitions that wrote a file.
* **Interruption and shutdown:** power off, battery removal or a crash during an exposure commits nothing. The record is
  written with its CRC in settings format 3, which keeps two copies; a torn record falls back to the last valid copy.
* **Recipe lock:** while a roll is loaded, film, effect and recipe changes are refused; the camera asks to unload.
  Exposure, focus, drive and image size stay free.
* **Review suppression:** image review after the shot is suppressed while a roll is loaded; playback stays available.
* **Display:** frames left in the Q menu and one native row (FILM ROLL: OFF / 12 / 24 / 36); no new drawing primitives.
* **End:** the last exposure ends the roll and restores the recipe that was active before loading. A bracket that
  crosses the end counts only up to the end.
* **Incomplete rolls:** unloading early marks the roll INCOMPLETE and keeps its count for the record. It is not
  resumable; a new roll starts at 0.
* **Sizes:** 12, 24 or 36; anything else is refused.
* **Storage:** unchanged from M84: one record in settings format 3, inside the existing 327,680-byte allocation. No
  new file and no new memory region.

## 3. The one native unknown

The mod has no proven per-acquisition event yet. The count source must not be the still pass's per-JPEG report
(M84's error) nor the DRIVE press counter (root 0xa9f944 +0x16BC counts presses, M84). M85 found that stock's still-pass
entry runs three times per JPEG, with identical arguments, and that developments interleave inside a bracket
(X100T_M85_CUSTOM_SETTINGS_BKT.md). So that entry is not an acquisition counter either. Locating a completed-acquisition
event is recorded with B-27.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
