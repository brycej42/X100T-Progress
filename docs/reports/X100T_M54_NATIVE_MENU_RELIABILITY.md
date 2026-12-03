# X100T M54: native menu reliability (SET-UP navigation)

*Menu architecture as in M46. X100T research and development by Bryce Joles.*

2026-12-02. Evidence level: full emulated boots. Machine-readable: `reports/m54-prov/m54.json` ("navigation"). Sheet: `reports/m54-prov/sheet-navigation.png`.

## Finding: the harness's key sequence, not a regression

**Cursor values:** the menu cursor byte reads **0–5 for SHOOTING 1–6 and 9–11 for SET-UP 1–3** in the tab column.
- 6–8 belong to the PLAYBACK tabs, which this column does not show.
- `ROW<n>` in our drive scripts waits for the cursor to equal `n`, so `ROW6` (M53's attempt) can never be reached, and pressing DOWN inside the item column stays within the current menu.

**The control build** (`--control`: no mod code; our menu data still installed) shows the same numbering: stock's column has five SHOOTING tabs and three SET-UP tabs.

**M46's column is intact:**
- nine tabs;
- the window moves one slot on SET-UP 3;
- every tab is reachable.

| Run | Sequence | Cursors |
|---|---|---|
| `m54-n-column` | OPEN LEFT, UP ×3, DOWN ×12 (CURSOR, SHOW at each) | 0, 11, 10, 9, 10, 11, 0, 1, 2, 3, 4, 5, 9, 10, 11, 0 |
| `m54-n-column-stock` | same, `--control` | same |
| `m54-n-setup1`/`2`/`3` | OPEN LEFT **ROW9/ROW10/ROW11** RIGHT, then DOWN, SHOW ×7 | tab 9/10/11; SET-UP 1/2/3 pages shown |

**Working sequences:**
- SHOOTING *n* (1–6): `OPEN LEFT ROW<n-1> RIGHT`
- SET-UP *n* (1–3): `OPEN LEFT ROW<8+n> RIGHT`
- From SHOOTING 1, `UP` wraps to SET-UP 3.

**PLAYBACK 1–3** are in the playback-mode menu, not this column. They were not re-run in M54; M46 and M47 playback runs cover them.

## For a later recipe-naming milestone

SET-UP 3 lists **EDIT FILE NAME**, a stock text-entry screen (`reports/custom-run/m54-n-setup3/`). This screen and its buffer were not investigated in M54.

## Harness

- **Added:** the drive key `CURSOR`, which records the cursor byte.
- **Unchanged:** the approved emulator, and M53's power-off before `--save-media`, `--live-snapshot` and modeled cuts.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
