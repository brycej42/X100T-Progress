# X100T C1–C7 effect settings and settings storage

*FujiMod by Jake, including the stock-choice and recipe designs this follows. Grain, Halation and Color Chrome, the recipe field names and `lib/cardio-replace` by Taylor Chapman (heytchap). X100T research, testing and development by Bryce Joles.*

2026-11-05. Evidence level: stock firmware under emulation, with the mod as emulated ARM and native key input. Nothing here has run on a camera. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY.**

## Result

Stock C1–C7 keep doing their own work, and effects now travel with them. Each slot holds its film and other stock custom values in stock's own storage, and Grain, Halation (including RED) and both Color Chrome controls on the card. Recalling a slot changes effects in RAM immediately, before the next photograph.

## What was reused

| Source | Reused | Different here |
|---|---|---|
| Jake, `lib/resources` stock choices | Wrap stock's one profile copy; extensions travel with it | Binary record rather than `SETTINGS.JSN`: the JSON codecs are not ported |
| Jake, `recipes` | Stock event map, preview and accept model, custom field comparison (`recipes_stock_edited`) | Stock slots stay visible. Jake's build replaces them with recipe assignments |
| Taylor, `lib/settings` recipe schema | Field names `grain_roughness`, `grain_size`, `color_chrome_effect`, `color_chrome_fx_blue` and their value order | Halation has no recipe field yet; `halation_strength` and `halation_color` are named to match, with RED added |
| Taylor, `lib/cardio-replace` | Read-back verification; the finding that stock has no rename | Two alternating files instead of a temporary commit file, so no delete or recovery pass is needed |
| Taylor, a private branch | Reviewed | Not needed: removing the card powers stock down in the emulator |

## Stock lifecycle on X100T

Measured with trace hooks, then read from code. X70 addresses do not apply.

| Routine | Address | Role |
|---|---|---|
| Profile copy | `0x8b46ec` | 42 settings, including film `0x193`, by read `0x8a35b8` and write `0x8a9bb8` |
| Apply mode | `0x107f4a4` | Selects a slot: `copy(slot, 8)`, or BASE from a snapshot |
| Profile kind | `0x107f5c0` | 1 enter, 2 leave, `0x15` stage current, `0x52` reset, `0x53` save |
| Restore | `0x107e634` | Leaves an edit, on some paths |
| Menu context | `0x107e670` | Sources `0x1c` and `0x1e` cancel a SELECT popup |

| Action | Stock does | Effects do |
|---|---|---|
| Move through SELECT, Q or Fn | Copies each slot into current | Preview, RAM only |
| SELECT: OK or half-press | Keeps it | Commit |
| SELECT: BACK | Restores | Restore |
| Q: BACK, Q, OK or half-press | All four kept the preview | Commit |
| EDIT page opens | Copies slot into current | Show the slot's effects |
| SAVE CURRENT SETTINGS | Stages settings from before entry | Same |
| BACK, then OK in "SET OK?" | `copy(8, slot)` | Store in the slot |
| CANCEL in that dialog | Kind 2 | Slot unchanged |

Stock offers its dialog only if its own fields differ from the slot, so a slot differing only in effects gets none. In that case, kind 2 compares 41 of stock's fields (`0x275` is conditional and left out) and stores the effects when they match. A difference means the dialog was shown and canceled.

A slot with no stored effects recalls as Off, which is stock's own look.

## Storage

`FUJIMOD/EFFECTS.BIN` and `FUJIMOD/EFFECTS.ALT`, 512 bytes each.

| Offset | Field |
|---|---|
| 0 | Magic `FXS2`, version 2, generation, size, set count, set size, 2 reserved words |
| 32 | Eight sets of 36 bytes: C1–C7, then current |
| 320 | 188 reserved bytes, preserved by saves |
| 508 | CRC-32 |

A set is `present`, 16 value bytes and a 16-byte `recipe` field. Values 0–5 are the six effects; the rest are preserved.

A save writes the older file, closes it, reads it back and compares it. Only then does the generation advance. Load reads both files and takes the newest valid one. There is no rename, delete or truncation step, and neither file is ever written while it is the only valid copy.

