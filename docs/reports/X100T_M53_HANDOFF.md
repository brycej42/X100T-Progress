# X100T M53 handoff: recipe management, naming, persistence and capture metadata (2026-12-01)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- **M52 record:** `records/m52-end`, all 1,611 files verified. Identity `4c64a9b7…5f0d47`. Every older record is preserved.
- **Regression alone** (`reports/m53-prov/baseline/`):
  - 2,720 passed, 0 failed, 0 skipped;
  - 0 input mutations of 4,176;
  - 78 handled Unicorn reports at the M52 sites (one fewer at `exr2.py:853` than M52's 79);
  - 0 correction activations.
- **Integrity:** firmware, emulator `bd5b709e…`, correction `1df1d8e8…`, both FujiMod trees and Jake's checkout all OK. Taylor's 27 files unchanged.
- **Jake's checkout:** `<private rev>`; the 20 modified tracked files and 0 untracked files are identical to the sealed status. `origin/main` is `<private rev>` (moved by its owner).

## Results

| # | Area | State | Evidence |
|---|---|---|---|
| 1 | Restart discrepancy | **Resolved.** Our harness saved NAND before stock's power-off, the only point where stock persists the film. Media saved mid-session restored `build7`'s ASTIA, whatever was chosen or captured. Fixed: `--save-media` powers off first. ETERNA and Velvia now persist, pixel-identical | `X100T_M53_PERSISTENCE.md` |
| 2 | RAW+JPEG restart | Refused by the approved emulator's card model (sparse allocation bound) for any film; reproducers kept | same |
| 3 | Native naming | **BLOCKED.** Stock's character sets found (`0x13910f4`, `0x1390ec4`); the entry screen was not reached in emulation; default names kept; no keyboard built | `X100T_M53_RECIPE_NAMING.md` |
| 4 | DUPLICATE RECIPE | **Works (emulator):** a byte-identical copy as the next `RECnnnnn.JSN` through the verified save route; applies pixel-identically; persists | `X100T_M53_NATIVE_RECIPE_EDITOR.md`, `m53.json` |
| 5 | DELETE RECIPE | **Works (emulator):** stock's delete request `0x99a4a8`, verified gone; only that file; refused while a favorite references it | same |
| 6 | EDIT RECIPE | Not implemented; not exposed | same |
| 7 | Favorites | References unchanged; deletion of a referenced recipe refused, so no broken reference | same |
| 8 | Recipe EXIF | Still BLOCKED; no new probe (time box) | `X100T_M53_CAPTURE_METADATA.md` |
| 9 | Memory | Image 302,884 (+3,456), headroom 24,796; STATE to `+0x2c00` (`x100t_fx_manage`); scratch unchanged; spill off | same |
| 10 | Upstream (read only, `<private rev>`..`<private rev>`) | Jake's generic native recipe save and replacement work (`<private rev>`, `<private rev>`, `<private rev>`, `<private rev>`) and a recipe EXIF page (`<private rev>`), all 2026-12-01, touch no X100T path. Not copied; our duplicate and delete are independent | `git log` in Jake's checkout |

**Evidence:** 21/21 checks (`reports/m53_tools/check.py`).

**Inventory:** 65 entries, classes unchanged: 8 EMULATOR VERIFIED, 7 EMULATOR PARTIAL, 3 HOST ONLY, 15 BLOCKED, 32 NOT IMPLEMENTED. The recipe library stays EMULATOR PARTIAL (no native naming or editing); its note gains duplicate and delete.

**M52 films:** preserved. ETERNA and Velvia after the fixed restart are pixel-identical to M52's.

**Regression:** 2,748 passed, 0 failed, 0 skipped (`reports/m53-prov/final/`); 0 input mutations of 4,290; 79 handled Unicorn reports at the baseline sites (no unexpected or fatal faults beyond them); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).

## What changed

- `mod/x100t_fx_recipes.c`: DUPLICATE and DELETE (`fx_manage_*`); the rows published with the library.
- `mod/x100t_fx_settings.c` / `.h`: the two action rows (recognized by node), their texts and OK; settings `0x3ea`, `0x3eb`.
- `mod/x100t_still_entry.S`: `0x3ea` and `0x3eb` read as `0x3e8`.
- `src/x100t_dev/fx_menu.py`: `MANAGE_ROWS`, two nodes.
- `src/x100t_dev/still_effects.py`:
  - `manage_plan` (STATE + `0x2a00`) and `STORAGE_DELETE`;
  - the `--save-media` power-off fix and `--live-snapshot`.
- `src/x100t_dev/memory_layout.py`: the `x100t_fx_manage` block.
- `src/x100t_dev/custom_run.py`: `DUPLICATE_ROW`, `DELETE_ROW`.
- Tests: `tests/test_m53_recipes.py` (new); `tests/host/parser_host.c` (stubs).
- Reports: `reports/m53_tools/*`.

### Regression corrections

- `tests/test_m38_gates.py::test_m37_mod_unchanged_except_the_fix`: `M53_RECIPE_HUNKS`, 3 exact (M53, M52) pairs generated from the sealed M52 file. Each must be present exactly once and is reverted first. Reverting them reproduces the sealed M52 file byte for byte, then the M50, M49 and M47 hunks and the full M37 comparison run as before.
- `tests/test_m51_memory.py::test_state_blocks_fit_and_do_not_overlap`: STATE now ends at `0x2c00`. M51's 26 blocks are still checked to end at `0x29c0`.
- Pre-change copies of every changed sealed file hash to their M52 values (`reports/m53-prov/m52-record-check.txt`).

## Corrections and incidents

137. **M52's restart statement corrected:** "without a photograph the film persists" held only with `--halt`; the shot was never the cause.
138. **The first SET-UP survey assumed the tab column reaches row 6;** it does not. The second wrapped within SHOOTING. Both are kept in `reports/m53-prov/attempts/`.
139. **The eight `m53-r-*-b` boots built from sources mid-change** (DUPLICATE and DELETE in progress). Their builds compiled, and their results agree with the later fixed-harness runs on the final sources.
140. **The handled Unicorn report count varies 78–79** across identical regressions at the same three sites.

## Provenance note (M52 films)

`film_transfer.py` is our code. Its inputs are not ours to redistribute without permission:
- X100VI 1.31 factory film tables, extracted with Jake's extractor;
- X100T stock tables from the firmware;
- Jake's X70 Classic Negative calibration.

Publication must ship the code without those values, unless rights are established.

## Not done

- Native naming and editing; stock text-entry reuse.
- Interrupted and write-protected delete tests.
- RAW-card restart (emulator limit).
- Recipe EXIF.
- Unchanged blockers: Grain TEXTURE, smooth skin, extended NR, extended tone, F14, uncached bit, burst, movie, Wi-Fi, memory regions, exact modern film accuracy.

## Next: M54 (not started)

1. Reach SET-UP in emulation and locate stock text entry: buffer, limits, return.
2. EDIT RECIPE as a full page over a bounded working copy, saved as a new verified file then the old deleted.
3. Recipe EXIF: the JPEG destination's allocator.

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
