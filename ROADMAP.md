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
| M47 | Halation SIZE and ULTRA; clarity (original approximations); C1–C7, RESET and recipe checks. Sealed: 2,392 tests passed |

## Next

1. **Clarity cost:** reduce about 1 billion emulated instructions per shot by interpolating per cell span.
2. **FILM EFFECTS reset:** a native row in stock's confirmation style that sets the effects to OFF. Stock's SHOOTING MENU RESET keeps its semantics.
3. **Noise reduction and tone extensions** from the FujiMod manual's noise-reduction and tone pages, where the X100T pipeline allows.
4. **Recipe in EXIF**, in camera.
5. **Native recipe library browser**, as a RECIPES page only once it works natively.

## Publication

This repository is updated after each sealed milestone, from that milestone's sealed identity only. The four held-back
files are added once their redistribution rights are established ([docs/HELD_BACK.md](docs/HELD_BACK.md)).

## Blocked

- **Grain TEXTURE:** the manual lists no options.
- **Smooth skin:** not documented.
- **Movie and Wi-Fi:** not exercised.
- **All hardware work:** see SAFETY.md.
