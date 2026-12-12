# X100T M72 — handoff: native half-step tone, EXR II integration and capture development

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Emulator and host only. No camera, no real network, no commits, no upstream or contributor contact.

## Completed native features

| Item | Status | Evidence |
|---|---|---|
| HIGHLIGHT / SHADOW half steps (−2…+2 in 0.5 steps) | **built and verified in the emulator**; not exercised on a camera | X100T_M72_HALF_STEP_TONE.md, X100T_M72_TONE_PHOTOGRAPHIC_VALIDATION.md |
| Native pickers (shooting menu), Q display, recipes, C1–C7, RESET | built; Q value changes not exercisable (B-11) | X100T_M72_TONE_MENU_INTEGRATION.md, X100T_M72_TONE_RECIPE_COMPATIBILITY.md |
| RAW CONVERSION half steps | **not implemented, by design**: no field records a half value (B-12); a RAF develops at its recorded integer | X100T_M72_TONE_MENU_INTEGRATION.md |
| NR modes | not exposed; no mode established | X100T_M72_NOISE_REDUCTION.md |
| Continuous capture (a private upstream change) | CL completes in experimental build 4; first divergence located | X100T_M72_MULTIFRAME_CAPTURE.md |
| 152-byte fold | measured: 128 bytes linked; not adopted, not reclaimed | X100T_M72_MEMORY_ACCOUNTING.md |

## Half-step tone in brief

* Stock keeps its integer field (the lower neighbor, the "anchor"). The mod keeps the half value (values 20 / 21 of
  the unchanged format-3 settings file).
* At each of stock's 8 grid-lookup call sites, a looked-up entry at the anchor level is mixed with its upper neighbor
  by stock's own blend (t = 64). Both controls at half steps: bilinear, HL first.
* Final plan **plan-d** (308,156 bytes, headroom 19,524): mixes all three tone-indexed key ranges (0–99, 100–199,
  200–224). Keys 225–235 are not tone-indexed and stay stock.
* Integer levels are byte-identical to stock (pixels max difference 0). Every half level lies between its neighbors
  (0 of 168 wedge checks outside). RAW CFA unchanged. Maker notes record the anchor.

## Failed attempts (kept)

* nav1 in batch 1: 19 runs navigated wrongly; rerun in batch 3.
* Tone-report peek at plan-a's address in plan-b runs; fixed by symbol resolution.
* First maker-note decoder (unsigned tone values).
* The "99 of 99" claim, corrected to 64 stage G + 16 stage A.
* The first EXR II grid search; cause not isolated.
* **plan-b's Velvia +1.5 captured at +1 while the menu showed +1.5** (keys 100–199 not mixed). Fixed in plan-c.
* **plan-c left 7 lookups per shot (keys 200–224) at the anchor.** Fixed in plan-d. Combined photographs and HL −1.5
  changed slightly (max 11–13); the stage that consumes these keys is not identified.
* The first block-layout tests (fixed field range; per-variant subset), replaced by the union-subset test.

## Inventory, matrix, ledger and blockers

* Inventory: 65 entries, 24 / 15 / 3 / 9 / 14 (NOT IMPLEMENTED / BLOCKED / HOST ONLY / EMULATOR PARTIAL / EMULATOR
  VERIFIED). Extended tone moved NOT IMPLEMENTED → EMULATOR PARTIAL (COLOR beyond ±2 is still unbuilt).
* Capability matrix: per-aspect half-step section (16 aspects); physical evidence NOT EXERCISED for all.
* Blockers: B-03 resolved in the emulator; B-11 (no command dial in the experimental runner) and B-12 (no half-step
  metadata field) added.
* Ledger: 78 records; INV-17, 18, 20, 23 and 24 changed.
* EXR II index: assets 20–22 added. X70 1.10's grid is byte-identical; lookup and blend are semantically equivalent.

## Final regression

* 3,451 passed, 0 failed, 0 skipped, 855.79 s, run alone. 0 input mutations of 42,352.
* 79 handled faults, identical to M71 per test. 0 correction lines.
* Jake's checkout status identical to `records/m71-end`; adapted engines unchanged.
* Details: TEST_RESULTS.md (M72 section) and `reports/m72-prov/final/`.

## Historical limitation (carried)

**563 entries remain unrecovered and are not verified** (X100T_M69_HISTORICAL_INTEGRITY.md).

## Recommendation B (preserved)

Continue in the emulators; no camera. M73 ranking in X100T_NEXT_MILESTONE.md. M73 was not begun.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
