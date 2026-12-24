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
| M77–M78 | NAME RECIPE; upstream emulator work integrated into experimental builds; the duplicate-name fix; VIGNETTE for development |
| M79–M81 | Native VIGNETTE; the emulator power-offs found to be stock AUTO POWER OFF; playback, RESIZE and CROP of the added sizes; PC AUTO SAVE in experimental builds |
| M82–M84 | Native SMOOTH SKIN; partial recipes; Thumb-2 and the playback hooks qualified and made default; task stack bounds |
| M85–M87 | Live-view masking of the added ratios; each bracket frame keeps its own film; CUSTOM SETTINGS BKT; C1–C7 names; favorite protection; phone copies in every ratio; -Oz. Sealed: 4,226 tests passed |

## Next

1. **FILM ROLL and FRAMING STYLE in the default image,** after more trials.
2. **Movie files (B-10):** only one frame in four reaches the encoder in emulation.
3. **The RAF preview correction in the approved emulator,** so conversions and stack measurements use one emulator.
4. **HALATION and CLARITY in RAW CONVERSION,** once a verified working buffer is found.
5. **Framing guides,** on the route the LINE style uses; the remaining-photos count for added sizes (B-16).
6. **Carried:** SMOOTH SKIN on licensed portraits, sensor noise (B-02), the optical viewfinder (B-30).

Ranking and evidence: `docs/reports/X100T_NEXT_MILESTONE.md`; open blockers: `docs/reports/X100T_BLOCKER_DATABASE.md`.

## Publication

This repository is updated after each sealed milestone, from that milestone's sealed identity only. The held-back
files are added once their redistribution rights are established ([docs/HELD_BACK.md](docs/HELD_BACK.md)).

## Blocked

- **Grain TEXTURE:** the manual lists no options.
- **Extended noise reduction:** the emulator does not model noise-reduction pixels (B-02).
- **Surround view, desqueeze:** not started; the optical viewfinder is not modeled (B-30).
- **Recipe EXIF in camera:** the capture buffer's capacity is unknown.
- **Movie and Wi-Fi:** not exercised.
- **All hardware work:** see SAFETY.md.
