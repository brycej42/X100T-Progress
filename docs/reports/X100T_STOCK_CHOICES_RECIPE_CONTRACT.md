# X100T stock_choices recipe contract

*FujiMod by Jake, whose schema this follows. X100T research and development by Bryce Joles.*

2026-11-10. Mapping and reasons: `X100T_STOCK_CHOICES_NATIVE_MAPPING.md`.

## Syntax accepted

```json
"stock_choices": {"values": [{"setting": "noise_reduction", "value": "luma_off"}, {"setting": "film_bracket_1", "stock": 3}]}
```

| Part | Rule | Otherwise |
|---|---|---|
| `stock_choices` | An object with no key but `values` | File refused |
| `values` | Optional array of at most 6 objects | File refused |
| `setting` | Required string, 1 to 63 bytes | File refused |
| `value` | Optional string, at most 63 bytes | File refused |
| `stock` | Optional integer, 0 to 65535 | File refused |
| Any other entry field | | File refused |
| Two entries with one `setting` | | File refused |
| `setting` names a dedicated recipe field | Contradiction | File refused |

Lengths are counted on the JSON text, so an escaped character counts its escape.

## Behavior

| Recipe holds | Result |
|---|---|
| No `stock_choices`, `{}` or `{"values": []}` | Nothing requested; status unaffected |
| One or more valid entries | Entries kept as names only, nothing applied. Recipe `partial`, `RECIPE_SKIPPED_KEYS` counted once, `retained_choices` holds the count |
| Malformed or contradicting entries | File refused at load: the slot behaves as stock |

The parser stores only the number of entries. No entry is converted to a setting ID, key, code or address, and recall (`fx_recipe_apply_stock`) never reads them. Tests check both.

## Status with other keys

`stock_choices` entries do not change all-or-nothing recall: the keys this body applies still apply or roll back together. The recipe is reported as `partial` because it asks for something this body does not do.

## Tests

`tests/test_parser_host.py`: 6 accepted extension forms, empty forms, limits, the film preference beside the film field, 21 malformed forms, 12 contradicting names, and a static check that the parse and apply code reach no setting write.
