# X100T M62: experimental key-calibration repair (P12)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-05. **Status: REPAIRED in the experimental emulator.** The approved emulator was not modified.

## 1. Correction to M61

- M61 (`X100T_M61_INPUT_CALIBRATION.md`) said the configuration block "lives at address 0" and that upstream `LiveCalibration` "wrongly refuses base 0". **Both statements were wrong.**
- M61 read the pointer at `0xBE0548`. That was a hex conversion error: the document fact `cfgdata_location` is 12453704 = **`0xBE0748`**.
- The M62 witness (`reports/m62_tools/cfg_witness.py`, `reports/m62-prov/cfg-witness/witness.json`) ran the approved key driver `tools/bringup/physical_keys.py` `adc_input` against the approved emulator.
  - It uses the document fact `cfgdata_location` = {pointer, `0xBE0748`}, `emulator_confirmed: strict`.
  - **At REC:** the pointer reads 0. Every key is refused ("not a bounded pressed ADC level").
  - **About 150 M instructions after REC:** the pointer reads `0x42063000`, and every key resolves on ADC channel 8:

    | Key | Band |
    |---|---|
    | MENU/OK (EXE_M) | 352–460 |
    | Q | 562–665 |
    | DISP/BACK | 666–886 |
    | UP | 0–43 |
    | DOWN | 44–130 |
    | LEFT | 131–234 |
    | RIGHT | 235–351 |
- `reports/m62_tools/cfg_mapping.py` (`reports/m62-prov/cfg-mapping/mapping.json`) confirms that the bytes at 0+offset are ARM code, not configuration. M61's "configuration at address 0" was produced by the wrong pointer.
- Upstream's rule "base 0 = not loaded" is **correct**.
- The M61 seal (`records/m61-end`) is immutable. This report is the correction, and a pointer note is appended to the M61 report.

## 2. The fix (P12, smallest justified)

| File (experimental tree `m59-experimental/m60/src`) | Change |
|---|---|
| `catalog/firmware/x100t/1.11/firmware.json` | `generated_facts.cfgdata_location = {"kind": "pointer", "address": 12453704}`. The value is the catalog's own `card-files.generated.json` `configuration_pointer` and the approved document's strict fact |
| `crates/emulator-controls/src/panel.rs` | `mod x100t_calibration_tests`, 3 tests (below) |

**What was not changed:**
- no null check was disabled;
- no band was invented;
- upstream's refusal rule;
- the approved emulator, its executable and the runtime correction.

**Record:**
- Patch: `m60/m62-p12.patch` (sha `eb73e155…`). It is a git diff against base, so it includes the M60 firmware.json edits.
- Pre-change copies: `m60/p12-firmware.json.before`, `m60/p12-panel.rs.before`.
- Ledger: `m60/PATCH_LEDGER.md` §M62.

## 3. Focused tests

| Case required by the brief | Test or evidence | Result |
|---|---|---|
| Valid nonzero | `x100t_calibration_tests`: each recorded band resolves through `interval_mask(…, Some(&block), 1024)` to `Mask::range` of its band | pass |
| Valid zero | UP's band starts at 0 (0–43) and resolves. A zero *lower bound* is valid; only a zero *pointer* means not loaded | pass |
| Missing calibration | refused | pass |
| Invalid (zero-filled block) | refused | pass |
| Out of range (escaping the 1024 range) | refused | pass |
| Existing configurations | the other bodies' catalog tests: `fujimod-catalog` 38 + 28, `fujimod-catalog-remote` 4 | pass |
| Firmware fact equals the card-files pointer | `include_str!` comparison | pass |

- `cargo test -p fujimod-emulator-controls --lib`: 9 passed (`tests-p12-controls.log`).
- Build 4: `_native.pyd` sha `376033b0c02eeebd5bd53dfa0af5685ba870ff4516f15f48a63968ea5d313058`, 194,171,904 bytes, staged in `m60/pkg4`. Build 3 (`m60/pkg`) is unchanged.

## 4. Native input matrix (experimental build 4, stock firmware)

Driver: `m60/qual/stock62.py`. Controls are connected at REC; configuration is loaded by then. Evidence: `reports/m62-prov/experimental/`.

| Function | Run, step | Result |
|---|---|---|
| MENU/OK | a s01, d s01 | opens the SHOOTING MENU |
| Selector UP/DOWN/LEFT/RIGHT | d s02–s13 | cursor moves; use a hold of 4 M (the default 30 M hold auto-repeats, as a held key does) |
| Picker commit | d s05–s08 | IMAGE QUALITY → FINE+RAW committed; Q screen shows RAW F |
| DISP/BACK | d s10, s14, s17 | leaves the picker and the menu, back to REC |
| Q | d s16 | Q menu opens |
| Half and full shutter | d, e s01–s03, f s10 | capture |
| JPEG | e | DSCF0001.JPG 795,725 bytes |
| RAW+JPEG | f | DSCF0001.JPG 785,139 + DSCF0001.RAF 33,097,216 |
| Playback | e s04, s11 | image shown |
| Command dial | e s05 | rotates in playback |
| Live view | a s00, e s00 | REC frame presents |
| Shutdown | e `S:power_switch:OFF` | stock power-off sequence, supply off |
| Cold boot | e `PO`, s10–s11 | DSCF0001 kept; playback shows 100-0001 |
| Menus deep (RAW CONVERSION) | h, j | `X100T_M62_RAW_CONVERSION.md` |

**Anomaly:**
- The long matrix process (`m62-d-matrix`) ended with a segmentation fault after its last recorded step (R:600 after a full press) had completed with both files on the card.
- It was not reproduced in runs e, f, h or j, which repeat those presses.
- It is recorded, not explained.

**Not fabricated:** every key event goes through `press` on the catalog control, which resolves its ADC level from the firmware's own calibration.

## 5. Still blocked

**REC (movie):** not exercised. It is not part of the stock still path, and movie stays blocked as recorded in M59.

**Experimental mod qualification: not done.** The experimental emulator has no mod loader. Porting `power_cycle.boot_install` and `still_effects.install` needs:
- a code-write check;
- a translation-cache coherence check (the analog of the approved runtime correction `code_buffer_commit`).

This is bounded out of M62 and does not block the milestone.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
