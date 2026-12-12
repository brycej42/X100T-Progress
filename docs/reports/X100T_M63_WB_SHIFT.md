# X100T M63: WB SHIFT with added films

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05.

**Status:**
- **WB shift responds with the added film tested** (CLASSIC NEG), in the correct direction on both axes.
- The evidence is experimental (mod loaded by the M63 loader), on neutrals only.
- No code was changed: nothing needed correcting.
- Upstream `fb4c915358` was not used (permission unknown, absent).

## Method

- **Stock route:** SHOOTING MENU 3 → WHITE BALANCE → MENU/OK (AUTO) → MENU/OK opens the WB SHIFT grid (`m63-b-wbx` s07–s09: "R: 0 B: 0", then RIGHT gives "R: 1", "R: 2"); OK SET.
- **Sequence per session:** shot at (0, 0); RIGHT ×6 → R+6, shot; LEFT ×6, UP ×6 → B+6, shot.
- **Measurement:** `reports/m63_tools/jpeg_measure.py` → `reports/m63-prov/wb-provia-acros.json`, `wb-cneg.json`.

| Film (selected natively) | Shift | Mean R, G, B | R/G | B/G | Chroma |
|---|---|---|---|---|---|
| PROVIA (`m63-b-wb-provia`) | 0, 0 | 233.3, 235.1, 234.1 | 0.9925 | 0.9958 | 1.39 |
| | R+6 | 254.3, 232.1, 234.6 | **1.0958** | 1.0106 | 12.35 |
| | B+6 | 233.1, 231.9, 251.0 | 1.0053 | **1.0825** | 10.30 |
| CLASSIC NEG (`m63-b-wb-cneg`, s14) | 0, 0 | 243.7, 245.0, 244.4 | 0.9946 | 0.9973 | 1.00 |
| | R+6 | 252.5, 243.9, 242.8 | **1.0353** | 0.9953 | 4.92 |
| | B+6 | 244.3, 244.9, 249.5 | 0.9974 | **1.0187** | 2.79 |
| ACROS (`m63-b-wb-added-cbc`, s18) | 0, 0 | 237.5 ×3 | 1.0 | 1.0 | **0.0** |
| | R+6 | 241.6 ×3 | 1.0 | 1.0 | **0.0** |
| | B+6 | 237.5 ×3 | 1.0 | 1.0 | **0.0** |

## Interpretation

**Shift against cast:**
- Each film's zero-shift frame is near neutral (R/G and B/G within 0.6 % of 1). The shift is measured as the change from that frame, so it is separated from the film's own cast.

**Magnitude:**
- CLASSIC NEG responds less than PROVIA. Its whole frame sits nearer white (mean 244 against 234), where the film's tone curve compresses, and PROVIA's R+6 frame clips at 255 in its outer bands.
- The magnitudes therefore cannot be compared on this scene. The direction and the axis separation are correct for both films.

**Scene limits:**
- The experimental `bars` picture renders as a bright, near-neutral field. No skin tones or saturated colours were available, so the brief's controlled scene is **not met**.
- A mid-gray and colour scene is the next measurement.

**ACROS:**
- WB shift changes only luminance; chroma stays exactly 0.
- This is consistent with monochrome films discarding chroma after the WB gains. It is also why MONOCHROMATIC COLOR needs its own stage (`X100T_M63_MONOCHROMATIC_COLOR.md`).

**Approved emulator:** not repeated there in M63. The navigation was done in the experimental English UI.

**Not tested:**
- ETERNA, ETERNA BLEACH BYPASS, NOSTALGIC NEG and REALA ACE;
- card films;
- recipes and C1–C7 (the mod saves WB shift through profile settings `0x1ab`… in `mod/x100t_fx_recipes.c`; unchanged);
- RAW CONVERSION WB SHIFT with added films (blocked, `X100T_M63_RAW_CONVERSION.md`).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
