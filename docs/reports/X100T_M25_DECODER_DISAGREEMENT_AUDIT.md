# X100T milestone 25: decoder disagreement audit (Gate 2)

*X100T research and development by Bryce Joles.*

2026-11-16. Per-record audit of the 6,417 ORACLE_ONLY words (oracle says candidate-relevant memory access, Capstone decodes the same word to a non-memory mnemonic). Tools: `reports/m25_tools/coproc_fields.py`, `oracle_only_audit.py`. Records: `reports/m25-prov/oracle_only_records.jsonl` (6,417 lines), `oracle_only_summary.json`. **No camera.**

## Method

Every record keeps the address, raw word, oracle interpretation, Capstone interpretation, ISA assumption (A32), condition field, architectural field class, kind/width/base, region evidence, classification, evidence list, confidence, and census treatment. The field class comes from the A32 encoding fields themselves, not from either decoder's mnemonic. In the coprocessor space (bits[27:25] = 110), op1 = bits[25:20] decides:

| op1 | Instruction | Memory? |
|---|---|---|
| `00000x` | UNDEFINED | no |
| `00010x` | MCRR / MRRC (coprocessors 10/11: VMOV between two core registers and a double) | **no** |
| otherwise | STC/LDC, VSTR/VLDR, VSTM/VLDM | yes |

Region evidence is the upstream fujimod X100T unit table (same firmware hash), which marks `resources2` (0x130000) and `resources3` (0x640000) non-executable. That is upstream evidence, not a proof of non-execution.

**Classifier validation.** Across every coprocessor-space word in the corpus, the field class agrees with Capstone on all words both decode: 32,240 memory and 4,921 register-only, with no memory-versus-register conflict. The only differences are words Capstone cannot decode: 17,199 UNDEFINED, 866 memory, 377 register-only, and 145 that Capstone decodes to another family.

## Results (all 6,417 retained)

| Classification | Count | Confidence |
|---|---|---|
| REGISTER_ONLY_OR_UNDEFINED_ORACLE_OVERCOUNT (MCRR 1,925, MRRC 1,075, MRRC2 381, VMOV 315, MCRR2 46) | **3,742** | high: field decode agrees with Capstone |
| MEMORY_ENCODING_IN_EXECUTABLE_REGION_UNRESOLVED | 2,346 | low |
| MEMORY_ENCODING_IN_UPSTREAM_DATA_REGION | 329 | medium |

- **2,358 are PC-based LDM/STM.** With Rn = PC the base is exact (instruction address + 8), so their footprints are exact under the A32-at-load-address model: **none reaches the candidate**.
- By region: section4 3,931, section5 1,816 (upstream-executable); resources3 560, resources2 110 (upstream data).
- 513 carry the AL condition.

## Corrected claims

1. **M24 said the ORACLE_ONLY set is "92% non-AL, so data-as-code." That framing is withdrawn.** A condition field is not evidence of data. Most of these words are valid register-only coprocessor transfers that the production oracle wrongly counts as memory, and most sit in upstream-executable sections.
2. **The production oracle over-counts the coprocessor space.** `decode_a32` treats every bits[27:25] = 110 word as LDC/STC. Across the whole 645,926-site census this adds **21,130 sites** (17,120 UNDEFINED, 4,010 register-only) that are not memory accesses. The error is conservative: extra sites, no hidden accesses.

## Census treatment

Nothing was removed. The production oracle and the 645,926 / 4,966,142 census are unchanged in M25 so the baseline stays reproducible. Fixing the oracle (oracle v2) and doing one controlled recount with a record-level delta is an M26 item.

## Limitations

- Capstone and our field classifier both follow the ARM ARM coprocessor encoding table. They agree, but they are not fully independent of each other's assumptions.
- Reachability is evidenced only at region level (upstream unit flags). A word in an executable section is not proven executed, and a word in a data unit is not proven never executed.
