# X100T M70 — memory accounting

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-07. Track E. Read only.

## 1. Code region: unchanged

M70 changed no mod source and no host module.
* Of the 55 `mod/`, `src/` and runner files sealed in `records/m69-end`, 54 hash equal.
* The one changed file is `experimental/m63_loader/run.py`, which gained the read-only `DUMP` step (host side; its M69 bytes are archived in the M69 snapshot).
* All 25 mod-loaded M70 runs (qual70f) loaded `reports/m67-prov/plan-final`, image SHA-256 `e9a1f9b46a6e2d3ca9853769ce3137b4da361f2fb91418daa3cc97f937a2dcc9`.

| | M69 | M70 |
|---|---|---|
| fx.bin SHA-256 | `e9a1f9b4…2dcc9` | equal |
| Region (`--card-budget 327680`) | 327,680 | 327,680 |
| Image | 306,168 | **306,168** |
| Headroom | 21,512 | **21,512** |

## 2. State, IDs, pages, icons

| Resource | M70 | Free |
|---|---|---|
| Settings format 3 file | 512 bytes, unchanged | 56 reserved bytes |
| Mod setting IDs 0x401–0x45f | none added | **84** |
| Native page groups (ceiling 13) | 9 used | **4** |
| Icon bitmaps | none added | — |

## 3. Budget for the deferred features

* A word filter for named NR modes or extended tone would sit at the still-engine upload. It needs no image buffer: a few words per shot, plus one setting ID each.
* SMOOTH SKIN as upstream describes it (quarter-resolution, both cores) would need a working buffer. That conflicts with "no additional full-resolution buffer" only if the buffer were full resolution. Not assessed further, since the feature is deferred.

## 4. Optimization

None applied: no change of behavior was justified by M70's evidence. The 21,512-byte headroom stands.

## 5. Constraints kept

Spill disabled. No additional guest region. No new full-resolution buffer. The `DUMP` step only reads guest memory.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
