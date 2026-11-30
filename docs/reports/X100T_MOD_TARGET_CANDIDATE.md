# X100T mod target candidate

*FujiMod by Jake. X100T research and development by Bryce Joles.*

Local candidate only: `reports/mod-target-candidate/`. No build, patch, image or package was generated. Jake's tracked files are unchanged. **NO SAFE REGION VERIFIED.**

## How it was made

`src/x100t_dev/local_generator.py` runs Jake's location logic (`mod_target_cache.collect`) with a two-firmware index and local cache. It never calls `publish()`, and a hash guard covers the tracked files. Mods are not compiled: requirements come from the recorded facts.
`src/x100t_dev/mod_candidate.py` then validates the result independently.

Fresh run against `facts.json`: 609 same addresses, 0 changed, memory identical, 44 newly resolved, 6 lost, 157 of 162 layouts reviewed (was 156).
Lost: `kernel0_task_table` and `kernel1_task_table` (X70 kernel units not exported), `ui_input_set_af_area_size_y` (no counterpart), and 3 `call-site` matches with no graded candidate here: `profile_get_extension_word0`, `s54_get_item_selection_mode`, `ui_record_control_dispatch_candidate`. Likely cause: this index has two firmwares (Inferred).

## Symbols

| Verdict | Count | Meaning |
|---|---:|---|
| trace-verified | 4 | Trace string equals X70's |
| trace-corrected | 11 | Wrong in facts; corrected by trace string |
| shape-agrees | 129 | Corpus entry; unique shape pair agrees |
| no-independent-pair | 385 | Corpus entry; no unique shape pair, so unconfirmed |
| shape-conflict | 0 | |
| not-a-corpus-entry | 0 | |

529 function symbols, 124 data symbols, 170 unresolved, including `ui_input_set_af_area_size_y`.

`shape-agrees` is candidate-level evidence, not identity: the setter errors show why. **The 385 are unverified, not known wrong.** Data symbols were not independently validated.

Per-mod unresolved counts are in `X100T_FEATURE_MATRIX.md`. Priority mods: film-sims 18, card-films 18, film-editor 32, recipes 17, framing-guideline 59, aspect-ratio 66, controls 22, menu-theme 36.

## Memory

| Region | Size | Loaded units | BSS | Observed |
|---|---:|---|---|---|
| `0x4D0000–0x600000` | 1,245,184 | No overlap | No overlap | All zero |
| `0x7C0000–0x840000` | 524,288 | No overlap | No overlap | All zero |

Observed: cold, REC, after a film selection, and after a capture. Store watches during boot saw none. Zero contents do not prove the space is unused, and playback, movie and Wi-Fi were not exercised.

## Blockers

1. No build or load test: mods require a build step and an emulator load path, and this target hasn't been exercised.
2. 170 unresolved symbols.
3. 385 unconfirmed function symbols, and 6 unaudited same-code addresses.
4. X70 kernel units are not unpacked: `tools/unpack_x70.py` writes tracked `firmware/mapped/`, so it was not run.
5. The capture additions are in-memory only, so any mod walkthrough depends on `capture_profile.py`.

## Emulator prerequisites now met

REC, native menus, film selection, stock FORMAT and stock capture.
