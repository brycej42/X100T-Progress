# X100T M75: surround view and desqueeze (Track E), card films in FILM SIMULATION BKT (Track F)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Bounded investigations, static analysis only. **Status: not implemented (E); unchanged from M74 (F).**

## Track E: SURROUND VIEW and DESQUEEZE

**SURROUND VIEW** (BLACK, SEMI-TRANSPARENT or LINE outside the chosen frame):
- On the X70 it is a client of the same framing library as the guidelines (`surround-view` (private source), reference only).
- It draws masks through the canvas-packet routine, which has no X100T match (`X100T_M75_FRAMING_GUIDELINES.md`).
- It therefore has no verified drawing path on the X100T and was not added.

**DESQUEEZE (display)** corrects the live view for an anamorphic adapter:
- It uses the live-view scale hook. That has an X100T match: `display_apply_scale_layout` 0x96b078 from 0x1204fd8.
- Writing scale registers from a matched but unexercised routine would be an unverified change to live view, and M75 has no emulator run that shows the X100T's live-view scaler responding.
- Not added.

**DESQUEEZE JPEG** stretches saved JPEGs:
- It would need a resampling pass. M75 keeps a no-extra-resampling rule for the aspect crops and adds no full-resolution buffer, so this is out of scope.
- Not added.

Nothing was drawn host-side or presented as native.

## Track F: card films in FILM SIMULATION BKT

Unchanged from M74 (`X100T_M74_FILM_BRACKETING.md`):
- The bracket pickers list the 20 plan-f films.
- Card films are not offered, because their processing path inside a bracket is not established.

M75 adds no film and no bracket choice. The aspect crop itself is verified in brackets: `m75-p-fbkt` gives 3/3 frames at 4896×1808 with matching Exif.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
