# X100T M71 — noise reduction

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. **Status: firmware writer located; emulator model inspected; no mode implemented.**

## Firmware (static and experimental-emulator evidence)

* **Luma NR group:** writer 0x93df08, descriptor table 0xb5f614 (12 descriptors from FFF44000), shadow 0x15328f0.
  It is uploaded through the dispatcher 0x10cad7c (mask bit 1) and copied by 0x97dff4 at shot time
  (`X100T_M71_REGISTER_WRITERS.md`).
* **Shadow fields** are written at shot time by pcs 0x93dcc8–0x93defc:
  * +0x10 = 0x960096 at NR 0, 0xfd00fd at NR +2;
  * texture halfwords 0x29, 0x1d, 0x19, 0x16 (`qual71p`).
* **Stock NR words** (M70): FFF44010/14 are 0 at −2 and 0xfd at +2; FFF44300 bit 16 is cleared at +2.
* The source of 0x96/0xfd upstream of the encoder was **not** found.

## Emulator NR model (experimental build 4, not modified)

* `crates/emulator-exr2-isp-output/src/still.rs`, header: "Spatial filtering remains unmodeled."
* The configuration words at still offsets 0x04–0x34 are range-checked and retained, and "not applied". The test
  `spatial_filter_configuration_is_retained_and_its_gap_still_refuses` pins this.
* RAW denoising and defect correction are also not modeled.

## Decision

No named mode is implemented:
* An NR mode changes only words the emulator retains and does not apply, so any pixel claim would be unsupported.
* The emulator is not modified.
* The mode contract stays as M70 recorded it, from the private upstream repository's noise-reduction design (reference only).

## Sensor model calibration

**Not determined in M71.** The stage at which sensor-scene color first oversaturates was not isolated. M70's
finding stands: sensor-scene colors are relative, not colorimetric. No film table was changed and no guest-side
compensation was added.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
