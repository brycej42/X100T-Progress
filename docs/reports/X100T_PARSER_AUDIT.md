# X100T card parser audit

*FujiMod by Jake. Contributor work by Taylor Chapman. X100T research and development by Bryce Joles.*

2026-11-06. Host evidence: `tests/test_parser_host.py` compiles `mod/x100t_fx_recipes.c` itself with AddressSanitizer and UBSan under llvm-mingw, and runs the real parsers. No ARM and no camera.

## Found and fixed

| Issue | Effect before | Now |
|---|---|---|
| Keys compared case-insensitively | `{"color":1,"COLOR":2}` passed the duplicate check | Keys and schema enums exact, as Jake's generated parsers. Film names stay as his `recipes_equal` |
| `member()` and assignment walks read `value` without bounds | One token past the array when the table is full | Bounded, and object type required |
| Text after the document | `{"color":1},` and `{...}{...}` loaded | Refused |
| jsmn accepts bad separators | `{"color":1,}`, `{"a":1 "b":2}`, `{"color"::1}` loaded | `separators_valid` checks every gap |
| Assigned file names unchecked | `..\X.JSN` reached the path | Plain 8.3 characters only |
| Duplicate and unknown film keys | First key won; unknown ignored | Refused at every level |
| Film ranges wider than the schema | Any 16-bit value | Schema limits: matrix and chroma ±4096, shift −1024 to 2047, gain 0 to 1023, points 0 to 16383 |
| Text limits unchecked | Long names truncated silently | Refused at schema limits |
| `v` unchecked | Any value | Must be 1 |
| JSON leading zeros | `01` read as 1 | Refused |
| Recipe with no film | Refused, though Jake's schema allows it | Loads; the slot's film stays |
| `1.0` for a tone | Refused, though Jake accepts integral numbers | Accepted; `1.5` is refused, never rounded |
| 192 tokens | A file with per-channel curves could exceed it | 384 |

## Coverage

| Check | Result |
|---|---|
| Valid files, third-party `212CNCV3.JSN` unedited | Load |
| All 20 manual ISO values, Auto −1 to −3 as partial, 17 bad ISO values, repeats and overrides | As `X100T_ISO_RECIPE_CONTRACT.md` |
| Invalid values and types, 40 recipes | Refused, slot unchanged |
| Malformed text, 25 cases | Refused |
| Invalid films, 32 cases; malformed film text, 7 | Refused |
| Assignments: traversal, separators, empty, long, wrong type | Refused |
| Full token table | No read past it |
| Mutation fuzz, 199,522 runs through all three parsers | 0 sanitizer findings. Earlier abort was in the mutator's own `memcpy`, fixed |

Per file: truncation, oversized input (`read_length` must be under 4,096), deep nesting (limited by tokens) and integer overflow (`read_int` stops above 1,000,000) are all in these cases.

The fuzz is a seeded mutator, not coverage-guided. `fx_recipe_apply_stock` is not reached on the host, since it calls stock.

## Schema compatibility

| Area | Decision |
|---|---|
| `halation_strength`, `halation_color` | Kept as a local extension at top level. Jake's checker validates every processor's overrides against the schema, so no layer hides them. **Files with these keys are refused by Jake's parser.** Files without them work on both |
| `overrides.exr2` | Applied. A replaced key is not read from the file's own layer, so an unsupported value can carry a supported one. Emulated: 0 values between `highlight: 1.5` with override 1, and plain 1 |
| Other processors' overrides | Must be objects; contents are not schema-checked here, stricter checks are Jake's |
| `white_balance` values 12 to 14, half tones, `high_iso_nr` beyond ±2 | Refused without an override, as on X70 |
| Film layers | The file's own groups are validated even when replaced, slightly stricter than Jake's resolver |

No third-party file was edited for compatibility.
