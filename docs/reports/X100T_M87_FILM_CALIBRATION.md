# X100T M87 — Twenty film simulations

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-23. **All 20 film simulations are preserved: the 11 stock films and the 9 added ones.** M87 changed no film table and no color matrix.

* With every M87 switch off, the build is **byte-identical** to M86's default (SHA-256 `3213823d…`). The film and effects engine files equal
  their sealed copies (27 of 27).
* One RAF was converted with each of the 20 films on the proposed default image and on M86's. **All 20 pictures equal M86's, no pixel differs**, and all 20 differ
  from one another (`reports/m87-prov/conversion/films.json`).
* Upstream's chroma change (a private upstream change) was measured on another camera and is **not applied**:
  this mod's films are already set relative to the X100T's own PROVIA.
* **Accuracy against real film or a newer Fujifilm camera is not claimed.** The emulated scene is not colorimetric (B-06).

| # | Question | Class |
|---|---|---|
| 75 | Twenty films preserved? | VERIFIED (emulator; engine and tables byte-identical) |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
