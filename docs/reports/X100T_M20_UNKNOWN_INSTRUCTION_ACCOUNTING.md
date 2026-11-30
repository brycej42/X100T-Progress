# X100T milestone 20: unknown-instruction accounting (Gate O)

*X100T research and development by Bryce Joles.*

2026-11-12. Complete accounting of undecoded / unknown-semantics words. **No camera.** Data: `reports/m20-prov/unsupported_instructions.jsonl`, `memory_census.json`.

## Executable-corpus accounting

| Class | Count |
|---|---|
| Undecodable (no recognized A32 encoding) | 2,258 |
| Recognized but unknown memory semantics | 51,439 |
| Capstone-undecoded (one-decoder) words | 203,232 (differential ONE_UNDECODED) |

## Unknown-memory-semantics breakdown

These are recognized classes whose footprint cannot be bounded precisely and are therefore conservatively flagged: generic coprocessor LDC/STC (footprint depends on the coprocessor, UNKNOWN); PLD/PLI-space unconditional loads (prefetch hints, read, non-candidate-writing but marked unknown); empty-register-list block transfers (UNPREDICTABLE). None is assumed non-memory.

## No "rare instruction" exemption

Any potentially-memory-affecting unknown form conservatively BLOCKS census closure: it is counted as UNKNOWN, never dropped and never assumed safe. The 40,827 Capstone-undecodable candidate-relevant words that Gate G could not analyze (because the function walk is Capstone-driven) are likewise carried as UNKNOWN/unanalyzed, not silently omitted.

## Census-closure status

Because undecodable + unknown-semantics + Capstone-undecoded words remain, the census is **not closed to 100% decoded-as-known**. It is closed to 100% ACCOUNTED: every word is decoded-known, decoded-unknown, or explicitly undecodable. Silent omission: none (verified by `test_census_accounting_complete_on_slice`).
