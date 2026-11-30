# X100T milestone 20: Capstone differential (Gate E)

*X100T research and development by Bryce Joles.*

2026-11-12. Oracle vs Capstone, per word. **No camera.** Tool: `reports/m20_tools/census_diff.py`. Data: `reports/m20-prov/m19_vs_m20_summary.json`, `m19_vs_m20_census.jsonl`.

## Why a differential

M19's census trusts Capstone twice: it enumerates instructions via `next(MD.disasm(word))` (words Capstone can't decode are silently dropped) and it classifies memory via the operand array. The oracle removes both dependencies. The differential measures exactly where they diverge.

## Category accounting (complete)

All 3,474,915 executable words fall in exactly one category; counts sum to the total. See the table in `X100T_M20_M19_RECONCILIATION.md`. Highlights:

- **BOTH_MEMORY_AGREE = 288,356** = M19's exact population.
- **WIDTH_DISAGREEMENT = 0**: no word where both call it memory but disagree on width.
- **M19_ONLY = 0**: Capstone+M19 never classify a candidate access the oracle misses.
- **M20_ONLY = 357,570**: the oracle's additional coverage.
- **ONE_UNDECODED = 203,232**: one decoder decoded the word, the other did not (mostly data regions; the oracle always produces an A32 decode, Capstone returns None on invalid encodings).
- **BOTH_UNDECODED = 2,123**.

## Two kinds of M20_ONLY

1. **New instruction classes** (~250k): block transfers, coprocessor, dual, signed, register-offset — memory semantics M19's 8-mnemonic dict never covered. These are genuine decoder-coverage gains.
2. **Capstone-undecoded words the oracle decodes as memory** (~104k STR/LDR/… forms): data-as-code disagreement. Both tools are decoding data here; the oracle's A32 decode is not "more correct," it is "more permissive." Reported, not claimed as real code.

## No decoder disagreement on candidate-relevant semantics

Across the 288,356 words both call memory, kind and width always agree (WIDTH_DISAGREEMENT = 0, and the oracle's read/write matches the mnemonic). No Gate-R decoder-disagreement stop condition is triggered on candidate-relevant words.
