# X100T M53: the restart persistence discrepancy

*X100T research and development by Bryce Joles.*

2026-12-01. Evidence level: full emulated boots under the approved emulator, with media saved and booted again. No camera. Machine-readable: `reports/m53-prov/m53.json` ("persistence"), runs `m53-r-*`, `m53-f-*`.

## Finding

**Our harness saved media before stock persisted the settings.** No camera, film or capture defect is involved.

- **When stock writes:** stock X100T writes the shooting settings (the selected film among them) to NAND in its power-off sequence. Selecting a film, shooting JPEG or RAW+JPEG, and leaving the menu do not write it.
- **What `--save-media` did:** without `--halt`, it dumped NAND at the end of the run, mid-session. The dump therefore held the settings of the media the run started from.
- **Why ASTIA:** every run starts from `build7`, which was built with `FILM1` (ASTIA) as its first key and saved after a stock power-off.
- **M52's earlier statement:** "saving without a photograph keeps the film" was true only for runs that also used `--halt`. Without power-off, a run with no photograph loses the film as well.

## Evidence

| Save path (ETERNA 14; stock Velvia 3 as control) | NAND saved | Film after cold boot |
|---|---|---|
| No shot, no `--halt` (`m53-r-*-live`) | `3e222442…` for both films | **ASTIA (1)** for both |
| JPEG shot, no `--halt` (`m53-r-*-shot`) | `3e222442…` for both | **ASTIA (1)** for both |
| RAW+JPEG shot, no `--halt` (`m53-r-*-raw`) | `3e222442…` for both | boot refused (below) |
| JPEG shot, then `--halt`: stock power-off (`m53-r-*-halt`) | different per film | **kept**, shot pixel-identical |
| After the fix: JPEG shot, `--save-media` alone (`m53-f-*-shot`) | different per film | **kept**; shot pixel-identical to M52's ETERNA and Velvia |

The six images saved without power-off are byte-identical whatever film was chosen and whether anything was captured, so the choice never reached NAND.

**Ruled out:**
- the capture pipeline (no shot loses the film too);
- the film adapter (stock Velvia behaves the same);
- settings serialization and snapshot restoration (a powered-off save restores exactly).

**Cause:** snapshot generation in our harness.

## Harness fix (`src/x100t_dev/still_effects.py`)

- **`--save-media` now runs stock's power-off first** (as `--halt` does) and records `save_point: after stock power-off` in the run report.
- **`--live-snapshot`** keeps the old mid-session dump for anyone who needs it.
- **Modeled power cuts** (`RCUT…`, `CUT…`) are still saved where they stopped.
- **Recorded runs are unchanged:** tests replay them, so none was rewritten.
- **The approved emulator binary is unchanged.**

## Remaining limit: RAW+JPEG cards

A cold boot from a card holding a RAF is refused by the approved emulator's card model: `NativeError: SD write exceeds sparse allocation bound`.
- It happens with ETERNA and Velvia alike, before and after the fix (`m53-r-*-raw-b`, `m53-f-*-raw-b`).
- It is a limit of the emulator's sparse card image, not of the camera or the mod.
- The reproducers are kept. Restart persistence is verified for JPEG-only cards.

## Not covered here

- **C1–C7 recall and recipe application after a restart:** these follow the same stock power-off persistence. M47 and M50 restart runs used `--halt` and kept them.
- **Persistent settings files on the card:** SETTINGS.JSN and EFFECTS.BIN are written by the mod when they change, not at power-off. This was unaffected by the snapshot timing (M50).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
