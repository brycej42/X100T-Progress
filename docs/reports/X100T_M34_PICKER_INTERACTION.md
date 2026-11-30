# X100T milestone 34: picker interaction with a hidden current film (Gate 1)

*X100T research and development by Bryce Joles.*

2026-11-19. Emulator only. No code change.

**Setup.** Card `reports/m33-prov/cards/hide3.json` (hidden 0, 5, 202). Recall C1, so the camera is on Sepia (5, hidden). "Live" is the film setting read after each step (`fsim`). The mod's readback field is the last recall, not the live film.

| Run | Steps | Live film | Image plane | Rows after |
|---|---|---|---|---|
| `m34-pick-cancel` | open the shooting-menu picker (cursor on SEPIA), cancel | 5 → 5 | Sepia's | Sepia listed |
| `m34-pick-up` | open; UP to MONOCHROME+G; OK; reopen (cursor on MONOCHROME+G) | 5 → 10 → 10 | different (B&W green) | **Sepia still listed** |
| `m34-pick-up-back` | as above, then DOWN to the Sepia row; OK | 5 → 10 → 5 | Sepia's | Sepia listed |
| `m34-pick-q-dial` | Q: the film tile shows SEPIA; one dial step | 5 → 25 (card film 201) | Pro Neg. Hi base | — |

## Cursor behavior

- The stock picker opens on the current film, here the hidden Sepia, because the M33 fix keeps its row.
- UP and DOWN move one row.
- OK applies the film; DISP/BACK cancels it.
- The Q tile shows the current film's icon.
- In the emulator, one dial step moves **two** rows (5 → 24 → 25). This is the known detent gap: the firmware counts half-cycles, while the modeled detent is a full cycle (M29–M30). It is not a picker fault.

## Finding (not fixed; the brief allows no code change)

After a direct pick away from a hidden film, its row stays listed and selectable until the next recall or card load. The M33 fix rebuilds rows on recall only.

It is harmless: the row belongs to the film just left, and choosing it again works. But it is inconsistent with "hidden". The fix would be to rebuild rows on any film change, for example from the profile write hook. Recorded by `test_known_hidden_row_lingers_after_a_direct_pick`.

## Not exercised

- **Fn picker:** the Fn key has no checked mapping to FILM SIMULATION.
- **Custom (C1–C7 edit) picker:** no checked route to its film row.

Their row tables equal the shooting-menu and Q tables in every run (all four pickers identical), but their interaction was not driven.
