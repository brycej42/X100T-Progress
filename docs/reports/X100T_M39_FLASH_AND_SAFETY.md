# X100T milestone 39: flash sites, section table and movie (Gates 4–6)

*X100T research and development by Bryce Joles. Static analysis of the decoded firmware. Emulator only; no camera.*

2026-11-22. **NO SAFE REGION VERIFIED. Nothing promoted to proven.**

## Gate 4: F11 and F14 (`reports/m39-prov/flash_ledger_m39.json`, from `reports/m39_tools/flash_ledger_m39.py`)

| Site | M37 | M39 | Evidence | Assumptions |
|---|---|---|---|---|
| **F11** `0x94df20` in `0x94de5c(dest, flash offset, length)` | UNKNOWN | **CONDITIONAL_BOUND** | The two callers `0x1a0255c` and `0x1a0c3ec` pass the constant **dest `0x426FE000`** and **length `0x20000`**: `[0x426FE000, 0x4271E000)`, physical `0x26FE000`, far above the candidate. The third route, wrapper `0x94dfa4` (call at `0x94dfc8`), is referenced nowhere: no `bl`, no data word, no `movw`/`movt` pair | ascending fill within `[dest, dest + length)`; code addresses formed only by branches, data words and `movw`/`movt` |
| **F14** `0x94e1b0` (call `0x99c96c` in `0x99c8dc`) | UNKNOWN | **UNKNOWN** (new evidence) | `0x99c8dc` is reached only through the function-table word at `0xb46aac`. Its destination is request field `[req+0xC]`, rounded up to even; its length is `[req+8]`, clipped by two frame values. All run time | — |

**Ledger:** CONDITIONAL_BOUND 8, OBSERVED_OUTSIDE 1 (F08), UNKNOWN 1 (F14). **PROVEN_BOUNDED 0; all 10 not proven.** An observed write outside the candidate (F08) proves nothing about other executions.

## Gate 5: the section table, forward from its accessors (`reports/m39_tools/section_table_flow.py`)

**New method:**
- M37 looked backward from each store, inside one function's straight-line window.
- M39 follows each accessor's result forward, one call level deep:
  - accessors: getter `0x920958`, lookup `0x920974`, header word 1 `0x9209dc`;
  - the result is followed through `mov`, immediate arithmetic and loads through the pointer;
  - into callees that receive it in `r0`–`r3`.

**Controls (tests):**
- **Positive:** a store through the pointer, a load-then-store, and an escape are all found.
- **Negative:** an overwritten pointer is not reported.

| Result | Value |
|---|---|
| Accessor calls in the firmware | **16** (7 × `0x9209dc`, 5 × `0x920974`, 4 × `0x920958`) |
| Stores through a table pointer in the callers | **0** |
| Escapes into other functions | **1**: `0x920974` → `0x9209dc` (an accessor that reads only) |
| Stores in the followed callee | **0** |
| Paths ending at an unconditional branch (not followed) | 8 of 16 |

**Interpretation:** no accessor result is written through, in the code reached straight-line from its call. That is new evidence that the table is read-only data for its users, **not a proof**: branches are not followed, and stores through pointers formed some other way (M37: 490,397 without established bounds) stay unbounded. The section table is **not** shown to be immutable. F16 still ends exactly at `0x4D0000` (zero margin).

## Gate 6: the movie warp table caller

The warp argument structure at `0x1575ee4` is filled in **`0x117d54c`** and passed to the warp entry at `0x117dad8`. Its table pointer (`+0x48`) is either:
- **`0x157605c`**, a RAM table, when the local flag `[fp-0x68]` is nonzero and either:
  - the mode (`r3`) is 9 and the table filled by `0x116e45c` has a nonzero word 1 or 2; or
  - the mode is not 9 and `0x1170eec(r6)` returns nonzero, in which case `0x117101c` fills the table;
- **0 (null)** otherwise, which selects the defaults the model accepts.

The other five callers forward structures that already exist. Which mode is movie recording is **not** established statically.

**Status: NOT-EXERCISED.** The two refusals stand:
- the warp register-content rule (0x30 / 0x48);
- the scaler zero-chroma rule.

No check was relaxed and no value forced.

**Wi-Fi: NOT-EXERCISED.** No upgrade, no PR, no toolchain or download.

## Unchanged

- 15 UNKNOWN register writes;
- the DMA maps reach the candidate;
- values 1 / 44 / 1;
- 1,028 held ABI sites;
- 301 AAPCS-conditional sites.

**NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.**
