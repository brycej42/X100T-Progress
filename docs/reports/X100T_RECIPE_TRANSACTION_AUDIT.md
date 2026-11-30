# X100T recipe transaction audit

*X100T research by Bryce Joles, after Jake's recipe design.*

2026-11-10. Emulator only.

## What recall writes

| Setting | Profile key | Where it lives | Writer |
|---|---|---|---|
| Film, film set | `0x193`, `0x2f` | Slot (stock copy) | Raw write and flush |
| AUTO presets | `0x1de`–`0x1e0`, `0x1eb`–`0x1ed`, `0x1f8`–`0x1fa` (P mode) | Slot | Raw write and flush |
| ISO | `0x1d0` (P mode) | Slot | `0x91530c` |
| Dynamic range | `0x199` | Slot | Raw write and flush |
| White balance, Kelvin | `0x16c`, `0x16d` | Slot | Raw write and flush |
| White balance shift | `0x1ab`–`0x1be` | **Global**, not in slot copy or BASE store | Raw write and flush |
| Highlight, shadow, color, sharpness, NR | `0x1a6`, `0x1a7`, `0x1a4`, `0x1a5`, `0x16e` | Slot | Raw write and flush |
| Effects | Mod's own store | Card file | `publish` |

Stock's apply step `0x107de90` carries the profile to live state, which stock's rules read.

## Validation before mutation

| Check | Before any write? |
|---|---|
| Parse, schema, vocabularies, ranges | Yes, at load |
| Code table rows exist | Yes, at recall |
| Preset availability and menu state | Yes |
| ISO availability and menu state | Yes |
| DR, Color, WB availability | **No**: they depend on the ISO and film written first, and stock answers only from live state |

So recall cannot validate everything before writing. Each write is remembered with its prior value. This milestone added that.

## Behavior

| Outcome | When | Result |
|---|---|---|
| Complete | Every key applied | Recipe state |
| Partial recipe | Keys this body does not apply (`exposure_compensation_thirds`, `stock_choices` entries); both are validated first since 2026-11-10 | Applied keys stand; `partial` 1, `complete` 0 |
| Skipped key | Color on a black and white film, which stock grays out and which has no effect | Counted; the rest applies |
| **Rolled back** | ISO, a preset, DR, WB or shift refused by stock, or ISO readback mismatched | Every remembered value is written back and flushed; stock's apply step runs. Equal to a plain stock recall of the slot; effects are the slot's own |
| Refused file | Invalid JSON or value | Recipe not loaded; stock slot |
| Cancel | BACK in SELECT | Stock restores; shift restored by the mod |

## Measured

All-or-nothing against stock, fresh boots on this build (`reports/custom-run/auto.json`):

| Case | Before this milestone | Now | Against the stock slot |
|---|---|---|---|
| ISO 200, DR400, Color +2 (`a-r6`) | ISO and Color applied, DR refused | Rolled back | State equal, 0 pixels, panel 0 |
| ISO 500, DR400 (`a-k7`) | ISO 500 applied, DR refused | Rolled back | State equal, 0 pixels, panel 0 |
| ISO 200, DR400 (`a-k2`) | ISO applied, DR refused | Rolled back | Film and DR equal, 0 pixels |
| ACROS, Color +1, Shadow +1 (`r8-acros`) | Color skipped | Color skipped, Shadow applied | See validation |

Each stage that can fail was exercised: preset (parse level for unreachable values), ISO (no unavailable row exists in P mode, so the rollback branch was reached through DR), DR (`a-r6`, `a-k2`, `a-k7`). WB refusal by stock (Custom 2) is in the same branch; its earlier run predates rollback.

## Limits

- **Not atomic against power loss.** A power cut between writes and flush is not covered. Stock's own copy has the same window.
- White balance shift is global. A committed shift outlives the recipe, as in stock.
- The rollback restores values, not stock's internal caches. Stock's apply step recomputes live state from the profile, which the equal state and pixels support.
- ISO readback mismatch was never observed, so its rollback branch is reached only through DR.
