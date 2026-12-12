# X100T M71 — handoff: EXR II library, register writers, tone source, cross-body matching

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Emulator and host only. No camera, no real network, no commits, no upstream or contributor contact.

## Completed native features

**None new in M71.** No mod source changed; the image is still `e9a1f9b4…2dcc9`, 306,168 bytes. M71 traced the
X100T's tone and NR register writers back to their source, defined a half-step contract on decoded fields, and indexed
the cross-body library. The one native candidate (half-step tone) is defined and checked, but not built.

| Item | Status | Evidence |
|---|---|---|
| Still-engine writer chain | **traced** (static and runtime) | X100T_M71_REGISTER_WRITERS.md |
| Tone source: grid 0xb6289c, lookup 0x93b4cc, stock blend 0x109bf18 | **decoded**; all 11 M70 word sets match one key | gain-grid.json |
| Half-step tone ±0.5, ±1.5 | **contract defined and checked on decoded fields; not implemented**; original approximation, not FujiMod's | X100T_M71_EXTENDED_TONE.md |
| NR modes | writer located; emulator does not apply NR; not implemented | X100T_M71_NOISE_REDUCTION.md |
| Aspect / 65:24 | X70 contract recorded; X100T sites not located; candidate only | X100T_M71_SHAPE_ASPECT.md |
| Native keyboard | BLOCKED (unchanged) | X100T_M71_NATIVE_KEYBOARD.md |
| Memory | measured; unchanged; 152 bytes foldable | X100T_M71_MEMORY_OPTIMIZATION.md |
| Sensor-model calibration | first oversaturating stage not isolated | X100T_M71_NOISE_REDUCTION.md |

## Baseline (verified)

`records/m70-end` (5,125 entries, `sources.sha256` c0ff7f08…) and `records/m69-end` verify from their own archives;
`m59-experimental/m60/m70-end-attempt1` preserved (`reports/m71-prov/baseline.txt`).

## Reports and databases

* X100T_EXR2_RESEARCH_INDEX.md (+ .json, 19 assets) and X100T_EXR2_COMPATIBILITY_MATRIX.md.
* X100T_M71_FUNCTION_MATCHING.md: X100T 0x97dff4/0x97e068 correspond to X70 image_registers_read/_write; X100T
  0x93d93c to X70 processing_configure_curves. Positive and negative controls pass.
* X100T_M71_REGISTER_WRITERS.md, X100T_M71_EXTENDED_TONE.md, X100T_M71_NOISE_REDUCTION.md,
  X100T_M71_SHAPE_ASPECT.md, X100T_M71_NATIVE_KEYBOARD.md, X100T_M71_MEMORY_OPTIMIZATION.md.
* X100T_BLOCKER_DATABASE.md (+ .json, 10 blockers) and X100T_DETAILED_CAPABILITY_MATRIX.md (+ .json, 65 entries; no
  percentages; physical evidence NOT EXERCISED for all).

## New tools and code

* `experimental/m63_loader/run.py`: `BW`/`BWE` bus transaction watch (read only). The pre-change copy is in
  `reports/m71-prov/pre-change/run.py`.
* `reports/m71_tools/`: runs, xrefs, reg_groups, gain_grid, match, memory, capability (+ blockers.json), inventory (+
  updates), integration_ledger, copy_experimental, post_regression, write_end_record.
* `write_end_record.check_inputs` refuses an empty `*.log` or the seal's own `*-write.log`. That is the condition
  behind M70's failed first seal, now covered by `tests/test_m71_seal_inputs.py`.

## Inventory and ledger

* **Inventory:** 65 entries, counts unchanged (14 / 8 / 3 / 15 / 25). Five entries gained M71 limitations, and the 13
  candidates are unchanged.
* **Ledger:** 78 records. INV-17, 18, 20, 24 and 32 were updated.

## Final regression

* 3,388 passed, 0 failed, 0 skipped, 790.11 s, run alone. 0 input mutations of 32,380.
* 79 handled faults, identical to M70 per test. 0 correction lines.
* Jake's checkout status identical to `records/m70-end`; adapted engines unchanged.

## Failed attempts (kept)

* `m71-w-shot-base-envconflict`.
* Three prepared watches not run.
* The `qual71t` read watches hit their record bound on another table (the grid reads were still captured).
* The first memory-measurement parser (wrong layout keys).
* The first separability check (wrong criterion; the field ownership is variant-dependent).

## Historical limitation (carried)

**563 entries remain unrecovered and are not verified** (X100T_M69_HISTORICAL_INTEGRITY.md).

## Recommendation B (preserved)

Continue in the emulators; no camera. M72 should build half-step tone natively and validate it in pixels
(X100T_NEXT_MILESTONE.md).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
