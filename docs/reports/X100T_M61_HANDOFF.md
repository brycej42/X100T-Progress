# X100T M61 handoff: community feature integration, native naming and emulator input (2026-12-05)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

## Baseline

- `records/m60-end` verified before any change: 2,023 files, `sources.sha256` identity `53e594f7…`, `sha256sum -c` OK.
- All 42 historical record directories are intact. Their tree hashes are in `reports/m61-prov/records-before.json`.
- Older records differ only where later milestones edited working files. The M60 correction notes to three M59 reports are separate appended notes; the sealed M59 artifacts are unchanged.
- **Regression alone** (`reports/m61-prov/baseline/`):
  - 3,259 passed, 0 failed, 0 skipped;
  - 0 input mutations of 5,926;
  - 79 handled reports; 0 activations.
- Integrity OK:
  - firmware `8c84b29e…` (53,086,984 bytes);
  - approved emulator `bd5b709e…`;
  - runtime correction `1df1d8e8…`;
  - both FujiMod trees.
- Taylor's 27 files are unchanged. Jake's checkout (HEAD `<private rev>`) status is identical to `records/m60-end`.

## Results, in the brief's priority order

1. **Ledger** (`X100T_UPSTREAM_INTEGRATION_LEDGER.md`, `reports/m61-prov/integration_ledger.json`):
   - 78 records with every field the brief lists: all 65 inventory entries plus 13 candidates.
   - Classifications: ALREADY IMPLEMENTED 23, REFERENCE ONLY 22, BLOCKED 21, PERMISSION UNKNOWN 8, PUBLIC LICENSED SOURCE 3, AUTHORIZED FOR LOCAL USE ONLY 1.
   - Approaches: E 23, F 55.
   - Source availability is a separate field from permission.
2. **Native stock keyboard** (`X100T_M61_NATIVE_KEYBOARD.md`):
   - The X100T engine is mapped: dispatch, insert, DEL, cursor, initialize, character tables, seven fields with their buffers and lengths.
   - Driven natively through WIRELESS NAME and EDIT FILE NAME. Insertion, SET (stores setting `0xb0`/`0xb1`), BACK, parent restoration and reentry prefill all work.
   - Ties' implementation is permission unknown and absent locally, so it was not used.
   - **Not hosted by the mod:** its only established host is the wireless app's state machine.
3. **RENAME RECIPE: BLOCKED**, designed (`X100T_M61_RECIPE_NAMING.md`, `X100T_M61_RECIPE_PERSISTENCE.md`).
   - Limits come from native behavior (fields of 24/32/63 bytes; schema 63).
   - Policy: no silent truncation; a name with unsupported characters is not opened; cancel writes nothing.
   - The camera never re-serializes a recipe, and the host refuses unknown keys. A byte-splice rename with a staging copy is designed; atomicity is not claimed.
4. **Naming at SAVE CURRENT SETTINGS: BLOCKED** (same host). Designed so that cancel creates no file; the 32 / 255 limits are kept.
5. **C1–C7 names: BLOCKED** (`X100T_M61_CUSTOM_SETTING_NAMES.md`).
   - Storage chosen from evidence: favorite slots show their recipe's name; other slots get a compact mod-owned record in `SETTINGS.JSN`.
   - Format 3's 60 reserved bytes are too small. Stock records are untouched.
6. **Recipe editing and update-current:** not started (naming first). No update control exists.
7. **Key calibration** (`X100T_M61_INPUT_CALIBRATION.md`): **diagnosed.**
   - `0xBE0548` is 0 in the approved emulator too.
   - The X100T's configuration block lives at address 0. It is valid about 150 M instructions after REC (MENU/OK [352, 460]).
   - Upstream `LiveCalibration` refuses base 0 as "not loaded", and the X100T catalog lacks `cfgdata_location`.
   - The fix (P12) is recorded, not applied. Nothing was fabricated or disabled.
8. **Experimental mod qualification:** not reached (keys still refused there).
9. **RAW CONVERSION, WB SHIFT, MONOCHROMATIC COLOR, GRAIN TEXTURE:** not reached (the primaries are blocked). Permission unknown for a private upstream change parts.

**Body-specific audit** (`X100T_M61_COMPATIBILITY.md`):
- The menu node size and the profile ids 0x16e / 0x1d0 / 0x199 agree with ours.
- The reported `ui_input_settings` offsets are not consumed by our code. Our +0x5c / +0x68 come from X100T setters.
- No working code was changed.

**Memory** (`X100T_M61_MEMORY_ACCOUNTING.md`):
- 292,116 / 327,680 bytes, headroom 35,564; scratch lease 503,168; spill off.
- Verified by the hashes of all 58 `mod/` and `src/` files against `records/m60-end`.

**Screenshots:** stock keyboard only (`reports/custom-run/m61-k-name-set/drive-13/21/26-panel.png`, `m61-k-editname/`). No mod feature was completed, so none is claimed.

## Final regression (`reports/m61-prov/final/`)

- **3,259 passed**, 0 failed, 0 skipped, in 751.29 s. No test was added, changed or weakened.
- 0 input mutations of 5,979. The 4 differences are the run's own output files.
- 78 handled Unicorn reports, all at the baseline sites. One fewer than the baseline: `test_fresh_boot_restores_the_stock_card` gave 10 against 11, the variation already seen in M58. 0 correction activations. No unexpected or fatal faults.
- Integrity OK. Taylor's 27 files are unchanged. Jake's checkout status is identical to `records/m60-end`; its origin/main moved to `<private rev>` without a fetch by us.
- No file was edited while the regression ran.

## Changes since M60

- **Tools:** `reports/m61_tools/` (`integration_ledger.py`, `post_regression.py`, `write_end_record.py`).
- **Reports:** `X100T_M61_*.md` (9) and `X100T_UPSTREAM_INTEGRATION_LEDGER.md`; standing docs updated.
- **Runs:** `reports/custom-run/m61-k-*`, `m61-i-*`, with logs `reports/m61-*.log`.
- **Outside the workspace:** public FujiMod `main` `b317664a` fetched into `m59-experimental/m60-ref` only.
- **Unchanged:**
  - the mod source and image, settings format 3, M58 single execution, `--card-budget` and its 7 tests;
  - the firmware, the approved emulator, the M60 experimental build 3;
  - both FujiMod trees, Jake's checkout, Taylor's files, the publication workspace;
  - the inventory (13 / 7 / 3 / 15 / 27).

## Failed attempts preserved

- `m61-k-editname-control-failed` (ROW11 not reached under `--control`).
- `m61-k-pcautosave` (Wi-Fi MMIO refusal).
- `m61-i-cfgptr-failed-peek-format` (integer peek JSON).
- `reports/m61-i-cfgptr-failed-exists.log`.

## Contribution history

- Ties' acknowledgment of the hue-stage report is recorded as user-provided Discord evidence. It is not a source grant.
- `itsties/X100T-Progress` (Ties) is distinct from `brycej42/X100T-Progress` (ours).

## Upstream

- Metadata read only.
- No contact, issue, comment, pull request or permission request. No commits or pushes.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
