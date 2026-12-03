# X100T M51 handoff: memory architecture, mod capacity and future expansion (2026-12-01)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- **M50 record:** `records/m50-end` verified. Identity `sha256(sources.sha256) = 6d40ac59…a127be`. Against the M51 working files, only the two intended files differ (`still_effects.py`, `conftest.py`). Both pre-change copies hash to their sealed values (`reports/m51-prov/m50-record-check.txt`).
- **Regression on M50 sources** (`reports/m51-prov/attempts/baseline-attempt1/`): 2,607 passed, 0 failed, 0 skipped; 79 handled Unicorn reports at known sites; 0 activations. Its one input mutation was our own `reports/m51-prov/spill-static.txt`, written into a frozen path during the run. No source or test changed. The rule is now strict: nothing is written to frozen paths during a regression.
- **Identities:** firmware, emulator `bd5b709e…` and correction `1df1d8e8…` verified.
- **Jake's checkout:** HEAD `<private rev>` on `main`, 20 modified tracked files, 0 untracked; read only. `origin/main` is `<private rev>`, moved by its owner.

## Results

| # | Area | State | Evidence |
|---|---|---|---|
| 1 | Exact budget | Section by section and symbol by symbol, per object | `X100T_M51_MEMORY_BUDGET.md`, `reports/m51-prov/budget.json` |
| 2 | M50's +24,448 bytes | Explained: recipes code +18,098 (save serializer inlined: 7,124), recipes state +4,680, settings +1,200, directory +444, entry +32 | same |
| 3 | Footprint | **−23,072 bytes:** management sources at `-Os`; image 322,500 → 299,428; headroom 5,180 → **28,252**. No function removed | same |
| 4 | Output and performance | **Identical:** 8 default runs equal their M49/M50 originals (pixels, RAW, values, counters); saved recipe and SETTINGS.JSN byte-identical; pass cost within 0.5 %; playback and power-off complete | `reports/m51-prov/m51.json`, 33/33 |
| 5 | Upstream's `0x2488000` range | Static analysis inconclusive. **0 records** in 3 watched scenarios plus the rest-of-range run; positive control works. **UNKNOWN for hardware** | `X100T_M51_ADDITIONAL_REGION.md`, `spill-watch.json` |
| 6 | Spill experiment | Emulator only, opt-in (`X100T_FX_SPILL=1`). Image 108,081 bytes; 5 runs equal the default; writes only inside its extent | same |
| 7 | Architecture | Allocation classes, region owners and lifetimes, resident and per-pass state, growth rules; no loader | `X100T_M51_MOD_ARCHITECTURE.md` |
| 8 | Layout checks | `memory_layout.py`: build and install refuse overruns and overlaps; every run report and install carries the layout | `reports/m51-prov/memory-layout.json`, `memory-layout-spill.json` |
| 9 | Scratch lease | 503,168 bytes, unchanged | budget |
| 10 | Capture EXIF | Still BLOCKED (destination allocation unknown); not reworked in M51 | M50 report |

**Inventory:** 65 entries, classes unchanged: 8 EMULATOR VERIFIED, 7 EMULATOR PARTIAL, 3 HOST ONLY, 15 BLOCKED, 32 NOT IMPLEMENTED. Halation and recipe notes updated (`reports/m51-prov/feature_inventory.generated.json`).

**Regression:** 2,653 passed, 0 failed, 0 skipped (`reports/m51-prov/final/`); 0 input mutations of 4,018; 79 handled Unicorn reports at the baseline sites (0 fatal); 0 correction activations; integrity OK; Taylor's sources unchanged (27 files).

## What changed

- `src/x100t_dev/memory_layout.py` (new): regions, STATE blocks, the spill experiment, and the build and install checks.
- `src/x100t_dev/still_effects.py`:
  - `SIZE_OPTIMIZED` (`-Os` for recipes, directory, settings and profiles);
  - the opt-in `.spill` linker section;
  - `layout.json` and `install-layout.json`, and `memory_layout` in run reports;
  - the spill zero-check and zero-fill.
- `tests/test_m51_memory.py` (new, host tier), registered in `tests/conftest.py`.
- `reports/m51_tools/`: `runs.py` (watch, validate and spill stages), `check.py`, `inventory.py`, `write_end_record.py`, the watch range files.
- **Not changed:** every `mod/` source, Taylor's engines, the photographic code's flags, the menus and the card format.

## Corrections and incidents

127. **The baseline regression recorded one input mutation:** our own static-analysis file, written to `reports/m51-prov` mid-run. Kept in `attempts/`.
128. **The first spill watch hit its 2M-record bound,** because grain touches its state constantly. The bound is reported, not hidden. The claim past the extent was then watched separately (0 records), and the in-extent writers were checked (mod code and the installer only).
129. **A linker-script patch failed** on escaped newlines inside an f-string. Fixed before any run.
130. **Earlier notes understated the M50 image** as 322,436 bytes. The final M50 image measured here is 322,500.

## Not done

- No region is physically verified; upstream's range stays UNKNOWN and unused by default.
- Moving the chrome, halation and grain tables (191 KB of per-pass state) into a lease or a verified region: designed, not done.
- Native recipe view and edit, naming (stock text entry), capture EXIF: unchanged from M50.
- Movie, burst, Wi-Fi and HDMI: not watched.

## Next: M52 (not started)

1. A recipe view and edit page, now that there is headroom (28 KB).
2. Stock text entry for recipe names: investigate.
3. Measure what stock leaves free in lease group `0x22`, before considering the per-pass tables there.
4. The capture JPEG destination's allocator (recipe EXIF).

No upstream contact. Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
