# X100T milestone 25: host-only feature, the recipe editor (Gate 6)

*X100T research and development by Bryce Joles. Recipe schema by Jake Teton-Landis (film identities) and Taylor Chapman (effect keys), as used by the emulator mod's parser.*

2026-11-16. Module: `src/x100t_dev/recipe_editor.py`. Tests: `tests/test_m25_recipe_editor.py` (31). **Host only: no firmware change, no installable or bootable artifact, no camera.**

## Why this feature

The project already has a real card-recipe parser (`mod/x100t_fx_recipes.c`) that the X100T emulator mod runs, and the suite already compiles it for the host with AddressSanitizer and UBSan. A host editor that produces files for that parser:

- improves the recipe and C1–C7 workflow, the feature X100T owners ask for most (fujimod issue #29);
- reuses existing infrastructure;
- can be checked against an **independent oracle**, the production parser itself, without hardware.

## What it does

- **Model and validation.** A `Recipe` with the parser's keys:
  - film simulation;
  - dynamic range (DR100/200/400/Auto);
  - white balance (11 stock modes, plus Kelvin over the 31 stock steps);
  - WB shift −9…+9;
  - highlight, shadow, color, sharpness and high-ISO NR as integers −2…+2;
  - stock ISO menu values;
  - exposure compensation in thirds;
  - name, author and description with the parser's length limits;
  - the emulator-mod effects: grain, Color Chrome, halation.

  Values outside a domain are refused, never rounded.
- **Native versus mod labelling.** Each film and effect carries a `native` flag. Provia through Sepia are native to the X100T 1.11; Eterna, Classic Negative, Eterna Bleach Bypass, Nostalgic Negative, Reala Ace, Acros and all effects are **emulator-mod** features. `validate(native_only=True)` refuses mod values, and `capabilities()` reports them, so a recipe cannot present a mod feature as a native X100T control.
- **Not-applied keys.** Exposure compensation is parsed but not applied on this body (the parser marks it *partial*); `capabilities()` lists it.
- **Save, recall and slots.** `CardLayout(root)` writes `FUJIMOD/RECIPES/<FILE>.JSN` and `FUJIMOD/SETTINGS.JSN` (`{"recipes":{"c1".."c7": FILE}}`) **only inside the given host directory**. It validates before writing anything, keeps unrelated slots byte-identical, and produces deterministic bytes.

## Verification (independent oracle)

| Test group | What it establishes |
|---|---|
| Table drift (3) | The editor's film, DR, WB, ISO, Kelvin and effect tables equal the ones extracted from the parser's C source |
| Valid output (3 + all films) | Every saved recipe, native or mod, and every one of the 21 film names **loads in the real parser** |
| Invalid edits (15) | 13 invalid values (tones ±3, ISO 300, WB shift ±10, unknown film, DR800, an unsupported WB mode, bad effect levels, EC 10, a name over 63 characters, an unknown key), a non-integer tone and a wrong Kelvin step are each refused by **both** the editor and the real parser |
| Partial key | Exposure compensation loads with `partial=1` and is labelled not applied |
| Native/mod (2) | `native_only` refuses mod films and effects; capabilities label them |
| Stricter rules (1) | The editor additionally requires Kelvin ⇔ `wb_kelvin` (documented, conservative) |
| Persistence (5) | Save → reload round trip; deterministic bytes; slot isolation (editing c3 leaves the other six byte-identical); the real parser assigns all 7 slots from `SETTINGS.JSN`; a refused save writes nothing; writes stay inside the root |

All 31 pass. Existing film-simulation, card-film, recipe, C1–C7, ISO and effect tests are unchanged and still pass in the full regression.

## Status

- This is **host tooling**. It strengthens the evidence for the `recipes` feature but does not change its tracker status (EMULATOR_ONLY), and it is **not** the FujiMod `film-editor` feature (still NOT_IMPLEMENTED).
- Not demonstrated yet: an emulator run that **recalls** an editor-written recipe through C1–C7 and checks the rendered JPEG. That is M26 priority 1.
- Nothing here says anything about the physical X100T.
