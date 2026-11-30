# X100T milestone 20: interprocedural audit (Gate L)

*X100T research and development by Bryce Joles.*

2026-11-12. Audit of the exact-return summaries and call transfer rules. **No camera.**

## What exists (from M18, reused by M20)

5,720 one-pass exact-return r0 summaries (args = TOP; EXACT only if r0 is a resolved constant at every return, else TOP), applied callsite-wise at `bl`. Caller-saved registers (r0–r3, r12) are havoced at every `bl`/`blx`.

## Audit findings

| Concern | Status in the model |
|---|---|
| direct BL | summary applied to r0 only when EXACT; else TOP |
| BLX / indirect call | caller-saved havoced; result TOP; no target set resolved |
| ARM/Thumb state change | not modeled; indirect/BLX result conservatively TOP |
| tail calls / recursion / SCCs | recursive summaries → TOP; no SCC fixpoint |
| callbacks / unknown targets | caller-saved havoced; TOP |
| callee-preserved (r4–r11) | NOT assumed preserved (r9/r11 platform-sensitive) — conservative |
| memory side effects | **never inferred absent from a return summary** |

## The key soundness rule (Gate L)

A return-value summary says nothing about memory side effects. The model NEVER concludes "no memory write" from a return summary: callee stores are invisible to the one-pass r0 summary, so any memory an unresolved call might write stays possible (mutable objects stay TOP). If a call target is unresolved, all state the sound model requires is havoced.

## ABI assumptions

The only ABI assumption used is that `bl` havocs caller-saved registers — the conservative direction (assumes MORE is clobbered). No callee-preservation is assumed, so a firmware-like function that violates AAPCS cannot make the analysis unsound; it can only make it less precise. Parameterized / k-call-string summaries and SCC fixpoints remain **OFFLINE-REMAINING**.
