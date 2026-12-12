# X100T M76 — hand-off: native text entry, RENAME RECIPE, aspect completion and memory

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Experimental build 4, emulator only, native keys only. Record: `records/m76-end` (snapshot seal). M77 was not begun.

## 1. Result

| Track | Outcome | Report |
|---|---|---|
| A Text entry | **Working.** Approach C: our own controller on stock menu resources. Stock's keyboard engine takes no caller buffer and runs only inside the wireless application, so it was not used. | X100T_M76_NATIVE_KEYBOARD.md, X100T_M76_TEXT_ENTRY_VALIDATION.md |
| B Naming | **RENAME RECIPE in the default build.** Naming at SAVE CURRENT SETTINGS: not implemented. C1–C7 names: deferred (B-17). | X100T_M76_RECIPE_NAMING.md, X100T_M76_CUSTOM_SETTING_NAMES.md |
| C Aspects | **Q discrepancy corrected.** Q cycles all choices and shows the active added ratio. 17:6, 2.35:1 and 7:6 added at L, M and S (27 choices). | X100T_M76_Q_ASPECT.md, X100T_M76_ADDITIONAL_ASPECTS.md |
| D Memory | **−8,640 bytes** from `-Oz` on the four menu and recipe sources. Photographic objects are byte-identical. | X100T_M76_MEMORY_OPTIMIZATION.md |
| E Recipe management | RENAME RECIPE, with its refusal and preservation rules | X100T_M76_RECIPE_MANAGEMENT.md |
| F Bracketing / fractional RAW | NOT BEGUN | X100T_M76_CARD_FILM_BRACKETING.md |
| G EXR II | Index 33 → 35 assets; Text entry matrix row updated | X100T_M76_EXR2_RECONCILIATION.md |

**Final build:** plan-final.

| Fact | M75 (plan-size5) | M76 (plan-final) |
|---|---|---|
| Image | 311,652 bytes | 307,012 bytes, `77edf692…28d5b8` |
| Headroom | 16,028 bytes | 20,668 bytes |
| Hooks | 12 | 12 |
| Rows | 133 | 136 |
| Install writes | 122 | 125 (one is the text block) |
| Spill | disabled | disabled |
| Added memory | — | 256-byte STATE block 0x1a00 inside the image; no image buffer; no guest region |

**What the 4,640 net bytes are:**
- −8,640 from `-Oz`;
- +4,000 for the text-entry engine, RENAME RECIPE and the three ratios.

`--card-budget 327680` is kept.

## 2. Native behavior (real input)

**RENAME RECIPE.** It is the last page of RECIPES and has these rows:
- RECIPE, a list of library names;
- NAME;
- CHARACTER (A–Z, 0–9, `-`, `.`, space);
- DELETE (LAST CHARACTER, ALL CHARACTERS);
- SET NAME.

Seven walkthroughs on a card (`reports/m76-prov/cards/rename.json`):

| Walkthrough | Result |
|---|---|
| street | STREET 400 → STREET 800; the list shows `STREET 800  C1` |
| mixed, long | not opened (−63) |
| noname | name member inserted |
| cancel | nothing written; SET with no recipe −60 |
| edge | trailing space −62; then `A` |
| max | 24 characters accepted; a 25th refused |

In every walkthrough:
- only the name bytes changed;
- no UPDATE.BAK was left;
- SETTINGS.JSN is unchanged.

**Q.** All 27 IMAGE SIZE choices cycle in menu order. Opening Q with an added ratio active shows it (e.g. `M2.35`) and keeps it. Choosing L 3:2 in Q leaves 65:24, and nothing is converted merely by opening Q.

**Ratios.** Every added choice is an exactly centered crop with consistent Exif:
- MCU-aligned row crops are pixel-identical to the stock 3:2 band;
- stock 3:2 itself is pixel-identical to M75.

## 3. Five-level consistency (§8)

