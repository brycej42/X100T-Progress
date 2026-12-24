# X100T M82 — hand-off

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-16. M82: native playback activation, Thumb-2 memory recovery, SMOOTH SKIN integration and consolidated X100T
source reconciliation. Emulator and host only: no camera, no installation, no NAND or flash write, no commit or push,
no contributor contact, no new allocation in 0x004D0000–0x00600000, no spill and no new full-resolution buffer.
Record: `records/m82-end` (X100T_M82_SEAL.md). Historical limitation (carried): **563 entries remain unrecovered and
are not verified**.

## 1. Results by track

| Track | Result | Classification | Report |
|---|---|---|---|
| Baseline | m69–m81 seals, firmware, approved emulator and builds 4–10 verify | VERIFIED | BASELINE_VERIFICATION |
| §3 Stock RAW | stock 1.11 develops every L/M 3:2, 16:9, 1:1 and S 3:2 original to L 3:2 4896×3264; B-25 = A | VERIFIED (S 16:9, S 1:1 UNEXERCISED) | STOCK_RAW_BEHAVIOR |
| A Playback | hook words verified; CROP from 18 added sizes; ERASE; mixed card; hooks stay opt-in | PARTIAL (cold boot, PROTECT, native malformed UNEXERCISED) | PLAYBACK_ACTIVATION |
| B Thumb-2 | four files save 14,144 B; interworking clean; 19/21 replays equivalent, 2 fail identically | VERIFIED (emulator, opt-in); default ARM | THUMB2_OPTIMIZATION, INTERWORKING_AUDIT |
| C SMOOTH SKIN | native setting, persistence, reset, C1, recipes, COMPARE; not applied in RAW CONVERSION | VERIFIED (emulator); portraits PARTIAL | SMOOTH_SKIN |
| D a private upstream change | 84 setters verified; PROVIA icon and WB index do not apply; `smooth_skin` key adopted | VERIFIED (static); optional items DEFERRED | UPSTREAM_3833_RECONCILIATION, SETTER_AUDIT |
| E Memory | still pass bound 1,568 B; lease peak 503,168 B; Chrome RAW conversions pixel-identical to M68; tables kept | VERIFIED (pass) / PARTIAL (other paths static only) | STACK_MEASUREMENTS, CHROME_MEMORY |
| F Framing | not started; B-15 unchanged | DEFERRED | NATIVE_FRAMING |
| G VIGNETTE | apply, save, COMPARE and C3 verified; partial recipe not listed (B-26) | VERIFIED / BLOCKED (B-26) | VIGNETTE_RECIPES |
| H Smartphone | no run; B-24 unchanged | DEFERRED | SMARTPHONE |
| Regression | 3,626 passed / 0 failed / 0 skipped, run alone; 0 input mutations; loader and supervisor 22 passed | VERIFIED | REGRESSION |
| Seal | `records/m82-end`; hash in the hand-over note outside the seal | VERIFIED | SEAL |

Image: the default is 320,412 of 327,680 B (headroom 7,268). With the four Thumb files it is 306,268 B (21,412). The
inventory keeps its 65 entries with no class change. The ledger has 80 records (M81-E-01 updated; M82-R-01 added).
Blockers: B-25 resolved (class A), B-26 added, the others unchanged.

## 2. Answers to the 32 questions

1. **Stock vs documentation:** they agree. FAQ 000004643 describes a fixed aspect at L. The manual's RAW CONVERSION
   menu has no IMAGE SIZE item. Stock develops 16:9 and 1:1 originals to L 3:2 4896×3264, ignoring the RAF's crop,
   whatever the current size. VERIFIED (emulator, stock 1.11; S 16:9 and S 1:1 UNEXERCISED).
2. **B-25:** class **A**, native compatibility; resolved. Crop-preserving development is an optional enhancement,
   DEFERRED.
3. **Default hooks:** none activated. Recognition, RESIZE and CROP stay opt-in (`X100T_PLAYBACK=1`) until cold boot
   and PROTECT with the hooks are exercised. RAW CONVERSION is compatible as is. PARTIAL.
4. **RESIZE combinations:** M81's verified set is unchanged (six L ratios and M 65:24 at the cropped aspect; host
   tests cover every allowed pair). Not rerun natively in M82. VERIFIED (M81) / UNEXERCISED in M82.
5. **CROP combinations:** all 18 added sizes with a 3-step zoom (L 65:24 and 17:6, every M and every S → 768×512; L 4:3,
   5:4, 7:6 and 2.35:1 → 2496×1664). The six L ratios also with 1 step + move (S for wide ratios, M for 4:3, 5:4, 7:6).
   Stock opens no CROP for them. VERIFIED (emulator, opt-in hooks).
6. **Mixed cards:** eight files (L 3:2, L 16:9, six added ratios) kept and stepped through. The 7:6 frame shows L icons
   with the hooks and a raw caption on stock. Only the last frame was captured. PARTIAL.
7. **Malformed:** host tests refuse unknown frames and records; not run natively. HOST-ONLY.
8. **RAF opt-in:** `X100T_RAF_GEOMETRY` stays opt-in, unchanged.
9. **Thumb files:** `x100t_fx_profiles.c`, `x100t_fx_directory.c`, `x100t_fx_settings.c` and `x100t_fx_recipes.c`,
   opt-in through `X100T_THUMB`. Everything else, and 13 functions stock calls, stay ARM.
10. **Interworking:** 0 branch defects, 0 function-word defects and 0 Thumb installer symbols on every variant; 15
    verified thunks for all four. Two replay-found defects were fixed with build-time refusals: a `bl` to a NOTYPE
    stock absolute, and a `bl` to an untyped `.S` label. VERIFIED (static and replay).
