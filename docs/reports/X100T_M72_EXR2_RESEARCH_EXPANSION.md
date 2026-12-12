# X100T M72 — EXR II research expansion: the tone grid across bodies

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-08. Priority G, bounded.

* No Deep Research and no network.
* the private upstream repository was read only. Its Ghidra corpus and the X70 1.10 ELF were read, and no LFS pointer was materialized.
* Nothing was copied into the mod.

## Question

M72's half steps are built from the X100T's tone grid and stock blend (X100T_M72_HALF_STEP_TONE.md). Does another EXR II
body with local bytes carry the same grid and the same lookup and blend routines?

## Grid search (`reports/m72_tools/grid_search.py`, `reports/m72-prov/exr2/grid_search.json`)

* The tool scans every 4-byte-aligned offset of each loadable segment for at least 100 consecutive 48-byte entries
  `{u32 key = 0, 1, 2, …; 22 × u16 in 0x40–0x1fff; field 21 = 0x200}`.
* **Positive control:** in the verified X100T 1.11 image it finds exactly 0xb6289c, with 236 entries.
* **X70 1.10 ELF:** exactly one hit, at 0xb5f89c, with 236 entries.
* `reports/m72-prov/exr2/grid_compare.json`: the two grids' 11,328 bytes are **byte-identical** (sha256 9c476bbf…), and
  no entry differs.
* No literal-pool word in either image equals the base, so the code reaches the grid through a nearby label rather
  than a pool word.

A first run found nothing, not even the positive control. It is kept as a failed attempt in this note. The tool was
revised, and its field bounds widened to 0x40–0x1fff, before the rerun above. The grid's actual field range is
0xaa–0x15ce, so the bounds do not explain the first failure, and its cause was not isolated. The positive control is
what qualifies the rerun.

## X70 routines (the private upstream repository `tools/arm_corpus.py`, read only; `reports/m72-prov/exr2/x70_tone.json`)

| Role | X100T 1.11 | X70 1.10 | Observed in X70 pseudocode |
|---|---|---|---|
| Grid | 0xb6289c | 0xb5f89c | same bytes |
| Count word | 0xb654e4 | 0xb624e4 | same position after the grid |
| Lookup | 0x93b4cc | 0x938660 | linear key search at a 48-byte stride, copies 22 halfwords, unknown key copies entry 0 |
| Blend | 0x109bf18 | 0x109e690 | two lookups, then `a + ((t·(b − a) + 0x40) >> 7)` per halfword, 22 fields |
| Lookup call sites | 8 in four callers (2, 2, 1, 3) | 8 in four callers (2, 2, 1, 3): 0x109e6b0/6c0, 0x109e834/850, 0x109e968, 0x109ed3c/d68/eeec | same structure |

* Classification: **INSPECTED, structurally equivalent.**
  * M71's masked 12-word signatures for 0x93b4cc and 0x109bf18 had no X70 hit (X100T_M71_FUNCTION_MATCHING.md). The
    instruction sequences differ even though the behavior read from the pseudocode is the same.
  * The equivalence rests on identical data and on reading Ghidra's recovered pseudocode, not on execution on the X70.
* **Consequence (not implemented):** M72's half-step definition uses only the grid and the blend rule. It would give
  the same 22 fields on the X70 for the same keys.
  * No X70 build or hook is made.
  * No address is transferred.
  * X70 behavior is not claimed.

## Other M72 EXR II items

* **Noise reduction** (X100T_M72_NOISE_REDUCTION.md): at the shot, stock NR changes FFF44010, FFF44014 and one bit of
  FFF44300. The X70 NR mod design stays **REFERENCE ONLY**, because the emulator does not model spatial filtering.
* **Multi-frame capture** (X100T_M72_MULTIFRAME_CAPTURE.md, a private upstream change): CL completes in experimental build 4. The
  first divergence from a single shot is a live-view reprogramming before each frame.
* **Memory** (X100T_M72_MEMORY_ACCOUNTING.md): X100T only.

## Index update

`X100T_EXR2_RESEARCH_INDEX.json` / `.md` gain assets 20–22: the X70 tone grid, the X70 lookup and the X70 blend.
Asset 19 (the X100T grid) gains the M72 half-step use.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