| Level | RENAME RECIPE | Added ratios / Q |
|---|---|---|
| Source | `mod/x100t_text_entry.c`, `rename_serialize` in `mod/x100t_fx_recipes.c` | `mod/x100t_shape.c` table; `fx_menu.size_q_choices` |
| Build | plan-final: symbol `x100t_fx_text`, rows 0x40c–0x411, 136 rows | 27 keys; Q node 0xaa35f4 records |
| Emulator state | text block peeks: `edit`/`done` `STREET 800`, status 0, renames 1 (m76-f-r-street) | FXSETS `aspect` 1–6 per choice; ratio word in each report |
| Output | card diff: name line only | JPEG sizes, crop locations, Exif consistent |
| Documentation and tests | X100T_M76_RECIPE_NAMING.md; tests/test_m76_text_entry_and_aspects.py | X100T_M76_ADDITIONAL_ASPECTS.md, X100T_M76_Q_ASPECT.md; same test file |

All five levels agree.

## 4. Pinned tests corrected (dated in the tests)

Each correction is marked `M76 correction (2026-12-11)` and has a pre-change copy in `reports/m76-prov/pre-change/`:

| Test | Correction |
|---|---|
| test_m51_memory | `-Oz` line |
| test_m57_settings, test_m66_setting_control, test_m64_recipe_update, test_m65_native_menu, test_m67_active_recipe | slot rows 0x40c–0x411 |
| test_m46_menu_architecture, test_m56_borders, test_m64_mono_color, test_m65_native_menu | ten page groups and settings |
| test_m38_gates | M76 recipe hunks unwound first; 12 hunks restore the M75 file exactly |

No assertion was weakened.

## 5. Failed attempts kept

- **Q labels.** plan-q, plan-q2 and plan-q3 failed. plan-q4 put the label in word0 without a space.
- **plan-text-value.** The value overflowed the arrow, so plan-text moves it to the row label. Its runs are kept as `m76-tv-*`.
- **Interrupted runs.** `m76-r0-*` was interrupted by the session; everything was rerun.
- **Clipped Q label.** `m76-a-q-cycle` showed `L2.35:` clipped; plan-final fixed it.
- **Diagnostic slot table.** The diagnostic build's `#elif` zero-filled 0x420–0x45f. The fix unified the tables, and the corrected diagnostic build is plan-text2.

## 6. Final regression (`reports/m76-prov/final/`)

It ran alone with `python -X faulthandler -m pytest tests -q -p no:cacheprovider` (`reports/m76_tools/regress.sh`). No file was edited while it ran.

**Result:** **3,499 passed**, 0 failed, 0 skipped, exit 0, 880.83 s (M75: 3,482). Of the 17 more tests than M75, 16 are in `tests/test_m76_text_entry_and_aspects.py`; the other was not individually identified.

**Freeze, M75's input scope:** 94,231 inputs before and after, **0 input mutations** (`freeze-scope.txt`, `reports/m76_tools/freeze_scope.py`).

**Freeze, broad scope.** M76's freeze also hashed every test build directory under `reports/` (`freeze-compare.txt`, 162,893 files). The run rewrote 26 files there:
- host harness executables;
- one clarity object;
- one film-ui thunk build.

Tests rebuild these on every run, and M75's freeze never included them. The broad file is kept unchanged.

**Handled faults:** 78 (M75: 78), in 1 distinct thread. Per test they equal M75's (`faults.txt`).

**Correction activation lines:** 0. **Unexpected or fatal faults:** 0.

**Protected engines:** `adapted/taylor` and `adapted/x100t/halation`: 27 files, 27 sealed, none changed (`taylor-check.txt`).

**Jake's checkout:** status identical to `records/m75-end` (`jake-status-diff.txt`).

**Discovery pass:** 8 pinned failures (`reports/m76-prov/discovery1/`), all corrected as listed in §4. It is kept as the first attempt.

## 7. Inventory and ledger

**Inventory:** 65 entries; classes unchanged:
- 16 EMULATOR VERIFIED;
- 8 EMULATOR PARTIAL;
- 3 HOST ONLY;
- 15 BLOCKED;
- 23 NOT IMPLEMENTED.

Recipes (INV-24) and ASPECT RATIO (INV-32) carry M76 limitations.

**Ledger:** 78 records; INV-24 and INV-32 updated.

**Blockers:**
- B-15 and B-16 are extended to the six added ratios.
- B-17 is added: C1–C7 names need settings format 4.

**Not exercised:** recovery statuses −47, −48 and −49. AUTO-UPDATE is deferred.

## 8. Next

See `X100T_NEXT_MILESTONE.md` (77).

Historical limitation (carried): **563 entries remain unrecovered and are not verified** (X100T_M69_HISTORICAL_INTEGRITY.md).

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
