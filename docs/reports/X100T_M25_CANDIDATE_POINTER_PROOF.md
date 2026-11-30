# X100T milestone 25: candidate-pointer proof, adversarial review (Gate 3)

*X100T research and development by Bryce Joles.*

2026-11-16. Re-examines the M24 claim that "no candidate pointer is formed." Tool: `reports/m25_tools/pointer_scope.py`. Records: `reports/m25-prov/pointer_scope_sites.jsonl`, `pointer_scope_summary.json`. **No camera.**

## Verdict on the M24 claim

**Not supported. Downgraded.** M24 scanned only `movw`+`movt` pairs in the resident sections and checked only the fall-through path after each site. A broader scan with a bounded data-flow explorer finds **160** candidate-range constructions, and **104 of them escape** the function. None is dereferenced on any explored path.

## Method

- **Scope:** every unit the upstream fujimod facts mark executable, bytes hash-verified (`exec_units.py`): boot, kernel0/1, section4, section5 and overlays 48/4a/4b. M24 covered only section4/5.
- **Construction scan:** a per-function linear constant tracker following `mov`/`mvn` with rotated immediates, `movw`/`movt`, register copies, `add/sub/orr/eor/bic #imm` and PC-relative literal loads.
- **Taint explorer:** from each construction, a bounded worklist over (pc, tainted registers) that follows both edges of every conditional branch. Taint flows through copies and arithmetic and is killed only by unconditional redefinition. It records DEREFERENCED, STORED, PASSED_AS_ARG, RETURNED, UNRESOLVED_CONTROL, STEP_LIMIT, COMPARED and MASKED.
- **Proof scope:** intraprocedural and bounded (600 states). Callees, memory round trips and values from mutable memory are **not** analysed.

## Results

| Unit | Sites | Proven non-pointer (intraprocedural) | Unresolved escape | Dereferenced |
|---|---|---|---|---|
| section4 | 4 | 1 | 3 | 0 |
| section5 | 3 | 0 | 3 | 0 |
| overlay48 | 36 | — | — | 0 |
| overlay4a | 1 | — | — | 0 |
| overlay4b | 116 | — | — | 0 |
| **Total** | **160** | **56** | **104** | **0** |

Constructions by form: movw+movt 152, `mov #imm` 7, PC-relative literal 1. The 153 overlay sites had never been scanned. Overlay escapes: 81 passed as call arguments, 52 stored.

## The four M24 sites, re-examined

| Site | M24 said | M25 finding |
|---|---|---|
| 0x91FE34 (0x57619E) | comparison constant | **Confirmed.** Compared, then dead on both paths: PROVEN_NON_POINTER |
| 0x10AC030 | value 0x55FFFF, comparison | **Value was wrong.** `mov r3,#1; movt r3,#0x55` gives **0x550001**; M24's tracker ignored `mov #imm` and used a stale `movw` half. On the branch path r3 is still live at `bl 0x10abca8`: UNRESOLVED_ESCAPE. Semantics: a switch over ID-like constants (0x450001, 0x550001, 0x660002, 0x760001) |
| 0x10BB480 (0x5C3A41) | "stored as data, overwritten before dereference" | **Wrong.** The overwrite is a `strb`, so only 1 of 4 bytes changes, and the slot's address escapes in r2 through `0x10ae438` → `0x99a870` → `0x99962c`. The bytes `41 3A 5C 00` are ASCII `"A:\"` with the drive letter patched in, so it is almost certainly a path string. If a callee read the word, though, it would get 0x005C3AXX, which is inside the candidate. UNRESOLVED_ESCAPE |
| 0x1184D8C | value 0x609B07, mask | **Value was wrong:** `mov r3,#1; movt r3,#0x60` gives **0x600001**, a bitmask tested by `ands r3,r3,r2,lsl r0` after `cmp r0,#0x16`. r3 reaches `bl 0x11ab3f0`: UNRESOLVED_ESCAPE. On that path the `ands` result is 0, so r3 = 0; that path-sensitive argument is not automated and not promoted |

## Bounded proof statements (what M25 does claim)

1. **Direct literal-load exclusion:** none of the 94 occurrences of the bytes 0x4D0000 / 0x5A0000 is the target of a PC-relative load (reproduced from M24). This covers only those two values. Other candidate-range literals are loaded (for example 0x5DB3D6 at 0xBD6C48).
2. **Proven non-pointer, intraprocedural:** 56 constructions.
3. **No intraprocedural dereference:** none of the 160 constructions is used as a memory base or index on any explored path. This agrees with the census (0 DEFINITE_OVERLAP).
4. **Unresolved constructed-pointer paths:** 104 constructions escape through stores, call arguments or returns. They stay UNKNOWN.
5. **Mutable-memory and DMA unknowns:** unchanged (Gate 7).

**M25 does not claim that no execution path can form a pointer into the candidate.**

## Controls

`tests/test_m25_analysis.py`:
- A genuine candidate pointer is detected, directly and through a register copy.
- An escape on the taken branch, the error class M24 missed, is caught.
- A stack store is an escape.
- A metamorphic mutation turns a proven-safe case into a dereference.
- The scanner finds rotated `mov`, `movw`/`movt` and add-chain constructions, and ignores out-of-range values.
