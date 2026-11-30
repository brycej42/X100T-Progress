# X100T milestone 11: storage recovery

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Simulated faults in the emulator. **No claim of physical power-loss atomicity.** Failure model: the emulated card writes whole sectors in order and stops at the instruction where the run is cut; whatever sectors were written stay written. Real cards may buffer, reorder or tear writes.

## Effects persistence: first save on a blank card (new)

Card with no `FUJIMOD` folder; grain Off → Weak; cut n instructions after the save starts; fresh boot from the cut media (`fcut*`, `fcut*-boot`).

| Cut | Store at the cut | File on the card | Next boot |
|---|---|---|---|
| 0 | Saving | None | Defaults (no record), status 6 |
| 300,000 | Saving | None | Defaults |
| 1,000,000 | Saving | `EFFECTS.BIN` complete | Generation 1 accepted after verification |
| 2,000,000 | Saved | `EFFECTS.BIN` | Generation 1 |
| 5,000,000 | Saved | `EFFECTS.BIN` | Generation 1 |

No partial record was accepted; verification failures 0 in every boot (VERIFIED THROUGH EMULATION).

## Effects persistence: replacing an existing record (milestone 10)

Ten cuts from 0 to 5,000,000 instructions: nine kept generation 30, one gave generation 31, never a partial record (`X100T_STORAGE_FAULT_QUALIFICATION.md`).

## Other required cases

| Case | Result | Evidence |
|---|---|---|
| Before file creation | No file; defaults | `fcut0` |
| After the first record | That record | `fcut1000000` and later |
| During a second-record update | Previous record survives | M10 cut series, `fc-blank-twice` |
| After write, before flush or close | Accepted only if the record verifies | `fcut1000000` |
| During card film discovery | A load writes nothing to the card | `readonly10.json` (M10) |
| During a custom-slot recall or recipe application | Recall writes stock's profile in NAND, not the card; stock commits NAND at its own power-off | Not cut this milestone (UNKNOWN for a cut mid-recall) |
| Card read error | **BLOCKED**: `X100T_M11_SD_ERROR_RESEARCH.md` | |

## Fresh-card first save

Not a defect: `X100T_M11_FRESH_CARD_SAVE_TRACE.md`.
