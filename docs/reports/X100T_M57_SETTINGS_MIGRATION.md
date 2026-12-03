# X100T M57: settings migration, recovery and downgrade

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-02. Format 3 is described in `X100T_M57_SETTINGS_V2.md`. All evidence here comes from host runs of the real state machine or from emulator runs on disposable card images. None is from a camera.

## Load order

1. Read `FXSETS.BIN` and `FXSETS.ALT` (format 3).
2. If **either** of them exists, they decide the load, valid or not, and the earlier files are not read. A damaged format 3 pair therefore never brings back older settings over newer ones.
3. Only when **neither** exists, read `EFFECTS.BIN` and `EFFECTS.ALT` (format 2, M45–M56; or format 1, a 44-byte `EFFECTS.BIN`, M44). The newest valid record is converted in RAM:
   - generation kept;
   - values 0–12 and the C1–C7 recipe names copied;
   - DATE STAMP (values 13–16) and every later value at its default (0).
4. Format 1 becomes the current set at generation 0.
5. A format 2 value past FILM BORDERS (indices 13–15) must be 0; otherwise that record is refused, because no earlier build wrote one.
6. The first save after a migration writes `FXSETS.BIN`. The earlier files are **never written again**, and nothing is deleted (stock has no delete or rename request that this code uses).

What stays where:

| Data | Where | Touched by migration |
|---|---|---|
| The 13 M56 values, the film | live values; the film is stock's own setting | values copied; the film is stock's |
| C1–C7 effect sets and names | the mod's settings file | copied |
| Hidden films, card films | `FUJIMOD/FILMS`, `FUJIMOD/SETTINGS.JSN` (`films.hidden`) | no |
| Favorites | `FUJIMOD/SETTINGS.JSN` | no |
| Recipes | `FUJIMOD/RECIPES` | no |
| Stock custom settings (C1–C7 stock values) | stock's storage | never |

## Results (host, `tests/test_m57_settings.py`, sanitizers on, 43 passed)

| Case | Result |
|---|---|
| Empty card | load −7 (missing), defaults; the first save writes `FXSETS.BIN` at generation 1, valid; no `.ALT`, no `EFFECTS` file created |
| Saves | alternate `.ALT`, `.BIN`, `.ALT`, …, generation +1 each; load takes the newest |
| Format 2, every value non-default, C1–C7 present and named | all 13 values, all seven sets and names kept; DATE STAMP 0; generation kept (41 → first save 42); both `EFFECTS` files byte-identical after the save |
| Format 2 with value 13 set | that record refused (−2); the other one loads |
| Format 1 | current set migrated; a value above format 1's range (strength 4) refused |
| `FXSETS.BIN` present but damaged, `EFFECTS.BIN` valid | −1, defaults: format 3 rules and there is no fallback |
| Damaged format 3 file (truncated to 300 bytes, empty, wrong magic, CRC, value count 33 or 0) | the other file loads; alone, −1 and defaults |
| A known value out of range (each of the 17) | record refused (−2) |
| A longer file | its first 512 bytes are one whole, checked record, and it loads |
| Values 17–22 written by a later build (value count 23) | preserved through a save, in every set; value count kept |
| Version 4 beside a valid version 3 | version 3 loads; read-only; save refused (−5); both files byte-identical |
| Version 4 alone | −4, defaults, read-only; save refused; nothing written |
| Short write (200 of 512 bytes) | −3; the previous file loads afterwards |
| Read-back differs | −3 |
| Open of the target fails | −7; no file changes |
| Power cut after 0, 4, 100, 508 or 511 bytes of the write | the previous generation loads; the next save replaces the damaged file |
| Power cut during the first save on a migrated card | `FXSETS.BIN` exists but is damaged: defaults, and `EFFECTS.BIN` is unchanged (see recovery) |

## Emulator (disposable card images; `reports/m57_tools/cards.py`, stage `migrate`)

See `X100T_M57_HANDOFF.md` for the run list and results. Every native M57 run also boots through a migration, because the base card `build7` holds format 2 `EFFECTS` files.

## Recovery

- **Damaged `FXSETS` pair:** the effects read as off. Choose them again, or apply a saved recipe; the next save writes a whole record. The earlier `EFFECTS` files still hold the pre-migration settings: deleting both `FXSETS` files on a computer makes the next boot migrate from them again.
- **Power cut on the first save after migration:** the same. `EFFECTS.BIN` and `EFFECTS.ALT` are untouched.
- **A later format on the card:** this build loads nothing from it and saves nothing. Use the later build, or delete the `FXSETS` files to start over from the `EFFECTS` files or the defaults.

## Downgrade

- An M56 build reads only `EFFECTS.BIN` and `EFFECTS.ALT`. It ignores `FXSETS`, so after a downgrade it shows the settings as they were **at migration time**. Changes made under M57 (including DATE STAMP) are not visible to it, and nothing breaks.
- If the M56 build then saves, it writes `EFFECTS`. Back on M57, `FXSETS` still exists and still decides the load, so M56's later changes are not taken over. Deleting the `FXSETS` files makes M57 migrate them.
- No silent truncation: M57 never writes a format 2 record, so it never drops values 13–16 into a smaller file.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
