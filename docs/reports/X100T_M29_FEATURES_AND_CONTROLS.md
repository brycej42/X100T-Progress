# X100T milestone 29: hide-films complete in the emulator, command-dial calibration (Gates 3 and 6)

*X100T research and development by Bryce Joles. hide-films specification from FujiMod by Jake Teton-Landis (the private upstream repository `hide-films` (private source), read only, no code reused). Dial decoder data first published by itsties (fujimod #378).*

2026-11-19. **Emulator only. No camera.**

## Gate 3: hide-films for built-in films

**Change.** `mod/x100t_fx_recipes.c` (pre-change copy in `reports/m29-prov/x100t_fx_recipes.c.m28`):

- SETTINGS.JSN `films.hidden` now also accepts built-in film IDs 0–23 (stock and added films, by native value).
- Each picker table's base rows are copied once before the first publish (up to 40 rows, the bound is checked) and rebuilt from that copy on every publish, skipping hidden IDs.
- Kept as before: the film the camera is set to keeps its row, and card rows follow the visible base rows.
- A reload restores the copy first, so a different hidden set restores rows exactly.
- **No default hidden set.** FujiMod's default hides MONOCHROME, ACROS and SEPIA; this study keeps every row unless asked, as the brief chose.
- The host-built tables are unchanged; all filtering happens in the emulated mod at load time.

**Tests.** `tests/test_m29_hide_builtin.py`, 9 tests, replay tier. The runs are `reports/custom-run/m29-hb-*`; the cards are `base1.json` with SETTINGS.JSN changed only.

| Test | Result |
|---|---|
| No `films` key: every row, identical to M28 | pass |
| Hide 13 / {5, 7, 8, 9, 10} / {13, 201}: rows leave all four pickers, remaining order exact | pass (3) |
| Hide every built-in ID: only the selected film (1, ASTIA) and the card rows remain | pass |
| Hidden Classic Chrome recalled by C4: film 13 applies; readback and **JPEG patch means equal** the recorded `base1-c4` | pass |
| Hidden built-in returns when selected after a reload (pickers equal the full set) | pass |
| Card hiding and recipe recalls unchanged by the built-in change | pass |
| Tracker: only hide-films changes status | pass |

**Status.** `hide-films` → **EMULATOR_ONLY**, the only status change in M29. Tracker counts: **4 EMULATOR_ONLY / 52 NOT_IMPLEMENTED**. There is no on-camera HIDE FILMS page and no physical claim.

## Gate 6: command dial

**Established statically.** The firmware transition table (`0xb66c3c`) emits **one event per half quadrature cycle**:

- 3 → 2 → 0 or 0 → 1 → 3 produces result 1;
- 3 → 1 → 0 or 0 → 2 → 3 produces result 2;
- a full cycle produces two events.

Test: `test_firmware_table_emits_one_event_per_half_cycle_and_two_per_full_cycle`.

**Emulator limitation.** The native encoder (`emulator/testbed/body_keys.py` → native input graph) schedules a **full** cycle per modeled detent, returning to `rest_phase` 3. There is no half-cycle option in the key layer or the encoder options (`phase_ticks`, `rest_phase`). One modeled click therefore moves two Q rows (M28 test).

**Not changed, and why.** A one-click-one-row calibration needs two things:

1. a native encoder that rests at phases 3 **and** 0 (a change to the native fork);
2. evidence that the X100T's physical detents are half-cycle.

The firmware table is consistent with half-cycle detents, the common two-detents-per-cycle encoder. That is an **inference**. The physical detent count and rotation sense are **OFFLINE-REQUIRED** (camera or schematic). Following the brief, the dial is treated as a symmetric control until proven: the recorded probes move equal and opposite amounts in the two directions (M28/M29 tests).

**Correction to the brief.** Cursor `+0x1350` is the menu's active flag (0 closed, 1 open; M27 runtime tests). The menu row is cursor `+0x8`. The Q film tile used by the dial probes is separate from the menu cursor.

## Gate 6: the 83 unresolved values

`reports/m29_tools/unresolved_regions.py` re-sorts them by the M29 regions:

| Region | Values |
|---|---|
| Retained candidate | **46** (including 0x10BB480 = 0x5C3A41) |
| Excluded hazard bank | **37** |

All 83 stay **UNKNOWN**, with 0 dereferenced. The 8 exact readers are unchanged (5 non-pointer, 3 unresolved). No new evidence came from the dial work, since no value is a dial address.
