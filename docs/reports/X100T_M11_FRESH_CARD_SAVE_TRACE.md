# X100T milestone 11: fresh-card effects save

*FujiMod by Jake Teton-Landis. X100T research and development by Bryce Joles.*

2026-11-10. Fresh emulated boots of the unchanged milestone 10 image (`cde8e702…`). Script `reports/m11_fresh_card.py`; records `reports/custom-run/fc-*`. **Resolved: not a defect. The milestone 10 observation was a test-script artifact.**

## Cause

The milestone 10 cut series opened GRAIN EFFECT and chose popup row 0, Off. On the `build7` card grain was stored as Weak (1), so row 0 was a change and stock committed it. On a fresh recipe card no effects file exists, so grain starts Off (0): row 0 was the value already set. Stock commits nothing for an unchanged choice, so no save started. The "nested menu stayed open" record came from the reference run, whose script deliberately ends inside the popup without OK or EXIT. VERIFIED THROUGH EMULATION below.

## Results

Each run: native install on `build7` NAND, the card shown, a key script, save media, power off; then a fresh boot from the saved media.

| Run | Card | Action | Saves | File written | Generation | Menu after | Cold boot loads |
|---|---|---|---|---|---|---|---|
| `fc-blank-weak` | Blank, no `FUJIMOD` | Grain Off → Weak | 1 | `FUJIMOD/EFFECTS.BIN` created with its folder | 1 | Closed, reopened | Weak, generation 1, from BIN |
| `fc-fujimod-weak` | `FUJIMOD` folder only | Same | 1 | `EFFECTS.BIN` | 1 | Closed, reopened | Same |
| `fc-films-weak` | Three card films | Same, after discovery | 1 | `EFFECTS.BIN` | 1 | Closed, reopened | Same |
| `fc-recipes-weak` | Recipes; C1 recalled first | Same, after a recipe recall | 1 | `EFFECTS.BIN` | 1 | Closed, reopened | Weak, with C1's Halation and film 25 |
| `fc-blank-twice` | Blank | Weak, then Strong | 2 | BIN, then ALT | 2 | Closed twice | Strong, generation 2, from ALT |
| `fc-existing-weak` | `build7` card with both files | Weak → Strong | 1 | Older file replaced | 31 | Closed | Generation 31 |
| `fc-blank-noop` | Blank | Off chosen while Off | 0 | None | 0 | Closed, reopened | Defaults |
| `fc-blank-cancel` | Blank | Weak highlighted, BACK | 0 | None | 0 | Closed, reopened | Defaults |

Menu words: descents equal returns after every action; MENU_ACTIVE back to 0 (VERIFIED THROUGH EMULATION). Native settings unchanged except the recalled C1 in `fc-recipes-weak`, as expected.

## First-write path (VERIFIED IN SOURCE, observed by result)

1. Commit hook `0x107ec68` (event `0x11`, OK) reports a changed effects value; `fx_settings_request_save` sets the save pending.
2. Next settings tick: `pack`, `make_path`, `storage_submit_name` makes `FUJIMOD` if absent (`made_folder`).
3. Open, write and close through stock's storage calls; the target alternates by generation.
4. Store returns to idle; `saves` counts; the menu was closed by stock's own handling before the write.

## Gate 16

Resolved: the first-use menu behaves correctly in every defined storage condition tested. The cut series should choose a value different from the stored one; `reports/storage_batch.py` uses the `build7` card, where it does.
