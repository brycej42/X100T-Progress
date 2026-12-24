# X100T M79 — memory footprint and optimization (Track G)

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-15. Every plan was recorded by `reports/m63_tools/install_plan.py` through `x100t_dev.launch` (approved emulator).

**Budget:** the linked-image budget is 327,680 B. Image bytes = `.ARM.exidx` + `.text` (rodata merged) + `.data` + `.bss`. `.state_bss` (36,168 B, `x100t_halo_tables`) lies outside the image.

## 1. Before and after

| Plan | Code bytes | Headroom | Hooks | Rows | Blob SHA-256 |
|---|---|---|---|---|---|
| M78 plan-m78 (sealed baseline) | 311,572 | 16,108 | 12 | 136 | `13244385f2837c3be169882b99fcefc904b39b0f9eb1823c96c3ae0c04b4c8a3` |
| M79 plan-vig1 (first native VIGNETTE) | 311,828 | 15,852 | 12 | 136 | `5a035e0d3388cdad04e3142eb90a8d44a07c9a7f02747b8d21ecdeb2ca7ead5b` |
| **M79 plan-m79 (final)** | **311,828** | **15,852** | 12 | 136 | `44aa201cd2689e4ac83e97b16c1b021feb9eae46cb3f392d42f409ac63ca950d` |

**Net: 256 B consumed, 0 B recovered.**

plan-vig1 and plan-m79 have the same code bytes and symbols. They differ only in menu data: five page-root pointers move by 0x120, because VIGNETTE's row moved from the FILM EFFECTS draft to CREATIVE EFFECTS before the final record.

## 2. Where the 256 B went

The changes are in recipes, settings, the still pass and the menu:

* the `tone_effects` parser branch and its four-entry choice table;
* COMPARE WITH CURRENT item 21;
* the 23rd limit and slot entry;
* `struct fx_recipe` grows from 52 to 54 B. In `.bss` the 32-entry library grows from 1,664 to 1,728 B (+64 B).

M78's global-VIGNETTE load block was removed, which offsets part of this.

## 3. Sections (measured on plan-vig1's link; plan-m79 has the same code bytes and symbols)

| Section | Bytes |
|---|---|
| `.ARM.exidx` | 16 |
| `.text` (rodata merged) | 111,566 |
| `.data` | 32 |
| `.bss` | 200,212 |

**Largest `.bss` objects:**

| Object | Bytes |
|---|---|
| still_effects `tables` (`x70_chrome_tables`) | 50,372 |
| grain `x70_grain_patterns` | 32,768 |
| grain canvas | 30,720 |
| grain `filtered` | 16,384 |
| grain `lanes` | 12,288 |
| recipes `pristine_records` | 10,240 |
| grain `x70_grain_table` | 8,192 |
| recipes `tokens` | 6,144 |
| light_leaks `light` | 6,144 |
| `template_bins` | 4,096 |
| recipes `update_original` | 4,096 |
| recipes `text` | 4,096 |
| recipes `save_text` | 4,096 |
| recipes `pristine_children` | 2,560 |
| recipes `library` | 1,728 |
| settings `candidate` | 1,024 |

**Per object file:**

* `x100t_fx_recipes`: `.text` 38,336, `.bss` 35,100;
* `grain`: `.bss` 104,460;
* `x100t_still_effects`: `.text` 8,012, `.bss` 51,248.

## 4. Optimization candidates (not applied)

| Candidate | Bytes | Why not applied |
|---|---|---|
| Move the Chrome tables (`x70_chrome_tables`, 50,372 B) from `.bss` into the per-shot record-object lease, as VIGNETTE's tables are | about 50 KB of image | it makes Chrome depend on the lease, so a shot without a usable lease would behave differently than today. That needs its own qualification (every film, every lease state) and is not a footprint-only change |
| Share recipes `text` / `save_text` (4,096 B each) | up to 4,096 | both can be live in one transaction (save during update); this needs a transaction audit |
| Overlay grain `filtered` / `lanes` with the canvas | not measured | the grain engine's buffer lifetimes need tracing first |

Spill stays disabled. No region was added, and no full-resolution buffer was allocated.

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
