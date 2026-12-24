# X100T M85 — Memory, -Oz and image size

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-19. The experimental allocation stays **327,680 bytes**. No new memory region, spill allocation or unverified
runtime storage was introduced.

## 1. Images

| Build | Image | Headroom | Identity |
|---|---:|---:|---|
| proposed default (Thumb-2 four files, playback hooks), unchanged | 306,428 B | 21,252 B | image 0dd055e5 (M84); plan blob 7b1a638e |
| default + framing (`X100T_FRAMING=1`, composer hook) | 306,988 B | 20,692 B | plan blob 505281c3 |
| default with -Oz on the cold non-pixel files (candidate) | 303,704 B | 23,976 B | scan build (not planned) |
| ARM fallback (`X100T_THUMB=ARM`) | 320,700 B | 6,980 B | — |

## 2. Thumb -Oz against Thumb

The candidate applies -Oz to the seven cold non-pixel files: x100t_fx_memory, x100t_shape, x100t_text_entry,
x100t_playback, x100t_raf_geometry, record_memory and setting. Every pixel engine keeps its level; this is M84's
`build_matrix.py oz` construction, reproduced by `scan_run.py OZ_COLD=1`.

| Measure | Thumb | Thumb -Oz |
|---|---|---|
| image | 306,428 B | 303,704 B (−2,724 B) |
| every-effect JPEG | 61facc06… | **byte-identical** |
| FILM SIM BKT JPEGs (3) | aaa084b0…, 88dce352…, b4af55a3… | **byte-identical** |
| task-27 high-water | 1,752 B | 1,752 B |
| passes, leases, skips | balanced, 0 skips | balanced, 0 skips |

**-Oz is not adopted (DEFERRED).** Its pixels and stack match in the measured workflows. Adoption needs a full
regression on the -Oz image, and the M85 final regression qualifies the unchanged default. The default stays the
fallback. Nothing else would need to change: the candidate is one build switch.

## 3. Headroom for features

21,252 B of headroom remain on the default. a private upstream change's grain store (101,696 B) does not fit and is not adopted
(X100T_M85_GRAIN_REVIEW.md). FILM ROLL's record fits inside the existing settings buffers
(X100T_M85_FILM_ROLL_DESIGN.md). No upstream spare-memory address (a private upstream change) is used.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
