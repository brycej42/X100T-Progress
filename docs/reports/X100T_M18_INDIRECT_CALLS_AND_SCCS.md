# X100T milestone 18: indirect calls and SCCs

*X100T research and development by Bryce Joles.*

2026-11-12. **HOST STATIC ANALYSIS. No camera.**

## Indirect calls

`bx`/`blx reg` and computed branches: M18 resolves **no** target set. Effect: caller-saved registers havoced, result TOP (`UNKNOWN_TARGET`). No invented return pointer; immutable firmware objects are not havoced. Controls: `test_unknown_call_does_not_fabricate_return`, `test_call_clobbers_caller_saved`.

## Direct call graph and SCCs

The direct call graph is built from `bl` targets (`reports/m18-prov/callgraph.json` conventions). Function return summaries are one-pass and **not** iterated over SCCs: a recursive function's summary is TOP (sound — not an exact constant), so recursion is handled by conservatism, not by a fixpoint. Jump tables, finite target sets and SCC return fixpoints are **OFFLINE-REMAINING** (designed, not built at scale).

## Soundness

An unknown callee or indirect target never improves precision: it havocs. A `BOUNDED_CODE_RANGE` is never treated as a finite target set. No unknown target is silently dropped.
