# X100T milestone 31: the 15 candidate-valued register writes (Gate 2)

*X100T research and development by Bryce Joles. Register semantics read from FujiMod's emulator crates (Jake Teton-Landis, GPL-2.0; read only, nothing copied). Pin: `reports/m31-prov/fujimod_pin.txt`.*

2026-11-19. **All 15 stay UNKNOWN. No camera.**

Record: `reports/m31-prov/register_audit.json`. Upload contexts: `table_upload_contexts.txt` and `table_upload_cover.json`.

| Register | Value | Writer | Formation | Model checked |
|---|---|---|---|---|
| 0xfff1009c | 0x590002 | 0x925a84 | FIELD_INSERTED (`bfi` 9 bits at 16, 3 bits at 0) | no model |
| 0xfff142d0 | 0x580078 | 0x146cab0 | RUNTIME_STRUCT_COPY from writable 0x148e2d4 | no model |
| 0xfff18104 | 0x596062 | 0x930064 | FIELD_COMPOSED_FROM_ZERO (statistics window) | no model |
| 0xfff18304 | 0x596062 | 0x931300 | FIELD_COMPOSED_FROM_ZERO (statistics window) | no model |
| 0xfff19104 | 0x500002 | 0x97e034 | TABLE_UPLOAD (caller 0x93cb58, list 0xb5f080) | no model |
| 0xfff4303c | 0x5000a0 | 0x935880 | FIELD_COMPOSED_FROM_ZERO (width 0xa0, height 0x50) | `lz.rs` |
| 0xfff4413c | 0x540000 | 0x97e034 | TABLE_UPLOAD (0x93dc48, 0xb5f5cc) | `still.rs` |
| 0xfff44f4c, 0xfff44f50 | 0x5d07b0, 0x5d0184 | 0x97e034 | TABLE_UPLOAD (0x93eba0, 0xb5f6ec) | `still.rs` |
| 0xfff4503c, 0xfff45060 | 0x5507e6 | 0x97e034 | TABLE_UPLOAD (0x93eba0) | `still.rs` |
| 0xfff4533c, 0xfff4534c, 0xfff45350, 0xfff45360 | 0x5a0000, 0x5a07c3, 0x5a0172, 0x5a07dd | 0x97e034 | TABLE_UPLOAD (0x93eba0) | `still.rs` |

## What M31 adds

**The table loader.** `0x97dff4` is a descriptor-driven copy:

- `ldr r4, [r1, #-0xc]` at 0x97e014 takes the destination register from the descriptor;
- `str r5, [r4], #4` at 0x97e034 writes it.

Its 30 callers are listed. The 10 uploaded registers come from callers 0x93cb58, 0x93cbd8, 0x93dc48 and 0x93eba0. Test: `test_register_loader_is_a_descriptor_driven_copy`.

**Decompressor 0xfff4303c.** FujiMod's `crates/emulator-exr2-codecs/src/lz.rs` reads register 0x3c as two 10-bit dimensions (`& 1023`, and `>> 16 & 1023`). That model's address registers are 0x10, 0x20, 0x40 and 0x48. In the M30 stock scenarios, no candidate-valued write hit any of those. Test: `test_decompressor_model_reads_0x3c_as_dimensions`.

**Still processor 0xfff44xxx/0xfff45xxx (9 registers).** FujiMod's `still.rs` models its address registers at 0x10050, 0x10058 and 0x10060 of its window. The bank offsets written here (0x4f00–0x5360) are not among them. This corroborates non-address use **in that model** only.

**DMA instrument.** The RAM watch records device writes as `model-bus-write`. The positive control is the language bank: two 0x20000 writes at 0x600000 and 0x620000 (`test_dma_write_instrument_positive_control`).

**Negative control.** In the MMIO census, a constant candidate address stored to a register is flagged (`test_candidate_constant_to_mmio_is_flagged`).

## Why all 15 remain UNKNOWN

FujiMod's models are written from observation and could be incomplete. For 5 of the registers (0xfff1xxxx) there is no model at all. Proving that a register is not a DMA address needs a device datasheet or hardware evidence, and neither is available offline (**OFFLINE-REQUIRED**). Formation and model semantics are evidence about the value. They are not a proof of how the device uses it.
