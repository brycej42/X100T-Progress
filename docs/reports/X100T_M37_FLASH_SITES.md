# X100T milestone 37: F03 and the other unresolved flash sites (Gate 3)

*X100T research and development by Bryce Joles. Static analysis of the decoded firmware and stock-only emulator traces (read-only instruction observer).*

2026-11-20. **None of the ten sites is proven. The strict count of 10 unproven sites stands; this milestone adds evidence per site.**

Records:

- `reports/m37-prov/flash_ledger_m37.json` (from `reports/m37_tools/flash_ledger_m37.py`);
- static references in `flash_site_refs.txt`;
- the callee-save audit in `f03_target_audit.txt`;
- the trace in `flash-trace/trace.json` (stock: boot, menu walk, photo, playback), alongside the M32 reader trace (boot, language).

| Site | Class | Destination and length | Evidence | Assumptions |
|---|---|---|---|---|
| **F03** `0x94d3cc` | CONDITIONAL_BOUND (+ observed) | `0x449C4000` (physical 0x49C4000), 26 blocks observed | r4 = 0x449C4000 observed both after `movt` (0x94d3a4) and at `mov r2, r4` (0x94d3c0). The indirect targets that broke the M28 audit, as observed: `0x9c52b4` → `0x412c0`; `0x9c52c0` → `0xd1190`, `0x41190`; **all pass** the callee-save audit. `0x415a0` was not taken (pointer word `[0xFFF00004]` = 0) | the target sets are as observed; `0x415a0` stays untaken or calls an audited target; ascending fill |
| **F05** `0x94d4e0` | CONDITIONAL_BOUND (+ observed) | **[0x1980000, 0x1F40000)** | length and flash offset from `section_table` entry 6 (`0x920974(6)`: 0x5C0000 bytes = 46 blocks); destination = static word **0x8A01A8 = 0x1980000** (via header word 1, `0x9209dc`); gate = header word 2 = 0 (`0x9209c8`). The static values equal the observation exactly | A: the `section_table` unit is unmodified when F05 runs (Gate 2); ascending fill |
| **F08** `0x94d808` | OBSERVED_OUTSIDE | `0x42068000`, 2 blocks observed (caller `0x9481d0`) | destination = `[0xBE0748]`, plus `0x9479b4(index)` for two callers. The **only constant-address writer** of 0xBE0748 stores the constant **0x42068000** (`0x948124`). The offset function is a range-checked jump table of small adds, not fully bounded | no computed-pointer writer of 0xBE0748; the offset stays below the wrap |
| **F11** `0x94df20` | UNKNOWN | — | two overlay callers pass `0x426FE000`; caller `0x94dfc8` passes a run-time r0. Not hit | — |
| **F14** `0x94e1b0` | UNKNOWN | — | the one caller `0x99c96c` passes r2 from a stack slot. Not hit | — |
| **F02** `0x94d26c` | CONDITIONAL_BOUND (no write) | — | `0x94d208`: no direct caller, no word equal to its address in **any** unit (executable or data), no movw/movt pair forming it, starts after `bx lr`. Never hit | code addresses are formed only by branches, data words and movw/movt (the strict checker's own stated assumption) |
| **F06** `0x94d5d0` | as F02 | — | `0x94d56c`: the same, starts after a `pop {…, pc}` | as F02 |
| **F21** `0x94e3e4` | as F02 | — | `0x94e3a4` | as F02 |
| **F22** `0x94e434` | as F02 | — | `0x94e404` | as F02 |
| **F24** `0x94f984` | as F02 | — | `0x94f944` | as F02 |

**Counts:** PROVEN_BOUNDED 0, CONDITIONAL_BOUND 7, OBSERVED_OUTSIDE 1, UNKNOWN 2.

**Coverage** (from `flash-trace/trace.json`):

- **Hit** in the M37 stock session: F01 (the wrapper), F03, F05, F08, F09, F16, F18, F19, F20, F23.
- **Not hit:** F02, F04, F06, F07, F10, F11, F12, F13, F14, F15, F17, F21, F22, F24.

**Correction 59.** M34 and M35 listed F05 as "object field `[r4+4]`" (run-time). It is static `section_table` data, read through header word 1.
