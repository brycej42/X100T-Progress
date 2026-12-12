# X100T M74 — explicit fractional RAW CONVERSION

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-10. Track E. **Status: not implemented. M73's design for capability B stands, and M74 adds no code to it. No RAF was modified, and no RAW metadata field was invented.**

## Carried forward (X100T_M73_TONE_RAW_CONVERSION.md)

* **AS SHOT develops the stock integer.** The RAF maker note records the stock anchor, and no field holds the half step. RAW CONVERSION AS SHOT therefore develops the anchor and does not reproduce a fractional-tone JPEG.
* **The conversion settings are temporary.** They live in the per-conversion block 0xcbf34c, written by stock's commit 0x1074668. That state ends with the conversion, so a half value that exists only during the conversion would need no RAF metadata.
* **The mod already marks development.** It sets `x100t_fx_tone_suspended` for RAW development, and the mixer then keeps every lookup at the anchor (M72).

## What M74 established that bears on it

* **The RAW samples do not depend on the tone setting.** In manual focus, plan-c, plan-d and stock RAFs are byte-identical (X100T_M74_RAW_INTEGRITY.md). M73's identical-CFA result now holds under a controlled focus, not only by matching timing.
* **The 5.27% CFA difference is closed.** It was focus timing, not development (X100T_M74_RAW_INTEGRITY.md). It was the only open question about the conversion's input.
* **Custom-setting pages show half steps natively.** The CUSTOM 2 edit page (SHOOTING MENU 3 → EDIT/SAVE CUSTOM SETTING) displays HIGHLIGHT TONE +1.5 (`m74-x-select-c2`, `m74-c2-c2`). That is the mod's half-step picker serving a second native page. RAW CONVERSION's own HIGHLIGHT / SHADOW TONE rows were not opened in M74.

## Not done, and why

The three facts B needs were not traced:

1. RAW CONVERSION's tone row setting IDs;
2. their commit offsets in 0xcbf34c;
3. the point where a conversion ends.

M74 spent its runs on the prompt's stated priorities: photographic integrity, persistence and film bracketing. Implementing B without these would mean guessing a setting ID and a lifetime, so nothing was implemented.

## Next experiment (unchanged)

1. Trace RAW CONVERSION's HIGHLIGHT TONE commit, as M65 did for FILM SIMULATION at 0x2d9.
2. Locate the conversion's end in 0x1074668's caller.
3. Prototype a conversion-only half value in an experimental plan, read by the mixer while `x100t_fx_tone_suspended` is set and cleared at the conversion's end.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
