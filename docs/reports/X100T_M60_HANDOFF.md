# X100T M60 handoff: experimental emulator repair, RAW card capacity and upstream reconciliation (2026-12-05)

*Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

## Baseline

- `records/m59-end` (2,143 files) verified before any change. Older records are preserved.
- **Regression alone** (`reports/m60-prov/baseline/`):
  - 3,252 passed, 0 failed, 0 skipped;
  - 0 input mutations of 5,858;
  - 79 handled reports; 0 activations.
- Integrity OK. Taylor's 27 files are sealed. Jake's checkout status is identical to M59.

## Results, in the brief's priority order

1. **Decoder refusal: resolved.**
   - Invariant: `Plan::validate_memory_outputs`. The boot control's reset word must select the memory decoder's initial choice.
   - The X100T body mapped reset word 0 to choice 1; the shared EXR II SoC's initial decode is choice 0.
   - The body is corrected (P9). The invariant is unchanged.
   - Next refusal: the sensor frame clock, fixed by selecting it in the run (P10). See `X100T_M60_EMULATOR_REPAIR.md` §4.
2. **Stock boot and capture: pass in the experimental emulator** (build 3, sha `e097895c…`):
   - boot ROM to REC (90.0 M instructions);
   - metered live view;
   - JPEG 4896 × 3264 with X100T Ver1.11 EXIF;
   - playback;
   - stock power-off;
   - cold boot with the file kept and the counter continued.
   - **Blocked:** menus. The X100T's resistor-ladder keys need its configuration data, which reads 0 at REC there.
   - Observation facts and device inputs: `X100T_M60_DEVICE_INITIALIZATION.md`.
3. **RAW card: corrected and validated** (`X100T_M60_RAW_CARD_PERSISTENCE.md`).
   - **Corrected description:** RAW cards restart. The refusal was the run card's 81,920-sector host sparse-allocation budget (`tools/emulator/prepare/storage_factory.py:25`), reached by any second RAW write.
   - **Fix:** a justified 327,680-sector budget through the supported option `--card-budget`. Capacity, files, revision and every bound are unchanged. 7 tests.
   - **Stock:** 2 RAW+JPEG; restart plus a third; 2 RAW-only. **Mod:** 2 RAW+JPEG; restart plus a third.
   - All pass. Earlier files are byte-identical after restart, and the RAF structure is valid. The CFA is identical between stock and mod.
   - The original reproducers are kept.
4. **Mod: approved emulator RAW+JPEG with persistence, pass.**
   - Experimental: not qualified, because of the menus and the runner (`X100T_M60_COMPATIBILITY.md`).
   - No golden test was changed.
5. **Framing: blocked.** The guide is reached through MENU and DISP/BACK, which are ADC keys there. No option was added (`X100T_M60_FRAMING.md`).
6. **Fallback (naming): not started.** Stock boot was unblocked, so the fallback condition did not arise.
7. **Upstream** (`X100T_M60_UPSTREAM_RECONCILIATION.md`):
   - FujiMod PR a private upstream change independently agrees with every one of our corrections. Its body reduction was not taken. Not adopted.
   - FujiMod a private upstream change and a private upstream change: static.
   - a private upstream change (540 / 419 walkthroughs on 2026-12-05), a private upstream change and a private upstream change (deferred): reviewed read only.
   - The keyboard, RAW CONVERSION films, ACROS toning, WB SHIFT, smartphone wireless and PC AUTO SAVE stay UPSTREAM REPORTED.
   - Ties' acknowledgment of the hue-stage evidence report and the `itsties/X100T-Progress` repository are recorded.

## Final regression (`reports/m60-prov/final/`)

- **3,259 passed** (3,252 + 7 in `tests/test_m60_card_budget.py`), 0 failed, 0 skipped, in 795.78 s.
- 0 input mutations of 5,901. The 4 differences are the run's own output files.
- 79 handled Unicorn reports, all at the baseline sites (the same count and sites as the M60 baseline). 0 correction activations. No unexpected or fatal faults.
- Integrity OK: firmware, approved emulator `bd5b709e…`, both FujiMod trees and Jake's checkout.
- Taylor's 27 files are unchanged. Jake's checkout (HEAD `<private rev>`) status is identical to `records/m59-end`.
- No file was edited while the regression ran.

## Changes since M59

- **Code:**
  - `src/x100t_dev/still_effects.py`: `--card-budget`, `rebind_card_budget`.
  - `reports/m60_tools/` (`post_regression.py`, `write_end_record.py`).
- **Tests:** `tests/test_m60_card_budget.py` (7).
- **Reports:**
  - `X100T_M60_*.md` (7);
  - correction notes appended to three M59 reports;
  - standing docs updated.
- **Outside the workspace:**
  - `m59-experimental/m60/` (patched tree, builds 1–3, `PATCH_LEDGER.md`, patches, qualification scripts and logs);
  - `m59-experimental/m60-ref/` (isolated PR reference clone).
  - The unmodified M59 build is kept.
- Unchanged:
  - the firmware, the approved emulator, both protected FujiMod trees, Jake's checkout, Taylor's files and the publication workspace;
  - the mod source, the image (292,116 / 327,680 bytes, headroom 35,564) and spill (off);
  - the safe regions (none verified) and the inventory (65 entries; 13 / 7 / 3 / 15 / 27).
  - The M59 classification stands. Mod entries are still not exercised in the experimental emulator.

## Failed attempts preserved

- M60 builds 1 and 2 (decoder and sensor-clock refusals): `m60/qual/b1`, `b2`.
- `reports/custom-run/m60-r-raw-budget-a-failed-helper` (helper called properties as methods).
- `m60-r-raw-two-shots` (the original 81,920-sector reproducer).

## Unresolved blockers (exact)

- **Experimental menus:** ADC key calibration (configuration word `0xBE0548` = 0 at REC).
- **Framing draw path:** the experimental emulator is blocked by the above; in the approved emulator, as in M59.
- **Movie, Wi-Fi, focus, OVF, exposure, CL burst:** as in M59. Upstream a private upstream change reports the same multi-frame symptom.

## Recommendation

- Keep the approved emulator as the default.
- Keep the M60 experimental build opt-in (recommendation B) for stock boot, capture and persistence evidence only.
- Next: `X100T_NEXT_MILESTONE.md`.

## Upstream

- PR and issue metadata only, read only. PR heads fetched only into the isolated reference clone.
- No contact, issue, comment, claim or pull request. No commits or pushes.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
