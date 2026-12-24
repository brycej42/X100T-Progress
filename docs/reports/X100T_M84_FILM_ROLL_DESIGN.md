# X100T M84 — FILM ROLL design (host only)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **Design only. HOST-ONLY; nothing built or run.**

## 1. Purpose

A FILM ROLL fixes a recipe and a frame count, like loading a roll: every frame is shot with the roll's recipe until the
roll is finished.

## 2. Architecture

* **Storage:** one record in the existing settings format 3 (`FXSETS.BIN`) holds:
  * the roll recipe's library index and name hash;
  * frames total (12, 24 or 36);
  * frames shot;
  * a roll id.

  No new file and no new memory region. The record lives in the existing 327,680-byte allocation's settings
  buffers.
* **Apply:**
  * When a roll is loaded, the roll recipe becomes the active recipe through the existing ACTIVE RECIPE path.
  * Changing film or effects while a roll is loaded asks to unload it.
* **Count:** the still pass's existing per-JPEG report increments frames shot once per written JPEG. A FILM SIM BKT
  press counts three frames, as it writes three JPEGs. A failed write does not count.
* **End:** at the last frame the roll unloads and the previous recipe is restored.
* **UI:** one native menu row (FILM ROLL: OFF / 12 / 24 / 36) and a frames-left value in the Q menu. No new drawing
  primitives.
* **Persistence:** cold boot keeps the roll (settings format 3 and its CRC). A card change keeps it, because the roll is
  in the camera, not on the card.

## 3. Host tests to write first

* Record round-trip and CRC.
* Counting, with a bracket press counting three frames.
* Unload and restore.
* Malformed and partial records.

The native walkthrough comes only after M85's priorities.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