11. **Bytes:** ARM 320,412 B. Saving per file: profiles 512, directory 864, settings 1,824, recipes 10,624; all four
    14,144 B (306,268 B).
12. **Capacity:** headroom 7,268 B (ARM) and 21,412 B (Thumb) of 327,680 B. No reserved memory is eliminated: the region,
    state area, lease and BSS are unchanged.
13. **Equivalence:** 19 of 21 replays agree. JPEG pixels, screenshots and card files are identical, and every
    difference is timing or layout (0 unexplained). Two replays fail identically in both states, from row drift since
    M66/M67. VERIFIED (emulator).
14. **SKIN menu:** the CREATIVE EFFECTS row "SMOOTH SKIN EFFECT" offers OFF/WEAK/STRONG. Value 23, setting 0x413, format
    3, no new record. VERIFIED.
15. **Cold boot:** STRONG persists across power-off and cold boot (m82-k-keep → keep-b). VERIFIED.
16. **Recipes/custom:** the `smooth_skin` key is applied and saved ("weak"), and COMPARE lists SMOOTH SKIN. C1 carries
    WEAK and OFF; C2–C7 share C1's code path. RESET clears it. VERIFIED (C2–C7 by code path).
17. **Portraits:** synthetic skin-tone plane and chart only. Native levels are pixel-identical to M81's development
    runs. No real portrait was run. PARTIAL.
18. **Scratch:** 95,240 B (lease peak 95,264 B) from the pass lease, returned after the pass. One core. Never in RAW
    CONVERSION: status 6, no lease. VERIFIED.
19. **Stack:** static bounds: still pass 1,568 B (ARM and Thumb), SMOOTH SKIN stage 732 B, recipe save 160 B (Thumb
    152), recipe apply 200 B, settings tick 248 B, playback RESIZE 104 B, RAF 148 B. Dynamic boundary samples show no
    drift. The stock task stack margin is UNEXERCISED. PARTIAL.
20. **Setters compared:** 84 (76 new in a private upstream change), each verified by unique trace string; our 11 overrides agree.
21. **Defects corrected:** none in our setters. The PROVIA icon and WB index-vs-code defects do not apply to our code.
    M82's own defects corrected: two Thumb interworking defects (question 10), the CROP route, and the stack tool's peek
    (the M81 incident below).
22. **a private upstream change reuse:** the `smooth_skin` key and levels; setter addresses as verified facts. Snap focus, pixel mapping
    and DR priority are DEFERRED (file lists only). The 20-film calibration is kept. No region or spill layout is
    adopted.
23. **Chrome RAW:** M66/M68 conversion workflows rerun on the M82 image: OFF, WEAK and STRONG are pixel-identical to
    M68. SMOOTH SKIN is not applied (status 6). VERIFIED (emulator, build 4).
24. **Chrome optimization:** none. The 50,372 B tables stay in BSS, because a conversion has no lease. Lossless
    reconstruction is possible but would need a new memory contract.
25. **Framing:** not started; B-15 unchanged. DEFERRED.
26. **VIGNETTE workflows:** apply (JPEG byte-identical to M79), save ("vignette weak"), COMPARE ("1 DIFFERENT /
    VIGNETTE") and C3 restore are VERIFIED. A partial recipe is not listed natively (B-26, pre-existing since M79).
    BLOCKED.
27. **Smartphone:** no run; B-24 (MT5931 P2P device mode) unchanged. DEFERRED.
28. **Blockers:** B-25 resolved (A); B-26 added; B-24, B-15, B-16, B-17 and B-01 unchanged. 26 entries.
29. **Regression totals:** 3,626 passed, 0 failed, 0 skipped (894.88 s, run alone, faulthandler on): M81 3,610 + 15 new + 1 parametrized. 79 handled faults (the known 10/11 variation of one test). 0 input mutations of 120,842. Loader and supervisor 22 passed. Pre-regression 3,570 passed (56 boot tests deselected).
30. **Seals:** m69–m81 verified before work; m82-end written after the reports. m69–m82 are verified after writing
    (hand-over note).
31. **M82 hash:** recorded in the hand-over note outside the seal (a report cannot contain the hash of its own seal).
32. **M83 priorities:** 1 playback default activation (cold boot, PROTECT, malformed natively); 2 Thumb adoption
    (rebuild the two drifted replays); 3 SMOOTH SKIN real portraits; 4 B-26; 5 stack margin; 6 smartphone B-24; 7
    framing and crop-preserving RAW. M83 is not begun.

## 3. Incidents and unsuccessful attempts (preserved)

- **Sealed M81 file touched:** the first stack run imported M81's `pipeline_runs.peek()`. That rewrote
  `reports/m81-prov/pipeline/peek.json` with identical bytes: its hash still matches records/m81-end, and only the
  modification time changed. The runs are archived in `m59-experimental/m82/stack-failed-1`, and the tool now has its
  own peek.
- A system fork failure (0xC000026B) interrupted one pre-regression and a playback batch:
  `m82/pre1-interrupted.out`, `m82/pb-interrupted-1`.
- The first CROP batch was misrouted to RESIZE: `m82/pb-misrouted-1`.
- Thumb replay attempts 1 and 2 found the two interworking defects: `m82/tq-failed-1`, `tq-failed-2`. The first static
  audit is `reports/m82-prov/thumb/audit-all.json`.
- Stock RAW: an early wait reached AUTO POWER OFF (`src-failed-1`), and M/S shots taken at L used modded row counts
  (`sr-failed-1`).
- VIGNETTE recipe B: "Row 1 not reached" (`m82/vig-recipe-b-failed-1`, B-26).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
