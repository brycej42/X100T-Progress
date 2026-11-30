# X100T milestone 20: PC-relative classification (Gate F)

*X100T research and development by Bryce Joles.*

2026-11-12. What a PC-based memory instruction actually accesses. **No camera.** Data: `reports/m20-prov/pc_relative_summary.json`, `pc_relative_classification.jsonl`.

## Four distinct things a "PC-relative" instruction may be

1. **Instruction-fetch bytes** — the processor fetching the instruction itself. This is never a DATA memory access and is never in the access population.
2. **Literal-pool data read** — `ldr rX,[pc,#imm]` reading a constant embedded in the code stream. The target lies in the read-only firmware image, NOT candidate RAM.
3. **Ordinary runtime RAM/data access** — a load/store whose base happens to be PC only in a mis-decode; excluded.
4. **Address-generation pseudo-op** — `adr`/`add rX,pc,#imm` computes an address but performs no memory access; not a memory effect, not counted.

## Counts (executable corpus)

| Class | Count | In candidate-RAM population? |
|---|---|---|
| LITERAL_POOL_READ (target in read-only region) | 26,357 | **No** — reads firmware image bytes |
| PC_BASE_NONLITERAL | 9,611 | **No** — excluded |
| PC_REL_OUT_OF_IMAGE | 0 | — |

Every PC-relative literal target resolved to a read-only region (0 out-of-image), so no PC-relative load is a candidate-RAM access.

## Why excluded from the candidate population

A literal-pool read touches the literal pool (firmware image), whose address space does not intersect `[0x4d0000,0x640000)`. Excluding PC-relative loads from CANDIDATE_RELEVANT does NOT exclude them from the ARCHITECTURAL memory population — they are real reads, just not of candidate RAM.

## Reconciliation with M19's 1,263

M19 counted 1,263 PC-relative literal loads only among the capped-function +1,688 delta. This census counts ALL 26,357 PC-based memory instructions across the whole corpus; the totals differ because the scopes differ, but the CLASS definition is identical and both exclude literal-pool reads from candidate RAM. Not merged with the separate +1,388 post-index repair.
