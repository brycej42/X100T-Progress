# X100T M61: experimental key calibration (`0x00BE0548`)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05. **Status: diagnosed, not repaired.**
- This was a bounded investigation.
- No pointer or calibration value was written or fabricated.
- No validation was disabled.
- The approved emulator (sha `bd5b709e…`) and the M60 experimental build 3 are unchanged.

## 1. Question

Why the M60 experimental build refuses every ADC key ("ADC calibration bytes are unavailable"), while the approved emulator drives the same keys.

## 2. Findings

| # | Finding | Evidence |
|---|---|---|
| 1 | The configuration pointer word `0xBE0548` holds **0** at REC in the **approved** emulator too, not only in the experimental build | `reports/m61-prov/peek-cfgptr.json`; `cfgptr/still-effects-path.txt` |
| 2 | In the approved emulator, virtual 0 maps to physical 0 (identity) | `cfgptr/approved-virtual-vs-physical.txt` |
| 3 | At REC (instruction 0 of the drive), physical 0 still holds boot code (`0x18f09fe5…`), and the bands read through it are unbounded. The approved driver refuses them: "Physical key calibration is not a bounded pressed ADC level" | `cfgptr/approved-adc-resolution.txt`, `still-effects-path.txt` |
| 4 | About 150 M instructions after REC, with the pointer **still 0**, the same reads at `0 + offset` are bounded. For example, MENU/OK (offsets 14312/14310) reads channel 8, bounds [352, 460], sample 406. This is unchanged after the menu opens (352 M instructions) | `cfgptr/still-effects-path-2.txt` |
| 5 | A physical write watch on `0xBE0548` saw only one write: the model-bus 32 KB block write at `0xBDE000`. The word is never written nonzero | `reports/m61-prov/watch-cfgptr.json`, run `m61-i-cfgwatch` |
| 6 | **Conclusion:** on the X100T 1.11 the configuration block lives at address 0. The firmware copies it over low memory after REC. A pointer value of 0 is the legitimate base, not "not yet loaded". The approved driver works only because the workspace drives keys after the copy | 1–5 |
| 7 | The experimental emulator's `LiveCalibration::new` (`crates/emulator-controls/src/lib.rs:59–74`) treats a base of 0 as "the firmware has not loaded its configuration yet" and refuses permanently. Separately, the experimental X100T catalog (`catalog/firmware/x100t/1.11/firmware.json`) has no `cfgdata_location` fact. The X70 entry has one (`pointer`, 12466684). The pointer is present only in `card-files.generated.json` as `configuration_pointer` 12453704 = `0xBE0548` | source read in `m59-experimental/m60/src` |

**The first meaningful divergence (finding 7):** upstream equates "base 0" with "not loaded". That holds on the X70 and is false on the X100T.

## 3. Proposed correction (not applied)

Recorded for a later, approved experimental patch (P12 in `m59-experimental/m60/PATCH_LEDGER.md` terms). It keeps every check:
1. Add the X100T fact `cfgdata_location: {kind: pointer, address: 12453704}` from the existing catalog value. No new number.
2. In `LiveCalibration`, decide readiness from the bands, not from `base == 0`. A location is ready when every admitted `configuration_u16` pair it serves reads as a bounded interval inside the ADC range, which is the approved driver's own rule (`tools/bringup/physical_keys.py` `adc_input`). Resolve this at press time, not once at open.
3. Before REC the keys stay refused, exactly as today.

**Not done, and why:**
- Writing a nonzero pointer, copying bands from the approved run, or skipping the bounded check would fabricate calibration or disable validation.
- Changing the readiness rule is an emulator design change for the experimental tree. It needs its own qualification (the X70 and other bodies must keep refusing early presses), which exceeds this milestone's bound.

## 4. Consequences

- Experimental menus, framing and mod qualification stay **blocked**, now for an identified cause rather than missing data.
- Priority 8 (qualify the mod in the experimental emulator) was not reached.
- The approved emulator's behavior is explained. No change there is needed.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.

---

**Correction note (appended in M62, 2026-12-05; the sealed copy in `records/m61-end` is unchanged).** The pointer read above was `0xBE0548`, a hex conversion error for the document fact 12453704 = `0xBE0748`. At `0xBE0748` the pointer is 0 at REC and `0x42063000` about 150 M instructions later. The configuration block is therefore not at address 0, and upstream's "base 0 = not loaded" rule is correct. The fix that was applied, P12, adds `cfgdata_location` to the catalog. See `X100T_M62_INPUT_REPAIR.md`.
