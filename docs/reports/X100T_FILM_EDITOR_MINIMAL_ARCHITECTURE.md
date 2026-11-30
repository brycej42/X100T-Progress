# X100T film editor: minimal architecture

*FujiMod and its film editor by Jake Teton-Landis. Per-channel curve and hue research by MariMul and Christopher Rudmin. X100T research and development by Bryce Joles.*

2026-11-10. Architecture study only. **No editor code was added** and no menu resources were allocated. Depends on an executable placement that is not verified: **NO SAFE REGION VERIFIED.**

## Jake's X70 editor, measured from source (UPSTREAM SOURCE FACT)

| Part | Lines | Role | Camera-specific? |
|---|---|---|---|
| `film-editor/film_edit.c` | 211 | Copy a group from a source film, move a curve handle, edit a matrix cell, saturation, hue rotation, JSON formatting and file naming | No: pure `struct film_recipe` math and text |
| `film-editor/film_editor.c` | 1,342 (107 functions) | Screens, input, preview, save, reload | Yes: built on the canvas host |
| `lib/menu` (canvas, canvas host, picker and more) | 4,674 | Custom drawing over stock menus | Yes: X70 hooks and layouts |
| `lib/menu-dialog`, `lib/menu-text` | 606, 333 | Dialogs, text | Yes |
| `lib/cardio`, `lib/settings`, `lib/session-ui` | 392, 634, 164 | Card I/O, JSON codecs, session | Partly |

Compiled sizes could not be measured: the sources need `api.h`, which Jake's build generates. **UNKNOWN**; by line count the UI side is roughly thirty times the editing logic (INFERRED).

## What X100T already has (VERIFIED IN EMULATION)

| Need | X100T component |
|---|---|
| Reading card films, schema checks, `base` inheritance | `parse_film`, `film_layer` in `mod/x100t_fx_recipes.c` |
| Discovery and IDs | `mod/x100t_fx_directory.c` (this milestone) |
| Processing a card film | Adapter `film_card_recipes`, 116-byte ABI unchanged |
| Native rows, popups and two-level menus | `fx_menu.py`, `x100t_fx_settings.c` nested menus |
| Card writes with alternating files | `x100t_fx_settings.c` (EFFECTS.BIN / EFFECTS.ALT) |
| Stock film sources | `x100t_film_sources`, generated from X100T tables |

## Minimal native editor (proposal)

Stock's own popup lists, as the effects rows use, instead of a canvas:

| Screen | Native form | Edits |
|---|---|---|
| FILM EDITOR row | One row in the shooting menu, opening a second level | |
| Film | Popup of loaded card films | Which file |
| Copy from | Popup of the 20 films | Whole recipe, or one group (Jake's `film_edit_copy_group`) |
| Color | Popups: saturation −30 % to +30 %, hue −15° to +15° in steps | `film_edit_saturation`, `film_edit_rotate` |
| Tone | Popups: shadows and highlights handle steps | `film_edit_move_handle` |
| Save | Stock confirmation | Writes the JSON, then the loader's idempotent reload |

Matrix cells and per-point curve editing stay out: a popup list cannot express them well.

## Estimated cost (INFERRED)

| Item | Code | Data |
|---|---|---|
| `film_edit.c` logic ported | 2 to 3 KB | One working `struct film_recipe`, 116 B |
| JSON writer for the film schema | 3 to 4 KB | Reuses the 4 KB parser text buffer |
| Native rows and handlers | 2 to 3 KB | Menu table words, about 200 B |
| Save through the existing store path | About 1 KB | |
| **Total** | **8 to 11 KB** | **Under 0.5 KB new** |

Against 66,464 bytes of code today (`X100T_CODE_SIZE_AUDIT.md`). The X70 canvas route would be several times larger and needs X70-specific hooks re-located on X100T.

## Requirements before any implementation

1. A verified executable placement and hook contract.
2. Popup capacity for the value lists, measured in emulation.
3. Writing card films safely: the effects store's alternating files show the method; a film file has no alternate yet.
4. Live preview: `film_preview` exists on X70; X100T has no equivalent. Without it, the user sees changes only after saving.
5. Stock physical navigation only: no new key handling.

## Not decided

Whether a popup editor is useful enough to justify its code before placement is verified. That is Bryce's decision.

## Milestone 12 findings, 2026-11-11

- Native icon drawing: the Q tile has its own 80 × 48 vector icon, separate from the 36 × 36 picker icon; icons are GVFF paths parsed near `0x979a00` (`X100T_M12_Q_MENU_ICON_RESEARCH.md`). An editor can draw state into per-film icons without new drawing code.
- Records must keep one shape (105 points); why other sizes fail is UNKNOWN.
- Menu cost at sixteen card films equals four within 0.8 %.
- Space: 57,632 bytes free at sixteen card films, enough for the 8–11 KB estimate (still unverified). Overlaying grain scratch (12,288 bytes, exact) is the first reserve if needed.
- No editor code was added.
