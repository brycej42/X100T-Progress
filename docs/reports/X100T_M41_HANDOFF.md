# X100T M41 handoff: upstream film library and still-processing support (2026-11-28)

## Summary

1. **Baseline verified:**
   - 2,203 passed, 0 failed, 0 skipped;
   - 0 input mutations of 2,590;
   - `m40-end` 698/698, apart from `tests/conftest.py`, which M41 then changed to register its test module;
   - fork `bd5b709e…` enforced;
   - firmware and protected trees unchanged.

   Logs: `reports/m41-prov/baseline/`.
2. **Fact package:** `reports/m41-prov/x100t_fact_package.json`, regenerated from the firmware bytes by `reports/m41_tools/x100t_fact_package.py`. 14 focused tests (`tests/test_m41_fact_package.py`).
3. **Upstream already has most of it.** Upstream's X100T `facts.json` (`main`, blob `177f093f`) locates five of our seven M40 film facts, plus `ui_initialize_record_settings`, at the same addresses. Its unresolved entries are `ui_film_bracket_3_conversion_slot`, `ui_film_compatibility_keys` and `ui_film_compatibility_rules`.
4. **Bracket layout:**
   - The X100T has three bracket slots, so upstream's own rule gives **per-mode**.
   - The per-mode setter pattern reproduces on the X100T (`0x90326c`/`0x9032dc`/`0x90334c` inside `0x911c20`, storing to `ui_input_settings + 0x684/0x688/0x68c`) and finds nothing on the X70.
   - Proposal: `target_libs.x100t-111` → `films/brackets-per-mode`; nothing else changes.
   - Upstream's located `ui_input_set_film_simulation_bracket` (`0x90381c`) is a single-field setter (`+0x16c`), not the paired one.
5. **Compatibility tables:**
   - Keys `0xa750d4` and rules `0xa752a8` are each formed once, in `0x8a1dd4`.
   - That function is the counterpart, at mnemonic similarity 0.943, of the X70's single consumer `0x8a22d0`.
   - This supplies the consumer identity upstream's locator reports missing. The contents differ by body.
6. **Still-pass fields, all five derived:**
   - plane 4896 / 3264, pitch 9888 (measured, L 3:2);
   - RAF preview width 1920 (two emulator RAFs);
   - timer reload 30000 (kernel `0x40c44` → `0xfff91004`; emulator timer device).

   `uncached_alias` stays inferred, and `kernel_tick_word_address` (not a required field) stays UNKNOWN (`X100T_M41_STILL_PLANE.md`).
7. **Mod blockers, a private upstream change route, inventory, PR description and message draft:** `X100T_M41_UPSTREAM_CONTRIBUTION.md`. **Nothing sent, opened or pushed.**
8. **Crash reproducer:** preserved unchanged (`X100T_M40_NATIVE_CRASH.md`). M41 had no new method to try, so it made no further crash runs.
9. **Regression at close:** 2,217 passed, 0 failed, 0 skipped, exit 0, 461.40 s, run alone on the verified fork (`reports/m41-prov/final/`); 0 input mutations of 2,605 inputs; integrity checks pass (`reports/m41-prov/final/integrity.json`).

10. **Log notice:** the pytest logs carry faulthandler "access violation" reports from the emulator's preparation code: 79 in M40, 78 in the M41 final. They are pre-existing and every test passes, but they had never been recorded. See `TEST_RESULTS.md`.

## Corrections

77. M40 said the seven film facts were "ours" and "the unblocking facts". Upstream's `facts.json` already had five of them (same addresses). Our new contribution is the compatibility tables, the layout decision and the still fields.
78. M40's blocker reading ("`lib/films` needs bracket conversion slots not located") was upstream's a private upstream change wording. The slot cannot be located because it does not exist. The fix is the layout selection, not a locator.
79. M40 listed `still_raf_preview_width` and `still_timer_reload` as missing. Both are now derived (above).
80. Earlier milestones did not mention the faulthandler reports in the regression logs (item 10).

## Safety

- No camera, USB, SD or NAND operation.
- No git write, fetch, PR or message. Upstream was read with `gh api` only, and only identities and facts were recorded (`reports/m41-prov/upstream/reads.json`); no upstream content was copied.
- The calibration file of a private upstream change was read but not copied or redistributed.
- F14 UNKNOWN; the candidate memory region unverified; movie and Wi-Fi NOT-EXERCISED.

## Next (M42), ranked

1. **Your decision:** send the message draft and offer packages A–C (layout line, two compatibility facts, five still fields) to the upstream owners. The realistic form is an issue or comment with evidence that their locators regenerate.
2. Measure the plane fields at M, S, 16:9 and 1:1 in the emulator to confirm L 3:2 is the maximum.
3. A cache test for `uncached_alias` in the emulator, if the emulator models the alias, or keep it labeled as inferred.
4. Decode the compatibility rule words (what 4, 6, 50, 10 … gate).
5. The crash, only with a new method (checkpoint before power-off; restore mod state step by step).

Hardware stays untouched until the `X100T_M14_FUTURE_EVIDENCE_PREREQUISITES.md` gates are met and separately authorized.

Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
