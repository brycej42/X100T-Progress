# X100T M60: observation facts and device startup inputs

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles.*

2026-12-05. These changes are in the experimental M60 tree only (`m59-experimental/m60/src`, ledger P6–P8).

## 1. REC observation facts (P6, P7)

**Schema:** `FirmwareObservation` (`crates/catalog-remote/src/lib.rs:1420-1468`).
- **Consumers:**
  - native boot's `prepared()` and `observe()` (`crates/emulator-boot/src/lib.rs:478-496`, `1858-1903`), which decide REC;
  - the remote memory reader (`crates/remote/src/memory.rs:155-185`).
- **Pending readiness:**
  - category-one bit 9;
  - or a nonzero input-pending word;
  - or category-two bits outside the excluded mask;
  - or excluded bits while the override word ≠ 1;
  - or a nonzero operation-alert timer.

Every X100T value below was located in X100T 1.11 code (Ghidra corpus `.tools/corpus/x100t-111`, read only). It was not projected from another camera.

| Fact | X100T 1.11 | Evidence |
|---|---|---|
| `ui_mode` | `0xCB7DF4` (13336052) | established in the approved environment (`facts.json`); the alert callback `0x106ab1c` tests it against 3 |
| `pending_mode` | `0xCB7E00` (13336064) | established (`facts.json`) |
| `menu_active` | `0xC8D430` (13161520) | established (`facts.json` remote menu facts) |
| `menu_node` | `0xC8C0E0` (13156576) | established (`facts.json`) |
| `system_mode` | `0xCA3FC4` (13254596) | getter `0x9dcf7c` returns it; `0x9de648` compares it with 1 and 3; equal to upstream's X100T service-workflow `system_mode` word |
| `category_one` / `category_two` | `0xCB7588` / `0xCB7590` | `ui_category_has_bits_outside_mask` = `0x8fef1c`: case 0x1000000 masks the 64-bit word at `0xCB7588`, case 0x2000000 the one at `0xCB7590` |
| `excluded_mask` | `0x4008` | REC parameter predicate `0x909820`: codes 0x20e0000 and 0x2030000 → bits 14 and 3 |
| `override_address` | `0xCB9200` | `0x909820`: `if (DAT_00cb9200 == 1) return false` after the category-two check |
| `input_pending` | **none** (0) | `0x909820` has no field check after the category-one bit-9 test; the X70's `ui_frame_field_d248` check is absent |
| `operation_alert_timer` | `0xCB7654` | activations `0x1080020` and `0x106d328` start timer `0x10F` with handle argument `0xCB7654` (`DAT_01080084`, `DAT_0106d6a8`); callback `0x106ab1c` posts `0xA00, 0` and clears it. Jake's strict-ff80 research lists the same handle and timer id |
| `rec_mode`, `setup_mode` | 3, 5 | established UI mode values |

- **Corrections to M59:** M59's experimental adapter projected six of these from X70 offsets.
  - Five of them were wrong: system mode, both categories, override and the alert timer.
  - M59's input-pending address does not exist on the X100T.
- **P7:** native boot read `input_pending` unconditionally, which for the X100T would mean physical address 0. It now treats 0 as "no such word", as the remote reader already does.
- **Validation through transitions:**
  - Readiness clear at REC: `rec` at 90,022,884 instructions.
  - Shot taken from REC (`s4`).
  - PLAYBACK enters UI 4 and returns.
  - Stock power-off.
  - Cold boot back to REC at 85,030,335 (`s6`).
  - MENU and SETUP transitions cannot be driven here (ADC calibration, `X100T_M60_EMULATOR_REPAIR.md` §5.1).
- **Independent agreement:** public FujiMod PR a private upstream change declares the same twelve values.

## 2. Device startup inputs (P8)

The startup inputs are defined in `crates/catalog-run-inputs/src/native_inputs.rs` (`RunNativeDeviceInputs`). For seven of the eight devices the input struct is **empty**. A bare `{"kind": …}` therefore declares no value at all, and the omission was a configuration omission, not a missing model.

| Node | Kind | Input struct | Register windows | Shared EXR II evidence | Classification |
|---|---|---|---|---|---|
| `dram_controller` | `dram` | `NativeDramInputs {}` | from the X100T construction (unchanged) | X-E2, X-E2S, X-M1, X-T10 declare `{"kind": "dram"}` | config omission |
| `dram_phy` | `dram-phy` | `NativeDramPhyInputs {}` | unchanged | same | config omission |
| `reset_control` | `reset` | `NativeResetInputs {}` | unchanged | same | config omission |
| `memory_dma` | `memory-dma` | `NativeMemoryDmaInputs {}` | unchanged | same | config omission |
| `peripheral_22_parameters` | `parameters` | `NativeParametersInputs {}` | unchanged | same | config omission |
| `hdmi` | `hdmi` | `NativeHdmiInputs {}` | unchanged | same | config omission |
| `peripheral_28_outputcontrol` | `block86000` | `NativeBlock86000Inputs {}` | unchanged | same | config omission |
| `avc_codec` | `avc-codec` | options in the construction: `backend: software`; IRQ core 0 line 75; windows `0xFFF60000`/256 and `0xFFF60700`/1280 | X-E2S identical | already declared; not an omission |

- No register value, IRQ or default was invented, and no assertion was disabled.
- Register windows, IRQ wiring and dependencies come from the unchanged X100T construction.
- The boot runs these models from reset through REC, capture, playback and power-off without a device refusal.

## 3. Boot control and sensor clock

See `X100T_M60_EMULATOR_REPAIR.md` §4 (P9, P10).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
