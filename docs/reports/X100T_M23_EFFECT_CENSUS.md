# X100T milestone 23: effect census — independent re-decode & completeness

*X100T research and development by Bryce Joles.*

2026-11-12. Confirms the M22 effect census is sound AND complete via a second decoder. **No camera.** Tools: `reports/m23_tools/decoder_crosscheck.py`. Data: `reports/m23-prov/decoder_crosscheck.json`, `candidate_literals.json`. Candidate `[0x4d0000,0x640000)`.

## Independent re-decode cross-check (Gate 3)

Every executable word was classified by TWO independent decoders: the encoding-level oracle (is_memory from encoding bits) and a COMPREHENSIVE Capstone memory-mnemonic detector (ldr/str/ldm/stm/push/pop/vldr/vstr/vldm/vstm/ldc/stc/swp/pld/pli/ldrex/strex — not just the 8 M19 forms).

| Category | Count |
|---|---|
| BOTH_MEMORY (both say candidate-relevant memory) | 598,682 |
| ORACLE_ONLY (oracle mem, Capstone other decode) | 6,417 |
| **CAPSTONE_MEM_ONLY (oracle MISS)** | **0** |
| CAPSTONE_UNDECODED | 246,047 |
| BOTH_NON_MEMORY | 2,623,769 |

**The oracle misses zero candidate-relevant memory forms Capstone catches.** BOTH_MEMORY + ORACLE_ONLY = 598,682 + 6,417 = **605,099** = the Capstone-decodable candidate-relevant population (reconciles with M22).

### A real completeness finding, investigated and resolved
The first pass flagged **38 CAPSTONE_MEM_ONLY**, all **VLDM/VSTM with base register = PC** (e.g. `vstmia pc!, {...}` — architecturally UNPREDICTABLE, i.e. data-as-code). The oracle correctly excludes PC-based accesses from candidate-RAM (identical to PC-literal LDR); the cross-check's Capstone-side PC-base filter had only caught the `[pc` single-transfer syntax, not the VFP `pc!` base. After making the filter family-precise (base is the first operand for ldm/stm/vldm/vstm; the destination for single transfers — so `ldr pc,[r1]` is NOT excluded), the count is 0.

## VFP double-word stride (Gate 3, verified against ARM VFP semantics)

A `VLDM/VSTM` of double-precision registers transfers 8-byte elements. Verified: `vldmia r0,{d0,d1,d2}` → child offsets [0, 8, 16], width 8 each, footprint 24 = Σ widths (conserves). Single-precision and word LDM stride by 4 ([0,4,8,12]). The M22 stride fix (stride = element width, not a fixed 4) is correct; before the fix an 8-byte-element block would have strided by 4 and broken conservation — which is exactly how the M22 conservation check caught it.

## Capstone-undecodable words (Gate 3)

Of 246,047 Capstone(ARM)-undecodable words, 203,899 are Thumb-mode-decodable and 42,148 are not. **This is NOT evidence of Thumb code**: the ISA surface is A32 (M20), and random data bytes frequently form valid 16-bit Thumb encodings. It only shows the bytes COULD form Thumb; no independently decoded Thumb entry point exists. The candidate-relevant subset (40,827, M21) remains classified UNKNOWN by the end-to-end census.

## Witness re-validation (Gate 3)

The effect-level witness checker re-validates NO_OVERLAP effects from firmware bytes (sample expanded to 5,000 for M23; see `reports/m23-prov/effect_witnesses.jsonl` and `witness_validation.json`). All 3 MAY_OVERLAP effects remain flagged. Zero definite overlap remains zero; UNKNOWN is not reduced.

## Candidate-range literals (cross-reference to memory safety)

Of the 94 candidate-range literal occurrences, **93 are not word-aligned** (cannot be a `ldr [pc,#imm]` pointer) and the 1 word-aligned one is targeted by **no** PC-relative load → **0 are loaded as pointers** into the candidate (`candidate_literals.json`). See `X100T_M23_MEMORY_SAFETY.md`.
