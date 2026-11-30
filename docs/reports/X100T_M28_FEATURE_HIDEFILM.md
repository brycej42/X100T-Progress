# X100T milestone 28: hide-films, card-film part (Gate 3)

*X100T research and development by Bryce Joles. Feature definition and settings format from FujiMod's hide-films by Jake Teton-Landis (`hide-films` (private source), read on the private upstream repository main; specification only, no code reused). Card films and the recipe system are this project's emulator mod.*

2026-11-18. **Emulator only. No camera, no card media, no firmware change.**

## What FujiMod's hide-films is

The README in the private upstream repository main defines it:

- Films are hidden by stable ID in SETTINGS.JSN as `{"films": {"hidden": [...]}}`. IDs 0–23 are built-in films; 200–215 are card films.
- Hidden films leave every film picker **except the film the camera is set to**, which keeps developing as before.
- Without a saved set, MONOCHROME, the ACROS variants and SEPIA start hidden.
- A HIDE FILMS page on the camera edits the set.

## What M28 implements (emulator mod)

`mod/x100t_fx_recipes.c`, SHA-256 `0dcb5e34…` (was `f7eb3359…`; the 39-line diff is in `reports/m28-prov/x100t_fx_recipes.c.diff`):

1. **Parse.** SETTINGS.JSN `films.hidden` sets a bit for each integer card ID 200–215. Strings, out-of-range values and built-in IDs are ignored.
2. **Publish later.** Card films still load and validate as before, but their picker rows now publish after SETTINGS.JSN has been read, or found absent, in ID order, skipping hidden IDs **unless the film is the current setting**.
3. **Reset.** A reload forgets the hidden set with everything else.

**Host harness** (`src/x100t_dev/still_effects.py`), all read-only reporting:

- `pickers`: each film picker's keys;
- a `RELOAD` drive token wrapping the existing test reload;
- `--peek`, from M27.

**Not implemented:**

- hiding built-in films (IDs 0–23);
- the default hidden set;
- the HIDE FILMS page.

So the tracker keeps **hide-films NOT_IMPLEMENTED**, with a PARTIAL note. The brief's definition (hide custom film slots) is met; FujiMod's full feature is not.

## Tests

`tests/test_m28_hide_films.py` (replay tier) runs fresh emulator boots `m28-hf-*`. The cards are `reports/native-recipes/base1.json`, with only SETTINGS.JSN changed (`reports/m28-prov/hide-films/`).

| Test | Result |
|---|---|
| Specs differ from base1 only in SETTINGS.JSN | pass |
| No hidden set: cards 24/25/26 in all four pickers (SHOOTING menu, Fn, custom, Q) | pass |
| No hidden set reproduces the recorded `base1-c4` run: readback, recipe status, **JPEG patch means** | pass, identical |
| Hide 201 / all / 200: rows leave every picker; all three cards still load (`card_valid` = 0b111) | pass (3 cases) |
| Stock rows untouched by hiding | pass |
| A recipe naming hidden film 201 still applies (film 25, equal to recorded `base1-c2`) | pass |
| Invalid entries (`"201"`, 999, 199, 5, 7, −1, 2.5) hide nothing | pass |
| The selected film keeps its row (C1 sets film 24, then RELOAD) | pass |
| Recipe system unchanged by the mod change (C7, ISO/DR acceptance, two rollbacks vs M26) | pass (4 cases) |

The ISO ≥ 2500 shot limitation (`0xfff30004`) is unchanged and was not touched.
