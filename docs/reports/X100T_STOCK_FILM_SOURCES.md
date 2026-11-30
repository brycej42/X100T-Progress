# X100T stock film sources

*FujiMod by Jake. Contributor work by Taylor Chapman. X100T research and development by Bryce Joles.*

2026-11-06. Emulator only. Nothing here was tested on a camera.

A card film can now name a `base`. It starts from that film and replaces only the groups it carries. The default is `provia`, as in Jake's schema.

## Where the values come from

`src/x100t_dev/film_sources.py` builds each row the way Jake's `lib/films/generate.py` builds `film_sources`, using X100T's own data. The extractor is `tools/film_sim_recipes.py`, read through the spans in `film_recipes.py`, which are located from X100T's code. No X70 values are transferred.

| Field | Source |
|---|---|
| `matrix`, `chroma` | Stock recipe tables with `reports/cfg-defaults-x100t-300M.bin` |
| `bounds`, `corrections`, `gains` | Stock luma band preset; black and white films have none and take Jake's neutral encoding |
| `segments`, `points` | Stock curve selected for DR slot 1 |
| `gain_source` | Film value + 1, PROVIA 0, as in Jake's generator. The adapter already honored this field |

Added slugs: `eterna`, `classic-neg`, `bleach-bypass`, `nostalgic-neg`, `reala-ace`, `neutral`, from the adapter's table. Their rows carry `gain_source` 0, as they do on X70.

The 116-byte `struct film_recipe` ABI is unchanged. The table is built into the emulator image from firmware at build time and stays local.

## Acceptance

A card film with `base` and nothing else, against the same stock film chosen by recipe. Same frame, decoded JPEGs, `reports/custom-run/base.json`.

| Film | Differing values | Status |
|---|---|---|
| PROVIA, Velvia, ASTIA | 0 | Stock under emulation |
| Classic Chrome, PRO Neg. Hi, PRO Neg. Std | 0 | Stock under emulation |
| Monochrome, +Ye, +R, +G | 0 | Stock under emulation |
| ETERNA, Classic Neg. | 0 | Adapter film against itself through the card path |
| Sepia | 0, **not accepted** | See below |

The comparison can fail: stock PROVIA against stock Velvia differs in 33,318,651 values, and Velvia against ASTIA in 34,061,872 (`reports/base_sanity.py`).

With DR200, Color +1 and Shadow −1 on both sides, Velvia, Classic Chrome and PRO Neg. Hi each differ in 0 values (`bd-c1` to `bd-c6`).

## Limits

- **Sepia is not established.** Stock Sepia enables the still hue stage and writes `0x54c = 0x1f880088`, which no model reads; it may be the tint (`X100T_HUE_STAGE_EVIDENCE.md`).
- Sepia, earlier note: Stock Sepia is pure gray under emulation, identical to Monochrome (0 values), so the emulator shows no tint. Jake's source notes that the tint is a code constant outside the recipe. A card film based on `sepia` should be expected to lose it on a camera. Inferred, untested.
- Tested at the emulator's scene, one frame per film, ISO 200 and DR100 or DR200. Other ISO values, DR400 and RAW conversion are untested.
- `curve_a_by_dr_slot[1]` is one curve per film. Whether stock selects another under other conditions, and whether a card film then diverges, is Unknown beyond the DR200 runs above.
- `reports/cfg-defaults-x100t-300M.bin` holds stock defaults read under emulation, not a camera's stored configuration.
- Per-channel curves are parsed and ignored, as on Jake's X70 loader.
- `icon` is validated but does not change the card film's picture: the row uses the plan's fixed icon.
- These results say nothing about X100VI rendering.
