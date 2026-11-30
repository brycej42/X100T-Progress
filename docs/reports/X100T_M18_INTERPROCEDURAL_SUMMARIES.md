# X100T milestone 18: interprocedural summaries

*X100T research and development by Bryce Joles.*

2026-11-12. The call-summary design. **HOST STATIC ANALYSIS. No camera.**

## Summary content

Per function, a one-pass summary of **r0 at return** computed with arguments = TOP: `EXACT(v)` if r0 is a resolved constant at every return point, else `TOP`. 5,720 functions have an exact-return summary.

## Callsite application

At `bl target`, caller-saved registers are havoced, and r0 is set from the callee's summary **when it is EXACT** — otherwise r0 stays TOP. This is **functional** (the summary is a function of the callee), and because exact-return summaries are constant, every callsite gets the same proven constant; a parameterized `return = arg0 + offset` summary is **not** implemented in M18 (it would need the callsite's arg0, which is designed but deferred — see limitation).

## Multiple callers

For an exact-constant return, all callers correctly get the same value. For functions whose return depends on arguments, M18 keeps the result TOP rather than fabricating a callsite-specific value — sound but imprecise.

## Recursion / SCCs / indirect calls

- Recursion: the one-pass summary does not iterate an SCC fixpoint; a recursive function's summary is TOP (sound — not an exact constant).
- Indirect calls (`bx`/`blx reg`): havoc caller-saved; result TOP. No target set is resolved in M18.

## Limitation (OFFLINE-REMAINING)

The parameterized `return = f(args)` summary, k-call-string context, and SCC fixpoints are **designed but not built at firmware scale** this milestone. M18's interprocedural gain is confined to exact-constant returns and immutable-firmware points-to. This is the honest, bounded scope.
