# X100T M63: MONOCHROMATIC COLOR

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05. **Status: NOT IMPLEMENTED.** The documented controls and the chroma behavior are now established; the design is below.

## 1. Documented behavior (FujiMod manual, Color page, read 2026-12-05)

- **Location:** SHOOTING MENU > MONOCHROMATIC COLOR.
- **WARM-COOL:** -9 to +9. Positive is warm.
- **MAGENTA-GREEN:** -9 to +9. Positive is green.
- **Films:** MONOCHROME, MONOCHROME with a filter, and the ACROS films. The row is grayed for other films.
- **Output:** still JPEGs only.
- **RAW CONVERSION:** keeps the values the RAF was shot with.
- **SEPIA:** not mentioned.

## 2. Evidence (new, experimental)

- **ACROS discards chroma after white balance:** three ACROS shots at WB (0, 0), R+6 and B+6 have chroma exactly 0. The R shift changes only luminance (`X100T_M63_WB_SHIFT.md`).
- **Toning cannot ride on WB gains:** they are applied before chroma is cleared.
- **Stock MONOCHROME and SEPIA were not compared in M63.**
- The M62 register-table finding stands. No routine was identified that tones after the chroma stage.

## 3. Design for an original toning stage (not built)

- **What:** an original, bounded pass in our still-pass framework, after the film stage, active only for MONOCHROME (+ filters) and ACROS (+ filters).
- **Math:** it adds a chroma offset proportional to luminance weighting (protected near black and white), along two axes, warm-cool and magenta-green, at -9…+9.
- **Neutral:** (0, 0) skips the pass, so existing ACROS pixels are unchanged.
- **Memory:** no new full-resolution buffer (row pass, like CLARITY).
- **Storage:** two values in settings format 3 and recipes (`monochromatic_color_wc`, `_mg`), C1–C7, RESET.
- **Label:** an approximation, not FujiMod's implementation.

**Blocking decision:** where the native row goes.
- SHOOTING MENU 6 and FILM EFFECTS are full (7 rows).
- The manual places it in the SHOOTING MENU.
- A native grouping (for example a COLOR subpage) must be designed and verified before a row is added.

**Not done in M63, by priority:**
- the loader;
- WB SHIFT.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
