# X100T M64 handoff: MONOCHROMATIC COLOR, RAW CONVERSION, WB SHIFT and native feature expansion

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-06. Record: `records/m64-end`. Recommendation B is kept: continue in the emulators; no camera.

## Completed features

| Feature | Classification | Evidence |
|---|---|---|
| **MONOCHROMATIC COLOR** (CREATIVE EFFECTS page: WARM-COOL, MAGENTA-GREEN, −9…+9) | **native camera feature, emulator-verified** | 95 of 95 checks; host word-exact against Taylor Chapman's tone_fx for all 361 settings (`X100T_M64_MONOCHROMATIC_COLOR.md`) |
| **UPDATE RECIPE** (SHOOTING MENU 6, after DELETE RECIPE) | **native camera feature, emulator-verified** except the write-failure path (an emulator boundary) | 14 of 14 checks (`X100T_M64_RECIPE_UPDATE.md`) |
| **WB SHIFT across films** | **stock feature with our films, emulator-verified** (no code change) | 65 of 65 checks over nine color films and ACROS on a color scene (`X100T_M64_WB_SHIFT.md`) |
| Framing guidelines GRID 9, GRID 24, HD FRAMING | **stock feature, menu and storage observed** in the experimental emulator; overlay not seen | `X100T_M64_FRAMING.md` |
| RAW CONVERSION added films | **not implemented: BLOCKED (narrowed)**. No stored list exists; the picker builds it at run time | `X100T_M64_RAW_CONVERSION.md` |
| GOLDEN RATIO | **not implemented** | `X100T_M64_FRAMING.md` §3 |
| GRAIN TEXTURE, recipe naming | **deferred** (unchanged, as the brief asks) | M63, M62 |

None is verified on a camera.

## Baseline and seals

- `records/m63-end`: 2,065 files, `sources.sha256` `966566587462ae88e5b0ef102e75cb8a9797f308c428478666145ef7b6729239`, verified.
- The historical seals m19–m62 (44 directories, 346 files) match M63's freeze record (`reports/m64-prov/historical-seals.txt`).
- No seal was modified.
- Firmware `8c84b29e…3dd3d` (53,086,984 bytes), approved emulator `bd5b709e…`, runtime correction `1df1d8e8…`: verified and unchanged.

## Final regression (`reports/m64-prov/final/`)

- **3,329 passed, 0 failed, 0 skipped**, in 782.51 s. Run alone, with no edits during it.
- 0 input mutations of 6,545; the 4 differences are the run's own output files.
- 79 handled Unicorn reports: the same sites and per-test counts as M63. 0 correction activations; 0 unexpected or fatal faults.
- Integrity OK: firmware, approved emulator, both FujiMod trees.
- Jake's checkout: HEAD `<private rev>`, status identical to `records/m63-end`.
- Taylor's 27 files are unchanged.
- **Tests:** two new files (67 tests); the suite grew by 70. Nine existing suites carry dated M64 corrections to exact layout values; none was weakened (`TEST_RESULTS.md`).

## Memory (`X100T_M64_MEMORY_ACCOUNTING.md`)

| Item | Value |
|---|---|
| Image | 302,700 of 327,680 bytes (M63: 292,116); headroom 24,980 |
| Image sha | `47831fdd…43f8` |
| Mod state | 48,456 bytes (unchanged); the UPDATE block uses the free gap at STATE + 0x1400 |
| Spill | off |
| New image buffer, new guest region | none |

## Capacity (`X100T_M64_NATIVE_MENU_EXPANSION.md`)

- No free setting ID below 0x400, page slot or row icon remains.
- The classification span is now 48.
- The next native page or icon needs a layout change, recorded there.

## Inventory and ledger

- **Inventory:** 14 / 7 / 3 / 15 / 26 (`reports/m64_tools/inventory.py`). MONOCHROMATIC COLOR moves to EMULATOR VERIFIED. The recipe library, FRAMING GUIDELINE and RAW CONVERSION notes are updated.
- **Ledger:** regenerated (`reports/m64_tools/integration_ledger.py`, 78 records).
  - INV-12 is now an authorized local adaptation of Taylor Chapman's code (approach B).
  - M61-B-01 records the WB SHIFT verification.
  - INV-23, INV-24 and INV-34 are updated.
- **Adaptation:** `X100T_ADAPTATION_LEDGER.md`, M64 row (Taylor's tone_fx, MONOCHROMATIC COLOR stage only).

## Changes since M63

**Mod:**
- `mod/x100t_mono_color.c` and `.h`;
- `x100t_fx_recipes.c`: `monochromatic_color`; UPDATE RECIPE; `serialize_titled`;
- `x100t_fx_settings.c` and `.h`: span 48, 0x400, values 18–19, the page;
- `x100t_still_entry.S`: `cmp r12, #48`;
- `x100t_still_effects.c`: the pass order.

**Host:**
- `fx_menu.py` (page, third manage row);
- `still_effects.py` (`update_plan`, link symbol, the `LOCK` drive step);
- `memory_layout.py` (block 0x1400);
- `custom_run.py` (rows 41, 42);
- `recipe_editor.py`;
- `fx_value_extents.json` (±6…±9 measured);
- the icon `adapted/x100t/icons/mono_color_icon.py` and `mono-color.gvff`.

**Tests:** `tests/test_m64_*.py`; `tests/host/mono_host.c` and `parser_host.c`; corrections in `test_m38`, `m46`, `m47`, `m48`, `m53`, `m55`, `m56`, `m57`, `m58`.

**Reports:**
- `reports/m64_tools/` (run plans, checks, inventory, ledger, post-regression, end record);
- `reports/m64-prov/` (cards, extents, checks, experimental framing copy, final);
- `X100T_M64_*.md` (8);
- the standing docs.

**Outside the workspace:** `m59-experimental/m60/qual64/` (copied into `reports/m64-prov/experimental/`).

**Unchanged:**
- the approved emulator; the runtime correction; firmware;
- experimental build 4; both FujiMod trees;
- Jake's checkout; Taylor's files; the publication workspace;
- every seal.

**Not done:**
- no commit or push;
- no external communication;
- no Focalized UI;
- no spill;
- no physical camera execution.

## Next (`X100T_NEXT_MILESTONE.md`)

1. RAW CONVERSION picker trace in the experimental emulator.
2. The framing overlay.
3. A card model for the UPDATE write failure.
4. Graying MONOCHROMATIC COLOR for color films.

M65 was not begun.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
