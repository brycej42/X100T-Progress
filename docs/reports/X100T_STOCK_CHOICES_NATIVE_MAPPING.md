# X100T stock_choices native mapping

*FujiMod by Jake, whose schema and extension framework this follows. X100T research and development by Bryce Joles.*

2026-11-10. Static reading of Jake's sources, read only. Emulator only. Contract: `X100T_STOCK_CHOICES_RECIPE_CONTRACT.md`.

## What stock_choices is

The milestone asked for a whitelist of stock settings. Jake's sources define something narrower, and this mapping follows them.

`stock_choices` holds **named extensions of stock settings**: extra values that installed mods add to a stock setting, declared with `X70_STOCK_CHOICE` (`lib/resources/README.md` (private source), "Persistent extra stock choices"). Each entry is `{setting, value, stock}` (`lib/settings/schemas/stock_choices.schema.json` (private source)): an extension's card name, one of its value names or empty, and a stock key used when the value is empty. At most six entries.

Ordinary stock settings never travel in `stock_choices`. They have dedicated recipe fields.

Validation (`x70_stock_choice_validate`, `lib/resources/stock_choice_persistence.c` (private source)):

- Names unique, strings terminated, stock key 0 to 65535.
- An extension not installed keeps its portable name and is skipped.
- For an installed extension: custom scope only, a known value name with stock 0, or an empty value with a stock key outside the extension's own keys.
- Restore applies through the owner's `apply` and `clear` callbacks, and `x70_settings_apply_stock`. No raw write exists.

## X70 extensions and X100T status

| Extension name | X70 owner | Scope on X70 | X100T owner | X100T result |
|---|---|---|---|---|
| `image_quality` | `jpeg-max` | Global; recipe rejected when installed | None | Kept, not applied |
| `control_ring` | `lib/bindings/core/ring.c` | Global | None. The X100T has a lens control ring (`X100T_FEATURE_MATRIX.md`, `controls`); Jake's binding is not ported | Kept, not applied |
| `noise_reduction` | `noise-reduction` | Custom | None | Kept, not applied |
| `advanced_mode` | `pro-low-light` | Per Jake's build | None | Kept, not applied |
| `film_simulation`, `film_bracket_1` and further | `lib/films/preference` | Custom | None. X100T card films are selected through the dedicated film field and the adapter | Kept, not applied |

Classification of the remaining stock settings: every setting a recipe can change on X100T has a dedicated field (`X100T_NATIVE_RECIPE_COVERAGE.md`). None is reachable through `stock_choices`.

## Whitelist

**Empty.** No extension owner exists on this body, so no entry can be applied. This is not an omission to fill with direct writes. An X100T extension would need its own owner, declared and verified as Jake's framework requires.

## Contradictions

Entries naming a dedicated recipe field (`iso`, `dynamic_range`, `white_balance`, `wb_kelvin`, both shifts, `highlight`, `shadow`, `color`, `sharpness`, `high_iso_nr`, `exposure_compensation_thirds`, the three Auto ISO presets, grain, Color Chrome, `clarity`, `d_range_priority`, `stock_choices` itself) refuse the file at load, before any write. Jake's X70 would keep such an entry as an uninstalled extension; refusing is stricter, and Jake's own capture never writes these names.

`film_simulation` is not refused. Jake's film preference extension uses that name beside the stock film field: the field holds the stock film, and the entry the extra film. Both together are what Jake's capture writes.

## Not known

- Whether an X100T recipe file written by Jake's X70 capture would ever name an extension this body could later gain.
- Whether `noise_reduction` levels have an X100T equivalent in stock code.
