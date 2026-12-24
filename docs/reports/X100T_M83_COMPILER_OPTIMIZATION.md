# X100T M83 — Compiler optimization (Track F)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-17. Classification: **HOST-ONLY (build and static review)**. Four candidates are built and compared. The hot
pixel engines are unchanged in every one of them. No candidate is adopted on size alone: the extra -Oz level is not
the default (see X100T_M83_DEFAULT_CONFIGURATION.md). No spill. The prohibited span 0x004D0000–0x00600000 outside
the verified mod allocation is untouched; the image stays inside 0x5A0000–0x5F0000.

## 1. Candidates (`reports/m83_tools/build_matrix.py`, `reports/m83-prov/build-matrix/matrix.json`)

Frozen M83 source (B-26 included). Allocation 327,680 B. Each configuration is linked in its own process.

| Candidate | Thumb-2 (four management files) | Level | Image (B) | Headroom (B) | SHA-256 prefix |
|---|---|---|---|---|---|
| arm base (shipped) | no | base | 320,700 | 6,980 | c5c5097c |
| thumb base | yes | base | 306,428 | 21,252 | 0dd055e5 |
| arm oz | no | oz | 317,944 | 9,736 | 29fed6fb |
| thumb oz | yes | oz | 303,704 | 23,976 | 30a2f921 |

* **base** is the M82 rule: -O2, with -Oz on the four management files (recipes, directory, settings, profiles) and
  -Os on `tone_fx.c`.
* **oz** adds -Oz to seven cold, non-pixel files: `x100t_fx_memory.c`, `x100t_shape.c`, `x100t_text_entry.c`,
  `x100t_playback.c`, `x100t_raf_geometry.c`, `record_memory.c`, `setting.c`.
* `X100T_PLAYBACK=1` links nothing extra (hooks are installed, not linked): every candidate is byte-identical with
  playback 0 and 1.
* B-26 cost 288 B in ARM (M82: 320,412) and 160 B in Thumb (M82: 306,268).

## 2. Hot engines unchanged

Per-object `.text` sizes, base against oz, in both states (matrix `objects`): only the seven cold files change:

| Object | base | oz |
|---|---|---|
| `x100t_shape.c` | 3,112 | 2,476 |
| `x100t_text_entry.c` | 2,388 | 1,328 |
| `x100t_playback.c` | 1,804 | 1,076 |
| `record_memory.c` | 1,724 | 1,644 |
| `x100t_raf_geometry.c` | 756 | 664 |
| color-chrome `setting.c` | 372 | 256 |
| halation `setting.c` | 292 | 272 |
| `x100t_fx_memory.c` | 264 | 252 |

Every pixel engine object (grain, chrome, clarity, halation, light leaks, vignette, SMOOTH SKIN, film borders,
negative, date stamp, mono color, tone) has the same size in all four candidates. The other differences in object names
are two empty generated files (0 B): `film-sources.gen.c.o`, whose name carries the build's process id, and
`stock-arm-calls.o`, the typed ARM call targets that Thumb candidates link.

## 3. mem* review (`reports/m83_tools/mem_review.py`, `reports/m83-prov/compiler/mem-*.json`)

| Candidate | memcpy | memset | __aeabi_memcpy/4/8 | __aeabi_memclr/4/8 | Calls inside memcpy/memset | Mod callers |
|---|---|---|---|---|---|---|
| arm base | 32 B | 28 B | 32 B each | 28 B each | none | 9 |
| thumb base | 32 B | 28 B | 32 B each | 28 B each | none | 9 |
| arm oz | 32 B | 28 B | 32 B each | 28 B each | none | 11 |
| thumb oz | 32 B | 28 B | 32 B each | 28 B each | none | 11 |

* The routines are the byte loops in `x100t_still_effects.c`. That file is built at -O2 with `-ffreestanding
  -fno-builtin` in every candidate, so clang cannot turn the loops back into a call to themselves. The tool refuses
  if memcpy or memset calls anything; neither does.
* Under oz, two more call sites use the mem* entries: -Oz turns two small copies in the cold files into calls.
* The routines stay ARM in every candidate. In the Thumb base candidate, 11 Thumb call sites reach them with `blx`.
  These are among the 73 crossing edges of the interworking audit, with 0 defects (X100T_M83_THUMB2_QUALIFICATION.md).
  The Thumb oz candidate was not audited.

## 4. Upstream a private upstream change

itsties' a private upstream change (d7da4a5d) builds the x100t-111 mods with Arm GNU 13.2 at -Oz instead of GCC 4.6.4 -Os. It is
**not transferable**: our build already uses clang with -Oz on the size-optimized files and has its own allocation.
Its memory architecture is not imported.

## 5. Decision

The shipped level stays **base**. The oz level saves 2,756 B (ARM) without touching an engine, but it changes seven
files' code that the full native regression has not exercised at that level. It is recorded as a measured, unqualified
build candidate for M84, not adopted.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
