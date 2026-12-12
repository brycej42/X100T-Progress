# X100T M76: native text entry

*X100T research and development by Bryce Joles. Credits: Jake Teton-Landis, itsties (Ties), andywot (HTCake), Christopher Rudmin (Christopherru), Taylor Chapman, MariMul, frogboy33b, Bryce Joles, tho160.*

2026-12-11. Emulator only.

**Status: a reusable native text-entry mechanism exists and is validated through native keys (X100T_M76_TEXT_ENTRY_VALIDATION.md).** RENAME RECIPE is its first caller (X100T_M76_RECIPE_NAMING.md).

The mechanism is built from verified native primitives: approach D of the M76 order. It does not use stock's keyboard.

## Approaches considered

| Order | Approach | Outcome |
|---|---|---|
| A | An existing authorized controller | Not available. Ties' a private upstream change implementation is not in this workspace and its permission is unknown (M61). Nothing was copied. |
| B | Stock's keyboard routine with a caller buffer | Not usable (see below). |
| C | Our own controller on verified stock keyboard resources | Not pursued. Stock's keyboard screen (0x927) is drawn only from the wireless state machine; hosting it elsewhere needs that state machine's context, which is not modeled. |
| D | Our own controller on verified native primitives | **Built.** |

**Why B is not usable.** Stock's keyboard engine (init 0x107c714, dispatch 0x107b2c4) takes no buffer argument (X100T_M62_NATIVE_KEYBOARD.md):
- it reads and writes the wireless-name settings 0xb0/0xb1;
- it is hosted only by the wireless application's state machine (state 0x24, handlers 0xfe80e8/0xfe81d8, screen 0x927).

Using it would mean storing recipe text in the wireless-name setting, which M76 forbids.

## Design

A native page drawn by stock's page screen, rows, lists, font and keys, using the menu framework every mod page uses (`src/x100t_dev/fx_menu.py` `text_entry_page`; `mod/x100t_text_entry.c`).

| Row | Setting | Behavior |
|---|---|---|
| (RECIPE) | 0x411 | RENAME RECIPE only: the library's rows; OK starts the edit from that recipe's name |
| NAME | 0x40c | the text being edited, drawn as the row's own label; its one list entry is the text again |
| CHARACTER | 0x40d | A–Z, 0–9, `-`, `.`, SPACE: the characters stock's keyboard offers (M61). OK appends one; the list reopens on the last character chosen |
| DELETE | 0x40e | LAST CHARACTER, ALL CHARACTERS |
| SET | 0x40f | the edited text becomes the caller's |

The page itself:
- the page is group 0x15 (a spare titled group, M65), page setting 0x410;
- it is listed last on SHOOTING MENU 6;
- the rows are action settings (`x100t_fx_setting_slots` kind A). Stock's own writes of them are ignored. Each OK in a list reaches `x100t_fx_commit` once with (setting, key), which calls `fx_text_commit`;
- the label texts are reserved menu texts the mod rewrites with glyphs 0xE100 + character, as the recipe labels are.

**Context and lifetime.** The context is caller-owned: `x100t_fx_text`, STATE + 0x1a00, 256 bytes, a new state block. It holds the host's plan, the edit state, a report, the edited text and the set text, each up to 63 characters. The length limit is 24 for RENAME RECIPE. Entering the page starts a new edit; that is detected from the menu manager's current node in the settings tick. Leaving with BACK without SET discards it.

**Why the text is a label, not a value.** The first prototype (plan-text-value) drew the text as the row's right-aligned value. A value's position is fixed from its measured width at build time, so a long text ran past the arrow (`reports/m76-prov/text-limits-sheet.png`). The row's left-aligned label holds 24 characters with room to spare (`text-label-sheet.png`).

## Build-time callers

| Build | Page | SET |
|---|---|---|
| Default | RENAME RECIPE | renames the chosen recipe's file through UPDATE RECIPE's transaction |
| `X100T_FX_DEFINES=X100T_TEXT_ENTRY_DIAGNOSTIC` (development only, never the default) | TEXT ENTRY | stores the text; entering prefills `X100T` and then the last set text, so the engine is tested alone |

The M65 capacity build uses the same groups and settings and has neither.

## Limits

- Characters are the stock keyboard's set. Lower case and punctuation beyond `-` and `.` cannot be typed, so names using them are not opened (they are never truncated).
- A leading space shows as an indent and a trailing space does not show; RENAME RECIPE refuses a name that starts or ends with a space.
- There is no cursor: editing is append and delete-last, as on stock's keyboard without its cursor keys.
- Physical behavior is not verified (B-01).

NO SAFE REGION VERIFIED. PHYSICAL TESTING NOT READY. NO CAMERA EXECUTION. GO/NO-GO: NO-GO.
