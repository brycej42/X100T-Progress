# X100T milestone 20: independent memory-effect census (Gate C/D)

*X100T research and development by Bryce Joles.*

2026-11-12. An architectural memory-effect census decoded from encoding FIELDS, not Capstone operands. **No camera.** Tool: `reports/m20_tools/isa_census.py` (+ `arm_memory_oracle.py`). Data: `reports/m20-prov/memory_census.json`.

## The independence requirement (Gate C)

`arm_memory_oracle.decode_a32` classifies each word's memory effect from the ARM encoding: bits[27:25] select the class; P/U/B/W/L, Rn, register-list, op2 fields give kind/width/addressing/writeback/count. A host control (`test_oracle_is_independent_of_capstone_operands`) asserts the oracle source contains no `ARM_OP_MEM`, no `operands`, and no `import capstone`. Capstone is used only for the differential cross-check (Gate E), never as the source of truth.

## Populations (Gate D) — executable corpus

| Population | Count |
|---|---|
| MEMORY_INSTRUCTION (one per memory-instruction word) | 681,894 |
| MEMORY_EFFECT (documented representation below) | 681,894 |
| CANDIDATE_RELEVANT (non-PC-literal base) | 645,926 |

**Chosen representation (Gate D):** block transfers (LDM/STM/PUSH/POP) → ONE conservative contiguous range effect of count×4 bytes (register count recorded); LDRD/STRD → ONE 8-byte effect; single transfers → one effect. So MEMORY_EFFECT == MEMORY_INSTRUCTION by construction; the denominator is never silently inflated by mixing instructions and expanded effects. Every report states which denominator it uses.

## Instruction classes the oracle recognizes (and M19 omitted)

M19's census keyed 8 mnemonics (ldr/str/ldrb/strb/ldrh/strh/ldrd/strd). The oracle additionally classifies, from encoding: LDM, STM, PUSH, POP (block, multi-address); LDREX/STREX/LDREXB/… (exclusive, STREX conditional-store); SWP/SWPB (RMW, deprecated); LDRSB/LDRSH (signed); register-offset LDR/STR; VLDR/VSTR/VLDM/VSTM and generic LDC/STC (coprocessor); PLD/PLI (prefetch read hint). Each carries: read/write/RMW, per-element width, transfer count, pre/post/offset addressing, writeback, conditional execution + cond code, store-conditional flag, multi-address flag, modulo-2^32 wrap flag.

## Undecodable / unknown-semantics
Executable corpus: undecodable 2,258; unknown-memory-semantics 51,439 (coprocessor-generic footprints, empty register lists, PLD-space). Sampled to `unsupported_instructions.jsonl`. These conservatively block census closure (Gate O) rather than being assumed non-memory.

## Caveat
No code/data separation; the corpus is largely data decoded as code. The census is a sound over-approximation of memory effects, not a proven instruction stream.
