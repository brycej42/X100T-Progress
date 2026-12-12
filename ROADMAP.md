# Roadmap

Development proceeds in sealed milestones (each with a full regression run alone, an integrity check and a hashed record).
Nothing below involves a physical camera; hardware stays untouched until the evidence gates in
`docs/reports/X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` are met and separately authorized.

## Done (emulator)

| Milestones | Work |
|---|---|
| M1–M12 | Boot and live view, native menus, film picker, power cycle, playback, bracket, card films |
| M13–M39 | Memory-safety analysis of the candidate region (no safe region verified); recipe tools |
| M40–M42 | Emulator identity enforcement; the Unicorn code-buffer correction |
| M43–M45 | Native grain, halation and Color Chrome / FX Blue; image sizes; RAW+JPEG; bounded chart route |
| M46 | Sixth SHOOTING tab; FILM EFFECTS pages; right-aligned values |
| M47 | Halation SIZE and ULTRA; clarity (original approximations); C1–C7, RESET and recipe checks |
| M48 | Clarity cost halved (same output); FILM EFFECTS RESET; NR and tone extensions examined (blocked / not implemented) |
| M49 | Native RECIPES list on SHOOTING MENU 6 |
| M50 | SAVE CURRENT SETTINGS and FAVORITE RECIPES; card-film correctness; capture-header layout |
| M51 | Exact memory budget and layout checks; management code compiled for size |
| M52 | Film simulation accuracy: X100VI films carried relative to PROVIA |
| M53 | DUPLICATE RECIPE and DELETE RECIPE; the restart film discrepancy traced to the run harness |
| M54 | SET-UP navigation; LIGHT LEAKS engine (original) |
| M55 | Native LIGHT LEAKS page |
| M56 | Native FILM BORDERS under CREATIVE EFFECTS |
| M57 | Settings format 3 with migration; native DATE STAMP |
| M58 | NEGATIVE; ULTRAFINE and ULTRAFINE+RAW |
| M59–M63 | A newer FujiMod emulator qualified as an opt-in experimental build: repaired locally, keys calibrated, the mod loaded in it; RAW card persistence; stock RAW CONVERSION and keyboard mapped |
| M64–M68 | MONOCHROMATIC COLOR, UPDATE RECIPE, WB SHIFT across films; added and card films and effects in RAW CONVERSION; SETTING CONTROL; UNSELECT and COMPARE WITH CURRENT; menu capacity of 128 setting IDs; stock shooting controls checked |
| M69–M71 | Wireless module in the emulator; test scenes at the sensor; stock tone and NR traced to their hardware words; historical seal integrity |
| M72–M74 | Half-step HIGHLIGHT and SHADOW TONE, in menus, Q, C1–C7 and after restart; FILM SIMULATION BKT with all 20 films; continuous shooting |
| M75–M76 | Added aspect ratios in IMAGE SIZE and Q, with per-image Exif; a native text-entry screen; RENAME RECIPE |
| M77–M78 | NAME RECIPE; upstream emulator work integrated into experimental builds; the duplicate-name fix; VIGNETTE for development only. Sealed: 3,536 tests passed |

## Next

1. **Wireless in the emulator:** make stock host its access point, so a virtual phone can connect.
2. **Emulator supply-off (B-20)** after playback refusals and in PC AUTO SAVE.
3. **Playback of non-3:2 pictures:** RAW CONVERSION, RESIZE and CROP refuse after a 65:24 FINE+RAW shot.
4. **VIGNETTE** as a menu row, and **SMOOTH SKIN**, which fits the memory budget but needs a new driver.
5. **Carried:** card-fault recovery paths, C1–C7 names, framing guidelines and remaining-frames figures for added
   sizes.

Ranking and evidence: `docs/reports/X100T_NEXT_MILESTONE.md`; open blockers: `docs/reports/X100T_BLOCKER_DATABASE.md`.

## Publication

This repository is updated after each sealed milestone, from that milestone's sealed identity only. The held-back
files are added once their redistribution rights are established ([docs/HELD_BACK.md](docs/HELD_BACK.md)).

## Blocked

- **Grain TEXTURE:** the manual lists no options.
- **Extended noise reduction:** the emulator does not model noise-reduction pixels (B-02).
- **Framing guidelines, surround view, desqueeze:** the X100T's overlay drawing routine is not located (B-15).
- **Recipe EXIF in camera:** the capture buffer's capacity is unknown.
- **Movie and Wi-Fi:** not exercised.
- **All hardware work:** see SAFETY.md.