A version 1 `EFFECTS.BIN` reads as generation 0, so the first save goes to `EFFECTS.ALT` and leaves it intact.

## Preparing for recipes

The `recipe` field holds the 8.3 name Jake's `SETTINGS.JSN` assigns to a slot, so a slot can point to a recipe without a new format. Value indices are stable keys that map to named recipe fields, and spare values and reserved space survive saves. Film Editor fields can use those.

## JPEG verification

Seven slots, each with a different film and effects, built by native keys with a clean shutdown and cold boot between slots. References set the same film and effects directly on a fresh card. All seven were recalled and compared again on the final build (`final1`–`final7`). The behavior, card and power-cut runs came before two later edits, removal of a log line and nothing else in the mod.

| Slot | Film | Effects | Against reference |
|---|---|---|---|
| C1 | Velvia | Grain Strong Large | 0 differing values |
| C2 | ACROS | Halation Strong RED | 0 |
| C3 | Classic Negative | Chrome Strong, FX Blue Strong | 0 |
| C4 | ETERNA | Grain Weak, Halation Medium Warm, Chrome Weak | 0 |
| C5 | PRO Neg. Std | All Off | 0 |
| C6 | Classic Chrome | Halation Weak Neutral | 0 |
| C7 | ASTIA | Grain Weak, FX Blue Weak | 0 |

| Check | Result |
|---|---|
| C1, C2, C1 in one session | Frames 1 and 3 equal plain C1 frames, 0 differing values; C2 frame equals C2 |
| Selected through Q | Equal to the slot |
| Selected through Fn picker | Equal to the slot |
| SELECT BACK, EDIT BACK | Equal to no recall; nothing saved |
| Effects-only save | Stored and recalled |
| RAW+JPEG from a slot | RAF saved, one run, one repeat, effects correct. Not compared by pixels |
| Film bracket from a slot | Three frames, three runs |

Grain differs per frame by design (`seed + runs × 40503`), so frames compare with the same frame number.

## Failure tests

| Case | Result |
|---|---|
| Power cut at 0, 100k, 300k, 500k instructions into a save | Previous settings, generation 30, image equal |
| Power cut at 600k to 5M | New settings, generation 31, image equal |
| Newest file damaged | Previous generation loads |
| Both files damaged | Effects Off, film from stock |
| Different card | Stock slot and film, effects Off |
| No card | Load and save report status 2, no crash |
| Full card, both files present | Save succeeds |
| Version 1 file | Loads, upgrades, reloads |

A cut never produced Off or a partial record. In the previous design the 600k case lost the settings.

## Host crash

Long English-media sessions followed by a shot still crash the host process inside native `board.run`. A session of 22.7 billion instructions crashed on its first shot. That is the known unexplained crash, not a guest failure. Tests avoid it with shorter sessions; the cause is still unknown.

## Limitations

| Item | Status |
|---|---|
| Effects live on the card | With another card or none, slots recall stock values and effects Off |
| First save on a fresh card | There is no previous copy until a second save |
| Custom list | Fixed: official icons. See `X100T_FILM_EDITOR_CONTRACTS.md` |
| Information screen | Fixed. The FILM tile was blank for all nine added films, not only Classic Negative |
| Slot effects in menus | EDIT and SELECT do not show effect values |
| Stock reset of a slot (`0x52`) | Implemented; not run |
| Physical Fn button | No located input in the model. Tested through DOWN, whose Fn number is Inferred |
| Q dial | Provisional model, two rows per detent |
| Q exits all keeping the preview | Emulated only. Jake's X70 notes describe separate SET and BACK keys |
| Write-protected card | Unknown |
| Real card, power loss and filesystem behavior | Unknown. The emulator's card has no real write ordering |
| Named recipes, card films | Read only, from card files. See `X100T_FILM_EDITOR_CONTRACTS.md` |
| On-camera Film Editor | Not implemented: blocked on the menu framework port |
| Q and Fn effect rows | Not implemented |

## Memory and safety

This adds five stock hooks: the profile copy and four observers. Code is 227,520 bytes, still in scratch at `0x5a0000`, which is not a safe location. Settings persistence says nothing about boot or code placement. **NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY.**
