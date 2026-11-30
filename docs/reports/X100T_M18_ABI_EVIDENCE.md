# X100T milestone 18: ABI evidence

*X100T research and development by Bryce Joles.*

2026-11-12. Whether the firmware follows AAPCS — not assumed. **HOST STATIC ANALYSIS. No camera.**

## What M18 assumes (conservatively)

M18 does **not** assume AAPCS register preservation to refine state. Its call model is deliberately conservative:
- at `bl`/`blx`, **all caller-saved registers (r0–r3, r12) are havoced to TOP**;
- r0 is set from a callee return summary **only** when that summary proves an exact constant return;
- **no** assumption that r4–r11 are preserved across a call is used to keep a pointer value (they are left as-is only because the analysis is intra-function and a call does not write them in this function's instruction stream — but any value flowing *into* the function via r4–r11 is already TOP at entry).

## Evidence observed (not relied upon)

Push/pop register sets across the firmware overwhelmingly save/restore `{r4–r8, fp, lr}`-style sets, consistent with AAPCS callee-saved preservation — but M18 does **not** use this as a refinement, because r9 is platform-sensitive and r11 is sometimes a frame pointer and sometimes a general callee-saved register. A per-function CALL_ABI classification was **not** forced; the conservative model above is used instead.

## Status

CALL_ABI per function: **INSUFFICIENT_EVIDENCE used conservatively** — M18 does not refine on ABI assumptions. This keeps results sound at the cost of precision (argument/return bases stay UNKNOWN unless a summary proves an exact constant).
