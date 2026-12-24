# X100T M79 — hand-off: power state, native photographic effects, playback compatibility and upstream integration

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Emulator only, native keys only. Record: `records/m79-end`. M80 was not begun.

## 1. Result

| Track | Outcome | Classification | Report |
|---|---|---|---|
| §1 Baseline | m69–m78 seals verify, 0 bad and 0 missing; M78 drift 0 at the start; firmware, the approved emulator and builds 4–8 are unchanged; `records/m78-end-failed-1` is preserved | verified | X100T_M79_BASELINE_VERIFICATION.md |
| A: B-20 | stock AUTO POWER OFF (2 MIN about 102 s after the last key; 5 MIN about 282 s; OFF none); reproduced on pure stock; not suppressed | verified (emulator) | X100T_M79_B20_POWER_STATE.md |
| B: VIGNETTE | native CREATIVE EFFECTS row with OFF/WEAK/MEDIUM/STRONG; dithered engine; every grade, reset, C1, recipes and cold boot checked; OFF identical to M78 | verified (emulator) | X100T_M79_NATIVE_VIGNETTE.md |
| C: playback (a private upstream change) | cause located: stock's 61-row size table (`0x1390bc0`) lacks the added sizes; not corrected | partial | X100T_M79_PLAYBACK_GEOMETRY.md |
| D: emulator | candidate build 9 = FujiMod main `406f443d` unpatched, opt-in; B-19 fixed upstream; approved emulator and builds 4–8 untouched | development-only | X100T_M79_EMULATOR_CANDIDATE.md |
| E: wireless | upstream's own X100T PC AUTO SAVE test retrieves a photo on the build 9 tree. Smartphone flow not exercised | development-only (C); unexercised (A) | X100T_M79_WIRELESS.md |
| F: SMOOTH SKIN | not integrated (lease size unmeasured) | deferred | X100T_M79_SMOOTH_SKIN.md |
| G: memory | 311,572 → 311,828 B (+256); 0 recovered; headroom 15,852 | verified (plan) | X100T_M79_MEMORY_OPTIMIZATION.md |
| H: fractional RAW CONVERSION | not begun | deferred | — |
| Upstream | cutoff FujiMod `406f443d`, the private upstream repository `8f9f172c`; provenance recorded | — | X100T_M79_UPSTREAM_RECONCILIATION.md |
| Photographic validation | five-level table; level 5 (camera) not exercised | — | X100T_M79_PHOTOGRAPHIC_VALIDATION.md |
| Regression | 3,552 passed / 0 failed / 0 skipped; 79 handled faults (as M78); 0 mutations | — | X100T_M79_REGRESSION.md |
| Seal | `records/m79-end`, written after the regression with output isolation | — | X100T_M79_SEAL.md |

Optional items: none begun.

## 2. Inventory

The denominator stays 65 entries (`reports/m79-prov/feature_inventory.generated.json`): 16 emulator verified, 8 emulator partial, 3 host only, 15 blocked, 23 not implemented. No entry changed class. VIGNETTE is an addition outside the 65.

**Community features (upstream) carried or advanced in M79:**

* VIGNETTE (a private upstream change, dithered);
* virtual PC and PC AUTO SAVE (a private upstream change, a private upstream change), on build 9 only;
* modeled power supply (a private upstream change);
* X100T configuration pointer (B-19).

**Original extensions (ours):**

* VIGNETTE as a per-set CREATIVE EFFECTS value with recipe and COMPARE support;
* the playback size-table diagnosis.

## 3. Answers (§17)

