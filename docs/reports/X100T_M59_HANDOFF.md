# X100T M59 handoff: emulator qualification, blockers and framing foundations (2026-12-05)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- **M58 record:** `records/m58-end` verified before any change (2,896 files). Every older record is preserved and M58 was not changed.
- **Regression alone** (`reports/m59-prov/baseline/`):
  - 3,235 passed, 0 failed, 0 skipped;
  - 0 input mutations of 5,749;
  - 79 handled reports at the baseline sites, 0 activations.
- **Integrity:** firmware, approved emulator (`bd5b709e…`), both FujiMod trees and Jake's checkout all OK. Taylor's 27 files unchanged.
- **Jake's checkout:** `<private rev>`, status identical to the M58 seal.

## Results

1. **Experimental emulator** (`X100T_M59_EMULATOR_QUALIFICATION.md`):
   - public FujiMod `98e18fef` built in an isolated, opt-in tree outside every protected checkout (`m59-experimental/`), after six attempts, with every build adapter recorded;
   - binary sha `8d1bc5c0…`; all toolchains downloaded for M59, with hashes recorded.
2. **X100T boot there: blocked.** In order:
   - no REC observation facts;
   - after an experimental-only facts adapter, eight devices without startup inputs;
   - after bare inputs, an upstream type defect: optics positions are `f64` in the catalog type and `i64` in the plan.
   - M59 stopped there, as the brief requires. Exact record: `reports/m59-prov/experimental/qual_BLOCKER.md`.
3. **Upstream reconciliation** (`X100T_M59_UPSTREAM_RECONCILIATION.md`):
   - all ten revisions postdate the approved pin `8ecd0309`, so none is in the approved emulator;
   - their X100T results (movie, WIRELESS screen, lens, focus) are upstream reported and were not reproduced;
   - requirements delta: none (`reports/m59-prov/requirements_delta.json`).
4. **Stock qualification, side by side:** approved environment, pass for:
   - cold boot, shutdown, LCD live view and menus;
   - JPEG (4896 × 3264), RAW+JPEG, playback and the nine sizes (in the regression);
   - JPEG-card persistence.

   Partial or not modeled: EVF, OVF, focus, exposure metering. Experimental environment: every row blocked.
5. **RAW card restart:** reproduced with **stock firmware only** (`m59-b-rawrestart2-a/-b`). A RAW+JPEG card fails to boot with `SD write exceeds sparse allocation bound`; the JPEG-only control restarts. The failure is independent of the mod.
6. **Movie:** stock Fn1 MOVIE is refused at the scaler exactly as in M37 (0x9398a4, 146,880 zero-chroma pairs).
7. **Wireless, focus and exposure:** not exercised or not modeled in the approved emulator. Upstream reports exist but were not reproduced.
8. **CL/CH burst:**
   - the stock DRIVE button and menu work;
   - with CL set (continuous word 1), a held full press saves no file and raises nothing, even 54 s later (`m59-b-burst-cl2/3`);
   - the mod's skip condition (+0x0c == 1) matches that live word, but the bypass cannot be exercised;
   - the requirement and the untested behavior are recorded.
9. **M58 mod in the experimental emulator:** not exercised, because stock does not boot there (`X100T_M59_COMPATIBILITY.md`). M58's behavior is preserved and unchanged in the approved environment.
10. **Framing foundations** (`X100T_M59_FRAMING_FOUNDATIONS.md`):
    - selection is established (picker node 0xa91b44, setting 0xe2, post and read sites);
    - in REC, stock never reads 0xe2, and none of the six resolved grid draw, fill, text or palette routines runs, in any DISP mode or after EVF/OVF (`m59-f-grid-calls`; only 0x19ac3ec runs);
    - there is no DISP. CUSTOM SETTING row;
    - **nothing was implemented** (no placeholder choice). Golden ratio and 65:24 remain unstarted.
11. **Memory:** no mod source changed. Image 292,116 of 327,680 bytes, headroom 35,564; layout enforcement kept; spill off; no new buffer; no region scans; 0 verified regions.
12. **Native UI:** unchanged, original style, no Focalized UI.
13. **Inventory:** 65 entries, unchanged (13 / 7 / 3 / 15 / 27); nothing promoted.
    - Separate classes are in `reports/m59-prov/classification.json`: approved verified 13, approved partial 7, experimental verified 0, upstream reported 4, host only 3, original approximation 7, static 42; physical: none.
14. **Regression** (`reports/m59-prov/final/`):
    - **3,252 passed** (3,235 + 17 in `tests/test_m59_qualification.py`), 0 failed, 0 skipped;
    - 0 input mutations of 5,834;
    - 79 handled Unicorn reports, all at the baseline sites (the same count as the M59 baseline); 0 correction activations;
    - integrity OK; Taylor's 27 files unchanged; Jake's checkout status identical to the M58 seal;
    - the experimental environment has only its own qualification report.
15. **Adoption recommendation: C (blocked for the X100T).** The approved emulator stays the default and was not replaced.

## Changes since M58

- **Code:** `src/x100t_dev/still_effects.py` gained the `BURSTn` drive token (native contacts only).
- **New tools:**
  - `reports/m59_tools/classify.py`;
  - `collect_experimental.py`;
  - `post_regression.py`;
  - `write_end_record.py`.
- **New tests:** `tests/test_m59_qualification.py` (17).
- **New reports:** `X100T_M59_*.md` (6). Standing docs updated.
- **Outside the workspace:** the opt-in `m59-experimental/` tree.
- No firmware, emulator, protected tree, Taylor file or publication workspace was changed.

## Unresolved blockers (exact)

- **Experimental X100T boot:** the optics type mismatch at `98e18fef`. Then avc-codec inputs, and further refusals that are unknown.
- **RAW card restart:** the approved emulator's sparse card bound.
- **Movie:** the scaler zero-chroma rule (route 2) and the warp packed-422 rule (route 1, M37).
- **Wireless:** not available in the approved fork.
- **Focus and OVF:** no device models.
- **Exposure:** unmetered.
- **CL burst:** no file, cause unknown.
- **Framing:** the draw path and its gate are unknown.
- **Aspect:** the L/M/S tables, encoder check, preview geometry and face arithmetic are unknown.

## Next task (not begun)

See `X100T_NEXT_MILESTONE.md`.

## Upstream

- Public repository only, cloned into the isolated tree. No contact, issue, comment or pull request.
- Nothing fetched into a protected repository. No upstream code, table or asset copied into the workspace.
- No commits or pushes.

NO DEEP RESEARCH. NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

**Correction (M60, 2026-12-05):** the RAW-card description above is superseded. A RAW+JPEG card restarts (`m60-r-rawrestart-noshot`); the refusal is the run card's 81,920-sector host sparse-allocation budget, reached by a second RAW write in the card's lifetime with or without a restart (`m60-r-raw-two-shots`). See `X100T_M60_RAW_CARD_PERSISTENCE.md`.
