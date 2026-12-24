# X100T M84 — Memory

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. **No bytes were recovered by a new optimization in the default.** The Thumb default saves 14,272 B against
the ARM image (qualified in M83, adopted in M84). -Oz was **benchmarked and DEFERRED**. No spill region, extra
allocation or undocumented memory was used. The 327,680-byte experimental allocation is the limit.

## 1. Images

| Build | Image | Remaining | SHA-256 |
|---|---|---|---|
| default: Thumb four files, playback on | 306,428 B | 21,252 B | 0dd055e5 |
| ARM reference | 320,700 B | 6,980 B | c5c5097c |
| framing (opt-in, on the default) | 306,732 B | 20,948 B | c2af1a4e |

## 2. -Oz after Thumb

`build_matrix.py oz`, `reports/m84-prov/build-matrix/oz.json`: -Oz on the cold non-pixel files only. Every pixel engine
keeps its level.

| Build | Image | Remaining | Saved |
|---|---|---|---|
| ARM -Oz | 317,944 B | 9,736 B | 2,756 B |
| Thumb -Oz | 303,704 B | 23,976 B | 2,724 B |

Deferred: a different code generation for seven files needs its own full regression, and M84 changes one variable at
a time.

## 3. Color Chrome tables

The Color Chrome tables (50,372 B) stay. Only a lossless change would be acceptable, and none was made.

## 4. Upstream a private upstream change

Generators and tables (memory savings phase 3b): REFERENCE ONLY. Its generated tables are for other bodies' layouts;
any X100T equivalent must be lossless against the X100T's own tables.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
