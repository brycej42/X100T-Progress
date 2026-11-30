# X100T milestone 17: updater transaction graph

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-11. Secondary to CPU provenance; revalidated primitives with corrected terminology. Data `reports/m17-prov/updater_graph.json`. **No modified package, DAT or recovery media. No camera.**

## Revalidated primitives (VERIFIED IN ORIGINAL X100T FIRMWARE)

Erase `0x94c958` (r0=block, r1=count), program `0x94cb28` (r0=buffer, r1=block, r2=count); NAND `0x9bc4a0`/`0x9bc690`. All gated on readiness global `0xb66c9c==1`. Semantics are **not** inferred from names.

## Graph (evidence only)

Validation / version / checksum (partial) / decompress / erase / program = **located**. Readback, verify, metadata, bank selection, commit, rollback, restart = **UNKNOWN** (not traced). A/B banks, journal, rollback, ROM fallback, commit marker are **not invented** — absent evidence, they are UNKNOWN.

## Corrected terminology (supersedes earlier phrasing)

- Before the first erase: **"NO DESTRUCTIVE TARGET-FLASH MUTATION OBSERVED BEFORE FIRST PROVEN ERASE IN ANALYZED PATH"** (not "PROVEN CONSISTENT" — a global consistency claim is not closed).
- After erase / mid-program: **"traced transaction state is incomplete"** (not "PROVEN INCOMPLETE therefore unrecoverable"). **Recoverability remains UNKNOWN** — no X100T recovery path is established.

## Status

Erase/program path VERIFIED; commit/verify/metadata/rollback UNKNOWN; recoverability UNKNOWN. Unchanged from M15/M16 in substance, tightened in wording.
