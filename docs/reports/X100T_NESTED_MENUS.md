# X100T nested effect menus

*FujiMod by Jake. Grain, Halation and Color Chrome engines and row icons by Taylor (heytchap). X100T research, testing and development by Bryce Joles.*

2026-11-05. Evidence level: stock firmware under emulation, with the mod as emulated ARM and native key input. Nothing here has run on a camera. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY.**

## Result

| Row | Opens | Choices |
|---|---|---|
| GRAIN EFFECT | ROUGHNESS, SIZE | OFF / WEAK / STRONG; SMALL / LARGE |
| HALATION EFFECT | STRENGTH, COLOR | OFF / WEAK / MEDIUM / STRONG; WARM / RED / NEUTRAL |
| COLOR CHROME EFFECT | Its own list | OFF / WEAK / STRONG |
| COLOR CHROME FX BLUE | Its own list | OFF / WEAK / STRONG |

OK descends and confirms. BACK cancels one level at a time. Lists open on the current value, a parent returns to its last row, and a half-press leaves the menu with nothing stranded. Screens: `reports/nested-final/screens2-sheet.png`.

## How it works

Stock has real menu levels: event `0x10` descends and `0x11` ascends, with depth and history on stock's cursor. Stock's renderer does not draw a popup over a popup, though. Real child nodes navigated correctly but drew tab 1 behind a blank list (`reports/nested/n8`), and no stock screen uses that shape.

So a level change is stock's whole dispatcher (`0x107ec10`) run twice: it closes the popup, the row node's setting and lists are swapped, and it opens the row again. Every frame is a normal one-level popup.

| Stock behavior found | Consequence |
|---|---|
| The dispatcher's post-step `0x107e670` switches on the event | Replays inside the handler got the close step, so the dispatcher runs whole instead |
| Callers run `0x1077df0` on a nonzero result, using the original event | A handled OK takes the popup down, so the level change returns 0 |
| Callers snapshot the cursor with `0x8a1464` and restore it with `0x8a1488` on 0 | The snapshot is retaken after the reopen, or the highlight rolls back |
| `0x108e2b0` translates a setting to its child key | The cursor and each row's value both come from it; hooked at entry, for IDs `0x3e0`–`0x3e7` only |
| List icons are font glyphs inside stock labels | Our row's one grid draw (`0x19ebfe0`) becomes two pixel draws (`0x19aaac4`): icon, then label at +48 |

X100T's draw item is not X70's: from `+0x24` on, fields sit 4 bytes earlier, and the no-color value is `0xa4`, not `0xaa`. The final hook avoids that struct entirely.

## Hooks added

Each checks the stock word before patching. All are runtime RAM writes in the emulator.

| Site | Stock | Purpose |
|---|---|---|
| `0x107ec84` | BL `0xf5a894` | Level changes |
| `0x108e2b0` | `0xe92d48f0` | Current key for effect IDs |
| `0x19ebfe0` | BL `0x19aa858` | Row icon and label |

`0x19ebfe0` matched 31 of 33 surrounding instructions against X70; the next caller scored 3. `0x19aa858` and `0x19aaac4` match X70 over 150 and 234 words.

## Icons

40×30 GVFF vectors, added after the film icons in stock's bitmap catalog. `record[1]` carries the key, so they also appear in the column behind popups, replacing the NR badge the rows had inherited.

| Row | Source |
|---|---|
| GRAIN EFFECT | Taylor's speckle motif, unchanged |
| HALATION EFFECT | Taylor's glowing bulb, unchanged |
| COLOR CHROME EFFECT | Taylor's three discs, unchanged |
| COLOR CHROME FX BLUE | New for X100T: the same discs, one solid and two outlined. Taylor has no FX Blue icon |

Generated once by `adapted/x100t/icons/generate.py`, with `shapely` in a throwaway ignored venv (`.icon-venv`). Runs only read the `.gvff` files. The artwork stays local.

## JPEG verification

19 runs, all reached by native keys (`reports/nested-final`, `reports/nested_compare.py`).

| Check | Result |
|---|---|
| Values match the keys pressed | 19 of 19 |
| Nested pixels against the flat-row run with the same values | 11 of 11 equal, 0 differing values. Those flat runs were checked against the engine |
| Each of 14 selections against Off | All differ |
| 11 sibling pairs | All differ; smallest 1,952,394 values (Halation Weak and Medium) |
| BACK at every level | 0 saves, equal to Off |
| RED on ACROS | Chroma 66–234. WARM on ACROS stays 128 |

