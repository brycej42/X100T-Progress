# X100T milestone 11: working buffer lifetimes

*Grain and Color Chrome by Taylor Chapman; Halation adapted for X100T; FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-10. Source analysis of the milestone 10 image (`reports/grain-arm/build/m10-build/fx.elf`, image SHA-256 `cde8e702…`), sizes from `llvm-nm -S` (MEASURED HOST RESULT). Lifetimes read from code (VERIFIED IN SOURCE); emulated behavior from earlier runs where noted.

## Image layout

| Section | Address | Bytes | Contents |
|---|---|---|---|
| `.ARM.exidx` | `0x5a0000` | 16 | Unwind index |
| `.text` | `0x5a0010` | 66,464 | Code and constants (the link script folds `.rodata` here) |
| `.data` | `0x5b03b0` | 12 | Initialized writable data |
| `.bss` | `0x5b03c0` | 203,520 | Zero-initialized buffers and state, copied into the image by the build |
| STATE | `0x5f0000` | Fixed offsets, written by the host at install | Settings, recipes, reports |
| Stack | Stock's, per calling task | | No stack of its own (INFERRED: the mod runs inside stock calls) |
| Heap | None | | The mod never calls the allocator |

## Buffers over 1 KB

| Buffer | Bytes | Owner | Written | Read | Lifetime | Must survive a shot? |
|---|---|---|---|---|---|---|
| `tables` (`struct x70_chrome_tables`) | 50,372 | Color Chrome, `x100t_still_effects.c` | `x70_chrome_prepare` when effect or blue changes | `x70_chrome_rows` each pass | Cache keyed by (effect, blue) | Yes, as a cache; rebuildable |
| `x100t_halo_tables` | 36,168 | Halation | `x70_halo_prepare` when strength or color changes | `x70_halo_process` | Cache keyed by (strength, color) | Yes, as a cache; rebuildable |
| `x70_grain_patterns` | 32,768 | Grain | `build_patterns` when pairs change | Every apply | Cache keyed by pairs | Yes, as a cache |
| `canvas` | 30,720 | Grain | `build_template` | `build_template` only | **Scratch inside one call** | No |
| `filtered` | 16,384 | Grain | `build_template` | `build_patterns` | Template; source for later pattern rebuilds | Yes, while patterns may rebuild |
| `lanes[2]` | 12,288 | Grain | `x70_grain_apply_rows` | Same call | **Per pass** | No |
| `x70_grain_table` | 8,192 | Grain | `build_table` when strength or pairs change | Every apply | Cache | Yes, as a cache |
| `tokens` | 6,144 | Card parser | Each parse | Same parse | Per parse | No |
| `text` | 4,096 | Card parser and loader | Each file read | Same parse | Per load | No |
| `template_bins` | 4,096 | Grain | Template build | Patterns | Cache companion | Yes, as a cache |
| Halation planes, columns, accumulators | Up to about 2.4 MB | Halation | Each pass | Same pass | **Already leased per pass** | No |

None of these buffers is written by DMA: the passes run on CPU0 and write the plane through cached or uncached CPU views (VERIFIED IN SOURCE; `X100T_MEMORY_LEASE.md`). None must survive menu navigation or a power cycle: every cache rebuilds from settings.

## Concurrency

Grain, Color Chrome and Halation run in sequence inside one pass on the compression task (INFERRED from Taylor's X70 notes, `X100T_MEMORY_LEASE.md`). The parser runs on the task that reads settings, at load only. The two never run together in the observed runs, but nothing locks them: a load during a pass is not excluded by design (INFERRED; never observed).

## Classes

| Class | Buffers | Bytes |
|---|---|---|
| Per-call or per-pass scratch | `canvas`, `lanes` | 43,008 |
| Caches rebuildable from settings | Chrome tables, Halation tables, grain patterns, table, template, bins | 148,180 |
| Parser buffers | `tokens`, `text` | 10,240 |
| Small state | Everything else | about 2,100 |
