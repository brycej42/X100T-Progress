# X100T M60: experimental emulator repair

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles. The experimental emulator is public FujiMod (Jake Teton-Landis and contributors, GPL-2.0). It is built locally with the changes below and never committed, pushed or sent upstream.*

2026-12-05.

**Result:**
- The stock X100T 1.11 now boots to REC in the patched experimental emulator, judged by the builder's own REC observation.
- From REC it captures a JPEG, plays it back, powers off through the stock sequence and cold-boots from its retained media with the file kept.
- **Recommendation: B, experimental and opt-in** (§6). The approved emulator stays the default and was not replaced.

## 1. Revisions and binaries

| | Identity |
|---|---|
| M59 experimental base | public FujiMod `98e18fef3ba438b17f2c9bde06bc032f284059a9` (2026-12-04T17:47:51-08:00); Unicorn `a98625a8ed6db488adf64fb082c031d78d8a8cbf` |
| M59 unmodified build (kept) | `m59-experimental/pkg/fujimod/_native.pyd`, sha `8d1bc5c0ee6d56647ade2d9665517358c87ed83c8c74b952bdbde349dcb75152` |
| M60 patched tree | `m59-experimental/m60/src`: a local clone of the same revision, built into `m60/target` with `m60/env60.sh` |
| M60 build 3 (qualified here) | `m59-experimental/m60/pkg/fujimod/_native.pyd`, sha `e097895c6983274524bd096172d045300d1278cbdfe05cc224a6608b0a45664c`, 194,171,904 bytes |
| Patch ledger | `m59-experimental/m60/PATCH_LEDGER.md`; diffs `m60-source.patch` (sha `c1a5dda6…`) and `m60-schemas.generated.patch` (sha `3e119096…`) |
| Upstream reference | public FujiMod PR a private upstream change head `8fd065b7dd8b7961a65fb3dcd9065838310a89fa`, fetched only into the isolated `m59-experimental/m60-ref` clone |
| Approved emulator | unchanged: sha `bd5b709ef091c25e1a86d72772dcb035fea2cc5081d2085bb9c8dbe6d550ada8` |

Build commands are those of M59: `exp_env.sh` + `cargo build --locked --release --manifest-path bindings/python/module/Cargo.toml --lib --no-default-features --features emulator`, with `m60/env60.sh` selecting `m60/target`.

## 2. Startup progression

Each refusal was reproduced, then repaired once its cause was established. Nothing was suppressed, and no invariant was weakened.

| Step | Build | Refusal or result | Cause | Change |
|---|---|---|---|---|
| 1 | M59 6 | `selected firmware has no observation facts` | the X100T declared no REC observation facts | P6, P7 (`X100T_M60_DEVICE_INITIALIZATION.md` §1) |
| 2 | M59 adapter | `body x100t plan: missing field 'options'` | seven devices without their (empty) startup inputs | P8 (§2 there) |
| 3 | M59 adapter | `invalid type: floating point '-102.0', expected i64` | the construction typed motor positions as `f64`, the plan and lens models as `i64` | P1–P5 (§3 here) |
| 4 | M60 1 (`f7029c72…`) | `boot control selections disagree with execution memory decoder` | the X100T body mapped the boot control's reset word 0 to decoder choice 1 | P9 (§4) |
| 5 | M60 2 (`846fcceb…`) | `missing physical sensor clock capture_sensor_43` | the run selected no sensor frame clock for the body's declared sensor | P10 (§4) |
| 6 | M60 3 (`e097895c…`) | **REC** at 90,022,884 instructions: UI 3, system 1, readiness clear | — | — |

Logs: `m60/qual/b1`, `b2`, `b3` (boot60.py) and `s1`–`s7` (stock60.py).

## 3. The lens-position defect (P1–P5)

- **Producer and consumer:** the catalog construction part `Optics.positions` (`crates/catalog-construction/src/parts.rs`) is produced from the body's `lens_bridge` optics. It is consumed by the plan (`emulator-exr2-plan/src/spec.rs:147`, `Vec<(i64, f64)>`), by `attach_aperture` (`emulator-parts-lens/src/lens/mod.rs:198`) and by the bridge (`lens/bridge.rs:91`).
- **Meaning:** the position is the iris motor's whole-step position. The X100T bridge declares `position_units_per_step` 64 and travel −109…0 steps. The model requires at least two rows with strictly increasing positions and finite positive f-numbers, and interpolates the f-number logarithmically *between* integer steps. No fractional step is intended anywhere.
- **Fix:** the construction type became `Vec<(i64, f64)>`. The X100T's seven rows (−102 … −11) were already integral; each was checked to be integral before it was rewritten without the decimal point. There is no truncation: a fractional or decimal-spelled position is now refused at parse time.
- **Regenerated, never hand-edited:** schemas (`catalog-schemas -- --write`, and `--check` passes) and Python catalog types.
- **Tests (6, `parts.rs`):**
  - whole steps;
  - travel boundaries and the i64 extremes;
  - fractional refusal;
  - decimal-spelled refusal;
  - malformed rows;
  - serialization round trip.
- **Other suites:** catalog 38 + 28, lens 49 and boot 65 + 4 pass. Every catalog body still parses.

## 4. Boot control and memory decoder (P9), sensor clock (P10)

**The invariant** is `Plan::validate_memory_outputs` (`emulator-exr2-plan/src/lib.rs:97-126`). For the boot control node (`block-98000`), every selection's choice must exist in its decoder. Some selection whose `word` equals the control's `selection_reset` must choose the decoder's `initial`.

