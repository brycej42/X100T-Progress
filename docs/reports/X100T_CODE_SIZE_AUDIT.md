# X100T code size audit

*FujiMod by Jake. Grain and Color Chrome by Taylor Chapman. X100T research and development by Bryce Joles.*

2026-11-10. **MEASURED HOST RESULT** throughout: `llvm-size -A` and `llvm-nm -S` on `reports/grain-arm/build/m10-build/fx.elf`, the milestone 10 image. Nothing here was run on a camera. **NO SAFE REGION VERIFIED.**

## The image is mostly zeros

The build copies `.bss` into the binary (`llvm-objcopy --set-section-flags .bss=alloc,load,contents`, `still_effects.build`), so the reported "code size" has always included every zero-filled buffer.

| Section | Bytes | Needs an executable location? |
|---|---|---|
| `.text` (code and constants; the link script folds `.rodata` into it) | 66,464 | Yes |
| `.data` | 12 | No |
| `.bss` (zero-filled buffers) | 203,520 | No |
| `.ARM.exidx` | 16 | No |
| **Image** | **270,016** | |

Only about 66 KB is code. **About 75 % of the scratch footprint is working memory that could live in non-executable memory**, such as a stock resource lease (`X100T_MEMORY_LEASE.md`), which already holds Halation's planes. That changes the executable-region question from "270 KB" to "about 66 KB plus small state".

## By object (code and constants / zero buffers)

| Object | Code and constants | Zero buffers | Origin |
|---|---|---|---|
| `grain.c`, `grain_row.S` | 8,792 | 104,460 | Taylor's grain: `x70_grain_patterns` 32,768, `canvas` 30,720, `filtered` 16,384, `lanes` 12,288, `x70_grain_table` 8,192 |
| `x100t_still_effects.c` | 3,708 | 86,830 | `tables` 50,372, `x100t_halo_tables` 36,168 |
| `x100t_fx_recipes.c` | 25,427 | 10,752 | JSON parser and recipe rules; `tokens` 6,144, `text` 4,096 |
| `halation.c` and rows | 10,132 | 0 | Halation |
| `x100t_fx_settings.c` | 5,404 | 1,097 | Settings store |
| `color_chrome.c`, setting, row | 3,546 | 0 | Taylor's Color Chrome |
| `film-sources.gen.c` | 2,044 | 0 | Stock film sources table (generated) |
| `x100t_fx_profiles.c` | 2,134 | 35 | C1–C7 |
| `x100t_fx_directory.c` | 1,904 | 177 | Card film discovery |
| `record_memory.c` | 1,724 | 0 | Jake's record-memory |
| Others | 920 | 0 | Entry stubs, memory |

## Savings, quantified

| Proposal | Saving in scratch | Risk | Recommendation |
|---|---|---|---|
| Move grain's `canvas`, `filtered`, `lanes`, patterns and table to a stock lease taken per pass | 100,352 | Lease lifetime: tables are rebuilt per pass or kept in a longer lease | Study: the lease mechanism exists, but patterns are generated once today |
| Move `tables` (50,372) and `x100t_halo_tables` (36,168) to a lease | 86,540 | Halation tables must be rebuilt when a lease ends | Study, same as above |
| Stop copying `.bss` into the image | 0 bytes of RAM, 203,520 bytes of image | None for RAM; it only affects how the region is written | Cheap; does not change the memory requirement |
| Parser `tokens[384]` (6,144) and `text[4096]` reuse with the effects store's buffers | Up to 4,096 | Shared buffers between load phases | Not worth the coupling |
| Dedicated-field name table for `stock_choices` | About 400 | Readability | No |
| `FILM_TRACE`, `FX_DR_ROW_DIAGNOSTICS`, `FX_FAIL_STAGE` | 0: all compile to nothing in normal builds (fault build hashes recorded in `X100T_RECIPE_TRANSACTION_QUALIFICATION.md`) | | Already free |

No duplicate helpers worth merging were found: the parser helpers are one copy each, and the card-film name check (`fx_card_id`) is shared by discovery and the host tests.

## Growth this milestone

| Build | Image | Change |
|---|---|---|
| Milestone 09 | 268,640 | |
| Discovery replaces the fixed loader | 269,632 | +992 |
| Load gate, idempotent reload | 270,016 | +384 |

## What this does not establish

That any of the 66 KB may execute on hardware. See `X100T_EXECUTABLE_MEMORY_FORENSICS.md`.
