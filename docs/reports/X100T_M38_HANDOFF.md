# X100T milestone 38: handoff, corrections and M39 plan

*FujiMod, the private upstream repository, the EXR II emulator and SoC catalog by Jake Teton-Landis. X100T upstream work by itsties (FujiMod #378/#379) and andywot. X30 warp work upstream by frogboy33b. Language-font bank and sd-boot-v2 by Christopher Rudmin. Contributed implementations by Taylor Chapman. Earlier imaging research by MariMul. X100T project research, testing, validation and development by Bryce Joles. No GPL code was reused, built or copied.*

2026-11-21.

## Reports

- `X100T_M38_BASELINE.md`: Gate 0
- `X100T_M38_ICON_FIX.md`: Gates 1–3, analysis, fix and regression
- `X100T_M38_POWER_OFF.md`: Gate 4, reported separately

## Results

1. **Tests:** **2,073 passed, 0 failed, 0 skipped**, exit 0, 306.20 s, 2026-11-21 21:58:28 → 22:03:36 −06:00, run alone in the foreground (`reports/m38-prov/final/`).
   - **Tiers:** 1,032 replay, 857 host, 128 static, 56 boot. The boot tier boots stock boards without the mod. The fixed mod was exercised by the twelve `m38-*` emulator runs (ten icon scenarios and two exchange runs) and the three fixed-mod crash runs; the replay tier checks their records.
   - **Freeze:** 2,346 inputs, **0 input mutations**. The raw comparison shows 3 differences, all **generated outputs** the run wrote into its own directory (`freeze-before.json`, `pytest.log`, `pytest.times`). The entire raw scope is therefore **not** unchanged; only the inputs are.
   - **New tests: +34:** `test_m38_gates.py` (host, 8) and `test_m38_scenarios.py` (replay, 26).
   - **Baseline:** 2,039 passed, 0 failed, 0 skipped (`X100T_M38_BASELINE.md`).
2. **Icon defect: fixed in the mod.**
   - **Cause:** the seven slot-list call sites ask stock's record lookup `0xf5a6a4(0x25, 0x193, stored film, 1)` for the icon; it searches the mod's pruned picker rows and falls back to row 0.
   - **Fix:** `x100t_fx_slot_icon` reads the stored film's own (pristine stock or valid card) row, or returns 0 (no icon) for a film with no row. Storage, selection, rows, order and hiding are unchanged.
   - Every brief case passes, including both lists (EDIT/SAVE and SELECT), all of C1–C7, hidden PROVIA, hidden and missing card film 202, OK, Cancel, a deliberate save, recall and restart.
3. **Power-off crash: still reproducible, with and without the fix. Not fixed.**
   - **Deterministic:** 6 crash runs, including 3 with the fix.
   - **Needs** a hidden film, the saved change, the recall and the shot.
   - **Location:** the host dies while core 0 executes `mov r5, r0` at `0x92f980`, after returning from stock's nested-critical entry `0x9c4bb8`, with no device deadline due.
   - No evidence of mod memory or state corruption: mod text intact, store idle, card idle, hooks intact.
4. **New, separate finding:** since 2026-11-21 ~02:00, power-offs that completed in M37 end in an emulator refusal (`0xfff85044` bus1 transmit 0x14 at PC `0x94abc0`), **with and without the mod**. It is reproducible within M38; the cause is not identified.
5. **Records and inputs:**
   - **Records:** `m37-end` was 559/559 at the start. M35, M36 and M37 records were not altered; their later differences are disclosed and accounted for.
   - **Unchanged inputs:** firmware, Jake's checkout, and both FujiMod trees.
   - **Seal:** `records/m38-end`.
6. **Safety status: unchanged.**
   - Section table: 490,397 stores without established bounds.
   - Flash: F11 and F14 UNKNOWN, 7 CONDITIONAL_BOUND (not promoted), F08 observed outside.
   - Movie and Wi-Fi: NOT-EXERCISED. No Wi-Fi work was attempted.

## Files modified in M38

| File | Purpose |
|---|---|
| `mod/x100t_fx_recipes.c` | `x100t_fx_slot_icon` and `setting_children` (one added block; pre-change copy `reports/m38-prov/x100t_fx_recipes.c.m37`) |
| `src/x100t_dev/still_effects.py` | installs the seven slot hooks (verifying stock's `bl 0xf5a6a4` first); read-only `WATCH_ROWS`/`WATCH_END` tokens; constants. Pre-change copy `reports/m38-prov/still_effects.py.m37` |
| `tests/test_m38_gates.py`, `tests/test_m38_scenarios.py`, `tests/conftest.py` | M38 tests and registration |
| `reports/m38_tools/*.py` | trace, run plans, crash probe and summary, freeze comparison, end record |
| `X100T_M38_*.md`, standing docs | reports |

## Corrections

| # | Earlier claim | Correction |
|---|---|---|
| 63 | M37: C1 with hidden Velvia shows the PROVIA icon | Broader. Any stored film without a row shows **row 0's** icon in both slot lists (EDIT/SAVE and SELECT, except the previewed slot). Hidden PROVIA shows **Velvia's**; all-hidden shows ASTIA's for every slot; a hidden or missing card film shows PROVIA's |
| 64 | M37: the fix needs (a) stored films always kept in the rows, or (b) menu-open detection | Neither. Reading the stored film's own pristine row at the seven call sites fixes it without changing rows or hiding |
| 65 | M37: the crash comes "at the start of the power-off sequence" | It comes at second 40 of power-off (instruction 21,179,350,000), after many seconds of normal power-off. M37 printed only the first mode record |
| 66 | M37: the crash "needs the mod" | It needs the mod **and** a hidden film, the saved change, the recall and the shot. It is localized to guest `0x92f980` with no device deadline due |
| 67 | M37: other mod-loaded power-offs (P1, P5) and the no-mod control complete | True in M37. In M38 the same drives end in a bus1 model refusal, with or without the mod; cause unidentified (`X100T_M38_POWER_OFF.md`) |

## M39 plan (ranked)

1. **The power-off refusal that appeared between M37 and M38.** It blocks every clean power-off.
   - Stock only: watch the bus1 controller's MMIO (`0xfff85000` page) through power-off in a run that is refused now, to see which device the firmware addresses with transmit `0x14`.
   - Compare with M37's recorded behavior.
   - Decide with you whether this is a FujiMod model gap to report or an input change still to be found.
2. **The access violation:** your decision whether to send `X100T_M38_POWER_OFF.md`'s reproducer and location to Jake.
   - Emulator-only next steps: reproduce from a checkpoint taken just before power-off, then drop single elements of state (hidden rows, the slot change) while keeping the same guest instruction stream, to find which state the fault needs.
3. **F11 and F14:** their callers' run-time arguments (`0x94dfc8`'s r0; `0x99c96c`'s stack slot), statically and in stock sessions that reach them.
4. **Section table:** caller-side propagation for stores whose base is a function argument, keeping the M37 controls.
5. **Movie:** which warp-entry caller passes a non-null table (static; no model change).
6. **Wi-Fi:** only with your written authorization of an isolated newer-FujiMod setup.

## Constraints (unchanged)

- No camera, USB, FF80 command, service or updater path, SD boot media, DAT image or physical firmware output.
- Jake's checkout and FujiMod are read only. the private upstream repository is private and unlicensed (facts only). FujiMod is GPL-2.0.
- Records are immutable. Test counts come only from the runner.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
