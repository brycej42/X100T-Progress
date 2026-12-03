# X100T M49 handoff: native recipe library and capture metadata (2026-11-30)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- **M48 record:** `records/m48-end`, 1,187 files verified. Identity `sha256(sources.sha256) = b594d5ee…3615`. Every older record is preserved.
- **Regression alone** (`reports/m49-prov/baseline/`): 2,479 passed, 0 failed, 0 skipped, 0 input mutations of 3,762; 78 handled Unicorn reports at the three known sites; 0 correction activations.
- **Identities** verified (`integrity.json`): firmware, emulator `bd5b709e…`, correction `1df1d8e8…`, both FujiMod trees, Taylor's sources (21 files).
- **Jake's checkout:** branch `main` at HEAD `<private rev>`, 20 modified tracked files, 0 untracked. Its `origin/main` tracking ref moved externally to `<private rev>` (was `<private rev>` at M48 end). That ref was only read, never fetched.
- **Development identity:** the workspace is not a Git repository. Its identity is the sealed record: start `records/m48-end`, end `records/m49-end`.

## Results

| Area | State | Evidence |
|---|---|---|
| Native recipe library | **Browse, select, apply and persist work.** RECIPES on SHOOTING MENU 6 is a stock choice list of the card's recipes. OK applies all or nothing; BACK changes nothing. Applied shots are pixel-identical to the same settings chosen by hand, and survive restart | `X100T_M49_NATIVE_RECIPES.md`, `reports/m49-prov/library.json` (33/33), `library-sheet.png` |
| Capacity | 32 native (the first by file name), 255 on the host | `X100T_M49_RECIPE_STORAGE.md` |
| Editing, naming, duplicating, deleting, favorite assignment, import, export on the camera | Not implemented. The host tools do these, and the card is the exchange | — |
| Favorites C1–C7 | Unchanged and verified: C2 → B_CC.JSN gives the browser's picture; the list marks favorites | m49-lib-c2 |
| Capture-time Exif | **Builder located** (still overlay, `0x1ca36d0` tag set; writers via copy `0x9c2f44`). The whole JPEG is contiguous in DRAM with APP2 straight after APP1. **Capacity not identified: in-camera recipe EXIF stays BLOCKED** | `X100T_M49_RECIPE_EXIF.md`, `reports/m49-prov/exif.json` |
| Upstream (read only) | 60 X100T commits since `<private rev>`: upstream's own port (USB RAM installer, films, a BSS placement claim); recipe EXIF on other bodies. Nothing copied | `reports/m49-prov/upstream-x100t.txt` |
| Inventory | 65 entries: 8 EMULATOR VERIFIED, 7 EMULATOR PARTIAL, 3 HOST ONLY, 15 BLOCKED, 32 NOT IMPLEMENTED (Recipe browsing HOST ONLY → EMULATOR PARTIAL) | `reports/m49-prov/feature_inventory.generated.json` |
| Regression | 2,535 passed, 0 failed, 0 skipped; 0 input mutations of 3,832; 79 handled Unicorn reports at the three known sites (exr2.py:779, exr2.py:853, harness_board.py:108); 0 correction activations; integrity OK | `reports/m49-prov/final/` |

## What changed

- `mod/x100t_fx_directory.c`: a second bounded listing (`FUJIMOD\RECIPES`, the first 32 by name).
- `mod/x100t_fx_recipes.c`: library load, labels, publish and `fx_library_apply`. The parser is shared through `parse_into`, so slot counters are unchanged.
- `mod/x100t_fx_settings.c` / `.h`: apply on OK (`FX_RECIPE_SETTING` 0x3e8), no row value, five row icons.
- `mod/x100t_still_entry.S`: 0x3e8 reads and translates as 0, and writes are ignored.
- `src/x100t_dev/fx_menu.py`: the RECIPES row, 32 reserved choices.
- `src/x100t_dev/still_effects.py`: library plan and report in STATE, and read-only `--scan-exif`.
- `src/x100t_dev/custom_run.py`: `RECIPES_ROW`.
- `adapted/x100t/icons/recipes_icon.py`, `recipes.gvff`.
- Tests: `tests/test_m49_library.py` (56). `tests/host/parser_host.c` defines the two new STATE symbols for the host build. `tests/test_m38_gates.py` gets the M49 hunks.

Every sealed M48 file that changed hashes, in its pre-change copy (`reports/m49-prov/pre-change/`), to the sealed value (`reports/m49-prov/m48-record-check.txt`).

### Regression corrections

`tests/test_m38_gates.py::test_m37_mod_unchanged_except_the_fix` pins `x100t_fx_recipes.c` to M37 except documented hunks.

- M49 adds `M49_RECIPE_HUNKS`: 12 exact (M49, M48) pairs, generated from the sealed M48 file.
- Each must be present exactly once and is reverted; reverting all twelve reproduces the sealed M48 file byte for byte.
- The M47 hunks and the full M37 comparison then run as before, so the pin is no weaker.

The first final attempt (`reports/m49-prov/final-attempt1/`, kept) had 1 failure (this pin) and 299 setup errors. The host harness compiles the mod sources as one unit, and two new static names (`library`, `library_entry`) clashed; they were renamed in `x100t_fx_directory.c` (output re-checked: m49-lib-cc-recheck is pixel- and counter-identical). The harness also lacked the two new STATE symbols.

## Corrections and incidents

114. **Pre-change copies written during the baseline run.** They landed under the frozen `reports/m49-prov`, were removed before the post-run freeze (0 mutations), and were recreated afterwards.
115. **The library plan was 86 words, not 80;** the reserved size is 88.
116. **The row icon table held four entries;** it holds five.
117. **The row showed the first recipe as its value;** the value is no longer drawn.
118. **`ROWn` moves at most 24 rows,** so the 40-recipe run steps through row 20.
119. **Card film 200 is a bare `base: classic-chrome` file.** It renders as PROVIA here, a pre-existing card-film behavior. The check is therefore equivalence with choosing card film 200 by hand.
120. **A run restored from a saved card holds that card's earlier photos;** the newest JPEG is compared.

## Not done

- Native create, edit, name, duplicate, delete, favorite assignment, import and export.
- A recipe settings view.
- Search and filter.
- In-camera recipe EXIF (blocked).
- Grain TEXTURE and smooth skin (blocked).
- Extended NR (blocked).
- Extended tone (not implemented).
- Modern film accuracy (partial).
- Burst, movie and Wi-Fi: not exercised.
- F14: unknown.
- Hardware: nothing verified.

## Next: M50 (not started)

1. SAVE CURRENT SETTINGS as a recipe file, and favorite assignment with a stock confirmation, through the verified settings-file write route.
2. Trace the capture JPEG buffer to its allocation and size.
3. A read-only recipe settings page.

No upstream contact. Publication of sealed M48 or M49 is a separate, approved step. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
