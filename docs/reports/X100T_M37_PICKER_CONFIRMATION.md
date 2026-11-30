# X100T milestone 37: custom picker confirmation, save, recall and restart (Gate 1)

*X100T research and development by Bryce Joles. Emulator only; the mod (C in emulated RAM, inside the candidate) is loaded except in the `--control` run.*

2026-11-20. **The M36 fix was not changed. One new display defect and one emulator crash were found and recorded.**

## The state variables, as found (not assumed)

| Variable | Where it lives | Evidence |
|---|---|---|
| Live (active) film | stock profile byte **0xC97BDB** (`0xC97AE4 + 0xF7`, set 7) | profile reader `0x8a35b8` → handler `0x8a5cf0` for setting 0x193 |
| Film stored in C1…C7 | **0xC98A3E + 0x100·k** (`0xC97AE4 + k·0x100 + 0xF5A`) | the same handler; values at boot `[3, 20, 15, 14, 11, 13, 1]` match the slot list's icons for the visible films |
| Film highlighted in an open picker | stock's cursor over the mod's row table; shown by screenshot | M36/M37 screenshots |
| Pending edit | **the live set itself**: entering the C1 edit copies the slot's film into it (1 → 3), and leaving restores it (3 → 1) | `SLOTS` records |
| Confirmed slot value | the slot byte, written **only** by OK in stock's **SAVE CUSTOM SETTING "CUSTOM n SET OK?"** dialog, which appears on BACK after a real change with the cursor on CANCEL | P5: C7 1 → 26 exactly at the dialog's OK |
| Persisted value | NAND. The slot commit persists **without** a power-off; the live film persists only through a clean power-off | P4b (no power-off: C1 = 0, live back to 1); P4c (power-off: C1 = 0, live 0) |

The harness gained one **read-only** drive token, `SLOTS`, in `src/x100t_dev/still_effects.py`. It reads the live film, the seven slot bytes and `fsim` by inspection. Pre-change copy: `reports/m37-prov/still_effects.py.m36`.

## Results

| Run | Card | Action | Slot | Live after recall | Rows |
|---|---|---|---|---|---|
| `m37-c1-ok` / `m37-c1-cancel` | Velvia hidden; C1 recipe SEPIA | OK on Velvia / Cancel | C1 = 3 throughout | 5 (the recipe applies) | — |
| `m37-p1-hidden-ok` | Velvia hidden, no recipes | picker opens on **Velvia**; OK; leave (no dialog: nothing changed) | **C1 = 3 throughout** | **3** | Velvia listed once while current |
| `m37-p2-restart` | (P1's media) | restart; recall | C1 = 3, live 3 at boot | 3 | — |
| `m37-p3b-change-nohalt` | Velvia hidden | UP to PROVIA; OK; BACK → dialog OK | 3 until the dialog, then **0** | **0** | **Velvia gone** (neither current nor edited) |
| `m37-p4b` / `m37-p4c` restarts | (P3b / P3c media) | restart; recall | **C1 = 0** | 0 | — |
| `m37-p5-c7-card202` | nothing hidden | C7: DOWN×20 to card film 202; OK; dialog OK | C7 1 → **26** at the dialog | — | — |
| `m37-p6-hidden-card202` | (P5's memory) + 202 hidden | C7 picker opens on **card film 3 "Base pro-neg-std"**; OK; recall C7 | **C7 = 26 throughout** (persisted) | **26** | 26 listed while current |
| `m37-allhidden-c1` | every ID hidden | C1 picker: rows **Velvia (edited) and ASTIA (live at entry)** only | C1 = 3 | — | `[1]` after the edit |
| `m37-nohidden-c1` | none hidden | C1 picker | unchanged | — | full stock list |

**Order and duplicates.** Every run's rows are a subsequence of stock order, and no row repeats. All four pickers always carry identical rows.

**Boundaries:** PROVIA (first in stock order) as a target; Velvia (second) as a hidden stored film; the card films (last) as a hidden stored film. Sepia, the last built-in, was covered in M33–M36.

**C1–C7:** C1 and C7 were exercised (the C7 route uses `ROW6` in the slot list). C2–C6 use the same route and were not run individually.

**Cancel in the picker:** no change (`m37-c1-cancel`).

**Cancel in the save dialog:** BACK chooses CANCEL (the default). That returns to the edit page with the change still pending, so the edit cannot be left without OK (`m37-c1-change`: "Stock menu did not close"). This is stock behavior.

**Other pickers.** Fn1 = FILM SIMULATION, Q, and the shooting menu were re-verified in M36 against the M35 close hook. M37 changed no mod code, and the regression replays those runs.

**Dial.** One emulator click moves two rows (full quadrature cycle against the firmware's half-cycle events). The M37 sequences use UP/DOWN only. Nothing was changed.

## Defect found, not fixed (needs your decision)

With Velvia hidden, the **EDIT/SAVE CUSTOM SETTING slot list shows CUSTOM 1 with the PROVIA icon**, although C1 stores Velvia (`m37-c1-ok`, `drive-25-panel.png`). The other six icons are correct.

The data is intact; only the label is wrong. Stock looks up the icon in the mod's pruned row table, and a missing value falls back to row 0. Two fixes:

- (a) keep every C1–C7 stored film in the rows at all times, which weakens hiding;
- (b) keep them only while a custom-setting list is open, which needs menu-open detection the mod does not have yet.

## Emulator crash found (not a picker defect)

The change-to-PROVIA flow followed by recall, a shot and **`--halt`** crashed the **native emulator** (0xC0000005) at the start of the power-off sequence, twice, with identical logs. Facts (`reports/m37-prov/halt_crash.json`):

- The same flow without power-off is fine (P3b).
- The same keys **without the mod** (`--control`) power off cleanly (P3c).
- Other mod-loaded power-offs (P1, P5) are fine.

So it needs the mod, but the fault is inside the protected FujiMod native code. The root cause is not identified.
