# X100T milestone 20: memory-effect model (Gate D)

*X100T research and development by Bryce Joles.*

2026-11-12. The schema and footprint semantics. **No camera.** Code: `reports/m20_tools/memory_effect_schema.py`.

## A memory EFFECT

One architectural access footprint. `MemEffect` fields: `kind` (read/write/read_modify_write), `width` (bytes per element), `transfer_count`, `addr_mode` (offset/pre_index/post_index/pc_relative_literal/block), `base_kind` (base_register/base_pc/base_sp), `base_reg`, `index_reg`, `imm_offset`, `shift_amount`, `writeback`, `conditional` + `cond_code`, `store_conditional`, `multi_address`, `can_wrap` (modulo 2^32), `mmio_possible`.

## Footprint

`footprint_bytes()` = width × transfer_count. Overlap against the candidate uses the full contiguous footprint `[base, base + footprint − 1]` with 32-bit modular arithmetic (`interval_domain.overlap`). This is conservative:

- ordinary LDR word → 4 bytes;
- LDRD/STRD → one 8-byte footprint (count 1, width 8), covering Rt and Rt+1;
- LDM/STM/PUSH/POP → one contiguous count×4 window (direction DB/DA/IB/IA varies; the window is taken conservatively around the base so any represented direction is covered);
- STREX → the write footprint is represented, with `store_conditional` recording that the write may not occur (the possible write is modeled, never assumed-away);
- SWP → read_modify_write (both an access).

## Instruction vs effect populations (Gate D)

Two populations are defined and never mixed silently: MEMORY_INSTRUCTION (one per memory word) and MEMORY_EFFECT (block = one range effect). With the chosen representation they are equal; every report names its denominator. This avoids inflating NO_OVERLAP or UNKNOWN counts by expanding block transfers into per-register effects.

## Multi-address and conditionality

`multi_address` marks block/dual transfers (more than one address). `conditional` marks cond != AL (the write/read may not happen on a given execution). Neither flag is used to shrink a footprint: a conditional store still contributes its full footprint to the overlap test (sound: it MIGHT execute).
