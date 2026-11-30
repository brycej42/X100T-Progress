# X100T milestone 21: independent decoder / oracle (Gate 2/6)

*X100T research and development by Bryce Joles.*

2026-11-12. The oracle and its adversarial controls. **No camera.** Code: `reports/m20_tools/arm_memory_oracle.py`, `reports/m21_tools/effect_census.py`, `reports/m20_tools/witness_checker_v2.py`.

## Independence

Memory-effect classification derives from ARM encoding bits (class selector 27:25; P/U/B/W/L; op2; register list; coprocessor id). A host control asserts the oracle source contains no `ARM_OP_MEM`, no `operands`, no `import capstone`. Capstone is used only as a secondary cross-check in the differential and as the (now-optional) data-processing register-transfer helper; where Capstone cannot decode, the word is a havoc marker, so no analysis silently trusts it.

## Synthetic coverage (regression)

`test_m20_oracle.py` (19) + `test_m21_effect_census.py` (8): offset/pre/post-index, register-offset, byte/halfword, signed, dual-word, LDM/STM/PUSH/POP, LDREX/STREX, SWP, VFP/coproc, conditional, interworking marker, unknown-opcode accounting, wrap flag, footprint, one-to-many expansion, undecodable-havoc soundness.

## Witness checker v2 results (Gate 6)

Reconstructs each NO_OVERLAP witness from firmware bytes + independent decode + independent overlap recomputation (does not trust serialized effective address/width/mnemonic). Site-level witnesses (whole-instruction footprint) so a block transfer's NO_OVERLAP implies every child.

Corruption battery (each REJECTED): address into candidate · widen to span · corrupt footprint · PC→non-memory · unparseable value · boundary corruption · larger width crossing boundary. Monotonic soundness: weakening an input never yields a more precise safety result (UNKNOWN/MAY/DEFINITE → NO_OVERLAP impossible).
