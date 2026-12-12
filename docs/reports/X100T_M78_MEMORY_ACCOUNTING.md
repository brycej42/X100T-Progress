# X100T M78 — memory accounting (§6, §39-§40)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11.

## 1. Budget

The budget is unchanged at 327,680 B:

* spill disabled;
* no new regions;
* no new full-resolution buffer.

| Plan | Code bytes | Headroom | Hooks | Rows | Blob SHA-256 |
|---|---|---|---|---|---|
| M77 plan-name2 (sealed baseline) | 307,940 | 19,740 | 12 | 136 | `433a78fa73ac89a122632b6582407ef4ee5b698f1a2c91b9cad389f7bba718db` |
| M78 plan-vig (VIGNETTE) | 311,444 | 16,236 | 12 | 136 | `4c8a2bfa2bd89381501d5b85b873f0e723fc89732ee219186fa4fff358880919` |
| **M78 plan-m78 (final)** | **311,572** | **16,108** | 12 | 136 | `13244385f2837c3be169882b99fcefc904b39b0f9eb1823c96c3ae0c04b4c8a3` |

All three plans were recorded with `reports/m63_tools/install_plan.py` through `x100t_dev.launch`.

## 2. Per feature (§40)

| Feature | Code | Static | Per-shot scratch (pass lease) | Integrated |
|---|---|---|---|---|
| VIGNETTE: `tone_fx.c` (-Os) + `tone_run.S` + glue | +3,504 B | 4 report words | `struct x70_tone_tables` **11,528 B** (`0x2d08`, measured), rewound after the pass | yes, no menu row |
| Rename-unchanged rule (`own_name`) | +128 B | none (stack buffer of 25 B) | none | yes |
| SMOOTH SKIN (measured, not integrated) | about 4,748 B at -Os (3,452 + 1,296) | gain tables in code | 95,240 B at 4896 width | no |
| GRAIN TEXTURE / upstream lib/grain | not measured (engine replacement) | — | X100VI LARGE field (`x70_grain.h:73`) | no |
| Candidate builds 6-8 | emulator only, not in the mod | — | — | opt-in emulators |

**Lease:** VIGNETTE's tables come from the same record-object lease as halation and clarity (`fx_memory_take`). It needs no allocation of its own. The lease is acquired when VIGNETTE is set, even with every other effect off.

**Remaining headroom after a hypothetical SMOOTH SKIN:** about 11,360 B.

## 3. Upstream memory items (§39)

| Item | Class | M78 note |
|---|---|---|
| a private upstream change (timer task stack; merged as `<private rev>`) | ADAPTABLE | Unchanged from M77; our settings tick parses JSON on the timer task. No watermark run was made in M78. |
| a private upstream change (effect arena, open) | INCOMPATIBLE | A shared arena is a new region; we keep the pass lease. |
| a private upstream change (GRAIN plane pitch, timer reload, uncached alias; merged) | RESEARCH ONLY | It applies to upstream's lib/grain, which we do not use (X100T_M78_GRAIN_TEXTURE.md). |
| a private upstream change (mod target fields, open) | RESEARCH ONLY | build refactor |

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
