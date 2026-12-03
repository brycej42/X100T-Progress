# X100T M48 handoff: photographic performance, FILM EFFECTS RESET and native recipe metadata (2026-11-30)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Results

| Area | State | Evidence |
|---|---|---|
| Clarity performance | **Done.** The pass fell from 1,038 M to about 540 M board instructions (−48 %); every effect together fell from 1,660 M to 1,163 M (−30 %). Output is byte-identical to M47: eight chart and RAW+JPEG runs (JPEG and RAF), plus 44 host comparisons | `X100T_M48_PERFORMANCE.md`, `reports/m48-prov/compare-clarity.json`, `tests/test_m48_clarity_host.py` |
| FILM EFFECTS RESET | **EMULATOR VERIFIED.** The RESET row on the FILM EFFECTS page opens stock's confirmation with our wording. OK resets the eight effects; CANCEL and BACK change nothing; the page refreshes at once; the reset persists across a restart; C1–C7 are kept; stock SHOOTING MENU RESET is unchanged. The effects-off chart is pixel-identical to M47's | `X100T_M48_EXTENDED_SETTINGS.md`, `reports/m48-prov/reset.json` (20/20), `reports/m48-prov/reset-sheet.png` |
| Native recipe EXIF | **BLOCKED.** APP1 has only 67 bytes of headroom, and the camera's metadata buffer capacity is unverified; there was no speculative expansion. The host path is unchanged | `X100T_M48_RECIPE_EXIF.md` |
| Extended NR | **BLOCKED.** The emulator models no NR pixels | `X100T_M48_EXTENDED_SETTINGS.md` |
| Extended tone | **NOT IMPLEMENTED.** No established reference beyond ±2 | `X100T_M48_EXTENDED_SETTINGS.md` |
| Inventory | 65 entries: 8 EMULATOR VERIFIED, 6 EMULATOR PARTIAL, 4 HOST ONLY, 15 BLOCKED (NR moved there), 32 NOT IMPLEMENTED | `reports/m48-prov/feature_inventory.generated.json` |
| M47 regression corrections | Reviewed; neither weakens an assertion (see below) | `tests/test_m38_gates.py`, `tests/test_parser_host.py` |
| Regression | 2,479 passed, 0 failed, 0 skipped; 0 input mutations of 3,746; 78 handled access-violation reports at M47's three known sites (exr2.py:779, exr2.py:853, harness_board.py:108); 0 correction activations; integrity OK | `reports/m48-prov/final/` |

### Source identity

- **Start:** M47's record, `sha256(records/m47-end/sources.sha256) = 8b892a3b…658f1f`.
- **End:** `records/m48-end`.

Six M47-sealed files changed, each only by M48's hunks (`reports/m48-prov/m47-record-check.txt`):

- `mod/x100t_clarity.c`, `mod/x100t_fx_settings.c`, `src/x100t_dev/fx_menu.py`: the pre-change copies in `reports/m48-prov/pre-change/` hash to the sealed values;
- `tests/conftest.py`, `mod/x100t_still_entry.S`: the hunks reverted in memory hash to the sealed values;
- `src/x100t_dev/still_effects.py`: the diff against a byte-identical copy of the sealed file, which has the same SHA-256 `c43b1a22…`, contains only the M48 hunks.

### What changed

- `mod/x100t_clarity.c`: restructured loops, the same arithmetic.
- `mod/x100t_fx_settings.c`: reset row detection, the dialog opener, the OK and BACK wrappers, the text substitution.
- `mod/x100t_still_entry.S`: the reset branch in `x100t_ok_entry`.
- `src/x100t_dev/fx_menu.py`: the RESET row and its texts.
- `src/x100t_dev/still_effects.py`: verified word writes at 0x19AAABC, 0x138C164 and 0x138C1D4, and the reset table at STATE + 0xB60.
- New: `tests/test_m48_settings.py`, `tests/test_m48_clarity_host.py`, `tests/host/`, `reports/m48_tools/`.

### Review of M47's two regression corrections

1. `tests/test_m38_gates.py::test_m37_mod_unchanged_except_the_fix` asserts each of M47's five recipe-source hunks appears exactly once and reverts it. It then still compares the result with the full M37 file, so the pin is as strict as before.
2. `tests/test_parser_host.py`:
   - `test_controls_this_body_lacks` still refuses d_range_priority Weak and Auto, clarity `'0'`, 6, −6 and 1.5.
   - The removed expectation ("non-zero clarity is refused") described pre-M47 behavior. M47 documented the change, and `test_clarity_is_applied_since_m47` asserts the new behavior for −5, −1, 1 and 5.

Neither weakens an assertion.

## Corrections and incidents

108. **Resumed after a usage-limit stop.** `reports/m48-prov/HANDOFF-IN-PROGRESS.md` is kept as written then; this file supersedes it.
109. **"Stock menu did not close" (m48-reset-probe5)** was first a key-sequence error: CANCEL returns to the choice list, so two BACKs are needed. With that fixed, it showed the real fault. Stock's confirmation leaves to state 6 (a SHOOTING-tab choice list), where our page's BACK no longer returned. The wrappers now restore the state saved when the dialog opened.
110. **SET-UP's RESET dialog** (machine 0x4C, screen 0x434) opened from our page but ignored UP (probe 3). The shooting menu is machine 0x4B, whose confirmation is state 8, screen 0x435. Stock's own OK action there (event 0xAB, 0x52) led to a fault in our context (probe 4), so on our row it is never sent.
111. **Wording:** the shooting confirmation's question is one text per custom slot (0x536–0x53C). After C3 was saved it read CUSTOM 3 RESET OK? until all seven were mapped.
112. **Reset check comparisons are on decoded pixels.** JPEG files differ outside the image data between drives. A run restored from a saved card also holds that card's photos, so the newest JPEG is compared.
113. **`still_effects.py` line endings.** The sealed M47 file is CRLF throughout (935 lines), and the current file is CRLF too. A first in-memory revert check failed only because of how the check rebuilt the text; the direct diff settles it.

## Not done

- Native recipe EXIF (blocked).
- Extended NR (blocked).
- Extended tone (not implemented).
- Grain TEXTURE (blocked).
- Smooth skin (undocumented).
- Burst, movie and Wi-Fi: not exercised.
- Hardware: nothing verified.
- Memory: the candidate region is unverified; F14 is UNKNOWN; the uncached bit is inferred.

## Next: M49 (not started)

1. Locate the capture-time Exif builder and measure its buffer capacity and write layout. This is the only path to in-camera recipe EXIF.
2. If NR is to be pursued: model or obtain reference NR output first. Nothing can be validated without it.
3. Tone half steps derived from stock's adjacent steps per film, with a reference for each film.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
