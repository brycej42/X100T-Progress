# X100T M64: framing guidelines (bounded)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. **Status: PARTIAL.**

| Feature | Classification |
|---|---|
| GRID 9, GRID 24, HD FRAMING | **stock camera feature: menu selection and storage observed in the experimental emulator.** The overlay in live view was not observed. |
| GOLDEN RATIO | **not implemented** (not a stock choice; no placeholder added) |

The experimental emulator was used opt-in only; it was not adopted.

## 1. Runs

**Setup:**
- Stage A: stock X100T 1.11 on experimental build 4, no mod.
- Runner: `experimental/m63_loader/run.py`, after `. ./m60/env60.sh`.
- Output: `m59-experimental/m60/qual64/`; step lists are in `*-steps.txt`.
- Each run takes about 40 s.

| Run | What it shows |
|---|---|
| `m64-e-nav` | Tabs: camera 1–5, then wrench 1–3. Six DOWNs from camera 1 land on wrench 2: FOCUS CHECK, SOUND SET-UP, SCREEN SET-UP, … (s09) |
| `m64-e-screen` | SCREEN SET-UP has 12 rows (wraps after FOCUS SCALE UNITS, s23 → s24). FRAMING GUIDELINE is row 9 (0-based), shown with the GRID 9 icon (s20) |
| `m64-e-framing-0/1/2` | FRAMING GUIDELINE opens stock's picker: GRID 9, GRID 24, HD FRAMING with their icons (`-1` s22). Each choice is set by OK, and the row then shows its icon: GRID 9 (`-0` s23), GRID 24 (`-1` s24), HD FRAMING (`-2` s25) |
| `m64-e-framing-1-disp` | GRID 24 set, then six DISP/BACK presses in shooting mode. Live view appears (s29, s32: the focus frame and stock's info). **No guideline is drawn** |
| `m64-e-disp-search` | UP from IMAGE DISP. reaches FOCUS SCALE UNITS (s13), so SCREEN SET-UP has no DISP. CUSTOM SETTING row. The later steps went off course (SELECTOR BUTTON SETTING opened, s17) and are not used |

## 2. Why the overlay was not seen

- Stock draws the guideline only in display modes that include it. On Fuji cameras the choice is made under DISP. CUSTOM SETTING, which is not in this firmware's SCREEN SET-UP.
- Finding where the X100T 1.11 enables it (another tab, or a fixed display mode) was beyond M64's bound.

**Next step:** search the remaining tabs for the display-content setting, enable FRAMING GUIDELINE there, and capture all three overlays.

## 3. GOLDEN RATIO

- Not one of stock's three choices.
- Adding it needs a fourth picker row plus a draw hook in stock's guideline routine. That routine is not yet located; the overlay above was never reached.
- Nothing was added. No nonfunctional placeholder.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