| Choice | JPEG bytes |
|---|---|
| Off | 1,268,221 |
| Grain Weak Small, Strong Small | 5,260,361; 8,157,477 |
| Grain Weak Large, Strong Large | 4,765,302; 7,269,890 |
| Halation Weak, Medium, Strong (Warm) | 1,292,189; 1,330,347; 1,369,304 |
| Halation Strong Red, Neutral | 1,441,691; 1,258,176 |
| Chrome Weak, Strong | 1,309,240; 1,343,480 |
| FX Blue Weak, Strong | 1,370,452; 1,424,258 |

Moving the translation hook to its entry came after this grid. `all2` and `back2` reran on the final build with the same sizes, 3,810,074 and 1,268,221; the other 17 were not rerun. That hook answers only for effect IDs and does not touch image code.

## Persistence

`FUJIMOD/EFFECTS.BIN` is unchanged: magic `FXS1`, version 1, 44 bytes. Values 6–7 hold parent cursors in RAM and are always written as 0, so old and new files have the same form.

| Case | Result |
|---|---|
| Set all six, stock auto power-off, cold boot, no menu use | `[2,1,2,1,1,2]` restored; frame after boot equals the first, 0 differing values |
| File saved by the flat-row build | Loads, `[2,0,0,1,0,0]` |

**Correction:** the earlier flat-row `cold_boot_vs_first` compared `DSCF0001.JPG` with itself, because the second run inherits that file from the card. Only the size of its second frame was real evidence. The nested check compares the frame shot after the cold boot.

## Card failures

| Case | Result |
|---|---|
| Wrong magic, version or checksum; garbage | Refused, all Off, stock-size JPEG, file not rewritten |
| Value out of range with a valid checksum | Refused (-2), same |
| File cut to 0, 16 or 43 bytes | Refused, same |
| No card | Load and save report status 2; no crash; choice kept in RAM |
| Full card | Save reports status 3; no crash |
| Camera memory with a different card | Status 6, all Off, stock-size JPEG |
| Card removed while on | Stock powers down: `supply off`, power hold released |
| Power cut 0, 100k, 300k instructions into a save | Old values |
| Power cut at 600k | File absent, all Off |
| Power cut at 1M, 5M | New values |
| Write-protected card | **Unknown.** Locked mid-session the emulator refuses the command; locked at boot, the menu does not open |

A cut never gave a partial record, but the 600k case loses the previous settings. Writing to a second file and renaming would close that window; it is not done.

The mod writes only that file, through stock's storage calls. These cases were built from real saves, and only the settings file was edited. A full comparison of every other card file was not run.

## Regressions

The film picker opens and steps, and Q opens, on the native build. Hook words stayed in place at the end of every run that recorded them.

Stock playback refuses at `0xfff85044` with fast key timing, with and without the mod (`play-stock`, `play2`). That is the provisional charge model, not this work.

## Spacing

Labels fit with no wrapping. Values sit in a column left of stock's, inherited from the NR text metrics. `COLOR CHROME FX BLUE STRONG` is the tightest row, and the selected row's arrow still clears it.

## Settings interface for C1–C7 and recipes

Not implemented. Rows are data in `fx_menu.py`; the record is one values array, with `pack` and `unpack` taking a record. The planned shape:

- Version 2: a header plus eight value sets, the current one and C1–C7. Version 1 reads as the current set.
- Stock's custom load and save select a set. This needs a study of stock's C1–C7 events first.
- A recipe becomes a named value set, extended by the Film Editor's fields.

## Verified, inferred, unknown

| Item | Level |
|---|---|
| Navigation, values, JPEG effect, persistence, failure handling | Verified under emulation |
| Bank 0 and 2 hooks persist | Verified in emulated sessions; the banks do not overlap (`sd-boot.json`) |
| Stock would not reload a bank in other modes | Unknown: movie, Wi-Fi and USB not run |
| I-cache coherence for patched code on a camera | Unknown. The emulator has no cache |
| Real timing of two dispatcher runs per key | Unknown |
| Real card behavior | Unknown |
