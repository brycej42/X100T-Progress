# X100T milestone 21: instruction-family census (Gate 2)

*X100T research and development by Bryce Joles.*

2026-11-12. Independent, end-to-end oracle enumeration with no silent drops. **No camera.** Tools: `reports/m21_tools/effect_census.py` + `reports/m20_tools/arm_memory_oracle.py`.

## Method

Every executable word is decoded by the encoding-level oracle. Words Capstone cannot decode are kept as **synthetic `<undec>` havoc markers** (an unknown instruction may write any register → all registers havoced), so the CFG abstract interpreter still classifies their oracle-decoded memory effect soundly. Nothing is dropped.

## Families covered (from encoding, not Capstone operands)

Ordinary LDR/STR (immediate, register-offset, scaled, pre/post-index, writeback), byte/halfword, signed byte/halfword, dual-word (LDRD/STRD), load/store multiple (LDM/STM/PUSH/POP), stack aliases, exclusive (LDREX/STREX family), SWP, coprocessor memory (LDC/STC/VLDR/VSTR/VLDM/VSTM), PC-relative literal, conditional A32 execution, and multi-effect block forms. Thumb subset covered synthetically (Thumb NOT OBSERVED in firmware; see `X100T_M20_ISA_SURFACE.md`).

## Unknown / unsupported accounting

Capstone-undecodable candidate words: **40,827** — all enumerated (as `<undec>`), none dropped. Their classification is in `undecodable_classification.json` (Gate below). Recognized-but-unknown-memory-semantics forms (generic coprocessor footprints, empty register lists) are carried UNKNOWN.

## The post-index lesson, generalized

M19 skipped post-indexed accesses (operand-position assumption); M20 found LDM/STM/coproc omitted; M21 removes the last decoder dependency (Capstone enumeration) by enumerating with the oracle. Decoder completeness is treated as part of the safety case, not an implementation detail.