1. **Does B-20 occur on stock?** Yes. Pure stock (stage A, no mod) powers off about 102 s after the last key with AUTO POWER OFF at 2 MIN.
2. **Shared cause?** Yes, stock AUTO POWER OFF, for every M78 and M79 case: idle playback, completed RESIZE, refused RESIZE and the PC AUTO SAVE wait.
3. **Earliest divergence?** None between stock and the mod. Between emulator builds, at the power-hold release: builds 4–8 raise the supply-off error 100,000 ticks later; build 9 drops a modeled supply.
4. **VIGNETTE in a native menu?** Yes, in the emulator: the last row of CREATIVE EFFECTS, drawn by stock, with all four options selected by keys.
5. **Dithering?** Yes. The engine equals the private upstream repository `ddfb2252`'s dithered version; band residual ≤ 0.008 EV on flat planes.
6. **OFF identical to M78?** Yes. The OFF pass is skipped and the JPEG differs only in 6 Exif date/time bytes.
7. **Recipe recall and cold boot?** Yes, in the emulator: recipe `"vignette medium"` → MEDIUM; SAVE RECIPE writes `tone_effects`; C1 save and recall; a cold boot keeps the grade.
8. **Cause of the missing RAW icon?** Stock classifies by the main JPEG's SOF size against a table that lacks the added sizes. Shown by SOF-only patches; Exif-only patches do not reproduce it.
9. **RAW CONVERSION, CROP and RESIZE with added aspects?** No. They are refused for L 65:24 (stock behavior, cause known); not corrected in M79. 3:2 works.
10. **Smartphone workflow?** Not exercised in M79 (unexercised).
11. **PC AUTO SAVE photo?** Yes, but only through upstream's own test on the build 9 tree with stock firmware (development-only). Not in our runner and not with mod outputs.
12. **Native completion?** VIGNETTE yes (emulator). Playback, wireless, SMOOTH SKIN and fractional RAW CONVERSION no.
13. **SMOOTH SKIN?** Not integrated (deferred).
14. **Fractional RAW CONVERSION?** Not implemented (deferred).
15. **Bytes?** +256 (311,572 → 311,828); 0 recovered; headroom 15,852 of 327,680.
16. **Blocker statuses?**
    * B-19: RESOLVED UPSTREAM;
    * B-20: CLOSED (not a defect);
    * B-18: RESOLVED IN EMULATOR;
    * B-01 (camera) and the others unchanged (X100T_BLOCKER_DATABASE.md, 20 blockers).
17. **Snapshots verified?** m69–m78 at the start and m69–m79 after sealing (the results after sealing are recorded outside the seal, in the hand-over note; X100T_M79_SEAL.md).
18. **Final regression?** 3,552 passed, 0 failed, 0 skipped; 79 handled faults (identical to M78); 0 input mutations; run alone with faulthandler.
19. **M80 tasks?** In order:
    1. the playback size-table hook;
    2. PC AUTO SAVE in our runner on build 9 with AUTO POWER OFF set to OFF;
    3. the smartphone workflow;
    4. build 9 mod qualification;
    5. VIGNETTE completion (ULTRAFINE, RAW CONVERSION, BKT);
    6. lease and Chrome-table memory;
    7. SMOOTH SKIN.

    Details in X100T_NEXT_MILESTONE.md.

## 4. Credits

The credits remain as the line above. Newly used in M79:

* FujiMod's contributors (main `406f443d`: virtual PC, PC AUTO SAVE, the power model, the X100T configuration pointer), as candidate build 9;
* the VIGNETTE dither commit in tomasrotger's a private upstream change, which was already in the M78 copy;
* the reporter of a private upstream change, whose X-E2S report matches the X100T playback finding.

## 5. Test changes

`tests/test_m79_vignette_native.py` is new (15 tests). Fifteen existing test files carry an "M79 correction" with its reason; none weakens an assertion:

* the twelve VIGNETTE layout pins (X100T_M79_NATIVE_VIGNETTE.md §4);
* `tests/test_m77_naming_and_builds.py`: the blocker database is now M79's;
* `tests/test_m78_standing.py`: B-20 is now CLOSED;
* `experimental/m63_loader/test_loader.py`: '9' is build 9; the unknown build is '10'.

## 6. Also updated

* X100T_NEXT_MILESTONE.md (M80 ranking);
* X100T_PROGRESS.md, CLAUDE_HANDOFF.md, X100T_ADAPTATION_LEDGER.md, TEST_RESULTS.md;
* X100T_EXR2_COMPATIBILITY_MATRIX.md (2 rows) and X100T_EXR2_RESEARCH_INDEX.md (items 45, 46);
* X100T_DEPENDENCY_GRAPH.json (M79, 31 nodes, 39 edges);
* the blocker database, capability matrix and integration ledger (M79).

a private upstream change calibrations were not replaced. Focalized UI remains excluded. The 563 unrecovered historical entries remain unverified.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
