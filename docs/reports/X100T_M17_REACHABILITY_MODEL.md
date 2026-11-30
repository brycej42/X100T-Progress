# X100T milestone 17: reachability model

*X100T research and development by Bryce Joles.*

2026-11-11. The scope of every "zero-hit" statement. **No camera.**

## Layers

| Layer | Extent |
|---|---|
| All decodable bytes | 3,228,868 words decode as ARM (92.9%); 246,047 words are data (literal pools, tables, resources) |
| Function bodies | 27,336 functions split at `push`/`stmdb sp!,{…lr}` boundaries (heuristic) |
| CFG-reachable per function | from the function's entry block via intra-function edges |
| Indirectly reachable unknown surface | indirect-call / computed-branch targets **not** resolved → their code may be analyzed as a separate function but their argument context is TOP |
| Data misdecoded as code | possible in the 7.1% data words; such "accesses" are spurious and overwhelmingly classify UNKNOWN |
| Alternate ARM/Thumb | the firmware is ARM state (`firmware.json`); Thumb was not assumed |

## Scope of the zero-overlap result

"**0 definite OVERLAP, 1 MAY_OVERLAP, 79,648 NO_OVERLAP**" is over: ARM-decoded memory-access records in functions analyzed by the intra-function CFG abstract interpreter, with caller argument context = TOP and indirect-call results = TOP. It is **not** "all firmware accesses": 209,007 records are UNKNOWN (unbounded bases, capped large functions), and inter-function/indirect reachability is not closed. The statement is scoped accordingly in every report.
