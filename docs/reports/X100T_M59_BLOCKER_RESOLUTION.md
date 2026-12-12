# X100T M59: blockers, reproducers and exact state

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles. Upstream results cited below are their authors' and are marked upstream reported.*

2026-12-05. **No blocker was resolved.**

- Every reproducer was rerun in the approved environment with **stock firmware only** (`--control`: no patches) and gave the result below.
- The experimental environment could not build an X100T board, so none of these could be tried there (`X100T_M59_EMULATOR_QUALIFICATION.md` §3).
- No failure was hidden, retried silently or worked around.

| Blocker | Approved environment, M59 stock reproducer | Experimental environment | Upstream reported |
|---|---|---|---|
| **RAW card restart** | **Reproduced, stock only.** Step A (`m59-b-rawrestart2-a`): IMAGE QUALITY set to FINE+RAW through the native picker, one shot, stock power-off, media saved. Result: DSCF0001.RAF (33,166,848 bytes, sha e415bb1e…) and DSCF0001.JPG (sha f6a89484…); card image sha d70fa107…. Step B (`m59-b-rawrestart2-b`): cold boot from that card fails with `NativeError: SD write exceeds sparse allocation bound`. **Control** (`m59-b-rawrestart-a/-b`, JPEG only, the same procedure): the restart succeeds and takes DSCF0002.JPG. Until M59 this failure was recorded only with the mod (M53); it is now shown to be independent of the mod. Cause: the approved emulator's sparse card image | not run (no board) | none |
| **Movie** | **Reproduced as in M37** (`reports/m59-prov/blockers/movie-fn1.out`, stock M37 tool `movie_fn1.py`): Fn1 (stock MOVIE) → the image scaler START (mode 1, written by 0x9398a4) is refused: `scaler zero-chroma validity tags are unsupported`; source 720 × 408 at 0x74C3480, all 146,880 pairs zero-chroma. The warp refusal of route 1 (M37) was not rerun. No frames, duration, dimensions or audio exist to measure | not run | `d71918a7`, `056bef79` (itsties): the browser camera records DSCF0001.MOV, 3 s 60 fps with audio. Not reproduced |
| **Wireless screen** | Not exercised. The approved fork (`8ecd0309`) predates the MT5931 capability reply and virtual network (M36 decision, option A). M59 tried option C, a newer upstream in a separate tree; it builds, but the X100T board does not | not run | `e0fa9c3e` (itsties): a declared all-zero 20-byte capability reply reaches WIRELESS COMMUNICATION; the body is a placeholder, not chip data |
| **Focus model** | Not modeled. REC shows AF-S and the selector moves the AF frame (`m59-b-drive-keys`); no lens focus device exists in the approved graph (feature matrix), so AF and MF cannot be measured with controlled scenes | not run | `a098e639`, `056bef79`: one physical focus axis; focus is the lens unit's first motor; "positions and calibrations were measured in the emulator, not on a camera" |
| **Exposure model** | Partial. A stock P shot records f/2.0, 4 s, ISO 200 in EXIF (`m59-q-stock-jpeg`), while the live view shows SS and F as dashes (unmetered). The exposure is the emulator's default; no controlled-scene metering was established | not run | `056bef79`: P 1/640 f/5.6 ISO 200 on color bars in the wasm camera |
| **CL/CH burst** | **New exact reproducer.** The DRIVE button (catalog `drive_button`, debug key DRIVE) opens stock's drive menu: single frame, CONTINUOUS (CL 低速 / CH 高速), and the bracket and panorama rows (`m59-b-drive-menu`). With CL selected (continuous word 1) a held full press saves **no file**, with no refusal or fault: 2 s hold plus 14 s (`m59-b-burst-cl2`), and 1 s hold plus 54 s (`m59-b-burst-cl3`). The card stays empty and the panel shows live view without OSD throughout. Cause not established | not run | none |

## Continuous-drive bypass (requirement reconciliation)

- **Requirement (FujiMod, M44):** effect passes must not run on burst frames.
- **X100T mod:** the still pass skips when `ui_input_settings` +0x0c == 1 (`mod/x100t_still_effects.c`). That is the word M59 shows set to 1 by stock CL (`continuous_word` in `m59-b-burst-cl*`), so the skip condition now matches a live stock state.
- **Untested behavior:** a burst never reaches a saved frame in the approved emulator, so the bypass itself (no hook runs, all frames stock) **cannot be exercised**. CH, and CL with the mod installed, were not run. The inventory entry "Continuous-burst limitation of still passes" stays EMULATOR PARTIAL.

## Harness change for these reproducers

`still_effects.drive` gained one token, `BURSTn`. It does a half press, waits 2.5 s, then holds the full press for n seconds, releases, and waits 14 s. Native contacts only, with nothing read back into emulation; it is checked by `tests/test_m59_qualification.py::test_burst_token_presses_and_holds_in_order`. The first burst attempt (`m59-b-burst-cl`), made before the token existed, failed with `Physical key lacks one checked body input: BURST2` and is kept.

## Failed attempts kept

- `m59-b-rawrestart-a`: the navigation reached ISO AUTO SETTING (SHOOTING 1, row 1) instead of IMAGE QUALITY (row 3), so the pair became the JPEG-only control.
- `m59-b-burst-cl`: described above.
- Experimental boot attempts q1–q5 (`reports/m59-prov/experimental/`).

NO DEEP RESEARCH. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

**Correction (M60, 2026-12-05):** the RAW-card description above is superseded. A RAW+JPEG card restarts (`m60-r-rawrestart-noshot`); the refusal is the run card's 81,920-sector host sparse-allocation budget, reached by a second RAW write in the card's lifetime with or without a restart (`m60-r-raw-two-shots`). See `X100T_M60_RAW_CARD_PERSISTENCE.md`.
