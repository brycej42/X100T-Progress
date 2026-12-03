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
| M57 | Settings format 3 with migration; native DATE STAMP; 37,968 bytes of image headroom. Sealed: 3,146 tests passed |

## Next

1. **NEGATIVE** (C-41 inversion) on the FILM BORDERS page, with its own recipe key; its requirements are in
   `docs/reports/X100T_M57_HANDOFF.md`. Its instruction cost is to be measured first.
2. **A cheaper ORANGE LED glow:** the date-stamp glow costs about 2.7 times a plain stamp.
3. **Native recipe naming and editing:** stock's text entry (SET-UP 3, EDIT FILE NAME) was found and is unexplored.
4. **Recipe in EXIF**, in camera, once the capture buffer's capacity is identified.

## Publication

This repository is updated after each sealed milestone, from that milestone's sealed identity only. The four held-back
files are added once their redistribution rights are established ([docs/HELD_BACK.md](docs/HELD_BACK.md)).

## Blocked

- **Grain TEXTURE:** the manual lists no options.
- **Smooth skin:** not documented.
- **Extended noise reduction:** the emulator does not model noise-reduction pixels.
- **Recipe EXIF in camera:** the capture buffer's capacity is unknown.
- **Movie and Wi-Fi:** not exercised.
- **All hardware work:** see SAFETY.md.
