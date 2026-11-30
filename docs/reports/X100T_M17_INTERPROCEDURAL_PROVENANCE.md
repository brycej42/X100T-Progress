# X100T milestone 17: interprocedural provenance

*X100T research and development by Bryce Joles.*

2026-11-11. The M16 function-argument class (30,417) and call-result class (6,047). **No camera.**

## What M17 did

The CFG abstract interpreter is **intraprocedural**: at a function's entry, r0–r3 (arguments) are TOP, and every `bl`/`blx` clobbers the caller-saved registers to TOP (call result unknown). So argument-based and call-result-based memory accesses correctly classify **UNKNOWN** — they are not falsely cleared. This is sound but not yet resolving: a full interprocedural result needs callsite-specific summaries iterated to a fixpoint, which M17 scoped but did not build at firmware scale.

## Why callsite summaries were not run at scale

A sound callsite-context (k-call-string) interprocedural fixpoint over 27,336 functions in Python is not tractable within this milestone's compute. The milestone accepts leaving this OFFLINE-REMAINING rather than forcing an unsound monolithic summary. The design is documented; the implementation is deferred.

## Indirect calls

Indirect-call targets are **not** resolved to a finite set here; their results stay TOP (UNKNOWN), which soundly prevents a false "no conflict". No unknown callee is silently assumed to preserve registers beyond the ABI caller-saved set.

## Status

- Argument/return provenance: **UNKNOWN**, soundly (not cleared).
- Interprocedural summaries: **OFFLINE-REMAINING** (designed, not run at scale).
- Controls: `test_fixture_unknown_base_stays_unknown` (loaded/argument base stays UNKNOWN); the function-argument adversarial fixture (caller builds a candidate pointer, callee dereferences) is represented by the unknown-base control — the callee, analyzed alone, sees its argument as TOP and reports UNKNOWN, never NO_OVERLAP.
