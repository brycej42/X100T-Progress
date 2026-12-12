# X100T M65 handoff: RAW CONVERSION films, MONOCHROMATIC COLOR availability, scalable native menus, recipe recovery

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Record: `records/m65-end`. Recommendation B is kept: continue in the emulators; no camera.

## Completed features

| Feature | Classification | Evidence |
|---|---|---|
| **RAW CONVERSION added films** (ETERNA, CLASSIC NEG., ETERNA BLEACH BYPASS, NOSTALGIC NEG., REALA ACE, ACROS, ACROS+Ye, ACROS+R, ACROS+G; explicit and AS SHOT) | **native camera feature, experimental-emulator verified**; approved emulator NOT EXERCISED (it refuses the screen). Inventory: EMULATOR PARTIAL | 21 of 21 checks. Each conversion is pixel-identical to the camera's shot with that film; RAF unchanged; FilmMode 0xf100+ (`X100T_M65_RAW_CONVERSION.md`) |
| **MONOCHROMATIC COLOR availability** (row dimmed and skipped unless a monochrome film is chosen; values kept) | **native camera feature, approved-emulator verified** | 33 of 33 checks, final build (`X100T_M65_MONOCHROMATIC_AVAILABILITY.md`) |
| **Scalable settings, pages and icons** (128 IDs, 16 page slots of which 13 usable, 64 row icons, nested pages, shared icon bitmaps) | **architecture, approved-emulator verified** through a development-only capacity build; no placeholder in the default build | 17 of 17 checks (`X100T_M65_SETTING_NAMESPACE.md`, `X100T_M65_NATIVE_MENU_ARCHITECTURE.md`) |
| **UPDATE RECIPE under replace-write faults** | **1–8 faults: experimental-emulator verified** (stock retries; update verified). Restore paths −47, −48 and −49: **NOT EXERCISED** (emulator boundary). The write-failure path stays unverified in the inventory | 11 of 11 checks (`X100T_M65_RECIPE_RECOVERY.md`) |
| Framing guidelines | **contract not established**: the stored choice is applied with event 0x50 and never read in live view | `X100T_M65_FRAMING.md` |
| GOLDEN RATIO | **not implemented** (no contract yet; no placeholder) | `X100T_M65_FRAMING.md` §3 |

None is verified on a camera.

## Baseline and seals

- `records/m64-end` verified, `sources.sha256` `24c8706f…4398`. The historical seals m19–m63 match M64's freeze record (`reports/m65-prov/historical-seals.txt`). No seal was modified.
- Firmware `8c84b29e…3dd3d` (53,086,984 bytes), approved emulator `bd5b709e…`, runtime correction `1df1d8e8…`: verified and unchanged.

## Final regression (`reports/m65-prov/final/`)

- **3,349 passed, 0 failed, 0 skipped**, in 819.93 s. Run alone, with no edits during it.
- 0 input mutations of 8,854; the 4 differences are the run's own output files.
- Faults:
  - 79 handled Unicorn reports, at the same sites and with the same per-test counts as M64;
  - 0 correction activations;
  - 0 unexpected or fatal faults.
- Integrity OK: firmware, approved emulator, both FujiMod trees.
- Jake's checkout: HEAD `<private rev>`, status identical to `records/m64-end`.
- Taylor's 27 files are unchanged.
- **Tests:** the suite grew by 20 (3,329 → 3,349): the two new M65 files.

**Outside the suite:**
- loader tests 9 passed (`reports/m65-prov/loader-tests.log`);
- M62 Rust calibration tests 9 passed in the P12 tree `m59-experimental/m60/src`, including the 3 `x100t_calibration_tests` (`rust-calibration-tests.log`). A first run in the unpatched tree `m59-experimental/src` ran 6 and is kept as `rust-tests-unpatched-tree.log`.

**Focused:** M46–M65 files, 1,033 passed (`reports/m65-prov/focus-final.log`).

## Memory (`X100T_M65_MEMORY_ACCOUNTING.md`)

| Item | Value |
|---|---|
| Image | 303,500 of 327,680 bytes (M64: 302,700); headroom 24,180 |
| Mod state | 48,456 bytes (unchanged); new blocks in the free gap 0x1400–0x2000 |
| Spill | off |
| New image buffer, new guest region | none |

An unresolved −1,024 .bss difference against M64's recorded figure is noted there.

## Inventory and ledger

- **Inventory:** M64's counts verified against its inventory (14 / 7 / 3 / 15 / 26). M65: **14 EV / 8 EP / 3 HO / 15 BLOCKED / 25 NI**, 65 entries kept.
  - One change: RAW CONVERSION additions, NOT IMPLEMENTED → EMULATOR PARTIAL, its evidence recorded as experimental-emulator verified, approved emulator not exercised.
  - Notes updated for MONOCHROMATIC COLOR, the recipe library (UPDATE RECIPE write failure still unverified) and FRAMING GUIDELINE.
  - Output: `reports/m65-prov/feature_inventory.generated.json`.
- **Ledger:** 78 records. Only INV-12, INV-23 (approach D, our own implementation), INV-24 and INV-34 change (`reports/m65_tools/integration_ledger.py`).
- **Adaptation:** no new adaptation. The M65 row in `X100T_ADAPTATION_LEDGER.md` records original work. Ties' a private upstream change was not used.

## Changes since M64

**Mod:**
- `x100t_fx_settings.c` and `.h`: span 128; 16 page slots; 64 icons; `x100t_fx_row_disabled`; `x100t_raw_commit`, `_key`, `_tag`; the capacity branch.
- `x100t_still_entry.S`: `cmp r12, #128`; the row-state entry; four RAW entries.
- `x100t_still_effects.c`.

**Host:**
- `fx_menu.py`: nested pages, `raw_conversion_choices`, `mono_rows`, the capacity build;
- `still_effects.py`: five checked hooks;
- `memory_layout.py`: blocks 0x1500–0x17ff.

**Tests:**
- new: `tests/test_m65_raw_conversion.py` (11), `tests/test_m65_native_menu.py` (9), `tests/host/raw_host.c`;
- dated M65 corrections, none weakened: `test_m56_borders`, `test_m57_settings`, `test_m64_mono_color`, `test_m64_recipe_update`, `tests/host/settings_host.c`.

**Experimental runner** (`experimental/m63_loader/run.py`, opt-in): FIND, ARM, PRESS, RELEASE, `--card-json`.

**Reports:**
- `reports/m65_tools/`;
- `reports/m65-prov/` (plan, cards, checks, experimental copy, final);
- `X100T_M65_*.md` (8);
- the standing docs.

**Unchanged:**
- the approved emulator, the runtime correction, firmware;
- experimental build 4; both FujiMod trees;
- Jake's checkout, Taylor's files, the publication workspace;
- every seal.

**Not done:**
- no commit or push;
- no external communication;
- no Focalized UI;
- no spill;
- no physical camera execution.

## Next (`X100T_NEXT_MILESTONE.md`)

1. The consumer of event 0x50 and the framing overlay; then GOLDEN RATIO.
2. RAW CONVERSION in the approved emulator.
3. The SD error path, for UPDATE RECIPE's restore paths.
4. Shared-group pages, when needed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
