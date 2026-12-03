# X100T M51: memory budget

*X100T research and development by Bryce Joles. Grain, halation and Color Chrome are Taylor Chapman's engines (unchanged); the film adapter, menus, recipes and clarity are ours.*

2026-12-01. Evidence level: linked images and object files (`llvm-readelf`, `llvm-nm`, `llvm-size`), emulator installs. Machine-readable: `reports/m51-prov/budget.json` (sections, objects, symbols, M49→M50→M51) and `reports/m51-prov/memory-layout.json` (every region and STATE block of an install).

## The boundary

The mod image is linked at `CODE = 0x5a0000` and must end before `STATE = 0x5f0000` (`still_effects.py`): **327,680 bytes**.

- The limit comes from the layout this project chose inside the candidate region `0x4d0000–0x600000`, not from the firmware. STATE (`0x5f0000–0x600000`) holds the mod's shared words, read by the host, and the menu data region ends where the image starts.
- **The image file includes the zero-initialized state:** `.bss` is copied as zeros (`objcopy --set-section-flags .bss=load`). So every static buffer counts against the 327,680 bytes, not only code.

| Region (candidate, emulator-tested, physically unverified) | Range | Used | Headroom |
|---|---|---|---|
| Film adapter | `0x4d0000–0x510000` | 5,420 | 256,724 |
| Menu data (nodes, records, texts, icons) | `0x510000–0x5a0000` | 147,320 | 442,504 |
| **Mod image** | `0x5a0000–0x5f0000` | M50 **322,500** → M51 **299,428** | M50 5,180 → M51 **28,252** |
| Mod state (26 STATE blocks) | `0x5f0000–0x600000` | 10,688 (to `+0x29c0`) | 54,848 |

## What the image is (M51 default build)

| Section | Bytes | Contents |
|---|---|---|
| `.text` (code and read-only constants) | 76,456 | M50: 99,540 |
| `.data` | 28 | |
| `.bss` (zero-initialized, carried as zeros) | **222,916** | 74 % of the image |
| `.ARM.exidx` | 16 | |

**Largest consumers:**
- **zero-initialized state:**
  - Color Chrome tables `tables` 50,372 (`x100t_still_effects.c`);
  - halation tables 36,168 (`x100t_still_effects.c`);
  - grain (Taylor's engine) 104,460: patterns 32,768, canvas 30,720, filtered 16,384, lanes 12,288, table 8,192, template bins 4,096;
  - card-film pristine copies 12,800 (`x100t_fx_recipes.c`);
  - JSON tokens 6,144;
  - read and save buffers 4,096 each.
- **code:** recipe management 31,122 (49,541 at `-O2`), halation 9,688, settings 5,770, grain rows 4,916, still effects 4,556.

## M50's +24,448 bytes (M49 298,052 → M50 322,500)

| Object | Code | State |
|---|---|---|
| `x100t_fx_recipes.c` | +18,098: save (`fx_recipe_save_run` inlined the serializer: 7,124), favorites (`fav_verified` 1,716, `fav_write` 1,436, labels and prepare ~2,800), listing changes | +4,680: `save_text` 4,096, `library_files` 416, favorite slots |
| `x100t_fx_settings.c` | +1,200 (action rows, store state) | — |
| `x100t_fx_directory.c` | +444 (highest REC number) | — |
| `x100t_still_entry.S` | +32 | — |

## Reclaimed in M51: 23,072 bytes, with no function removed

The four management sources are compiled with `-Os` instead of `-O2` (`still_effects.SIZE_OPTIMIZED`). They are menus, card storage and recipes: none runs inside the still pass.

| Object | `-O2` | `-Os` | Saved |
|---|---|---|---|
| `x100t_fx_recipes.c` | 49,541 | 31,122 | 18,419 |
| `x100t_fx_settings.c` | 8,918 | 5,770 | 3,148 |
| `x100t_fx_directory.c` | 3,984 | 2,932 | 1,052 |
| `x100t_fx_profiles.c` | 2,538 | 2,074 | 464 |
| Image | 322,500 | **299,428** | **23,072** (link alignment included) |

**Not changed:**
- the photographic code, at `-O2`: Taylor's engines, `x100t_still_effects.c`, `x100t_clarity.c` (M48's optimized clarity) and the film sources;
- the 503,168-byte scratch lease.

**Considered and rejected:**
- *Merging the read and save buffers:* a save compares one against the other.
- *Shrinking the token array:* it bounds every recipe and film file the parser accepts.
- *Moving the chrome and halation tables into the scratch lease:* their lifetime fits one pass, but it would raise the 503,168-byte scratch requirement. Kept as an option (`X100T_M51_MOD_ARCHITECTURE.md`).
- *Dead code:* the linker keeps only what is referenced; every remaining function has a caller.

Output and performance are unchanged: `reports/m51-prov/m51.json` (`X100T_M51_HANDOFF.md`).

## Checks now enforced

`src/x100t_dev/memory_layout.py`:
- **at build:** the image's sections must lie inside `0x5a0000–0x5f0000` without overlap, and its file must fit;
- **at install:** adapter, menu data, image and STATE blocks must each stay inside their region, and the 26 STATE blocks must not overlap.

A violation raises `LayoutError` before anything is written. Each run report carries the layout (`memory_layout`); the build writes `layout.json` and the install writes `install-layout.json`. **A passing check is a linker and layout fact, not hardware evidence.**
