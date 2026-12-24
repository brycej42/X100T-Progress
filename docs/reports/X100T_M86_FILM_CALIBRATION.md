# X100T M86 — Film calibration

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. **All 20 film simulations are preserved: the 11 stock films and the 9 added ones.** M86 changed no film table, recipe or
color matrix.

* With M86's three additions switched off, the build is byte-identical to M85's default image (SHA-256 `7b1a638e…`). The film code
  itself did not change.
* All 20 films were converted from one RAF in the camera menus. All 20 pictures are distinct and carry the right film tag
  (X100T_M86_RAW_CONVERSION.md, section 6).
* Upstream's chroma correction (a private upstream change) was measured on an X-E2S and changes live
  view and movies only. **Not applied.** This mod's films are already set relative to the X100T's own PROVIA; the correction would
  count the sensor difference twice.
* **Accuracy against real film or a newer Fujifilm camera is not claimed.** The emulator's scene colors are not colorimetric (B-06).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