| Value | X100T before | Source |
|---|---|---|
| boot control `selection_reset` | 0 | body `native_device_inputs.block98000` |
| selections | word 0 → choice **1**, word 1 → 1, word 2 → 1 | body construction `block98000.model.wiring` |
| decoder `initial` | choice-0's mappings (`cpu0-map-00`, `cpu1-map-01`, `dma-map-00`), index 0 | shared `catalog/soc/exr2/soc.json` |
| decoder choices | 2 | same |

- **Semantics:** at reset the EXR II address decoder holds its initial decode. The boot control's register reads its reset word then, so that word must name the initial choice. Later words select the remapped choice-1 decode.
- **Divergence:** the X100T body declared choice 1 for the reset word, so the plan contradicted the SoC before the first instruction. This is a catalog data inconsistency, not a model defect and not one of our adapters.
  - Bodies that boot natively (X-E2, X-E2S, X-M1, X-T10) declare 0.
  - The X100T, X100S, X20, X30, XA1, XA2, XQ and X-T1 declared 1.
- **P9** sets word 0 → choice 0. The invariant is unchanged.
- **P10:** the next refusal was `missing physical sensor clock capture_sensor_43`.
  - The body's image input names the sensor clock, which the builder connects only when the run selects one (`emulator-boot/src/exr2.rs:154`).
  - The X-E2S run selects `"sensor_frame_clock": "sensor"`, and the X100T run now does too.

**a private upstream change** contains the same two corrections (`9a4f28e15`: "the boot control's reset word selects the memory decoder's initial choice, which a ROM start requires (as on the X-E2S)"; `8fd065b7d`: the sensor frame clock). The full comparison is in the patch ledger and `X100T_M60_UPSTREAM_RECONCILIATION.md`.

## 5. Stock operation in the experimental emulator (build 3)

Stock firmware only: no mod, RAM patch, callee stub or memory write. The camera is opened through the shared camera builder (`Board.open_camera(body='x100t', firmware='1.11', …)`) with native physical-control input. The scripts are `m60/qual/stock60.py` and `boot60.py`.

| Capability | Result | Evidence |
|---|---|---|
| Boot ROM and firmware initialization | pass | `b3`: boot ROM sha `4ecedfbf…`, update sha `8c84b29e…` |
| REC screen | **pass**: builder status `rec` at 90,022,884 instructions, UI 3, system 1, readiness not pending | `s1`, `s3` |
| Live view and OSD | **pass**: P, SS 250, F 5.6, ISO 200 metered; AF-S; FHD60 14m31s; 883 frames | `s1/s01.png` |
| JPEG capture | **pass**: `DSCF0001.JPG`, 817,886 bytes, 4896 × 3264; EXIF FUJIFILM X100T, Digital Camera X100T Ver1.11, 1/250 s, f/5.6, ISO 200 | `s7` (sha `f17fe0be…`) |
| Playback | **pass**: PLAYBACK → UI 4, frame 100-0001 with its exposure | `s4/s04.png` |
| Normal shutdown | **pass**: power switch OFF → the firmware released its power hold (`supply off: power hold FFF88084 bit 0 released`) at 613,976,637 instructions | `s6` |
| Cold boot with the same card | **pass**: REC at 85,030,335; `DSCF0001.JPG` kept; the next shot is `DSCF0002.JPG` (the frame counter persisted in flash) | `s6` |
| Native menus (MENU/OK, DISP/BACK, selector, Q, dials, rings) | **blocked**: these controls are unavailable, `ADC calibration bytes are unavailable` | §5.1 |
| RAW+JPEG, image quality, framing, mod menus | **blocked** by the same | — |

### 5.1 New blocker: resistor-ladder keys need factory calibration data

- The X100T's MENU/OK, DISP/BACK, selector, Q, AEL/AFL, aperture ring, exposure compensation and shutter-speed dials are ADC resistor-ladder inputs. Upstream's control compiler (`emulator-controls/src/panel.rs:114`) reads their thresholds from the firmware's loaded configuration data (`generated_facts.cfgdata_location`).
- On the X70 that location is the service workflow's `configuration_pointer` (12466684). The X100T's equivalent word is `0xBE0548` (12453704).
- That word reads **0** at REC in this emulator: the camera's factory configuration data is never loaded. The service workflow's value `0x42068000` was recorded in a different state.
- Supplying that data would mean modeling factory calibration contents. That is outside M60's bound, and no fact was added for it.
- The eleven supported controls cover the shutter, PLAYBACK, DRIVE, Fn1, VIEW MODE, the viewfinder lever, Wi-Fi, the focus-mode switch, the command dial and the power switch.

## 6. Adoption recommendation

**B: usable for qualification as an opt-in experimental environment; not a replacement.**
- **Evidence for:**
  - stock boot, live view with metered exposure, JPEG, playback, stock power-off and cold-boot persistence pass;
  - upstream's own planning test now independently reports the X100T at REC.
- **Evidence against replacement:**
  - native menu keys are unavailable, so RAW+JPEG, image quality, framing and the mod's menus cannot be exercised;
  - the workspace runner is not API-compatible with this binary (M59);
  - none of the 3,252 approved tests runs on it.
- The approved emulator was not replaced, rebuilt or redirected. Its launcher and identity guard are unchanged.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
