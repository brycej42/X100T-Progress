# X100T milestone 32: corrections

*X100T research and development by Bryce Joles.*

2026-11-19. This continues the M29 correction ledger (entries 1–18) and the M31 handoff (19–25).

| # | Earlier claim | Correction | Evidence |
|---|---|---|---|
| 26 | M31 ledger: F03 `0x94d3cc` EXACT `0x449c4000` | **UNKNOWN**: r4 must survive `bl 0x951ffc` and `bl 0x42190`, and both fail the callee-save audit | `flash_ledger_strict.json`, `test_f03_callees_fail_the_callee_save_audit` |
| 27 | M31 ledger: F10 `0x94decc` EXACT `0xc6c0e0` | **BOUNDED_OUTSIDE**: 0x94deb8 is a branch target between movw and movt; the destination is within [0xc60000, 0xc90000) | `test_f10_bound_reads_the_instructions` |
| 28 | M31 test `test_exact_sites_are_in_the_instructions` as proof | It only shows the value occurs nearby. Replaced as evidence by `test_every_exact_site_has_its_value_in_r2_at_the_call` (the M31 test itself is unchanged and still true as stated) | `test_value_that_must_survive_a_call_is_not_exact` |
| 29 | M22–M31 records: `effect_census.py` provenance | Changed in M22 (stride fix) after `m21-end`; never re-hashed. Now hashed in `m32-end` | `X100T_M32_BASELINE_AND_INTEGRITY.md` |
| 30 | M31: the 0xaf000 watched bytes stood for the candidate | The whole candidate is now watched in stock sessions (0 writes); the mod-occupied ranges were blind in M31 runs only | `X100T_M32_MEMORY_SAFETY_AUDIT.md` |
| 31 | M30–M31: the candidate's neighbors were unobserved | The candidate abuts run-time loads on both sides: F16 ends at 0x4D0000, F19 starts at 0x640000 | `reader-trace/trace.json` |
| 32 | M30/M31 hide-films: "the film the camera is set to keeps its row" | True only at SETTINGS load; a later recall into a hidden film loses the row | `test_known_defect_hidden_current_film_has_no_picker_row` |
| 33 | M32 brief: host tier 418 | 727 (M31) | `TEST_RESULTS.md` |
| 34 | M32 brief: the bank is the candidate's "upper half" | The bank [0x600000, 0x640000) is above the candidate | `regions.py` |
| 35 | M32 brief: hide films is an on-camera menu to be moved to EMULATOR_ONLY | Emulator mod plus host page; it already was EMULATOR_ONLY | tracker |
| 36 | M32 brief: Gate 1 "every byte written under test" | A watch can only observe what the firmware writes. Coverage means every byte watched in every exercised stage, plus positive controls proving detection | `scenarios/` |
