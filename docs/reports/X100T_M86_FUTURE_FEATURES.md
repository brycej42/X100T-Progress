# X100T M86 — Features not built, and what each needs

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-22. Every row is emulator or host work. Nothing here may run on a camera while B-01 is open.

| Feature | Value to a photographer | What exists now | What it needs | Order |
|---|---|---|---|---|
| Smaller phone copies of the added ratios in their real shape | High | Cropped to 4:3 today; RESIZE OFF sends the whole photo (B-29) | Their own copy size at three stock sites | 0: a defect, first |
| FILM ROLL | High: a fixed film and count per outing | Host model and menu proposal, tested | A native page; the count hooked where stock finishes writing a photo | 1 |
| CUSTOM SETTINGS BKT as its own DRIVE entry | High | Works through stock's FILM SIMULATION BKT entry (X100T_M86_CUSTOM_SETTINGS_BKT.md) | A DRIVE row and a page to choose the three settings | 2 |
| Names for C1–C7 | High | Host prototype: 160-byte card file, stock name as fallback (X100T_M86_RECIPES.md) | The text-entry screen for these rows; load and save beside the settings file | 3 |
| HALATION, CLARITY and VIGNETTE in RAW CONVERSION | Medium | Skipped: no working memory is available then | A verified buffer during conversion | 4 |
| LINE and SEMI-TRANSPARENT framing | Medium | BLACK works on LCD and EVF | A way to draw on the display layer (B-15) | 5 |
| A larger GRAIN LARGE | Medium | Measured (X100T_M86_GRAIN.md) | About 100 KB, or a new design of 20 KB or less | 6 |
| GRAIN AUTO | Medium | ISO rule proposed | X100T noise measurements (B-02, B-01) | 7 |
| Framing guides, SURROUND VIEW | Medium | Stock's grid draws nothing in emulation | B-15 | 8 |
| Exact remaining-frames figure for added sizes | Low | A conservative figure is shown | B-16 | 9 |
| A DRIVE SETTING menu row (upstream a private upstream change) | Low | Nothing | Upstream is still a draft | 10 |
| NOISE REDUCTION beyond stock's range | Medium | **Blocked** | B-02: the emulator does not model it | — |
| Exposure accuracy, exposure tools | Medium | **Blocked** | B-06, B-07 and a real scene | — |
| Movie films | Medium | X100T_M86_MOVIE.md | A way to check encoded frames | — |
| Phone app sync (upstream a private upstream change) | Medium | Stock's own transfer works in emulation | An app, network code and permission to test it | — |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
